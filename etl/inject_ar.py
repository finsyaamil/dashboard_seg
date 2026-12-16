import json

with open('/home/claude/work/etl/ar_data.json', encoding='utf-8') as f:
    AR = json.load(f)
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

marker = 'const AR_ITEMS = (window.__DATA__&&window.__DATA__.arItems)||'
idx = html.index(marker)
start = html.index('[', idx)
end = find_balanced(html, start, '[', ']')
new_json = json.dumps(AR['AR_ITEMS'], ensure_ascii=False, allow_nan=False)
html = html[:start] + new_json + html[end+1:]
print('AR_ITEMS replaced, new len', len(new_json))

marker2 = 'const AR_SNAPSHOT_DATE = "'
idx2 = html.index(marker2)
start2 = idx2 + len(marker2)
end2 = html.index('"', start2)
html = html[:start2] + AR['AR_SNAPSHOT_DATE'] + html[end2:]
print('AR_SNAPSHOT_DATE ->', AR['AR_SNAPSHOT_DATE'])

marker3 = 'const EXTRA = {'
idx3 = html.index(marker3)
start3 = html.index('{', idx3)
end3 = find_balanced(html, start3, '{', '}')
extra_obj = json.loads(html[start3:end3+1])
extra_obj['piutang_timeline'] = AR['piutang_timeline']
extra_obj['piutang_cust_drill'] = AR['piutang_cust_drill']
new_extra_json = json.dumps(extra_obj, ensure_ascii=False, allow_nan=False)
html = html[:start3] + new_extra_json + html[end3+1:]
print('EXTRA (AR) replaced, new len', len(new_extra_json))

with open('/home/claude/work/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('total html len', len(html))