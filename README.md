# Codex Environment Observer

A local, read-only observer for Codex session records. It reports visible command startup failures and observed recovery intervals. It cannot inspect host internals or predict future recovery.

## Quick start

`py -3 -m codex_env_observer --sessions "$HOME/.codex/sessions"`

The JSON response contains event counts and aggregate durations only. Session text and paths are never returned.
