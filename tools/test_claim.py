from pathlib import Path
import subprocess, tempfile
src=Path("script.lua").read_text(encoding="utf8")
claim=src[src.index("local function claimedHive()"):src.index("while localPlayer.SpawnPos.Value.Position.Y")]
test="""
local _G={hive=6}
local cfg,claimHive=true,nil
local player={Honeycomb={},Character={PrimaryPart={AssemblyLinearVelocity={Magnitude=0}}}}
local localPlayer=player
function player:FindFirstChild(k)return self[k]end
local platform={Name="Pad6",FindFirstChild=function(self,k)return self[k]end}
local hive={Name="Hive6",HiveID={Value=3},FindFirstChild=function(self,k)return self[k]end,Platform={Value=platform},Owner={},patharrow={Base={Position=1}}}
platform.Hive={Value=hive}
local workspace={Honeycombs={FindFirstChild=function()return hive end}}
local Enum={Material={Air=0},KeyCode={E="E"}}
local button={Visible=true,Position={Y={Offset=4}},TextBox={Text="Claim Hive"}}
local gameGui={ActivateButton=button}
local focused=false
local UserInputService={GetFocusedTextBox=function()return focused end}
local function getHumanoid()return {FloorMaterial=1}end
local env={WallahiStartup={}}
local Vector3={new=function()return {}end}
local other={Name="Hive5",Platform={Value={}},Owner={},patharrow={Base={Position={X=1,Z=2}}}}
local function goTo()other.Owner.Value={};error("lost route to taken hive")end
local function getgenv()return env end
local game={ReplicatedStorage={Activatables={Hives={}}}}
local function require()return {Search=function()return platform end,ButtonText=function()return "Claim Hive"end}end
local calls,ticks=0,0
local input={pressKey=function(key)assert(key=="E" and ticks>=10);assert(env.WallahiHiveClaim.State=="dispatching" and not env.WallahiHiveClaim.DispatchReturned);calls+=1;assert(calls==1)end}
local function secureCall(fn,...)return fn(...)end
local RunService={Heartbeat={Wait=function()ticks+=1;assert(ticks<=300);
 button.Visible=ticks>1
 button.TextBox.Text=ticks>3 and "Claim Hive" or "Talk"
 focused=ticks<=6
 if calls>0 then assert(env.WallahiHiveClaim.DispatchReturned and env.WallahiHiveClaim.State=="awaiting-ownership")end;if ticks==300 then player.Honeycomb.Value=hive end return .1 end}}
"""+claim+"""
end
platform.Hive.Value=other
assert(not pcall(claimHive) and calls==0 and not env.WallahiHiveClaim)
platform.Hive.Value=hive
ticks=0
claimHive()
assert(env.WallahiStartup.Stage=="hive-verified")
assert(env.WallahiHiveClaim.HiveID==3 and env.WallahiHiveClaim.Platform=="Pad6")
assert(env.WallahiHiveClaim.VerifiedAt>=env.WallahiHiveClaim.ReturnedAt)
assert(calls==1 and ticks==300 and env.WallahiHiveClaim.State=="verified")
claimHive()
assert(calls==1)
player.Honeycomb.Value=nil
calls,ticks=0,0
_G.hive=5
workspace.Honeycombs.FindFirstChild=function(_,name)if name=="Hive5" then return other end return hive end
claimHive()
assert(other.Owner.Value and calls==1 and env.WallahiHiveClaim.Hive=="Hive6")
player.Honeycomb.Value=nil
calls,ticks=0,0
input.pressKey=function()calls+=1;error("native exception") end
assert(not pcall(claimHive) and calls==1)
assert(env.WallahiHiveClaim.State=="dispatch-error" and not env.WallahiHiveClaim.DispatchReturned)
print("PASS binding, dispatch failure, delayed ownership, existing hive, concurrent claim during failed travel")
"""
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"test.luau"
 p.write_text(test)
 subprocess.run([r"C:/Users/admin/AppData/Local/Temp/ball2-luau/luau.exe",str(p)],check=True)
