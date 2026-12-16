import json, datetime

with open('/home/claude/work/etl/dm_data.json', encoding='utf-8') as f:
    D = json.load(f)
items = D['schedItems']
MONTH_NAMES = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
todayStr = '2026-12-16'

candidates = sorted([it['date'] for it in items if it['date']<=todayStr and it['has_realisasi']])
last_actual_date = candidates[-1] if candidates else todayStr
lastDt = datetime.date.fromisoformat(last_actual_date)

monthlyAgg = {}
for it in items:
    m = it['month']
    a = monthlyAgg.setdefault(m, {'budget':0,'realisasi':0,'count':0,'countRealized':0})
    a['budget'] += it['budget']; a['count'] += 1
    if it['has_realisasi']:
        a['realisasi'] += it['realisasi']; a['countRealized'] += 1

monthly = []
for m in range(1,13):
    a = monthlyAgg.get(m, {'budget':0,'realisasi':0,'count':0,'countRealized':0})
    monthStart = datetime.date(2026, m, 1)
    isElapsed = lastDt >= monthStart
    variance = (a['realisasi']-a['budget']) if a['countRealized']>0 else 0
    achievementPct = (a['realisasi']/a['budget']*100) if a['budget']!=0 else 0
    monthly.append({'monthNum':m,'month':MONTH_NAMES[m-1],'budget':a['budget'],'realisasi':a['realisasi'],
                     'variance': variance if isElapsed else 0, 'achievementPct': achievementPct if isElapsed else 0,
                     'count':a['count'],'countRealized':a['countRealized'],'isElapsed':isElapsed})

kelompokAgg = {}
for it in items:
    k = it['kelompok']
    if not k: continue
    a = kelompokAgg.setdefault(k, {'budget':0,'realisasi':0,'count':0})
    a['budget'] += it['budget']; a['count'] += 1
    if it['has_realisasi']: a['realisasi'] += it['realisasi']

kelompok = []
for k,a in kelompokAgg.items():
    kelompok.append({'kelompok':k,'budget':a['budget'],'realisasi':a['realisasi'],
                      'variance': a['realisasi']-a['budget'], 'count':a['count'],
                      'achievementPct': (a['realisasi']/a['budget']*100) if a['budget']!=0 else 0})
kelompok.sort(key=lambda x: -x['budget'])

ytd_budget = sum(it['budget'] for it in items if it['date']<=todayStr)
ytd_realisasi = sum(it['realisasi'] for it in items if it['has_realisasi'] and it['date']<=todayStr)
budget_full_year = sum(it['budget'] for it in items)
variance_full_year = ytd_realisasi - budget_full_year
achievement_full_year = (ytd_realisasi/budget_full_year*100) if budget_full_year!=0 else 0
total_items = len(items)
total_realized = sum(1 for it in items if it['has_realisasi'])

SCHED = {'items':items,'monthly':monthly,'kelompok':kelompok,'last_actual_date':last_actual_date,
         'ytd_budget':ytd_budget,'ytd_realisasi':ytd_realisasi,'budget_full_year':budget_full_year,
         'variance_full_year':variance_full_year,'achievement_full_year':achievement_full_year,
         'total_items':total_items,'total_realized':total_realized}

with open('/home/claude/work/etl/sched_full.json','w',encoding='utf-8') as f:
    json.dump(SCHED, f, ensure_ascii=False)
print('last_actual_date', last_actual_date, 'ytd_budget', ytd_budget, 'ytd_realisasi', ytd_realisasi, 'achievement', achievement_full_year)