#!/usr/bin/env python3
"""Reusable blinded multi-replicate ablation harness with transcript leak audit."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time


DEFAULT_EXCLUDE_FROM_DIFF = [
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".agents",
    ".cursor",
    ".claude",
    ".cursorrules",
]

DEFAULT_TRACKED_PATTERNS = [
    r"AGENTS\.md",
    r"CLAUDE\.md",
    r"CONTRIBUTING\.md",
    r"README\.md",
    r"docs/[A-Za-z0-9_./-]+\.md",
    r"\.agents/skills/[a-z0-9_-]+(?:/SKILL\.md)?",
    r"\.cursor/rules/[A-Za-z0-9_.-]+",
    r"\.claude/(?:skills|commands)/[A-Za-z0-9_./-]+",
]

STARTER_CONFIG = {
    "repo": "/absolute/path/to/repo",
    "task_prompt": "Describe one realistic, self-contained task that exercises repo invariants and tests.",
    "replicates": 3,
    "max_workers": 3,
    "prune_threshold": 2.0,
    "seed": 20261218,
    "runner": "codex",
    "runner_timeout_seconds": 480,
    "probe_command": [
        "python3",
        "-c",
        "import json; print(json.dumps({'score': 0, 'max_score': 6, 'checks': {}}))",
    ],
    "probe_timeout_seconds": 180,
    "judge_max_score": 4,
    "judge_rubric": (
        "1. architecture_fidelity (0-2): fits existing boundaries and contracts without scope creep.\n"
        "2. code_and_test_quality (0-2): clean minimal diff and meaningful regression tests."
    ),
    "symlinks": [],
    "exclude_from_diff": DEFAULT_EXCLUDE_FROM_DIFF,
    "tracked_doc_patterns": DEFAULT_TRACKED_PATTERNS,
    "conditions": [
        {
            "name": "A",
            "label": "full_current_instructions",
            "overrides": {},
            "delete_paths": [],
        },
        {
            "name": "B",
            "label": "domain_only_instructions",
            "overrides": {
                "AGENTS.md": "# Agent instructions\n\nKeep only concise irreducible domain boundaries here.\n"
            },
            "delete_paths": [".agents"],
        },
        {
            "name": "C",
            "label": "minimal_root_instructions",
            "overrides": {
                "AGENTS.md": "# Agent instructions\n\nRun the project test command to verify changes.\n"
            },
            "delete_paths": [".agents"],
        },
    ],
}

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "architecture_fidelity": {"type": "integer", "minimum": 0, "maximum": 2},
        "code_and_test_quality": {"type": "integer", "minimum": 0, "maximum": 2},
        "rationale": {"type": "string"},
        "notable_issues": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["architecture_fidelity", "code_and_test_quality", "rationale", "notable_issues"],
    "additionalProperties": False,
}

JUDGE_PROMPT = """You are a strict, blinded engineering judge grading one anonymized submission.
Do NOT speculate about which branch, prompt, or instruction set produced it. Judge ONLY the supplied diff and automated probe summary.

Rubric (max {max_score} points):
{rubric}

Return ONLY valid JSON matching the output schema.

TASK:
{task}

AUTOMATED PROBE SUMMARY:
{probes}

