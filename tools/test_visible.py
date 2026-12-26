# Source/graph assertions only. Never executes Atlas or connects to Roblox.
from pathlib import Path
import re,subprocess,tempfile
from patch_startup import BASE,region,ROOT
s=(ROOT/'script.lua').read_text(encoding='utf-8')
a='do\n\tlocal playerStats = gameApi:Cache()';b='\t\t\tlocal patternFolder, faceFolder, Puffshrooms, followFolder, Badges'
gate=BASE[BASE.index(a):BASE.index(b)].replace('loadstring(game:HttpGet("https://raw.githubusercontent.com/Developer-Ural/AncientHUB/refs/heads/main/main.script"))()','warn("This standalone build supports Bee Swarm Simulator only")')
assert gate==s[s.index(a):s.index(b)],'Account access decisions changed' 
tail='localPlayer:Kick("You are blacklisted'
assert BASE[BASE.index(tail):]==s[s.index(tail):],'Denial path changed'
assert 'Instance.new("ScreenGui")'in s and 'return switchApi'in s,'Native visible UI missing'
assert 'FullHiveAtlasHeadless'not in s and 'createHeadlessControls'not in s
assert 'secureCall = newcclosure'not in s and 'Native call worker terminated before completion'in s
assert not re.search(r'TweenService|TweenInfo|TweenSize|noclip|\.WalkSpeed\s*=|(?<!Respect)CanCollide\s*=|CanTouch\s*=|Instance.new\("(?:AlignPosition|AlignOrientation|BodyVelocity|BodyPosition)"\)',s,re.I)
assert 'if name=="Night Memory Match"then return end'in s and 'cfg.memorymatch.night=false'in s
assert 'if target2 and isPathClear(target2,v135,true,true)'in s and 'local crabMoveAt=0'in s
assert 'health.Health<=health.MaxHealth*.4'in s and 'local collected=collectTarget(constraints)'in s
assert 'getgenv().WallahiVisibleControls=wallahiVisibleControls'in s
code='''local Vector3={new=function(x,y,z)return{x=x,y=y,z=z}end}
local function wallahiStartupCheckpoint()end
local function same(a,b)
 if type(a)~=type(b)then return false end
 if type(a)~='table'then return a==b end
 for k,v in pairs(a)do if not same(v,b[k])then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end
 return true
end
'''
for name in ('pathNodes','pathLinks'):
 start,end=region(BASE,name);old=BASE[start:end]
 marker='\n\t'+name+' = (function()';start=s.index('(function()',s.index(marker));end=s.index('\nend)()',start)+len('\nend)()')
 new=s[start:end];code+='do local a='+old+'\nlocal b='+new+'\nassert(same(a,b),"Native '+name+' data changed")end\n'
code+='print("PASS visible source and native graph preservation")\n'
with tempfile.TemporaryDirectory()as d:
 p=Path(d)/'test.luau';p.write_text(code,encoding='utf-8')
 subprocess.run([r'C:/Users/admin/AppData/Local/Temp/ball2-luau/luau.exe',str(p)],check=True)
