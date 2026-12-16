import re,json,datetime
P='/mnt/user-data/outputs/index.html'
t=open(P,encoding='utf-8').read()
MID=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
def iso(s):
    s=(s or '').strip()
    if not s:return ''
    if re.fullmatch(r'\d{4}-\d\d-\d\d',s):return s
    m=re.fullmatch(r'(\d{1,2})[-/]([A-Za-z]{3})[-/](\d{2,4})',s)
    if m:
        y=int(m[3]);y+=2000 if y<100 else 0
        return f"{y:04d}-{MID.index(m[2].capitalize())+1:02d}-{int(m[1]):02d}"
    m=re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{2,4})',s)
    if m:
        y=int(m[3]);y+=2000 if y<100 else 0
        return f"{y:04d}-{int(m[2]):02d}-{int(m[1]):02d}"
    raise SystemExit('bad '+s)
def span(t,i):
    o=t[i];c={'[':']','{':'}'}[o];d=0;s=False;e=False
    for k in range(i,len(t)):
        ch=t[k]
        if s:
            if e:e=False
            elif ch=='\\':e=True
            elif ch=='"':s=False
        else:
            if ch=='"':s=True
            elif ch==o:d+=1
            elif ch==c:
                d-=1
                if d==0:return i,k+1
m='const AP_ITEMS = (window.__DATA__&&window.__DATA__.apItems)||'
i=t.index(m)+len(m);a,b=span(t,i);it=json.loads(t[a:b])
for x in it:x['eff_date']=iso(x['eff_date']);x['due_date']=iso(x['due_date'])
t=t[:a]+json.dumps(it,ensure_ascii=False)+t[b:]
open(P,'w',encoding='utf-8').write(t)
print(it[0]['eff_date'],it[0]['due_date'],sorted(x['due_date'] for x in it if x['due_date'])[-3:])
