import csv, json

UP = '/mnt/user-data/uploads/'
def idn_num(v):
    v = (v or '').strip()
    if v == '': return 0.0
    neg = v.startswith('-')
    if neg: v = v[1:].strip()
    v2 = v.replace('.', '').replace(',', '.')
    try: n = float(v2)
    except: n = 0.0
    return -n if neg else n

with open('/mnt/user-data/uploads/f401d213-2018-2023_SO_Related_SEG_-_Product.csv', encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

entities=[]; sales=[]; soldto=[]; products=[]
e_idx={}; s_idx={}; st_idx={}; p_idx={}
def get_idx(val, lst, idxmap):
    if val not in idxmap:
        idxmap[val] = len(lst); lst.append(val)
    return idxmap[val]

out_rows = []
for r in rows:
    entity = (r['Entity'] or '').strip(); salesv = (r['Sales'] or '').strip()
    soldtov = (r['Sold_To'] or '').strip(); productv = (r['Description1'] or '').strip()
    if not productv: continue
    year = int(idn_num(r['year'])); month = int(idn_num(r['month']))
    bruto = idn_num(r['bruto']); netto = idn_num(r['netto']); cost = idn_num(r['total_cost'])
    gp = idn_num(r['gross_profit']); qty = idn_num(r['qty'])
    ei = get_idx(entity, entities, e_idx); si = get_idx(salesv, sales, s_idx)
    sti = get_idx(soldtov, soldto, st_idx); pi = get_idx(productv, products, p_idx)
    out_rows.append([ei, si, sti, pi, year, month, bruto, netto, cost, gp, qty])

print('rows built', len(out_rows))
DATA = {'entities':entities,'sales':sales,'soldto':soldto,'products':products,'rows':out_rows}
with open('/home/claude/work/etl/so_data.json','w',encoding='utf-8') as f:
    json.dump(DATA, f, ensure_ascii=False)
print('saved', len(entities), len(sales), len(soldto), len(products))