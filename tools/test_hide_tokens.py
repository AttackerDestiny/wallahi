from pathlib import Path
s=Path('script.lua').read_text(encoding='utf8')
start=s.index('antiLagFolder.AddSwitch("Hide Tokens"')
end=s.index('antiLagFolder.AddSwitch("Hide Particles"',start)
block=s[start:end]
assert 'if type(u.Spawn)~="function" then error("CollectiblesAnimator Spawn unavailable") end' in block
assert 'for _,name in ipairs({"AnimateCollect","Destroy","Update"}) do' in block
assert 'tokenFilter.list[u.AnimateCollect]' not in block
assert 'tokenFilter.list[u.Destroy]' not in block
assert 'tokenFilter.list[u.Update]' not in block
assert 'tokenFilter.list[P] = true' in block
assert 'tokenFilter.list[previous or target]=true' in block
print('PASS Hide Tokens partial animator guard and nil-safe registry ownership')
