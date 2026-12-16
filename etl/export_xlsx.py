import openpyxl, csv, datetime, sys
SRC=sys.argv[1]; OUT='/home/claude/work/new/'
PFX='SEG_Cash_Management_Report_-_'
MON=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
sheets=['data_omset','data_budget_omset','data_saldo','data_cash','data_schedule1','link_cash_flow26','data_lr','data_lpk']
wb=openpyxl.load_workbook(SRC,data_only=True,read_only=True)
def idn(x):
    if isinstance(x,float) and x!=int(x):
        s=f'{abs(x):,.2f}'.replace(',','X').replace('.',',').replace('X','.')
    else: s=f'{abs(int(x)):,}'.replace(',','.')
    return ('-' if x<0 else '')+s
def cell(v,sheet,ci,ri):
    if v is None: return ''
    if isinstance(v,datetime.datetime):
        if sheet=='data_lpk':
            return f'{MON[v.month-1]} {str(v.year)[2:]}' if ri==0 else v.strftime('%d.%m.%Y')
        return v.strftime('%Y-%m-%d')
    if isinstance(v,bool): return str(v).upper()
    if isinstance(v,(int,float)):
        if sheet=='data_lpk': return idn(v)
        return repr(int(v)) if float(v)==int(v) and abs(v)<1e15 else repr(v)
    return str(v)
for n in sheets:
    ws=wb[n]; rows=[]
    for ri,r in enumerate(ws.iter_rows(values_only=True)):
        rows.append([cell(v,n,ci,ri) for ci,v in enumerate(r)])
    # trim fully-empty trailing rows
    while rows and not any(rows[-1]): rows.pop()
    if n=='data_schedule1':  # drop placeholder rows (no budget & no realisasi)
        rows=rows[:2]+[r for r in rows[2:] if any(r) and ((len(r)>3 and (r[2] not in ('','0') or r[3] not in ('','0'))))]
    with open(OUT+PFX+n+'.csv','w',encoding='utf-8',newline='') as f: csv.writer(f).writerows(rows)
    print(n,len(rows))
