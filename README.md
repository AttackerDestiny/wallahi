# wallahi

Visible Atlas v1.0 build based on the user-supplied source. Original authorship and account access decisions remain. Atlas and Feather use separate loaders.

```lua
loadstring(game:HttpGet("https://raw.githubusercontent.com/AttackerDestiny/wallahi/main/loader.lua"))()
```

Current build: `visible-walk-13`. Native walking/jump/glider controls remain; character movement tweens, speed overrides, collision bypasses, artificial combat platforms and movement-force creation are removed. UI transitions apply immediately; the full native Atlas UI remains. Saved movement preferences cannot restore removed features. Native visible checkbox/slider setters are exported for Feather to verify actual settings. Night Memory Match stays disabled.

Coconut Crab Walk selects at most one collection action per frame, rechecks existing targets against new warning areas, has its own movement clock, and disengages through normal walking at low health. Live survival has not yet been verified.

Hive conversion sends one native owned-hive command and waits silently for observed server progress. Unknown outcomes retain `getgenv().WallahiHiveConversionReceipt` and never replay on a timer. Optional external hive/other-game executable add-ons are disabled; the Reload action uses this repository. Telemetry URLs and original account denial decisions remain unchanged.

The loader refuses duplicate/half-loaded instances. Startup progress is in `_G.WallahiStartup` and `getgenv().WallahiStartup`. A clean-session test is still required before claiming this new build is live-verified. Do not stack it over a partial window.

The embedded NewTest base overlays native defaults before Atlas writes `atlas/default.json`. Account autoload or the existing Preset 1 then takes precedence. Empty webhook and detected sections retain native defaults. The base omits `vars.walkspeedenabled`, `vars.walkspeed`, `vars.walkspeed2`, `vars.walkdynamic` and `vars.tweenspeed`. The supplied `memorymatch.night=true` is forced off, including after preset loading. Walk remains mandatory. Run `python tools/test_base.py` to verify the embedded settings.

Historical generated source and build tools: [full-hive-assist e3b90c2](https://github.com/AttackerDestiny/full-hive-assist/tree/e3b90c2). Run `tools/build_atlas_visible.ps1` there. The build never invokes the archived headless renderer.

Offline verification: Luau compilation, native waypoint-data equivalence, unchanged access/denial decisions, forbidden movement-write scan, visible UI and single-command conversion checks. Run `python tools/test_startup.py` and `python tools/test_loader.py`. Historical Service08 results describe the earlier cooperative startup build, not a live test of visible-walk-2.

Native API calls now use a yieldable Lua function with the original managed identity-5 worker. Identity setup errors and dead workers propagate explicitly; nil argument/return positions are retained. This removes a yielding C-closure boundary without a retry loop. Optional `WallahiStartPaused` is consumed once for controlled lifecycle testing.

Hive claims verify both pad bindings and the visible claim prompt before one native E press with keyboard focus free. `getgenv().WallahiHiveClaim` records the hive name, native HiveID, platform, call start and return, and ownership confirmation. A returned call alone does not confirm ownership.

Visible walk 13 exposes the running window's token tracker to Feather. Glue admission blocks an unresolved Gumdrop receipt. A new entry requires a changed server statue-touch timestamp less than two seconds old, proximity and inventory. Conversion recognizes a grounded owned platform with the native honey prompt before walking or accepting a waypoint timeout. Run `python tools/test_contact.py` for isolated contact and ownership checks.
