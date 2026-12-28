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
assert 'if hiveConversion.blocked()then return false end' in script
assert 'if not hiveConversion.awaitCycle(attempted)then return false end' in script
assert 'connections:Add("hiveConversionPhase",hive.Phase.Changed:Connect(changed))' in script
assert script.count('secureCall(gameApi.Hives,localPlayer,platform)') == 1
event=script[script.index("gameApi.Event = function"):script.index("gameApi.CanBuy = function")]
source += "local gameApi={}\n"+event+"""
gameApi.Events={RetrievePlayerStats={
 IsA=function(_,name)return name=="RemoteFunction"end,
 InvokeServer=function(_,...)assert(select("#",...)==0);return {Pollen=50}end}}
assert(gameApi:Event("RetrievePlayerStats").Pollen==50)

local hive,platform={},{}
local env={}
local phase,stock,balloon="Idle",100,nil
local connected,notices,sends,now=0,0,0,0
local signal,dispatch,roundTrip,heartbeat
local reads,settles=0,0
local near,owned,active=true,true,true
local model,disabled,serverBalloon=false,true,nil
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
        if stock==0 and not balloon then return "To Make Honey, Collect Pollen From Flower Fields",nil,disabled end
        return phase=="Idle"and "Make Honey"or "Stop Making Honey"
    end,
    contact=function(p)return near and p==platform end,
    active=function()return active end,
    spawn=function(fn)fn()end,
    settle=function()settles+=1;return near end,
    read=function()
        reads+=1
        if roundTrip then roundTrip()end
        return {Pollen=stock,HiveBalloon=serverBalloon or balloon,Totals={NumHoneyToggles=sends}}
    end,
    empty=function()return stock==0 and not model and not balloon end,
    wait=function()heartbeat()end,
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
assert(sends==1 and notices==0 and connected==1 and reads==2 and settles==1)
near=false;assert(api.blocked() and notices==0);near=true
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
assert(api.step()=="ended"and sends==2 and env.WallahiHiveConversionReceipt.State=="complete")
dispatch=function()error("outcome unknown")end
assert(api.step()=="pending"and env.WallahiHiveConversionReceipt.State=="uncertain")
assert(api.blocked()and api.step()=="blocked"and sends==3)
owned=false;changed("MakingHoney");assert(api.blocked()and sends==3)
owned=true;changed("Idle");assert(api.blocked())
changed("MakingHoney");assert(not api.blocked()and env.WallahiHiveConversionReceipt.State=="verified")
changed("Idle")
-- Loss of contact on a long preflight round trip must not send.
dispatch=nil
roundTrip=function()near=false end
assert(api.step()=="unavailable" and sends==3)
near=true
local base=reads
roundTrip=function()
    now+=35
    if reads==base+2 then
        assert(sends==4 and api.blocked() and notices==0)
        changed("Produced")
    end
end
assert(api.step()=="making" and reads==base+2)
heartbeat=function()now+=87;changed("Idle")end
assert(not api.awaitCycle(env.WallahiHiveConversionReceipt) and sends==4 and reads==base+2)
-- Stats may return before replication. Wait for positive phase evidence.
roundTrip=nil
assert(api.step()=="pending" and sends==5)
local frames=0
heartbeat=function()
    frames+=1;now+=1
    if frames==35 then changed("Produced")elseif frames==122 then changed("Idle")end
end
assert(not api.awaitCycle(env.WallahiHiveConversionReceipt) and frames==122 and reads==base+4 and notices==0)
assert(api.step()=="pending"and sends==6)
heartbeat=function()near=false end
assert(not api.awaitCycle(env.WallahiHiveConversionReceipt)and api.blocked()and sends==6)
near=true
changed("Produced");changed("Idle")
-- No acknowledgement. Allow at least 15 seconds after a slow ordered response.
roundTrip=function()if env.WallahiHiveConversionReceipt.State=="sent"then now+=55 end end
local state,pending=api.step()
assert(state=="pending"and sends==7)
heartbeat=function()now+=1;assert(now<=pending.SentAt+71)end
assert(not api.awaitCycle(pending)and now==pending.SentAt+70 and notices==1)
local finishedReads=reads
for i=1,100 do now+=100;assert(api.step()=="blocked")end
assert(sends==7 and reads==finishedReads and pending.State=="sent" and notices==1)
changed("Produced");changed("Idle");assert(pending.State=="complete")
-- An unresolved throwing dispatch also releases farming, without replay.
roundTrip=nil
dispatch=function()error("unknown")end
state,pending=api.step()
assert(pending.State=="uncertain"and sends==8)
assert(not api.awaitCycle(pending)and now==pending.SentAt+60 and notices==2)
changed("Produced");changed("Idle")
-- The managed read worker can outlive observation, never overwrite its replacement.
dispatch=nil
local worker
H.spawn=function(fn)
 if env.WallahiHiveConversionReceipt.State=="sent"then worker=fn else fn()end
end
heartbeat=function()now+=1 end
state,pending=api.step()
assert(worker and state=="pending"and pending.ReadFailed and now==pending.SentAt+60)
assert(not api.awaitCycle(pending)and sends==9 and api.blocked())
local replacement={State="verified",Hive=hive,Platform=platform,Owner=1,Job="server"}
env.WallahiHiveConversionReceipt=replacement
worker();assert(not api.awaitCycle(pending)and pending.State=="sent")
assert(not api.blocked()and replacement.State=="complete")
-- Cancellation during preflight prevents dispatch.
H.spawn=function(fn)fn()end
roundTrip=function()active=false end
assert(api.step()=="blocked" and sends==9)
active=true;roundTrip=nil
state,pending=api.step()
heartbeat=function()active=false end
assert(not api.awaitCycle(pending)and sends==10 and api.blocked())
changed("Produced");changed("Idle");assert(pending.State=="complete")
active=true
-- A never-returning preflight cannot schedule further reads or trips.
local start=now
heartbeat=function()now+=1;assert(now<=start+60)end
H.spawn=function(fn)worker=fn end
assert(api.step()=="blocked"and now==start+60 and api.blocked()and sends==10)
worker();assert(not api.blocked()and sends==10)
env.WallahiHiveConversionReceipt={State="sent",Hive=hive,Owner=2,Job="server"}
assert(api.blocked()and api.step()=="blocked"and sends==10)
-- Actual native phase remains ProducingHoney until leaving the pad.
env.WallahiHiveConversionReceipt=nil
H.spawn=function(fn)fn()end
dispatch=function()changed("ProducingHoney")end
stock=100;balloon=nil;model=true
state,pending=api.step()
assert(state=="making"and pending.BeforeToggles==10)
base=reads;frames=0
heartbeat=function()
    frames+=1;now+=1;assert(frames<=4)
    stock=0
    if frames==2 then model=false;disabled=false end
    if frames==4 then disabled=true end
    assert(reads==base)
end
roundTrip=function()now+=147 end
assert(api.awaitCycle(pending)and frames==4 and phase=="ProducingHoney")
assert(pending.Drained and pending.FinalToggles==11 and pending.EndReason=="drained")
assert(reads==base+1 and api.step()=="empty"and sends==11)
changed("Idle");assert(pending.EndReason=="drained")
-- A delayed zero-sized server balloon still blocks drain proof and replay.
roundTrip=nil;stock=90
state,pending=api.step()
stock=0;serverBalloon={Pollen=0};base=reads
assert(not api.awaitCycle(pending)and not pending.Drained and pending.VerifiedReleased)
for i=1,100 do assert(api.blocked()and api.step()=="blocked")end
assert(reads==base+1 and sends==12)
changed("Idle");assert(pending.EndReason=="idle"and not pending.Drained)
-- A verified phase with no drain evidence cannot hold farming forever.
stock=100;serverBalloon=nil
state,pending=api.step()
heartbeat=function()now+=30;assert(now<=pending.ObservedAt+300)end
assert(not api.awaitCycle(pending)and pending.VerifiedReleased and api.blocked())
assert(api.step()=="blocked"and sends==13)
changed("Idle");assert(not api.blocked()and not pending.Drained)
-- Idle alone is an end signal, never a drained conversion count.
dispatch=function()changed("ProducingHoney");changed("Idle")end
state,pending=api.step()
assert(state=="ended"and not api.awaitCycle(pending)and not pending.Drained and sends==14)
-- A stuck final read releases farming, never marks success on late return.
dispatch=function()changed("ProducingHoney")end
state,pending=api.step()
H.spawn=function(fn)worker=fn end
base=now;stock=0
heartbeat=function()now+=30;assert(now<=base+180)end
assert(not api.awaitCycle(pending)and pending.VerifiedReleased and api.blocked())
worker();assert(not pending.Drained and api.blocked()and sends==15)
changed("Idle");assert(not api.blocked()and pending.EndReason=="idle")
print("PASS conversion receipt, contact, no replay, late phase proof, cancellation and empty checks")
"""
cli = sys.argv[1] if len(sys.argv)>1 else root.parent / "Vichop/.local/luau/luau.exe"
with tempfile.TemporaryDirectory() as temp:
    trial = Path(temp) / "conversion.luau"
    trial.write_text(source, encoding="utf-8")
    subprocess.run([str(cli), str(trial)], check=True)
