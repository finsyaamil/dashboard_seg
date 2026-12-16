import csv, json, collections, re

UP = '/mnt/user-data/uploads/'
MONTHS_ID_ABBR = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'Mei':5,'Jun':6,'Jul':7,'Agu':8,'Sep':9,'Okt':10,'Nov':11,'Des':12}

def idn_num(v):
    v = (v or '').strip()
    if v == '': return 0.0
    neg = v.startswith('-')
    if neg: v = v[1:].strip()
    v2 = v.replace('.', '').replace(',', '.')
    try: n = float(v2)
    except: n = 0.0
    return -n if neg else n

def parse_dmon_y(s):
    s = (s or '').strip()
    if not s: return None
    m = re.match(r'^(\d{1,2})-([A-Za-z]{3})-(\d{4})$', s)
    if not m: return None
    d, mon, y = m.groups()
    monnum = MONTHS_ID_ABBR.get(mon)
    if not monnum: return None
    return f"{y}-{monnum:02d}-{int(d):02d}"

with open('/mnt/user-data/uploads/22ceb97d-Data_Piutang_SEG_Resume_2026_fix_-_data.csv', encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

clean = []
for r in rows:
    cust = (r.get('Customer') or '').strip()
    entitas = (r.get('Entitas') or '').strip()
    upd = (r.get('update_date') or '').strip()
    if not cust or not entitas or not upd:
        continue
    iso = parse_dmon_y(upd)
    if not iso:
        continue
    clean.append((r, iso, upd))

print('clean rows', len(clean), 'of', len(rows))
all_dates_iso = sorted(set(iso for _,iso,_ in clean))
print('distinct update dates', len(all_dates_iso), all_dates_iso[:3], all_dates_iso[-3:])
latest_iso = all_dates_iso[-1]
latest_orig_str = [orig for _,iso,orig in clean if iso==latest_iso][0]
print('latest iso', latest_iso, 'orig str', latest_orig_str)

def aging_bucket(days):
    if days < 45: return '01_< 45'
    if days <= 60: return '02_45-60'
    if days <= 90: return '03_61-90'
    if days <= 120: return '04_91-120'
    if days <= 360: return '05_120-360'
    return '06_> 360'

AR_ITEMS = []
for r, iso, orig in clean:
    if iso != latest_iso: continue
    jenis = (r.get('jenis piutang') or '').strip()
    aging2 = (r.get('aging2') or '').strip()
    aging_days = idn_num(r.get('aging'))
    if not aging2:
        aging2 = aging_bucket(aging_days)
    if not jenis:
        jenis = 'Piutang Lama' if aging2 in ('05_120-360','06_> 360') else 'Piutang Baru'
    AR_ITEMS.append({
        'entitas': r.get('Entitas','').strip(),
        'sales': (r.get('Nama Sales') or '').strip(),
        'customer': r.get('Customer','').strip(),
        'kategori': (r.get('Kategori') or '').strip().upper(),
        'nominal': idn_num(r.get('sum Outstanding Payment IDR')),
        'aging2': aging2,
        'jenis': jenis,
        'ref': (r.get('Remarks') or '').strip(),
        'eff_date': (r.get('Effective Date') or '').strip(),
        'due_date': (r.get('due_date') or '').strip(),
    })

print('AR_ITEMS count (latest date)', len(AR_ITEMS))
total_nominal = sum(x['nominal'] for x in AR_ITEMS)
print('total nominal latest date', total_nominal)

timeline = {}
cust_drill = {}
by_date = collections.defaultdict(list)
for r, iso, orig in clean:
    by_date[iso].append(r)

for iso, rlist in by_date.items():
    lama = 0.0; baru = 0.0
    cust_sum = collections.defaultdict(float)
    for r in rlist:
        nominal = idn_num(r.get('sum Outstanding Payment IDR'))
        jenis = (r.get('jenis piutang') or '').strip()
        aging_days = idn_num(r.get('aging'))
        aging2 = (r.get('aging2') or '').strip() or aging_bucket(aging_days)
        if not jenis:
            jenis = 'Piutang Lama' if aging2 in ('05_120-360','06_> 360') else 'Piutang Baru'
        if jenis == 'Piutang Lama': lama += nominal
        else: baru += nominal
        cust_sum[r.get('Customer','').strip()] += nominal
    timeline[iso] = {'Lama': lama, 'Baru': baru}
    drill = sorted(({'name':k,'val':v} for k,v in cust_sum.items()), key=lambda x:-x['val'])
    cust_drill[iso] = drill

print('timeline dates', len(timeline))
print('sample timeline latest', timeline[latest_iso])

OUT = {
    'AR_ITEMS': AR_ITEMS,
    'AR_SNAPSHOT_DATE': latest_iso,
    'piutang_timeline': timeline,
    'piutang_cust_drill': cust_drill,
}
with open('/home/claude/work/etl/ar_data.json','w',encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False)
print('saved ar_data.json')