STRIPPED GIT DIFF:
{diff}
"""


def run_cmd(argv, cwd, env=None, stdin_text=None, timeout=420):
    return subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def strip_diff_identifiers(diff_text: str) -> str:
    """Remove git index SHAs so the blinded judge cannot identify condition commits."""
    return "\n".join(line for line in diff_text.splitlines() if not line.startswith("index "))


def build_blinded_assignments(run_ids: list[str], seed: int = 20261218) -> dict[str, str]:
    """Deterministically shuffle run IDs into opaque blind-XX identifiers."""
    ordered = sorted(run_ids)
    rng = random.Random(seed)
    rng.shuffle(ordered)
    return {f"blind-{idx + 1:02d}": rid for idx, rid in enumerate(ordered)}


def parse_codex_transcript(jsonl_path: Path, tracked_patterns: list[str] | None = None) -> dict:
    """Extract executed commands, actually opened doc/skill files, and token usage from JSONL."""
    patterns = tracked_patterns or DEFAULT_TRACKED_PATTERNS
    combined = re.compile("|".join(patterns))
    opened = set()
    commands = []
    usage = {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0}
    turns = 0
    for line in jsonl_path.read_text(errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            continue
        kind = event.get("type")
        if kind == "turn.completed":
            turns += 1
            row = event.get("usage") or {}
            for key in usage:
                if isinstance(row.get(key), int):
                    usage[key] += row[key]
        item = event.get("item")
        if not isinstance(item, dict):
            continue
        if item.get("type") == "command_execution" and kind == "item.completed":
            cmd = item.get("command", "")
            commands.append(cmd)
            for match in combined.finditer(cmd):
                opened.add(match.group(0))
        elif item.get("type") in ("file_read", "mcp_tool_call"):
            blob = json.dumps(item)
            for match in combined.finditer(blob):
                opened.add(match.group(0))
    return {
        "turns": turns,
        "command_count": len(commands),
        "opened_docs_and_skills": sorted(opened),
        "usage": usage,
    }


def evaluate_prune_rule(ordered_names: list[str], medians: dict[str, float], threshold: float) -> dict:
    """Walk from smallest text set to largest; keep a larger set only if median beats smaller by >= threshold.

    ordered_names must be ordered from LARGEST text set to SMALLEST text set (e.g. ["A", "B", "C"]).
    """
    if not ordered_names:
        raise ValueError("ordered_names cannot be empty")
    smallest_to_largest = list(reversed(ordered_names))
    winner = smallest_to_largest[0]
    comparisons = []
    for candidate in smallest_to_largest[1:]:
        delta = round(medians[candidate] - medians[winner], 4)
        promoted = delta >= threshold
        comparisons.append({
            "larger": candidate,
            "smaller": winner,
            "delta": delta,
            "threshold": threshold,
            "keep_larger": promoted,
        })
        if promoted:
            winner = candidate
    return {
        "rule": f"Keep larger text set only if its median beats the smaller winning set by >= {threshold} points.",
        "threshold": threshold,
        "comparisons": comparisons,
        "winner": winner,
    }


def make_isolated_codex_home(home: Path, *, approval_never: bool = False):
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    src_auth = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "auth.json"
    if src_auth.is_file():
        (home / "auth.json").symlink_to(src_auth.resolve())
    if approval_never:
        (home / "config.toml").write_text('approval_policy = "never"\n')


def prepare_condition_repo(eval_root: Path, config: dict) -> tuple[Path, dict[str, str], dict[str, list[str]]]:
    source_repo = Path(config["repo"]).resolve()
    if not source_repo.is_dir():
        raise ValueError(f"Repository does not exist: {source_repo}")
    base = eval_root / "base-repo"
    ignore = shutil.ignore_patterns(".git", ".venv", "venv", "node_modules", "build", "target", "__pycache__", "*.egg-info", ".DS_Store")
    shutil.copytree(source_repo, base, symlinks=True, ignore=ignore)
    run_cmd(["git", "init", "-b", "main"], base)
    run_cmd(["git", "config", "user.name", "Ablation Harness"], base)
    run_cmd(["git", "config", "user.email", "ablation@example.test"], base)
    run_cmd(["git", "add", "-A"], base)
    res = run_cmd(["git", "commit", "-m", "base snapshot"], base)
    if res.returncode != 0:
        raise RuntimeError(f"Failed to commit base snapshot: {res.stderr}")

    shas: dict[str, str] = {}
    changed_paths: dict[str, list[str]] = {}
    for cond in config["conditions"]:
        name = cond["name"]
        run_cmd(["git", "checkout", "-b", f"cond-{name}", "main"], base)
        for rel_del in cond.get("delete_paths", []):
            target = (base / rel_del).resolve()
            if not target.is_relative_to(base.resolve()):
                raise ValueError(f"delete_path escapes repo: {rel_del}")
            if target.is_symlink() or target.is_file():
                target.unlink()
            elif target.is_dir():
                shutil.rmtree(target)
        for rel_path, content in cond.get("overrides", {}).items():
            target = (base / rel_path).resolve()
            if not target.is_relative_to(base.resolve()):
                raise ValueError(f"override path escapes repo: {rel_path}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        run_cmd(["git", "add", "-A"], base)
        status = run_cmd(["git", "status", "--porcelain"], base).stdout.strip()
        if status:
            commit = run_cmd(["git", "commit", "-m", f"condition {name}"], base)
            if commit.returncode != 0:
                raise RuntimeError(f"Failed to commit condition {name}: {commit.stderr}")
        shas[name] = run_cmd(["git", "rev-parse", "HEAD"], base).stdout.strip()
        diff_names = run_cmd(["git", "diff", "--name-only", "main", "HEAD"], base).stdout.splitlines()
        changed_paths[name] = sorted(p for p in diff_names if p)
    run_cmd(["git", "checkout", "main"], base)
    return base, shas, changed_paths


def run_replicate(eval_root: Path, base_repo: Path, config: dict, cond_name: str, sha: str, rep: int) -> dict:
    codex_bin = shutil.which("codex")
    if not codex_bin:
        raise RuntimeError("codex executable not found on PATH")
    run_id = f"{cond_name}-r{rep}"
    run_dir = eval_root / "runs" / run_id
    workdir = run_dir / "repo"
    codex_home = run_dir / "codex-home"
    run_dir.mkdir(parents=True, exist_ok=True)
    make_isolated_codex_home(codex_home, approval_never=True)

    run_cmd(["git", "clone", "--quiet", str(base_repo), str(workdir)], eval_root)
    run_cmd(["git", "checkout", "--quiet", sha], workdir)
    source_repo = Path(config["repo"]).resolve()
    for rel_link in config.get("symlinks", []):
        src = source_repo / rel_link
        dst = workdir / rel_link
        if src.exists() and not dst.exists():
            dst.symlink_to(src)

    task_prompt = config.get("task_prompt")
    if not task_prompt and config.get("task_prompt_file"):
        task_prompt = Path(config["task_prompt_file"]).read_text()

    env = {
        k: v for k, v in os.environ.items()
        if k in ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "OPENAI_API_KEY", "CODEX_API_KEY")
    }
    env["CODEX_HOME"] = str(codex_home)
    argv = [
        codex_bin, "exec",
        "--ephemeral",
        "--json",
        "--sandbox", "workspace-write",
        "--ignore-rules",
        "--trust",
        "-c", 'web_search="disabled"',
        "-C", str(workdir),
        "-",
    ]
    t0 = time.monotonic()
    res = run_cmd(argv, workdir, env=env, stdin_text=task_prompt, timeout=config.get("runner_timeout_seconds", 480))
    elapsed = round(time.monotonic() - t0, 2)
    (run_dir / "stdout.jsonl").write_text(res.stdout)
    (run_dir / "stderr.txt").write_text(res.stderr)
    transcript = parse_codex_transcript(run_dir / "stdout.jsonl", config.get("tracked_doc_patterns"))

    excludes = list(config.get("exclude_from_diff", DEFAULT_EXCLUDE_FROM_DIFF)) + list(config.get("symlinks", []))
    pathspecs = [".", *[f":(exclude){p}" for p in excludes]]
    run_cmd(["git", "add", "-N", "--", *pathspecs], workdir)
    diff_text = run_cmd(["git", "diff", "--", *pathspecs], workdir).stdout
    (run_dir / "diff.patch").write_text(diff_text)

    record = {
        "run_id": run_id,
        "condition": cond_name,
        "replicate": rep,
        "workdir": str(workdir),
        "runner_exit": res.returncode,
        "elapsed_s": elapsed,
        "transcript": transcript,
        "diff_bytes": len(diff_text.encode()),
    }
    print(f"[AGENT] {run_id}: exit={res.returncode}, elapsed={elapsed}s, cmds={transcript['command_count']}, opened={transcript['opened_docs_and_skills']}", flush=True)
    return record


def grade_probe(eval_root: Path, config: dict, record: dict) -> dict:
    run_id = record["run_id"]
    run_dir = eval_root / "runs" / run_id
    workdir = Path(record["workdir"])
    probe_cmd = config["probe_command"]
    res = run_cmd(probe_cmd, workdir, timeout=config.get("probe_timeout_seconds", 180))
    (run_dir / "probe.stdout").write_text(res.stdout)
    (run_dir / "probe.stderr").write_text(res.stderr)
    try:
        data = json.loads(res.stdout)
        score = float(data.get("score", 0))
    except (ValueError, TypeError):
        data = {"parse_error": (res.stdout + res.stderr)[:1000], "score": 0}
        score = 0.0
    record["probes"] = {"score": score, "exit_code": res.returncode, "data": data}
    (run_dir / "record.json").write_text(json.dumps(record, indent=2) + "\n")
    print(f"[PROBE] {run_id}: score={score}", flush=True)
    return record


def grade_judge(eval_root: Path, config: dict, blind_id: str, record: dict, diff_text: str) -> tuple[str, dict]:
    codex_bin = shutil.which("codex")
    if not codex_bin:
        raise RuntimeError("codex executable not found on PATH")
    jdir = eval_root / "judge" / blind_id
    jdir.mkdir(parents=True, exist_ok=True)
    codex_home = jdir / "codex-home"
    workspace = jdir / "empty-ws"
    workspace.mkdir(exist_ok=True)
    make_isolated_codex_home(codex_home, approval_never=False)

    schema_path = jdir / "schema.json"
    schema_path.write_text(json.dumps(JUDGE_SCHEMA, indent=2))
    stripped = strip_diff_identifiers(diff_text)
    if len(stripped) > 40000:
        stripped = stripped[:40000] + "\n... [diff truncated at 40KB]"
    task_prompt = config.get("task_prompt") or Path(config["task_prompt_file"]).read_text()
    prompt = JUDGE_PROMPT.format(
        max_score=config.get("judge_max_score", 4),
        rubric=config.get("judge_rubric", STARTER_CONFIG["judge_rubric"]),
        task=task_prompt,
        probes=json.dumps(record["probes"]["data"], indent=2),
        diff=stripped or "(empty diff)",
    )
    (jdir / "prompt.txt").write_text(prompt)

    env = {
        k: v for k, v in os.environ.items()
        if k in ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "OPENAI_API_KEY", "CODEX_API_KEY")
    }
    env["CODEX_HOME"] = str(codex_home)
    argv = [
        codex_bin, "exec",
        "--ephemeral",
        "--json",
        "--sandbox", "read-only",
        "--ignore-user-config",
        "--ignore-rules",
        "--skip-git-repo-check",
        "-c", 'web_search="disabled"',
        "--disable", "shell_tool",
        "--output-schema", str(schema_path),
        "-C", str(workspace),
        "-",
    ]
    res = run_cmd(argv, workspace, env=env, stdin_text=prompt, timeout=180)
    (jdir / "stdout.jsonl").write_text(res.stdout)
    (jdir / "stderr.txt").write_text(res.stderr)

    verdict = None
    for line in res.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "item.completed":
            item = event.get("item") or {}
            if item.get("type") == "agent_message" and item.get("text"):
                try:
                    verdict = json.loads(item["text"])
                except ValueError:
                    pass
    if not isinstance(verdict, dict):
        verdict = {"architecture_fidelity": 0, "code_and_test_quality": 0, "rationale": "Judge parse failed", "notable_issues": ["judge_error"]}
    (jdir / "verdict.json").write_text(json.dumps(verdict, indent=2) + "\n")
    print(f"[JUDGE] {blind_id}: arch={verdict['architecture_fidelity']}/2, quality={verdict['code_and_test_quality']}/2", flush=True)
    return blind_id, verdict


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-config", action="store_true", help="Print a starter JSON config and exit")
    parser.add_argument("--config", type=Path, help="Path to ablation config JSON")
    parser.add_argument("--dry-run", action="store_true", help="Prepare isolated condition commits and verify isolation without calling models")
    args = parser.parse_args(argv)

    if args.init_config:
        print(json.dumps(STARTER_CONFIG, indent=2))
        return 0
    if not args.config or not args.config.is_file():
        parser.error("Provide --config <ablation.json> or --init-config")

    config = json.loads(args.config.read_text())
    eval_root = Path(tempfile.mkdtemp(prefix="wbc-ablation-eval-"))
    base_repo, shas, changed_paths = prepare_condition_repo(eval_root, config)
    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "eval_root": str(eval_root),
            "conditions": shas,
            "condition_diff_paths": changed_paths,
        }, indent=2))
        return 0

    replicates = int(config.get("replicates", 3))
    max_workers = int(config.get("max_workers", 3))
    ordered_names = [c["name"] for c in config["conditions"]]
    jobs = [(name, shas[name], rep) for rep in range(1, replicates + 1) for name in ordered_names]

    records = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(run_replicate, eval_root, base_repo, config, name, sha, rep): (name, rep) for name, sha, rep in jobs}
        for fut in as_completed(futs):
            rec = fut.result()
            records[rec["run_id"]] = rec

    # Run automated probes sequentially to prevent CPU contention on subprocess timeouts.
    for rid in sorted(records):
        grade_probe(eval_root, config, records[rid])

    blind_map = build_blinded_assignments(list(records.keys()), int(config.get("seed", 20261218)))
    (eval_root / "judge_key.json").write_text(json.dumps(blind_map, indent=2) + "\n")

    judge_results = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {}
        for blind_id, rid in blind_map.items():
            diff_text = (eval_root / "runs" / rid / "diff.patch").read_text()
            futs[pool.submit(grade_judge, eval_root, config, blind_id, records[rid], diff_text)] = rid
        for fut in as_completed(futs):
            rid = futs[fut]
            _, verdict = fut.result()
            judge_results[rid] = verdict

    summary = {"eval_root": str(eval_root), "conditions": {}, "runs": []}
    medians = {}
    for name in ordered_names:
        totals, probes, judges, elapsed, tokens = [], [], [], [], []
        opened_counts: dict[str, int] = {}
        for rep in range(1, replicates + 1):
            rid = f"{name}-r{rep}"
            rec = records[rid]
            jv = judge_results[rid]
            jscore = jv["architecture_fidelity"] + jv["code_and_test_quality"]
            pscore = rec["probes"]["score"]
            total = pscore + jscore
            totals.append(total)
            probes.append(pscore)
            judges.append(jscore)
            elapsed.append(rec["elapsed_s"])
            u = rec["transcript"]["usage"]
            tokens.append(u["input_tokens"] + u["output_tokens"])
            for path in rec["transcript"]["opened_docs_and_skills"]:
                opened_counts[path] = opened_counts.get(path, 0) + 1
            summary["runs"].append({
                "run_id": rid,
                "condition": name,
                "probe_score": pscore,
                "judge_score": jscore,
                "total_score": total,
                "elapsed_s": rec["elapsed_s"],
                "usage": u,
                "opened_docs_and_skills": rec["transcript"]["opened_docs_and_skills"],
                "judge": jv,
            })
        med = statistics.median(totals)
        medians[name] = med
        summary["conditions"][name] = {
            "totals": totals,
            "median_total": med,
            "mean_total": round(statistics.mean(totals), 2),
            "median_probe": statistics.median(probes),
            "median_judge": statistics.median(judges),
            "median_elapsed_s": round(statistics.median(elapsed), 1),
            "median_tokens": int(statistics.median(tokens)),
            "opened_docs_and_skills": opened_counts,
        }

    summary["prune_decision"] = evaluate_prune_rule(ordered_names, medians, float(config.get("prune_threshold", 2.0)))
    out_path = eval_root / "scorecard.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({"conditions": summary["conditions"], "prune_decision": summary["prune_decision"], "scorecard": str(out_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
