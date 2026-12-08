# 진입점 기준으로 텍스트를 단위(unit)로 분할 -> units.json, jp_units.txt
import json
from extract import r,groups,ptab,rom,parse
from jp_table import dec
entries={}   # off -> [ptr locations]
tables=[]
for name,b,a,n in groups:
    ps=ptab(b,a,n)
    tables.append({'name':name,'bank':b,'addr':a,'n':len(ps),'tab':rom(b,a)})
    for i,v in enumerate(ps):
        entries.setdefault(rom(b,v),[]).append(rom(b,a)+i*2)
offs=sorted(entries)
units=[]
for k,off in enumerate(offs):
    nxt=offs[k+1] if k+1<len(offs) else 1<<30
    toks=[];p=off;fall=False
    while True:
        if p==nxt: fall=True;break
        b=r[p]
        if b<0xE0: toks.append(('c',b));p+=1
        elif 0xF0<=b<=0xF5: toks.append(('c',(b-0xF0)<<8|r[p+1]));p+=2
        elif b in (0xE8,0xE9,0xEC): toks.append(('x',b,r[p+1]));p+=2
        else:
            toks.append(('x',b));p+=1
            if b==0xFC: break
    units.append({'id':'U%04d'%k,'off':off,'end':p,'fall':fall,'ptrs':entries[off],'toks':toks})
json.dump({'tables':tables,'units':units},open('units.json','w'))
with open('jp_units.txt','w',encoding='utf8') as o:
    for u in units:
        o.write('#%s %06X%s\n%s\n'%(u['id'],u['off'],' >' if u['fall'] else '',dec(u['toks'])))
print(len(units),sum(u['end']-u['off'] for u in units))
