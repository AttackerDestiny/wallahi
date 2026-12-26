from pathlib import Path
import subprocess,tempfile
loader=(Path(__file__).resolve().parents[1]/'loader.lua').read_text(encoding='utf-8')
code='local source=[====['+loader+']====]\n'+r'''
local checks=0
local function check(v,msg)assert(v,msg);checks+=1 end
local function run(mode)
 local shared={};local globals={};local downloads,runs=0,0
 if mode=='busy'then shared.WallahiLoaderActive=true end
 if mode=='loading'then globals.loading=true end
 if mode=='present'then globals.atlas={}end
 local context={_G=globals,getgenv=function()return shared end,warn=function()end,
 task={wait=function()end},game={HttpGet=function()
 downloads+=1
 if mode=='download-error'then error('download failed')end
 return 'Wallahi cooperative startup scheduler'
 end},loadstring=function()
 if mode=='compile-error'then return nil,'compile failed'end
 return function()
 runs+=1
 if mode=='runtime-error'then error('startup failed')end
 if mode~='incomplete'then shared.WallahiStartup={Complete=true}end
 end
 end}
 setmetatable(context,{__index=getfenv()})
 local fn=assert(loadstring(source));setfenv(fn,context)
 local ok=pcall(fn)
 return ok,shared,globals,downloads,runs
end
for _,mode in ipairs({'busy','loading','present'})do
 local ok,e,g,d,r=run(mode)
 check(d==0 and r==0,mode..' blocks before any download or execution')
 if mode=='loading'then check(g.loading==true,'Interrupted loading flag retained')end
 if mode=='present'then check(g.atlas~=nil,'Existing instance retained')end
end
local ok,e,g,d,r=run('ready')
check(ok and d==1 and r==1 and e.WallahiLoader.State=='ready'and not e.WallahiLoaderActive,'Fresh startup executes once and releases loader ownership')
for _,mode in ipairs({'download-error','compile-error','runtime-error'})do
 local ok,e,g,d,r=run(mode)
 check(not ok and d==1 and r<=1 and e.WallahiLoader.State=='failed'and not e.WallahiLoaderActive,mode..' records failure without retry')
end
local ok,e,g,d,r=run('incomplete')
check(ok and d==1 and r==1 and e.WallahiLoader.State=='returned-before-ready','Incomplete startup never reports ready')
print('PASS loader',checks)
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'loader_test.luau';p.write_text(code,encoding='utf-8')
 subprocess.run([r'C:/Users/admin/AppData/Local/Temp/ball2-luau/luau.exe',str(p)],check=True)
