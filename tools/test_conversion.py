"""Run the published hive receipt logic offline against simulated native events."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
script = (root / "script.lua").read_text(encoding="utf-8")
start = script.index("hiveConversion=(function()")
end = script.index("end)()({env=getgenv()", start)
source = "local create = (function()\n" + script[script.index("return function(H)", start):end] + "end)()\n"
assert 'if not v125 and hiveConversion.blocked()then return false end' in script
assert 'if attempted and attempted.State=="complete"then break end' in script
assert 'connections:Add("hiveConversionPhase",hive.Phase.Changed:Connect(changed))' in script
assert script.count('secureCall(gameApi.Hives,localPlayer,platform)') == 1
source += """
local hive,platform={},{}
local env={}
local phase,stock,balloon="Idle",100,nil
local connected,notices,sends,now=0,0,0,0
local signal,dispatch
local near,owned=true,true
local function changed(nextPhase)
    phase=nextPhase
    if signal then signal(phase)end
end
local H={
    env=env,owner=1,job="server",clock=function()return now end,
    owned=function(a,b)return owned and a==hive and (not b or b==platform)end,
    phase=function(a)assert(a==hive);return phase end,
    facts=function()return {hive=hive,platform=platform,pollen=stock,balloon=balloon}end,
    prompt=function(p)
        assert(p==platform)
        if stock==0 and not balloon then return "To Make Honey, Collect Pollen From Flower Fields"end
        return phase=="Idle"and "Make Honey"or "Stop Making Honey"
    end,
    contact=function(p)return near and p==platform end,
    warn=function()notices+=1 end,
    watch=function(a,callback)assert(a==hive);signal=callback;connected+=1 end,
    fire=function(p)
        assert(p==platform and env.WallahiHiveConversionReceipt.State=="sent"and signal)
        sends+=1
        if dispatch then dispatch()end
    end,
}
local api=create(H)
near=false;assert(api.step()=="needs-position"and sends==0)
near=true;owned=false;assert(api.step()=="unavailable"and sends==0)
owned=true;assert(api.step()=="pending"and sends==1 and connected==1)
for i=1,100 do now+=100;stock+=1;assert(api.blocked()and api.step()=="blocked")end
assert(sends==1 and notices==1 and connected==1)
stock=0;balloon={Pollen=0};assert(api.blocked(),"Balloon presence prevents false empty")
balloon=nil;assert(not api.blocked()and env.WallahiHiveConversionReceipt.State=="complete")
assert(api.step()=="empty"and sends==1)
stock=42129;balloon={Pollen=102800000}
local old={State="sent",SentAt=6660,BeforePollen=17953641,Hive=hive,Owner=1,Job="server"}
env.WallahiHiveConversionReceipt=old
api=create(H)
assert(api.blocked()and old.State=="sent"and sends==1)
changed("MakingHoney");assert(old.State=="verified"and not api.blocked()and api.step()=="making")
changed("Idle");assert(old.State=="complete"and not api.blocked()and sends==1)
-- Brief activation and completion between polls, including cancelled farming.
dispatch=function()changed("MakingHoney");changed("Idle")end
assert(api.step()=="empty"and sends==2 and env.WallahiHiveConversionReceipt.State=="complete")
dispatch=function()error("outcome unknown")end
assert(api.step()=="pending"and env.WallahiHiveConversionReceipt.State=="uncertain")
assert(api.blocked()and api.step()=="blocked"and sends==3)
owned=false;changed("MakingHoney");assert(api.blocked()and sends==3)
owned=true;changed("Idle");assert(api.blocked())
changed("MakingHoney");assert(not api.blocked()and env.WallahiHiveConversionReceipt.State=="verified")
changed("Idle")
env.WallahiHiveConversionReceipt={State="sent",Hive=hive,Owner=2,Job="server"}
assert(api.blocked()and api.step()=="blocked"and sends==3)
print("PASS conversion receipt, contact, no replay, late phase proof, cancellation and empty checks")
"""
cli = sys.argv[1] if len(sys.argv)>1 else root.parent / "Vichop/.local/luau/luau.exe"
with tempfile.TemporaryDirectory() as temp:
    trial = Path(temp) / "conversion.luau"
    trial.write_text(source, encoding="utf-8")
    subprocess.run([str(cli), str(trial)], check=True)
