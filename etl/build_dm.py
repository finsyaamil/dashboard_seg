import csv, json, re

UP = '/home/claude/work/new/'

def dm_num(v):
    if v is None: return 0.0
    v = str(v).strip()
    if v == '': return 0.0
    if re.fullmatch(r'-?\d+(\.\d+)?', v): return float(v)
    s = v.replace('.', '').replace(',', '.')
    try: return float(s)
    except: return 0.0

def read_csv_skip_first_line(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        text = f.read()
    nl = text.index('\n')
    text2 = text[nl+1:]
    reader = csv.DictReader(text2.splitlines())
    return list(reader)

def parse_date_loose(s, monthsId):
    s = (s or '').strip()
    if not s: return ''
    if '/' in s:
        d,m,y = s.split('/')
        return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    parts = re.split(r'[\s-]+', s)
    parts = [p for p in parts if p]
    if len(parts)==3 and parts[1] in monthsId:
        d,mon,y = parts
        if len(y)==2: y='20'+y
        return f"{y}-{monthsId[mon]}-{d.zfill(2)}"
    return s

MONTHS_ID = {'Jan':'01','Feb':'02','Mar':'03','Apr':'04','Mei':'05','Jun':'06','Jul':'07','Agu':'08','Sep':'09','Okt':'10','Nov':'11','Des':'12'}

def dm_parse_omzet_upload(rows):
    out = []
    for r in rows:
        date_raw = (r.get('Tanggal') or '').strip()
        date = date_raw
        if '/' in date_raw:
            d,m,y = date_raw.split('/')
            date = f"{y}-{m.zfill(2)}-{d.zfill(2)}"
        entitas = (r.get('Entitas') or '').strip()
        if not date or entitas != 'SEG': continue
        out.append({'date': date,'bruto': dm_num(r.get('Pendapatan Bruto')),'diskon': dm_num(r.get('Diskon')),
                     'netto': dm_num(r.get('Pendapatan Netto')),'cost': dm_num(r.get('Cost')),'gp': dm_num(r.get('GP'))})
    return out

omzet_rows = read_csv_skip_first_line(UP+'SEG_Cash_Management_Report_-_data_omset.csv')
omzetRaw = dm_parse_omzet_upload(omzet_rows)
print('omzetRaw', len(omzetRaw), omzetRaw[-1])

def dm_parse_saldo_upload(rows):
    out = []
    for r in rows:
        date_raw = (r.get('Tanggal') or '').strip()
        date = date_raw
        if '/' in date_raw:
            d,m,y = date_raw.split('/')
            date = f"{y}-{m.zfill(2)}-{d.zfill(2)}"
        elif '-' in date_raw and not re.match(r'^\d{4}-', date_raw):
            parts = date_raw.split('-')
            if len(parts)==3 and parts[1] in MONTHS_ID:
                yr = '20'+parts[2] if len(parts[2])==2 else parts[2]
                date = f"{yr}-{MONTHS_ID[parts[1]]}-{parts[0].zfill(2)}"
        entitas = (r.get('Entitas') or '').strip()
        if not date or entitas != 'SEG': continue
        out.append({'date': date,'saldoAwal': dm_num(r.get('Saldo Awal')),'debit': dm_num(r.get('Debit')),
                     'kredit': dm_num(r.get('Kredit')),'saldoAkhir': dm_num(r.get('Saldo Akhir')),
                     'saldoTersedia': dm_num(r.get('Saldo Tersedia'))})
    return out

saldo_rows = read_csv_skip_first_line(UP+'SEG_Cash_Management_Report_-_data_saldo.csv')
saldoRaw = dm_parse_saldo_upload(saldo_rows)
print('saldoRaw', len(saldoRaw), saldoRaw[-1])
last_actual_saldo = [r for r in saldoRaw if r['debit']!=0 or r['kredit']!=0]
print('last actual saldo:', last_actual_saldo[-1] if last_actual_saldo else None)

def dm_parse_cashproj_upload(rows):
    out = []
    for r in rows:
        date = parse_date_loose(r.get('Tanggal'), MONTHS_ID)
        entitas = (r.get('Entitas') or '').strip()
        sublabel = (r.get('') or '').strip()
        if not date: continue
        out.append({'date': date, 'entitas': entitas, 'sublabel': sublabel,
                     'budgetCashIn': dm_num(r.get('Budget')),'realCashIn': dm_num(r.get('Realisasi')),
                     'budgetCashOut': dm_num(r.get('Budget1')),'realCashOut': dm_num(r.get('Realisasi1'))})
    return out

cash_rows = read_csv_skip_first_line(UP+'SEG_Cash_Management_Report_-_data_cash.csv')
cashRaw_all = dm_parse_cashproj_upload(cash_rows)
cashProjRaw = [{'date':r['date'],'budgetCashIn':r['budgetCashIn'],'realCashIn':r['realCashIn'],
                'budgetCashOut':r['budgetCashOut'],'realCashOut':r['realCashOut']}
               for r in cashRaw_all if r['entitas']=='SEG' and r['sublabel']=='']
print('cashProjRaw', len(cashProjRaw), cashProjRaw[-1])

def dm_parse_sched(rows):
    items = []
    for r in rows:
        rincian = (r.get('Rincian') or '').strip()
        if not rincian: continue
        real_str = (r.get('Realisasi') or '').strip()
        has_real = real_str != '' and real_str != '0'
        items.append({'date': r.get('Tanggal') or '','rincian': rincian,'budget': dm_num(r.get('Budget')),
                      'realisasi': dm_num(r.get('Realisasi')),'has_realisasi': has_real,
                      'month': int(r.get('Month') or 0) if str(r.get('Month') or '').strip().isdigit() else 0,
                      'kelompok': r.get('Kelompok') or '','budgetType': r.get('Budget/Non Budget') or 'Budget',
                      'variance': (dm_num(r.get('Realisasi')) - dm_num(r.get('Budget'))) if has_real else None})
    return items

sched_rows = read_csv_skip_first_line(UP+'SEG_Cash_Management_Report_-_data_schedule1.csv')
SCHED_ITEMS = dm_parse_sched(sched_rows)
print('SCHED items', len(SCHED_ITEMS))

def dm_parse_csv_raw(text):
    lines = text.split('\n')
    rows = []
    for l in lines:
        l = l.rstrip('\r')
        if l.strip()=='':
            rows.append(['']); continue
        res=[]; in_q=False; cur=''
        for c in l:
            if c=='"': in_q = not in_q
            elif c==',' and not in_q: res.append(cur); cur=''
            else: cur+=c
        res.append(cur)
        rows.append(res)
    return rows

with open(UP+'SEG_Cash_Management_Report_-_link_cash_flow26.csv', encoding='utf-8-sig') as f:
    cf_text = f.read()
cfDetailRaw = dm_parse_csv_raw(cf_text)
print('cfDetailRaw rows', len(cfDetailRaw))

out = {'omzetRaw': omzetRaw, 'saldoRaw': saldoRaw, 'cashProjRaw': cashProjRaw, 'cfDetailRaw': cfDetailRaw, 'schedItems': SCHED_ITEMS}
with open('/home/claude/work/etl/dm_data.json','w',encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False)
print('saved dm_data.json')