import csv,json,re,calendar,collections,datetime
F='/home/claude/work/new/PO_Credit_0cd.csv'
OUT="/home/claude/work/index.html"
TODAY=datetime.date(2026,12,16)
MID=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
def num(s):
    s=(s or '').strip().replace('.','').replace(',','.')
    if s in('','-'):return 0.0
    try:return float(s)
    except:return 0.0
def pdate(s):
    s=(s or '').strip()
    m=re.match(r'^(\d{1,2})-([A-Za-z]{3})-(\d{4})$',s)
    if m and m[2].capitalize() in MID: return datetime.date(int(m[3]),MID.index(m[2].capitalize())+1,int(m[1]))
    m=re.match(r'^(\d{1,2})/(\d{1,2})/(\d{2,4})$',s)
    if m:
        a,b,y=int(m[1]),int(m[2]),int(m[3]); y+=2000 if y<100 else 0
        try:return datetime.date(y,b,a) if a>12 else datetime.date(y,a,b)
        except:return None
    return None
def bucket(d):
    return '01_< 45' if d<=45 else '02_45-60' if d<=60 else '03_61-90' if d<=90 else '04_91-120' if d<=120 else '05_120-360' if d<=360 else '06_> 360'
rows=[];
for r in csv.DictReader(open(F,encoding='utf-8-sig')):
    if r['Entitas']!='SEG':continue
    o=num(r['Outstanding'])
    if o<=0:continue
    inv=pdate(r['Tanggal Invoice'])
    ag=(r['aging2'] or '').strip()
    if not ag:
        try:ag=bucket(int(float(r['aging'].replace(',','.'))))
        except:ag='01_< 45'
    jenis='Hutang Lama' if ag[:2] in('05','06') else 'Hutang Baru'
    kat=(r['Financing/Vendor'] or '').strip() or 'Vendor'
    effs=inv.isoformat() if inv else ''
    ref=(' '.join([r['Nomor PO'].strip(),r['Detail Invoice'].strip()])).strip()
    rows.append(dict(entitas='SEG',vendor=r['Nama Vendor'].strip(),kategori=kat,nominal=o,aging2=ag,jenis=jenis,ref=ref,eff_date=effs,due_date=(lambda d:d.isoformat() if d else '')(pdate(r['Tanggal Jatuh Tempo'])),_inv=inv))
past=[x['_inv'] for x in rows if x['_inv'] and x['_inv']<=TODAY]
snap=max(past); print('snapshot',snap,'items',len(rows),'total',sum(x['nominal'] for x in rows))
items=[{k:v for k,v in x.items() if k!='_inv'} for x in rows]
key=datetime.date(snap.year,snap.month,calendar.monthrange(snap.year,snap.month)[1]).isoformat()
tl={'Lama':0.0,'Baru':0.0,'Vendor':0.0,'Financing':0.0,'Royalti':0.0}
va={};vd=collections.defaultdict(float)
for x in items:
    tl['Lama' if x['jenis']=='Hutang Lama' else 'Baru']+=x['nominal']; tl[x['kategori']]=tl.get(x['kategori'],0)+x['nominal']
    a=va.setdefault(x['vendor'],{b:0.0 for b in ['01_< 45','02_45-60','03_61-90','04_91-120','05_120-360','06_> 360']}|{'_total':0.0})
    a[x['aging2']]=a.get(x['aging2'],0)+x['nominal'];a['_total']+=x['nominal'];vd[x['vendor']]+=x['nominal']
drill=[{'name':k,'val':v} for k,v in sorted(vd.items(),key=lambda z:-z[1])]
print(key,tl)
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
t=open(OUT,encoding='utf-8').read()
def splice(marker,obj):
    global t
    i=t.index(marker)+len(marker);a,b=span(t,i);t=t[:a]+json.dumps(obj,ensure_ascii=False)+t[b:]
splice('const AP_ITEMS = (window.__DATA__&&window.__DATA__.apItems)||',items)
k=t.index('const EXTRA = ')+len('const EXTRA = ');a,b=span(t,k);E=json.loads(t[a:b])
E['hutang_vendor_aging']=va;E['hutang_timeline'][key]=tl;E['hutang_vendor_drill'][key]=drill
t=t[:a]+json.dumps(E,ensure_ascii=False)+t[b:]
old=re.search(r'const AP_SNAPSHOT_DATE = "[^"]*";',t).group(0)
t=t.replace(old,f'const AP_SNAPSHOT_DATE = "{snap.isoformat()}";',1)
open(OUT,'w',encoding='utf-8').write(t)
