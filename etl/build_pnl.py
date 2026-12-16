import csv, json, re

UP = '/home/claude/work/new/'
with open(UP+'SEG_Cash_Management_Report_-_data_lr.csv', encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

data = {}
years = set()
for r in rows:
    if r['Entitas'].strip() != 'SEG':
        continue
    rincian = r['Rincian']
    m = re.match(r'^(\d+)_Actual_(.+)$', rincian)
    if not m:
        print('SKIP unmatched rincian', rincian); continue
    label = m.group(2)
    tanggal = r['Tanggal']
    year = int(tanggal[:4]); month = int(tanggal[5:7])
    years.add(year)
    key = f"{year}-{month}"
    total_str = (r['Total'] or '0').strip().replace(',', '.')
    try:
        total = float(total_str) if total_str else 0.0
    except:
        total = 0.0
    val = total * 1e6
    data.setdefault(key, {})[label] = val

years = sorted(years)
print('years', years)
print('num keys', len(data))
print(data['2023-1'])
print(data.get(f'{years[-1]}-6'))

with open('/home/claude/work/etl/pnl_data.json','w',encoding='utf-8') as f:
    json.dump({'years':years,'data':data}, f, ensure_ascii=False)