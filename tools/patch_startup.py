"""Add cooperative startup scheduling to the original publication; retain access checks."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent.parent
ORIGINAL_BYTES = subprocess.check_output(['git', 'show', 'e9652f1:script.lua'], cwd=ROOT)
NEWLINE = '\r\n' if b'\r\n' in ORIGINAL_BYTES else '\n'
BASE = ORIGINAL_BYTES.decode('utf-8-sig').replace('\r\n', '\n')

HELPER = '''-- Wallahi cooperative startup scheduler: scheduling only, no access changes.
local wallahiStartupCheckpoint = (function()
    local started = os.clock()
    local lastYield = started
    local finished = false
    local progress = {Build = "cooperative-2", Stage = "modules", Yields = 0, StartedAt = started, Complete = false}
    _G.WallahiStartup = progress
    if type(getgenv) == "function"then getgenv().WallahiStartup = progress end
    return function(stage, complete)
        if finished then return end
        progress.Stage = stage
        if complete then
            finished = true
            progress.Complete = true
            progress.CompletedAt = os.clock()
            return
        end
        if os.clock() - lastYield >= 0.008 then
            progress.Yields += 1
            task.wait()
            lastYield = os.clock()
        end
    end
end)()
local function wallahiStartupRequire(module)
    wallahiStartupCheckpoint("before module", false)
    local result = require(module)
    wallahiStartupCheckpoint("after module", false)
    return result
end
-- End Wallahi startup scheduler.
'''

def region(source, name):
    marker = '\n\t' + name + ' = {'
    begin = source.index(marker)
    first = source.index('{', begin)
    depth = 0
    quote = None
    escape = False
    for i in range(first, len(source)):
        c = source[i]
        if quote:
            if escape: escape = False
            elif c == '\\': escape = True
            elif c == quote: quote = None
        elif c in ('"', "'"): quote = c
        elif c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return first, i + 1
    raise ValueError('Unclosed data table: ' + name)


def fields(literal):
    # These two native graph literals contain no comments or long strings.
    assert '--' not in literal and '[[' not in literal
    result, start, depth, quote, escape = [], 1, 0, None, False
    for i in range(1, len(literal) - 1):
        c = literal[i]
        if quote:
            if escape: escape = False
            elif c == '\\': escape = True
            elif c == quote: quote = None
        elif c in ('"', "'"): quote = c
        elif c in '{([': depth += 1
        elif c in '})]': depth -= 1
        elif c == ',' and depth == 0:
            item = literal[start:i].strip()
            if item: result.append(item)
            start = i + 1
    item = literal[start:-1].strip()
    if item: result.append(item)
    return result


def cooperative_table(literal, label):
    parts = ['(function()', '\t\tlocal values = {}']
    implicit, seen = 1, set()
    for i, item in enumerate(fields(literal), 1):
        keyed = re.match(r'^\[(\d+)\]\s*=\s*(.*)$', item, re.S)
        if keyed: index, value = int(keyed[1]), keyed[2]
        else: index, value = implicit, item; implicit += 1
        assert index not in seen, 'Duplicate native key needs separate analysis'
        seen.add(index)
        parts.append(f'\t\tvalues[{index}] = {value}')
        if i % 32 == 0:
            parts.append(f'\t\twallahiStartupCheckpoint("{label}", false)')
    parts += [f'\t\twallahiStartupCheckpoint("{label}", false)', '\t\treturn values', '\tend)()']
    return '\n'.join(parts)


def patch():
    s = BASE
    assert s.count('gameApi.Setup = function(api)') == 1
    s = s.replace('gameApi.Setup = function(api)', HELPER + '\ngameApi.Setup = function(api)', 1)
    a = s.index('gameApi.Setup = function(api)')
    b = s.index('\ngameApi.Cache = function', a)
    body = s[a:b]
    body = re.sub(r'\brequire\(', 'wallahiStartupRequire(', body)
    s = s[:a] + body + s[b:]
    # UI factories are safe scheduling boundaries before each owned widget is built.
    pattern = r'(^[\t ]*(?:ui|tabApi|folderApi)\.[A-Za-z_]+\s*=\s*function\([^\n]*\)[\t ]*$)'
    s, count = re.subn(pattern, lambda m: m.group(1) + '\n' + re.match(r'^[\t ]*', m.group(1)).group() + '\twallahiStartupCheckpoint("building UI", false)', s, flags=re.M)
    assert count >= 12, count
    # Keep both graph tables private until complete, with unchanged native entries.
    for name in ('pathLinks', 'pathNodes'):
        a, b = region(s, name)
        s = s[:a] + cooperative_table(s[a:b], name) + s[b:]
    # The normal startup reaches this existing return only after all settings UI exists.
    end = '\t\t\t\tdetectedFolder.Toggle(true, true)\n\t\t\tend\n\n\t\t\treturn'
    assert s.count(end) == 1
    s = s.replace(end, end.replace('\n\t\t\treturn', '\n\t\t\twallahiStartupCheckpoint("ready", true)\n\t\t\treturn'), 1)
    return s

if __name__ == '__main__':
    patched = patch()
    (ROOT / 'script.lua').write_bytes(patched.replace('\n', NEWLINE).encode('utf-8'))
    print('Added startup checkpoints; access checks and external loads retained.')
