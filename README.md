# wallahi

Atlas v1.0 source supplied by the repository owner, with cooperative startup scheduling in `script.lua`. Original authorship is retained. The original upload is preserved in commit `e9652f1`.

## Loader

```lua
loadstring(game:HttpGet("https://raw.githubusercontent.com/AttackerDestiny/wallahi/main/script.lua"))()
```

Run this separately from Feather. Publishing this repository does not change or restart existing Atlas/Feather sessions.

## Source review

The supplied file contains 68,046 lines and passes the Luau compiler. The current startup patch yields during module loading, UI construction and graph-table construction. Its original blacklist checks, external script downloads, telemetry integrations, movement features and shutdown behavior remain present. Compilation does not establish runtime correctness. See [SOURCE_REVIEW.md](SOURCE_REVIEW.md).

Startup diagnostics are available in `_G.WallahiStartup`. `Complete=true` means the allowed initialization path reached its normal final return. This does not bypass the original access checks. No watchdog settings, timeout limits, automatic restarts or retries are changed. A single blocking engine/executor operation cannot be preempted by these checkpoints.
