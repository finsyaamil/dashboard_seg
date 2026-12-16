import re, sys, datetime
P='/home/claude/work/index.html'
MON=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
if len(sys.argv)>1: dt=datetime.datetime.fromisoformat(sys.argv[1])
else: dt=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
txt=f'{dt.day} {MON[dt.month-1]} {dt.year}, {dt.strftime("%H:%M")} WIB'
h=open(P,encoding='utf-8').read()
new=f'<div id="shellUpdatedAt" style="margin-bottom:6px;padding-bottom:6px;border-bottom:1px solid rgba(255,255,255,.18);">Diperbarui <b style="color:#fff">{txt}</b></div>'
if 'id="shellUpdatedAt"' in h:
    h,n=re.subn(r'<div id="shellUpdatedAt".*?</div>',new,h,count=1,flags=re.S); assert n==1
else:
    a='<div style="font-weight:600;letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px;color:#fff;">Update Data</div>\n'
    assert h.count(a)==1; h=h.replace(a,a+'      '+new+'\n')
open(P,'w',encoding='utf-8').write(h); print('stamp:',txt)
