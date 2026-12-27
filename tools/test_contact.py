from pathlib import Path
import subprocess,tempfile
s=Path("script.lua").read_text(encoding="utf8")
contact=s[s.index("local confirmGummyContact="):s.index('handlers["Glue Dispenser"] = function')]
pad=s[s.index("local function atOwnedConversionPad()"):s.index("convertHoney = function()",s.index("local function atOwnedConversionPad()"))]
assert s.count('gameApi:Event("PlayerActivesCommand",{Name="Gumdrops"})')==1
code=contact+"""
local function trial(age,stock,near,baseline)
 local t,calls=0,0
 local touch,n=confirmGummyContact({
 character=function()return 1 end,healthy=function()return true end,near=function()return near end,
 move=function()end,jump=function()calls+=1 end,clock=function()return t end,wait=function()t+=1 end,
 baseline=baseline or 100,serverTime=function()return 100+t end,
 stats=function()return {Transient={GummyBeeTouchTime=t>=19 and 119-age or 100},Eggs={Gumdrops=stock}}end})
 assert(calls==1)
 return touch,n
end
assert(trial(.2,1,true)==118.8)
assert(not trial(2,1,true) and not trial(.1,0,true) and not trial(.1,1,false) and not trial(0,1,true,119))
local platform={PlayerRef={}}
local hive={Owner={},Platform={Value=platform}}
local localPlayer={Honeycomb={Value=hive}}
hive.Owner.Value=localPlayer
platform.PlayerRef.Value=localPlayer
local game={ReplicatedStorage={Activatables={}}}
local Enum={Material={Air=0}}
local hum={FloorMaterial=1}
local function getHumanoid()return hum end
local function secureCall(fn,...)return fn(...)end
local target,text=platform,"Make Honey"
local function require()return {Search=function()return target end,ButtonText=function()return text end}end
"""+pad+"""
assert(atOwnedConversionPad())
target={}
assert(not atOwnedConversionPad())
target=platform
text="Claim Hive"
assert(not atOwnedConversionPad())
text="Stop Making Honey"
assert(atOwnedConversionPad())
hum.FloorMaterial=0
assert(not atOwnedConversionPad())
hum.FloorMaterial=1
platform.PlayerRef.Value=nil
assert(not atOwnedConversionPad())
print("PASS server contact, freshness, stock, grounded owned hive focus")
"""
with tempfile.TemporaryDirectory() as folder:
 p=Path(folder)/"trial.luau"
 p.write_text(code)
 subprocess.run([r"C:/Users/admin/AppData/Local/Temp/ball2-luau/luau.exe",str(p)],check=True)
