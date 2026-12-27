"""Exercise the production defaults and preset merger in isolated Luau."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
s = (root / "script.lua").read_text(encoding="utf8")
config = s[s.index("local cfg = {"):s.index("local cache = {}")]
raw = config.split("[==[", 1)[1].split("]==]", 1)[0]
data = json.loads(raw)
# Canonical NewTest after removing five obsolete vars and forcing Night off.
assert hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest() == (
    "6623de7f1d458ca908e5f6ad1512170284dbe8986706ba3195f61f713214d33e"
)
assert s.index(config) < s.index('writefile("atlas/default.json"') < s.index("mergeTable(cfg, result)")
assert s.count("mergeTable(cfg, result);wallahiSanitizePreferences()") == 2


def literal(v):
    if isinstance(v, dict):
        return "{" + ",".join("[" + json.dumps(k) + "]=" + literal(x) for k, x in v.items()) + "}"
    if isinstance(v, list):
        return "{" + ",".join(map(literal, v)) + "}"
    return json.dumps(v)


code = "local supplied=" + literal(data) + """
local HttpService={JSONDecode=function() return supplied end}
""" + config + s[s.index("local mergeTable\n"):s.index("local function saveConfig(")] + """
local function check(target,source)
 for k,v in pairs(source) do
  if type(v)=="table" then
   assert(target[k]~=v)
   check(target[k],v)
  else assert(target[k]==v,k) end
 end
end
check(cfg,supplied)
assert(cfg.webhook.key=="")
local result={misc={custompatterns={saved={1,2}}},combat={killwindy=false},
 vars={movement="Tween",walkspeed=80},memorymatch={night=true}}
mergeTable(cfg, result);wallahiSanitizePreferences()
assert(cfg.misc.custompatterns.saved[2]==2 and not cfg.misc.custompatterns.altpinsift)
assert(supplied.misc.custompatterns.altpinsift[1]==-30)
assert(cfg.combat.killwindy==false and cfg.combat.killSpider==true)
assert(cfg.vars.movement=="Walk" and cfg.vars.walkspeed==nil and not cfg.memorymatch.night)
print("PASS NewTest base, nested copies, saved selections and enforced settings")
"""
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "base.luau"
    path.write_text(code, encoding="utf8")
    subprocess.run([shutil.which("luau") or str(Path(tempfile.gettempdir()) / "ball2-luau/luau.exe"), str(path)], check=True)
