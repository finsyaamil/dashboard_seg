import json

with open('/home/claude/work/etl/lpk_data.json', encoding='utf-8') as f:
    LPK = json.load(f)

with open('/home/claude/work/index.html', encoding='utf-8') as f:
    html = f.read()

def find_balanced(content, start_idx, open_ch, close_ch):
    depth=0; i=start_idx; in_str=False; esc=False
    while True:
        ch=content[i]
        if in_str:
            if esc: esc=False
            elif ch=='\\': esc=True
            elif ch=='"': in_str=False
        else:
            if ch=='"': in_str=True
            elif ch==open_ch: depth+=1
            elif ch==close_ch:
                depth-=1
                if depth==0: return i
        i+=1

marker = 'window.__DATA__.lpk = '
idx = html.index(marker)
start = html.index('{', idx)
end = find_balanced(html, start, '{', '}')
new_json = json.dumps(LPK, ensure_ascii=False, allow_nan=False)
html = html[:start] + new_json + html[end+1:]
print('LPK replaced, new length', len(new_json))

with open('/home/claude/work/index.html', 'w', encoding='utf-8') as f:
    f.write(html)