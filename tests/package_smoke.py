"""Build and run the wheel outside the source tree. Retain evidence externally."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    repository = Path(__file__).resolve().parents[1]
    base = Path(tempfile.mkdtemp(prefix="wbc-package-smoke-"))
    source = base / "source"
    source.mkdir()
    shutil.copy2(repository / "pyproject.toml", source / "pyproject.toml")
    shutil.copytree(repository / "wbc", source / "wbc", ignore=shutil.ignore_patterns("__pycache__"))
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    def command(argv, label, expected=0):
        result = subprocess.run(argv, cwd=base, env=env, capture_output=True, text=True)
        (base / f"{label}.stdout").write_text(result.stdout)
        (base / f"{label}.stderr").write_text(result.stderr)
        if result.returncode != expected:
            raise AssertionError(f"{label}: exit {result.returncode}, expected {expected}; evidence: {base}")
        return result.stdout
    command([sys.executable, "-m", "pip", "wheel", "--no-build-isolation", "--no-deps", "--wheel-dir", str(base / "wheels"), str(source)], "build")
    command([sys.executable, "-m", "venv", str(base / "venv")], "venv")
    python = base / "venv/bin/python"
    wheel = next((base / "wheels").glob("*.whl"))
    command([str(python), "-m", "pip", "install", "--no-deps", str(wheel)], "install")
    shutil.rmtree(source)
    module_path = command([str(python), "-I", "-c", "import wbc; print(wbc.__file__)"], "module-path").strip()
    assert Path(module_path).is_relative_to(base / "venv"), module_path
    # An isolated interpreter cannot see the repository or either sibling package.
    command([str(python), "-I", "-c", "import importlib.util; assert all(importlib.util.find_spec(n) is None for n in ('wbg','wbr','adapters','rulepacks','profiles'))"], "no-sibling-imports")
    fake_bin = base / "protocol-bin"
    fake_bin.mkdir()
    fake_codex = fake_bin / "codex"
    fake_codex.write_text("#!" + str(python) + "\n" + r'''
import json, os, pathlib, shlex, subprocess, sys
request = json.loads(sys.stdin.read().split("REQUEST:\n", 1)[1])
source = next(f for f in request["source_files"] if f["path"].endswith((".go", ".rs")))
citation = {"path": source["path"], "line": 1, "end_line": 1}
report = {"schema_version": 2, "review_id": request["review_id"], "binding_hash": request["binding_hash"],
          "rules": [{"id": r["id"], "status": "excluded" if r["exception"] else "pass", "reason": "Protocol fixture only",
          "assessment": {k: "Protocol fixture only" for k in ("scope", "verification", "counterexample_search", "limits")},
          "evidence": [] if r["exception"] else [citation], "missing_evidence": [], "trigger": "", "consequence": ""} for r in request["obligations"]]}
hooks=json.loads((pathlib.Path(os.environ["CODEX_HOME"])/"hooks.json").read_text())["hooks"]
payload={"session_id":"package-fixture","turn_id":"turn","model":os.environ["WBC_REVIEW_MODEL"]}
for name in ("PreModelRequest", "PostModelRequest"):
    value={**payload,"hook_event_name":name}
    if name=="PostModelRequest":
        value.update(status="completed",token_usage={"input_tokens":100,"cached_input_tokens":20,"output_tokens":50,"total_tokens":150})
    subprocess.run(shlex.split(hooks[name][0]["hooks"][0]["command"]),input=json.dumps(value),text=True,check=True,stdout=subprocess.DEVNULL)
for event in [{"type": "thread.started", "thread_id": "package-fixture"}, {"type": "turn.started"},
              {"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps(report)}},
              {"type": "turn.completed", "usage": {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 50}}]:
    print(json.dumps(event))
''')
    fake_codex.chmod(0o755)
    for language, count in (("go", 30), ("rust", 21)):
        project = base / language
        project.mkdir()
        if language == "go":
            (project / "go.mod").write_text("module example.test/wheel\n\ngo 1.22\n")
            (project / "value.go").write_text("package wheel\n\nfunc Value() int { return 42 }\n")
            (project / "value_test.go").write_text('package wheel\n\nimport "testing"\n\nfunc TestValue(t *testing.T) {\n\tif Value() != 42 {\n\t\tt.Fatal("wrong value")\n\t}\n}\n')
        else:
            (project / "src").mkdir()
            (project / "Cargo.toml").write_text('[package]\nname = "wheel-trial"\nversion = "0.1.0"\nedition = "2021"\n')
            (project / "src/lib.rs").write_text("pub fn value() -> u32 {\n    42\n}\n\n#[test]\nfn test_value() {\n    assert_eq!(value(), 42);\n}\n")
        arguments = ["--project", str(project), "--language", language, "--state", str(base / "state"), "--json"]
        cli = [str(base / "venv/bin/wbc")]
        prepared = json.loads(command(cli + ["prepare", *arguments], language + "-prepare"))
        assert len(prepared["obligations"]) == count
        checked = json.loads(command(cli + ["check", *arguments], language + "-check"))
        assert all(c["status"] == "pass" for c in checked["checks"])
        assert checked["full_policy_acceptance"]["exit_code"] == 2
        command(cli + ["status", *arguments], language + "-status", 2)
        # This installed transport control uses synthetic Codex events, not a model.
        (project / ".wbc.json").write_text(json.dumps({"schema_version": 1, "review": {
            "model": "protocol-fixture", "max_calls": 1, "token_budget": 1000, "reservation_tokens": 1000,
            "timeout_seconds": 10, "deadline_seconds": 120, "request_bytes": 512 * 1024}}))
        previous_path = env["PATH"]
        env["PATH"] = str(fake_bin) + os.pathsep + previous_path
        try:
            protocol_cli = [str(python), "-I", "-c", "from wbc import reviewer; reviewer.require_trust=lambda *a: None; from wbc.cli import main; raise SystemExit(main())"]
            reviewed = json.loads(command(protocol_cli + ["review", *arguments], language + "-protocol-review"))
            assert reviewed["report_valid"] and len(reviewed["semantic_assessments"]) == count
            command(cli + ["status", *arguments], language + "-review-status")
        finally:
            env["PATH"] = previous_path
        # Confirm data bytes, rather than only the count, survived the wheel.
        installed_pack = Path(module_path).parent / "providers" / language / "baseline.json"
        assert installed_pack.read_bytes() == (repository / "wbc/providers" / language / "baseline.json").read_bytes()
        file = project / ("value.go" if language == "go" else "src/lib.rs")
        file.write_text(file.read_text().replace("return 42", "return 41") if language == "go" else file.read_text().replace("    42", "    41"))
        failed = json.loads(command(cli + ["check", *arguments], language + "-failure", 1))
        assert failed["findings"]
    summary = {"wheel": str(wheel), "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
               "module": module_path, "providers": {"go": 30, "rust": 21}, "result": "passed"}
    (base / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({**summary, "evidence": str(base)}, indent=2))


if __name__ == "__main__":
    main()
