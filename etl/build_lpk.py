import csv, json, re

UP = '/home/claude/work/new/'

def idn_num(v):
    v = (v or '').strip()
    if v == '': return 0.0
    neg = False
    if v.startswith('-'):
        neg = True; v = v[1:].strip()
    v2 = v.replace('.', '').replace(',', '.')
    try:
        n = float(v2)
    except:
        n = 0.0
    return -n if neg else n

with open(UP+'SEG_Cash_Management_Report_-_data_lpk.csv', encoding='utf-8-sig') as f:
    rows = list(csv.reader(f))

header = rows[0]
month_cols = header[6:]  # Jan 24 .. Des 30
print('total month cols', len(month_cols))
data_rows = rows[1:]

# find "Total Liabilitas & Ekuitas" row
tle_row = None
for r in data_rows:
    if r[1].strip()=='' and r[4].strip()=='Total Liabilitas & Ekuitas':
        tle_row = r
        break
assert tle_row is not None
tle_vals = [idn_num(x) for x in tle_row[6:]]
last_nonzero_idx = max(i for i,v in enumerate(tle_vals) if v != 0)
latestMonth = month_cols[last_nonzero_idx]
print('latestMonth', latestMonth, 'idx', last_nonzero_idx)

monthsFull = month_cols[0:last_nonzero_idx+1]
# months = Des of prior year .. latestMonth (7 recent months window, matching original: Des25..Jun26 = 7 entries)
# original had 7 months ending at latest; start = latestMonth - 6
start_idx = max(0, last_nonzero_idx - 6)
months = month_cols[start_idx:last_nonzero_idx+1]
print('months window', months)
print('monthsFull len', len(monthsFull))

SUBTOTAL_NAMES = {'Aset Lancar','Aset Tetap','Total Aset','Liabilitas Lancar','Liabilitas Tidak Lancar','Total Liabilitas','Ekuitas','Total Liabilitas & Ekuitas'}

detail = []
subtotals = {k:{} for k in SUBTOTAL_NAMES}
subtotalsFull = {k:{} for k in SUBTOTAL_NAMES}

for r in data_rows:
    laporan = r[0].strip()
    acc1 = r[1].strip()
    acc2 = r[2].strip()
    noakun = r[3].strip()
    namaakun = r[4].strip()
    vals_all = [idn_num(x) if x.strip()!='' else None for x in r[6:6+len(month_cols)]]

    is_subtotal = (acc1=='' and laporan!='Prive')
    if is_subtotal:
        if namaakun in SUBTOTAL_NAMES:
            for i,m in enumerate(monthsFull):
                subtotalsFull[namaakun][m] = vals_all[i] if vals_all[i] is not None else 0.0
            for i,m in enumerate(months):
                idx = start_idx + i
                subtotals[namaakun][m] = vals_all[idx] if vals_all[idx] is not None else 0.0
        continue
    else:
        # detail row
        values = {}
        for i,m in enumerate(months):
            idx = start_idx + i
            values[m] = vals_all[idx] if vals_all[idx] is not None else 0.0
        latest = vals_all[last_nonzero_idx] if vals_all[last_nonzero_idx] is not None else 0.0
        # Title case Account1
        acc1_title = acc1.title() if acc1 else acc1
        detail.append({
            'laporanBulanan': laporan, 'account1': acc1_title, 'account2': acc2,
            'noAkun': noakun, 'namaAkun': namaakun, 'values': values, 'latest': latest
        })

print('detail count', len(detail))
print('detail[0]', detail[0])
print('subtotals Total Aset (window)', subtotals['Total Aset'])
print('subtotalsFull Total Aset (first 3, last 3)', list(subtotalsFull['Total Aset'].items())[:3], list(subtotalsFull['Total Aset'].items())[-3:])

LPK = {'months':months,'monthsFull':monthsFull,'latestMonth':latestMonth,'detail':detail,'subtotals':subtotals,'subtotalsFull':subtotalsFull}
with open('/home/claude/work/etl/lpk_data.json','w',encoding='utf-8') as f:
    json.dump(LPK, f, ensure_ascii=False)
print('saved')