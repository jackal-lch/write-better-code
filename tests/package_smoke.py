"""Build and run the wheel outside the source tree. Retain evidence externally."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
import tarfile


def main():
    repository = Path(__file__).resolve().parents[1]
    base = Path(tempfile.mkdtemp(prefix="wbc-package-smoke-"))
    source = base / "source"
    source.mkdir()
    for name in ("pyproject.toml", "MANIFEST.in", "README.md", "CONTRIBUTING.md", "CHANGELOG.md", "AGENTS.md", "LICENSE"):
        if (repository / name).is_file():
            shutil.copy2(repository / name, source / name)
    for name in ("docs", "tests"):
        shutil.copytree(repository / name, source / name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(repository / "wbc", source / "wbc", ignore=shutil.ignore_patterns("__pycache__"))
    if (repository / "wbc-stack").is_dir():
        shutil.copytree(repository / "wbc-stack", source / "wbc-stack")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    def command(argv, label, expected=0):
        result = subprocess.run(argv, cwd=base, env=env, capture_output=True, text=True)
        (base / f"{label}.stdout").write_text(result.stdout)
        (base / f"{label}.stderr").write_text(result.stderr)
        if result.returncode != expected:
            raise AssertionError(f"{label}: exit {result.returncode}, expected {expected}; evidence: {base}")
        return result.stdout
    # Build the wheel from the sdist, so missing source-release inputs cannot hide.
    distribution = base / "sdist"
    distribution.mkdir()
    command([sys.executable, "-c", "import os,sys; from setuptools.build_meta import build_sdist; os.chdir(sys.argv[1]); build_sdist(sys.argv[2])", str(source), str(distribution)], "sdist-build")
    sdist = next(distribution.glob("*.tar.gz"))
    (base / "sdist.json").write_text(json.dumps({"path": str(sdist), "sha256": hashlib.sha256(sdist.read_bytes()).hexdigest()}, indent=2) + "\n")
    extracted = base / "extracted"
    with tarfile.open(sdist) as archive:
        assert not any("wbc-stack" in Path(n).parts for n in archive.getnames()), "Optional stack leaked into sdist"
        archive.extractall(extracted, filter="data")
    extracted_source = next(extracted.iterdir())
    command([sys.executable, str(extracted_source / "tests/check_docs.py")], "sdist-docs")
    for name in ("pyproject.toml", "README.md", "tests/package_smoke.py", "tests/d4_trial_control.py", "tests/README.md", "docs/ARCHITECTURE.md", "LICENSE", "wbc/skills/wbc/SKILL.md"):
        assert (extracted_source / name).is_file(), name
    command([sys.executable, "-m", "pip", "wheel", "--no-build-isolation", "--no-deps", "--wheel-dir", str(base / "wheels"), str(extracted_source)], "build")
    command([sys.executable, "-m", "venv", str(base / "venv")], "venv")
    python = base / "venv/bin/python"
    wheel = next((base / "wheels").glob("*.whl"))
    with zipfile.ZipFile(wheel) as archive:
        assert not any("wbc-stack" in n or "wbc-prevent" in n for n in archive.namelist()), "Optional stack leaked into wheel"
    command([str(python), "-m", "pip", "install", "--no-deps", str(wheel)], "install")
    shutil.rmtree(source)
    shutil.rmtree(extracted)
    metadata = json.loads(command([str(python), "-I", "-c", "import importlib.metadata,json; m=importlib.metadata.metadata('write-better-code'); print(json.dumps(dict(m)))"], "installed-metadata"))
    assert metadata["Version"] == "0.1.0"
    assert metadata["Description-Content-Type"] == "text/markdown"
    assert "# Write Better Code" in metadata["Description"]
    assert metadata["License-Expression"] == "MIT"
    license_path = base / "venv/lib"
    installed_licenses = list(license_path.rglob("write_better_code-*.dist-info/**/LICENSE"))
    assert len(installed_licenses) == 1, installed_licenses
    assert installed_licenses[0].read_bytes() == (repository / "LICENSE").read_bytes()
    module_path = command([str(python), "-I", "-c", "import wbc; print(wbc.__file__)"], "module-path").strip()
    assert Path(module_path).is_relative_to(base / "venv"), module_path
    skill_path = Path(module_path).parent / "skills/wbc/SKILL.md"
    assert skill_path.read_bytes() == (repository / "wbc/skills/wbc/SKILL.md").read_bytes()
    profile_files = ("rulesets/repository_structure/go-http-servemux.json", "providers/go/structure.py",
                     "providers/go/servemux.go", "providers/structure.py", "providers/rust/structure.py",
                     "providers/rust/modules.py", "rulesets/repository_structure/rust-cargo-library.json")
    for name in profile_files:
        assert (Path(module_path).parent / name).read_bytes() == (repository / "wbc" / name).read_bytes()
    from go_structure_trial import trial
    profile_base = base / "servemux-trial"
    profile_base.mkdir()
    trial([str(base / "venv/bin/wbc")], profile_base)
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
        installed = json.loads(command(cli + ["install", *arguments], language + "-setup"))
        assert installed["installation"]["created_configuration"]
        project_skill = project / ".agents/skills/wbc/SKILL.md"
        assert installed["agent_skill"]["scope"] == "project"
        assert project_skill.read_bytes().startswith(skill_path.read_bytes())
        skill_binding = json.loads(project_skill.read_text().split("```json\n", 1)[1].split("\n```", 1)[0])
        assert skill_binding == {"project": str(project.resolve()), "language": language, "state": str((base / "state").resolve())}
        installed_config = (project / ".wbc.json").read_bytes()
        command(cli + ["install", *arguments], language + "-setup-repeat")
        ready = json.loads(command(cli + ["doctor", *arguments], language + "-doctor"))
        assert ready["readiness"]["tools_and_configuration"] == "ready"
        assert ready["full_policy_acceptance"]["exit_code"] == 2
        command(cli + ["uninstall", *arguments], language + "-remove")
        command(cli + ["uninstall", *arguments], language + "-remove-repeat")
        assert not (project / ".wbc.json").exists()
        assert not project_skill.exists()
        assert not list(project_skill.parent.glob(".wbc-install-*"))
        command(cli + ["install", *arguments], language + "-setup-again")
        prepared = json.loads(command(cli + ["prepare", *arguments], language + "-prepare"))
        assert len(prepared["obligations"]) == count
        checked = json.loads(command(cli + ["check", *arguments], language + "-check"))
        assert all(c["status"] == "pass" for c in checked["checks"])
        assert checked["full_policy_acceptance"]["exit_code"] == 2
        assert json.loads(command(cli + ["status", *arguments], language + "-status"))["requested_scope"] == "deterministic_full"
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
        # Review configuration is a user edit. Removal must preserve it.
        command(cli + ["uninstall", *arguments], language + "-preserve-edit", 2)
        assert (project / ".wbc.json").exists()
        (project / ".wbc.json").write_bytes(installed_config)
        command(cli + ["uninstall", *arguments], language + "-resolved-remove")
        # Run the cross-state collision through installed modules and real providers.
        collision_control = r'''
import json, os, pathlib, sys
from unittest.mock import patch
from wbc import installation
from wbc.core import operate
root, language, state_a, state_b = sys.argv[1:]
config = pathlib.Path(root) / ".wbc.json"
publish = installation.publish
def collide(path, data, temporary):
    with patch("wbc.installation.publish", publish):
        winner = operate("install", root, language, state=state_b)
    assert winner["exit_code"] == 0, winner
    publish(path, data, temporary)
with patch("wbc.installation.publish", side_effect=collide):
    loser = operate("install", root, language, state=state_a)
assert loser["exit_code"] == 2, loser
identity = config.stat().st_ino
contents = config.read_bytes()
for operation in ("install", "doctor", "uninstall"):
    result = operate(operation, root, language, state=state_a)
    assert result["exit_code"] == 2, result
    assert config.stat().st_ino == identity and config.read_bytes() == contents
assert operate("doctor", root, language, state=state_b)["exit_code"] == 0
assert operate("uninstall", root, language, state=state_b)["exit_code"] == 0
assert operate("uninstall", root, language, state=state_a)["exit_code"] == 0
assert not config.exists() and not list(pathlib.Path(root).glob(".wbc-install-*"))
print(json.dumps({"language": language, "cross_state_ownership": "passed"}))
'''
        command([str(python), "-I", "-c", collision_control, str(project), language,
                 str(base / "collision-state-a"), str(base / "collision-state-b")], language + "-ownership-collision")

        # Installed Codex adapter execution with synthetic inputs. This does not
        # launch Codex or establish native activation, trust, or model receipt.
        command(cli + ["install", *arguments, "--host", "codex"], language + "-codex-setup")
        command(cli + ["doctor", *arguments, "--host", "codex"], language + "-codex-doctor")
        adapter_control = r'''
import json, pathlib, shlex, subprocess, sys
root, language, state = sys.argv[1:]
root = pathlib.Path(root)
config = json.loads((root / ".codex/hooks.json").read_text())
def event(name, **kwargs):
    payload = {"hook_event_name":name,"cwd":str(root),"session_id":"installed-protocol",
               "turn_id":"origin","source":"startup","stop_hook_active":False,**kwargs}
    command = shlex.split(config["hooks"][name][0]["hooks"][0]["command"])
    result = subprocess.run(command, input=json.dumps(payload), text=True, capture_output=True, cwd=root)
    assert result.returncode == 0, result.stderr
    value = json.loads(result.stdout)
    print(json.dumps({"event":name,"output":value}))
    return value
startup = json.loads(event("SessionStart")["hookSpecificOutput"]["additionalContext"])
raw = json.loads(pathlib.Path(startup["delivery_record"]).read_text())["payload"]
assert len(startup["guidance"]["obligations"]) == (30 if language == "go" else 21)
assert startup["guidance"]["obligations"] == raw["guidance"]["obligations"]
assert "binding" in raw["guidance"] and "binding" not in startup["guidance"]
prompt = json.loads(event("UserPromptSubmit",prompt="Protocol edit")["hookSpecificOutput"]["additionalContext"])
raw = json.loads(pathlib.Path(prompt["delivery_record"]).read_text())["payload"]
assert "binding" in raw["current"] and "binding" not in prompt["current"]
assert prompt["current"]["gaps"] == raw["current"]["gaps"]
assert event("PostToolUse",tool_name="Bash") == {}
file = root / ("value.go" if language == "go" else "src/lib.rs")
original = file.read_text()
file.write_text("package trial\nfunc Value()int{return 42}\n" if language == "go" else "pub fn value()->u32{42}\n")
early = event("PostToolUse",tool_name="Bash")
assert json.loads(early["hookSpecificOutput"]["additionalContext"])["current"]["exit_code"] == 1
finding = event("Stop")
assert finding["decision"] == "block", finding
event("UserPromptSubmit",turn_id="repair",prompt=finding["reason"])
file.write_text(original.replace("return 41", "return 42") if language == "go" else original.replace("    41", "    42"))
event("PostToolUse",turn_id="repair",tool_name="Bash")
settled = event("Stop",turn_id="repair",stop_hook_active=True)
assert "decision" not in settled, settled
current = json.loads(settled["systemMessage"])["current"]
assert not current["findings"] and current["full_policy_acceptance"]["exit_code"] == 2, current
event("Interrupt",turn_id="repair")
assert "decision" not in event("Stop",turn_id="repair",stop_hook_active=True)
'''
        command([str(python), "-I", "-c", adapter_control, str(project), language,
                 str(base / "state")], language + "-codex-installed-protocol")
        command(cli + ["uninstall", *arguments], language + "-codex-remove")
        assert not (project / ".codex/hooks.json").exists()
        native_collision_control = r'''
import json,pathlib,sys
from unittest.mock import patch
from wbc import codex_installation
from wbc.core import operate
root,language,state_a,state_b=sys.argv[1:]
hooks=pathlib.Path(root)/".codex/hooks.json"
publish=codex_installation.publish
def collide(path,data,temporary):
    from wbc.core import state_location
    from wbc.installation import locked
    project=pathlib.Path(root).resolve()
    location=state_location(project,language,state_b)
    # Isolate the native journal from the separate project-skill publication.
    with patch("wbc.codex_installation.publish",publish),locked(location):
        winner=codex_installation.native_installation("install",project,language,state_b,location)
    assert winner["status"]=="configured_unqualified",winner
    publish(path,data,temporary)
with patch("wbc.codex_installation.publish",side_effect=collide):
    loser=operate("install",root,language,state=state_a,host="codex")
assert loser["exit_code"]==2,loser
inode=hooks.stat().st_ino
data=hooks.read_bytes()
for op in ("install","doctor","uninstall"):
    result=operate(op,root,language,state=state_a,host="codex")
    assert result["exit_code"]==2,result
    assert hooks.stat().st_ino==inode and hooks.read_bytes()==data
assert operate("uninstall",root,language,state=state_b)["exit_code"]==0
assert operate("uninstall",root,language,state=state_a)["exit_code"]==0
print(json.dumps({"language":language,"native_cross_state_ownership":"passed"}))
'''
        command([str(python), "-I", "-c", native_collision_control, str(project), language,
                 str(base / "native-collision-a"), str(base / "native-collision-b")], language + "-codex-ownership-collision")

    from rust_structure_trial import trial as cargo_trial
    cargo_trial(cli, base / "cargo-trial")

    summary = {"wheel": str(wheel), "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
               "module": module_path, "profile_files": profile_files, "providers": {"go": 30, "rust": 21}, "result": "passed"}
    (base / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({**summary, "evidence": str(base)}, indent=2))


if __name__ == "__main__":
    main()
