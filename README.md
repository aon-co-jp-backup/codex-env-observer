# Open Easy Diag V2

Vendor-neutral local diagnostics for ChatGPT, Codex, Claude and Cursor. Cursor hooks can forward lifecycle JSON to the bundled adapter. Codex setup_error.json and recent sandbox logs are inspected read-only. No transcript, user email or conversation body is stored.

## Cursor
Add this to .cursor/hooks.json:
{"version":1,"hooks":{"stop":[{"command":"py -3 cursor_hook.py"}]}}
Cursor hook input is normalized to open-easy-diag/1 and appended locally.

## Codex
py -3 -m codex_env_observer.v2 status
py -3 -m codex_env_observer.v2 failure "setup refresh failed"
py -3 -m codex_env_observer.v2 recovery INCIDENT_ID

The tool reports observed facts only. Future recovery ETA is unavailable. Data stays under the user's home directory.

Run diagnostics and automatically test recommendations with: py -3 -m codex_env_observer.v2 status --auto-test

Research packs: py -3 research.py "Rust Axum Poem Cosmo versionless" --out research.json
