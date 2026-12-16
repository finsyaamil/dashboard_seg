import json

with open('/home/claude/work/etl/dm_data.json', encoding='utf-8') as f:
    D = json.load(f)
with open('/home/claude/work/index.html', encoding='utf-8') as f:
    html = f.read()

def find_balanced(content, start_bracket_idx, open_ch='[', close_ch=']'):
    depth = 0; i = start_bracket_idx; in_str = False; esc = False
    while True:
        ch = content[i]
        if in_str:
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == '"': in_str = False
        else:
            if ch == '"': in_str = True
            elif ch == open_ch: depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0: return i
        i += 1

def replace_array_after_marker(content, marker, new_array_json, occurrence=0):
    idx = -1
    for _ in range(occurrence+1):
        idx = content.index(marker, idx+1)
    start = content.index('[', idx)
    end = find_balanced(content, start)
    return content[:start] + new_array_json + content[end+1:]

def jdump(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False)

html = replace_array_after_marker(html, 'omzetRaw:', jdump(D['omzetRaw']))
print('omzetRaw done')
html = replace_array_after_marker(html, 'saldoRaw:', jdump(D['saldoRaw']))
print('saldoRaw done')
html = replace_array_after_marker(html, 'cashProjRaw:', jdump(D['cashProjRaw']))
print('cashProjRaw done')
html = replace_array_after_marker(html, 'cfDetailRaw:', jdump(D['cfDetailRaw']))
print('cfDetailRaw done')

with open('/home/claude/work/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('saved, len', len(html))