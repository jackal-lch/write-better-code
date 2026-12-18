---
name: wbc-prune-context
description: Audit unstructured agent-facing instructions, rules, skills, and spec docs in a repository, replace mechanically enforceable prose with code/types/lints/tests, and run a blinded ablation eval to prune text that does not earn its context window. Use only when explicitly asked to audit or prune repo instructions/context.
---

# Prune agent-facing context with empirical ablation

Unstructured agent-facing prose (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, local skills, spec/architecture docs) has a real token, latency, and distraction cost. Convert enforceable claims into executable code first, then keep remaining prose only if a blinded ablation proves it earns its context window.

Keep all temporary clones, transcripts, and evaluation outputs outside the repository (in `$TMPDIR`). Preserve shipped deliverables and historical archives unless the user explicitly authorizes changing them.

## Stage 1: Inventory and classify

Run the bundled inventory script against the target repository:

```sh
python3 scripts/inventory.py --repo /path/to/repo
```

1. Separate **repo-development instructions** (root agent files, editor/agent rules, local skill symlinks, contributor/test guides, active specs) from **shipped deliverables** (packaged user skills/templates) and **historical archives** (`archive/`, `evaluations/`). Confirm deletion scope with the user if shipped deliverables or archives are present.
2. Classify every material claim across in-scope files into one of three buckets:
   - **Restates code or types** — already visible in source, schemas, or CLI help → **delete**.
   - **Mechanically enforceable** — layout rules, import boundaries, packaging manifests, link checks, naming/style, or invariant assertions → **convert into types, linters, CI, or fast unit tests first, then delete the prose**.
   - **Irreducible judgment call** — product scope boundaries, evidence honesty, tradeoff priorities → **candidate to keep only if concise and validated in Stage 3**.

## Stage 2: Enforce before pruning

1. Implement executable guards (types, compiler checks, linters, or fast unit tests) for every mechanically enforceable claim.
2. Verify each new guard rejects a concrete seeded violation and passes on the clean repo.
3. Delete dead or code-restating prose, move completed milestone logs out of active specs into archive records, and draft a concise domain-only root instruction candidate (`B`) plus a minimal root instruction candidate (`C`, e.g. test command only).

## Stage 3: Pre-registered blinded ablation eval

Before keeping any remaining instructions or local skills, prove their value empirically using `scripts/ablation.py`:

1. **Pre-register before running**:
   - Pick 1–2 representative real tasks from the repository that exercise its core invariants and boundaries.
   - Define an objective automated probe command (returning JSON `{"score": ..., "max_score": ..., "checks": {...}}`) plus a bounded blinded judge rubric.
   - Pre-register a numeric **prune rule** (default: drop a larger text set unless its median score beats the smaller set by at least **+2.0 points** on a 10-point scale).
2. **Isolate conditions cleanly**:
   - Build clean commits differing **only** in the unstructured text under test (zero code or test differences):
     - **A**: full current instructions and local skills
     - **B**: pruned domain-only instructions (0 extra local skills)
     - **C**: minimal root instructions only (0 skills, 0 extra doc pointers)
   - Verify isolation with `--dry-run` before spending model calls.
   - Run **at least 3 fresh isolated replicates per condition** in clean `$TMPDIR` clones with an isolated agent home (zero global skills, hooks, or prior memory leakage).
3. **Audit transcripts and grade blinded**:
   - Parse every JSONL transcript to record which docs and skills were **actually opened** vs merely sitting in the repo/system prompt, alongside token counts and wall-clock duration.
   - Strip branch names, git index SHAs, condition names, and instruction-file diffs; shuffle into opaque `blind-XX` IDs; score with automated probes plus a separate read-only judge model.

Generate a starter config and dry-run:

```sh
python3 scripts/ablation.py --init-config > "$TMPDIR/ablation.json"
python3 scripts/ablation.py --config "$TMPDIR/ablation.json" --dry-run
python3 scripts/ablation.py --config "$TMPDIR/ablation.json"
```

## Stage 4: Apply prune rule and report

1. Apply the pre-registered prune rule strictly: delete every instruction block or local skill link that fails to beat the smaller set by the threshold.
2. Inspect every failure or subtle defect observed across all replicates. Turn recurring failure modes into executable tests or linters—never add new prose reminders.
3. Re-run the full repository test suite and link checks after pruning.
4. Deliver a concise scorecard reporting:
   - Byte/file reductions and newly added executable guards;
   - Per-condition median/mean scores (probes + blinded judge), median tokens, and median duration;
   - Transcript audit listing every doc/skill that was never opened and where extra text helped or hurt;
   - Explicit limits (tasks tested, sample size, and runner used).
