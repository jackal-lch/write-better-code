"""Resolve the mandatory provider baseline and optional built-in profiles."""
from collections.abc import Callable
from importlib.resources import files
import json
from pathlib import Path
from typing import NamedTuple

from ..common import Gap, excluded_subtree, keys, require
from .identity import RuleIdentity
from ..providers.go import structure as servemux
from ..providers.rust import structure as cargo_library


class Observation(NamedTuple):
    status: str
    reason: str
    locations: tuple[str, ...] = ()


class Evaluator(NamedTuple):
    check_id: str
    observations: Callable[[dict, bytes], dict[RuleIdentity, Observation | list[Observation]]]
    report_artifact: bool = False


class Profile(NamedTuple):
    language: str
    fields: dict
    rules: tuple = ()
    evaluator: Evaluator | None = None

    def missing_evaluator(self):
        return not self.rules or (self.evaluator is None and any(r["duty"] == "deterministic" for r in self.rules))


def structure_observations(selection, stdout):
    rows = {}
    for item in json.loads(stdout)["rows"]:
        ref = RuleIdentity(selection["id"], selection["version"], item["rule"], Path(selection["scope"]["resources"]).as_posix())
        rows.setdefault(ref, []).append(Observation(item["status"], item["reason"], tuple(item["locations"])))
    return rows


STRUCTURE_PROVIDERS = {"go-http-servemux": servemux, "rust-cargo-library": cargo_library}


def structure_selection(policy):
    return next((s for s in policy.get("rulesets", []) if s["id"] == "repository-structure"
                 and s["profile"] in STRUCTURE_PROVIDERS), None)


CATALOG = {
    "repository-structure": {
        "1.0.0": {
            "go-http-servemux": Profile("go", {"resources": "directory", "router": "file"},
                                        tuple(servemux.LAYOUT["rules"]), Evaluator(servemux.CHECK, structure_observations)),
            "rust-cargo-library": Profile("rust", {"resources": "directory"}, tuple(cargo_library.LAYOUT["rules"]),
                                          Evaluator(cargo_library.CHECK, structure_observations, report_artifact=True)),
        },
    },
}


def read_pack(language):
    return json.loads(files(f"wbc.providers.{language}").joinpath("baseline.json").read_text())


def resolve_path(root, name, value, *, language="go"):
    require(isinstance(value, str) and value.strip() and "\x00" not in value and "\\" not in value,
            f"Ruleset scope {name} needs a project-relative POSIX path")
    relative = Path(value)
    require(not relative.is_absolute() and ".." not in relative.parts,
            f"Ruleset scope {name} must stay inside the project: {value}")
    path = root / relative
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError) as error:
        raise Gap(f"Cannot resolve ruleset scope {name}: {value}") from error
    require(resolved.is_relative_to(root), f"Ruleset scope {name} resolves outside the project: {value}")
    if excluded := excluded_subtree(root, language, path):
        if excluded == "environment":
            raise Gap(f"Ruleset scope {name} must stay outside the WBC environment: {value}")
        raise Gap(f"Ruleset scope {name} must stay outside excluded directory {excluded}: {value}")
    return resolved


def validate_scope(root, profile, fields, scope, *, language="go"):
    require(isinstance(scope, dict) and scope.keys() == fields.keys(),
            f"Ruleset profile {profile} requires scope fields: {', '.join(fields)}")
    paths = {name: resolve_path(root, name, scope[name], language=language) for name in fields}
    if profile == "go-http-servemux":
        require(not paths["resources"].is_relative_to(paths["router"]),
                f"Scope conflict: resources directory '{scope['resources']}' cannot equal or be inside "
                f"router file '{scope['router']}'")
    for name, path in paths.items():
        require(all(parent.is_dir() for parent in path.parents if parent.is_relative_to(root) and parent.exists()),
                f"Ruleset scope {name} has a non-directory parent: {scope[name]}")
        if path.exists():
            kind = fields[name]
            require(path.is_dir() if kind == "directory" else path.is_file(),
                    f"Ruleset scope {name} must name a {kind}: {scope[name]}")


def resolve(root, language, selections):
    require(isinstance(selections, list), ".wbc.json rulesets must be a list")
    root = Path(root).resolve()
    profiles = []
    seen = set()
    for item in selections:
        keys(item, ("id", "version", "profile", "scope"))
        identifier, version, profile = (item.get(key) for key in ("id", "version", "profile"))
        require(isinstance(identifier, str) and identifier in CATALOG, f"Unknown built-in ruleset: {identifier}")
        require(identifier not in seen, f"Duplicate ruleset selection: {identifier}")
        versions = CATALOG[identifier]
        require(isinstance(version, str) and version in versions, f"Unsupported pinned version for {identifier}: {version}")
        require(isinstance(profile, str) and profile in versions[version], f"Unknown profile for {identifier}: {profile}")
        descriptor = versions[version][profile]
        require(language == descriptor.language, f"Ruleset profile {profile} requires {descriptor.language}, selected {language}")
        scope = item.get("scope")
        validate_scope(root, profile, descriptor.fields, scope, language=language)
        profiles.append({"id": identifier, "version": version, "profile": profile, "scope": scope})
        seen.add(identifier)
    return read_pack(language), profiles


def rule_definitions(baseline, policy):
    for rule in baseline["rules"]:
        yield RuleIdentity.baseline(baseline, rule["id"]), rule
    yield from profile_definitions(policy)


def profile_definitions(policy):
    for selection, profile in selected_profiles(policy):
        yield from scoped_rules(selection, profile)


def scoped_rules(selection, profile):
    scope = Path(selection["scope"]["resources"]).as_posix()
    for rule in profile.rules:
        require(rule.get("duty") in ("deterministic", "semantic"), "Profile rules must declare their duty")
        yield RuleIdentity(selection["id"], selection["version"], rule["id"], scope), rule


def selected_profiles(policy):
    for selection in policy.get("rulesets", []):
        yield selection, CATALOG[selection["id"]][selection["version"]][selection["profile"]]


def ruleset_exceptions(policy):
    entries = policy.get("ruleset_exceptions", [])
    require(isinstance(entries, list), ".wbc.json ruleset_exceptions must be a list")
    if not entries:
        return {}
    selected = dict(profile_definitions(policy))
    exceptions = {}
    for index, entry in enumerate(entries):
        label = f"ruleset_exceptions[{index}]"
        fields = (*RuleIdentity._fields, "reason")
        require(isinstance(entry, dict) and entry.keys() == set(fields),
                f"{label} requires exactly: {', '.join(fields)}")
        for field in fields:
            require(isinstance(entry[field], str) and entry[field].strip(), f"{label}.{field} needs a non-empty string")
        ref = RuleIdentity(*(entry[field] for field in RuleIdentity._fields))
        require(ref in selected, f"{label} refers to an unselected optional duty: {ref}. "
                "Omit this entry and run prepare to see the selected obligations")
        require(ref not in exceptions, f"Duplicate optional exception for {ref}. Keep one entry with its reason")
        exceptions[ref] = entry
    return exceptions


def evaluation_gaps(policy):
    excluded = ruleset_exceptions(policy)
    gaps = []
    for selection, profile in selected_profiles(policy):
        if not profile.missing_evaluator():
            continue
        gap = {"ruleset": selection, "reason": "Selected ruleset has no evaluator. Structure evidence is unavailable."}
        if any(ref.pack_id == selection["id"] for ref in excluded):
            gap["remaining_rule_ids"] = [ref.rule_id for ref, rule in scoped_rules(selection, profile)
                                         if rule["duty"] == "deterministic" and ref not in excluded]
        gaps.append(gap)
    return gaps
