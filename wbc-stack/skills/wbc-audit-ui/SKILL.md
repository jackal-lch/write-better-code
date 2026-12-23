---
name: wbc-audit-ui
description: Audit a web page or running frontend app across responsive viewports for layout overflow, text clipping or spill, tiny touch targets, broken images or canvases, and runtime console or HTTP errors. Use when verifying frontend layout geometry or browser runtime health, not for visual redesign, functional test authoring, or logic bug debugging.
---

# Audit web UI across responsive viewports

Use deterministic browser DOM geometry checks before relying on visual eyeballing. Keep temporary servers and Playwright packages outside the target repository.

## Workflow

1. Identify the target URL or built HTML entry point. For a static bundle (such as `dist/`), serve it from an ephemeral `127.0.0.1` HTTP server so relative assets and fonts load normally.
2. Run the bundled auditor from this skill folder:
   ```sh
   node scripts/dom-audit.mjs <url-or-file> --matrix standard
   ```
   Use `--matrix all` for the full 15-viewport sweep (`fold-narrow` 280px through `ultrawide` 3440px), `--viewports WxH@DPR,...` for targeted widths, and `--json` for machine-readable output. Pass `--playwright <path>` if `playwright` or `playwright-core` lives outside the current project; when bundled Chromium is absent, the script falls back to system Chrome/Chromium automatically.
3. Inspect each finding in source before editing:
   - **`broken`**: `blank`, `zoomedOut`, `overflowX`, `offscreen`, clipped interactive/heading `truncated`, text `spill` ≥ 6px outside its box, `brokenImage`, collapsed/stretched/blurry `canvas`, `pageerror`, `consoleError`, `httpError`. Fix or explicitly justify each item.
   - **`weak`**: `tinyTap` (< 40px on touch viewports), `tinyText` (< 11px), `overlap`, `unreachable`, missing viewport meta. Fix where user interaction or readability is affected.
   - **`info`**: informational notices (such as a 2x canvas backing cap on 3x screens).
4. After applying fixes (when edits are authorized), re-run the same `dom-audit.mjs` command on the same viewports and confirm `broken` findings dropped to zero without introducing regressions.

## Reporting and limits

Report the target, matrix/viewports tested, totals (`broken`, `weak`, `info`), and concrete CSS selectors for remaining issues. If Playwright or a browser binary is unavailable, report the unverified boundary instead of claiming layout verification. This tool verifies layout geometry and runtime errors (first 4,000 DOM elements in settled state); it does not judge visual aesthetics or multi-step business logic.
