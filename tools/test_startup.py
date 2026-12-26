"""Isolated scheduling/data checks. Never executes the full Atlas script."""
from pathlib import Path
if 'visible-walk-1' in (Path(__file__).resolve().parents[1]/'script.lua').read_text(encoding='utf-8'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('test_visible.py')),run_name='__main__')
    raise SystemExit(0)

import re,subprocess,tempfile
from patch_startup import ROOT,BASE,HELPER,patch,region,cooperative_table,fields

s=(ROOT/'script.lua').read_text(encoding='utf-8').replace('\r\n','\n')
assert s==patch(), 'Published script is not the reproducible scheduling-only patch'
prefix=BASE[:BASE.index('gameApi.Setup = function(api)')]
assert s.startswith(prefix), 'Original pre-startup checks changed'
start='do\n\tlocal playerStats = gameApi:Cache()'
end='\t\t\tlocal patternFolder, faceFolder, Puffshrooms, followFolder, Badges'
assert BASE[BASE.index(start):BASE.index(end)]==s[s.index(start):s.index(end)], 'Access gate changed'
tail='localPlayer:Kick("You are blacklisted'
assert BASE[BASE.index(tail):]==s[s.index(tail):], 'Denial handling changed'
assert re.findall(r'https?://[^\s\"\']+',BASE)==re.findall(r'https?://[^\s\"\']+',s), 'Network targets changed'
print('Original access checks, denial behavior and external targets unchanged')

code='''local checks=0
local function check(v,m)assert(v,m);checks+=1 end
local realClock=0
local waits=0
local _G={}
local os={clock=function()return realClock end}
local task={wait=function()waits+=1;realClock+=.016 end}
local function require(module) return module end
'''+HELPER+'''
wallahiStartupCheckpoint('cheap',false)
check(waits==0,'Cheap work does not add an unnecessary frame delay')
realClock=.009
wallahiStartupCheckpoint('budget',false)
check(waits==1 and _G.WallahiStartup.Yields==1,'Consumed CPU budget yields to the scheduler')
realClock+=.009
check(wallahiStartupRequire('module')=='module'and waits==2,'Module boundary preserves result and yields')
wallahiStartupCheckpoint('ready',true)
realClock+=30
wallahiStartupCheckpoint('post-startup callback',false)
check(waits==2 and _G.WallahiStartup.Complete and _G.WallahiStartup.Stage=='ready','Scheduling instrumentation becomes a no-op after startup')
'''
code+='''
local checkpointCounts={}
local function wallahiStartupCheckpoint(stage)checkpointCounts[stage]=(checkpointCounts[stage]or 0)+1 end
local Vector3={new=function(x,y,z)return {X=x,Y=y,Z=z}end}
local function same(a,b)
 if type(a)~=type(b)then return false end
 if type(a)~='table'then return a==b end
 for k,v in pairs(a)do if not same(v,b[k])then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end
 return true
end
'''
for name in ('pathLinks','pathNodes'):
 a,b=region(BASE,name);literal=BASE[a:b]
 code+='do\nlocal original='+literal+'\nlocal scheduled='+cooperative_table(literal,name)+'\n'
 code+=f"check(same(original,scheduled),'{name} retains every native data entry')\n"
 code+=f"check((checkpointCounts['{name}']or 0)>1,'{name} construction has multiple scheduling boundaries')\nend\n"
code+="print('PASS',checks)\n"
luau=Path(r'C:\Users\admin\AppData\Local\Temp\ball2-luau\luau.exe')
with tempfile.TemporaryDirectory(prefix='wallahi-startup-') as d:
 p=Path(d)/'test.luau';p.write_text(code,encoding='utf-8')
 subprocess.run([str(luau),str(p)],check=True)
