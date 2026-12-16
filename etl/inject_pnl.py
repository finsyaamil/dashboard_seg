import json

with open('/home/claude/work/etl/pnl_data.json', encoding='utf-8') as f:
    PNL = json.load(f)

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

marker = 'const PNL_DATA = (window.__DATA__&&window.__DATA__.pnlData)||'
idx = html.index(marker)
start = html.index('{', idx)
end = find_balanced(html, start, '{', '}')
old_obj_text = html[start:end+1]
old_obj = json.loads(old_obj_text)
old_obj['years'] = PNL['years']
old_obj['data'] = PNL['data']
new_json = json.dumps(old_obj, ensure_ascii=False, allow_nan=False)
html = html[:start] + new_json + html[end+1:]
print('PNL_DATA replaced, new length', len(new_json))

with open('/home/claude/work/index.html', 'w', encoding='utf-8') as f:
    f.write(html)