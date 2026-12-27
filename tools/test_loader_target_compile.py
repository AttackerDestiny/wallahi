from pathlib import Path
import subprocess
compiler=Path(r'C:\Users\admin\AppData\Local\Temp\ball2-luau\luau-compile.exe')
source=Path(__file__).resolve().parents[1]/'script.lua'
r=subprocess.run([str(compiler),str(source)],capture_output=True,text=True,encoding='utf-8',errors='replace')
assert r.returncode==0, r.stdout+r.stderr
print('PASS loader target compiles')
