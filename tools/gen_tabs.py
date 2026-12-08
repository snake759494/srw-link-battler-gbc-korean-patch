# tr_*.py 번역 -> ko/tab_XXXXXX.json (키: 표주소:인덱스, 중복 포인터 포함)
import json
J=json.load(open('jp_tabs.json',encoding='utf8'))
r=open('../tools/orig.gbc','rb').read()
g={}
for f in ['tr_menu.py','tr_names.py','tr_units.py','tr_ui.py','tr_weap.py']: exec(open(f,encoding='utf8').read(),g)
wu=[];[wu.append(v) for v in J['018044']['strs'].values() if v not in wu]
WM=dict(zip(wu,g['W']))
for t,info in J.items():
    T=int(t,16);bank=T//0x4000;n=info['n']
    keys=list(info['strs'])
    if t=='018044': tr={k:WM[info['strs'][k]] for k in keys}
    else:
        L=g['M'+t];assert len(L)==len(keys),t;tr=dict(zip(keys,L))
    off2k={}
    for k in keys:
        i=int(k[7:]);v=r[T+i*2]|r[T+i*2+1]<<8;off2k[v]=k
    out={}
    for i in range(n):
        v=r[T+i*2]|r[T+i*2+1]<<8;out['%s:%03d'%(t,i)]=tr[off2k[v]]
    json.dump(out,open('ko/tab_%s.json'%t,'w',encoding='utf8'),ensure_ascii=False,indent=0)
print('ok')
