import re,json
P='/home/claude/work/index.html'
t=open(P,encoding='utf-8').read()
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
def const(marker):
    i=t.index(marker)+len(marker);a,b=span(t,i);return t[a:b]
src={'arItems':'const AR_ITEMS = (window.__DATA__&&window.__DATA__.arItems)||',
     'apItems':'const AP_ITEMS = (window.__DATA__&&window.__DATA__.apItems)||',
     'sched':'const SCHED = (window.__DATA__&&window.__DATA__.sched)||',
     'pnlData':'const PNL_DATA = (window.__DATA__&&window.__DATA__.pnlData)||'}
vals={k:const(m) for k,m in src.items()}
boot=t.index('window.__DATA__ = {')
for k,v in vals.items():
    key='\n  '+k+': '
    i=t.index(key,boot)+len(key)
    a,b=span(t,i)
    print(k,'old',b-a,'new',len(v),'same' if t[a:b]==v else 'CHANGED')
    t=t[:a]+v+t[b:]
open(P,'w',encoding='utf-8').write(t)
