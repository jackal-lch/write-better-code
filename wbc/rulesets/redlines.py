"""Explicit semantic review red-line obligations shared by prepare and review."""

_BASELINE_MAP = {
    "WBC-SEM-1": {
        "go": ["ARC-01", "CONC-02", "ERR-02"],
        "rust": ["ARC-01", "ASYNC-02", "ERR-02"],
    },
    "WBC-SEM-2": {
        "go": ["TEST-01", "TEST-02"],
        "rust": ["TEST-01", "TEST-02"],
    },
    "WBC-SEM-3": {
        "go": ["CONC-01", "DB-01", "CONC-03"],
        "rust": ["ASYNC-01", "ASYNC-03", "ARC-01"],
    },
}

_DEFINITIONS = (
    {
        "id": "WBC-SEM-1",
        "title": "Single Choke Point / Anti-Shadow-Path",
        "requirement": (
            "Secondary execution paths (resume, retry, queued vs immediate, async child, batch continuation, "
            "reconcile) must reuse the primary path's guarded executor/policy wrapper. Reject duplicated raw "
            "lower-layer calls unless justified in a Path Parity table in the owning design doc. "
            "Critical state (billing, tokens, quotas, terminal state) must be computed on a synchronous path, "
            "never derived exclusively from a droppable or best-effort event stream."
        ),
        "applicability": "All multi-path execution flows, async/resumable workflows, and critical state accounting.",
        "evidence": (
            "Trace the primary and every secondary execution path to confirm they share one guarded choke point, "
            "and verify critical state updates run synchronously rather than relying on a lossy subscription."
        ),
    },
    {
        "id": "WBC-SEM-2",
        "title": "Invalid Test Substitute Rejection",
        "requirement": (
            "Reject a test as insufficient acceptance evidence for an integration, API, or cross-layer claim if it: "
            "(1) stubs an internal production collaborator or callback (e.g. a lifecycle/resume hook, policy wrapper, "
            "processor, or dispatcher) instead of wiring the real component; "
            "(2) uses a test-only constructor or fixture that populates capabilities or metadata the real production "
            "entry point never populates; "
            "(3) peeks into internal storage or hardcodes internal IDs an external caller cannot obtain via public APIs; "
            "(4) tests a cross-cutting behavior on only 1 implementation of a multi-implementation interface "
            "(Provider, Backend, Transport)."
        ),
        "applicability": "All integration, API, cross-layer, and multi-implementation contract tests.",
        "evidence": (
            "Inspect test wiring from the real public entry point down to edge-only fakes, confirm public-API-only "
            "ID acquisition, and verify multi-implementation contract coverage across every real implementation."
        ),
    },
    {
        "id": "WBC-SEM-3",
        "title": "Cross-Resource State Visibility Ordering",
        "requirement": (
            "When an async transition persists both a sub-resource (e.g. a child record, task, or pending action) "
            "and a parent state or checkpoint, check for precondition races (HTTP 412/409 or equivalent state "
            "rejection) if an external consumer polls or acts on the sub-resource before the parent transition commits."
        ),
        "applicability": "Async state transitions that persist parent state/checkpoints alongside child or sub-resources.",
        "evidence": (
            "Trace persistence ordering and external consumer polling windows between sub-resource publication and "
            "parent-state visibility; verify atomic publication or safe ordering so consumers cannot observe a "
            "precondition race."
        ),
    },
)


def semantic_redlines(language):
    """Return the three explicit semantic red-line obligations mapped to the language baseline."""
    return [
        {**item, "related_baseline_rules": list(_BASELINE_MAP[item["id"]].get(language, []))}
        for item in _DEFINITIONS
    ]
