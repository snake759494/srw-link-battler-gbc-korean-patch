import json
from jp_table import T
r=open('../tools/orig.gbc','rb').read()
TABS={0x018044:519,0x03214C:91,0x03255F:91,0x032835:141,0x032F61:45,0x09869D:200,0x09B636:23,0x09B709:77,0x09B7AD:36,0x0B8F5D:54,0x0CC094:239}
def sdec(p):
    o=''
    while r[p]!=0xFF:
        x=r[p]
        if 0xF0<=x<=0xF5: c=(x-0xF0)<<8|r[p+1];o+=T.get(c,'{%03X}'%c) if c>=0xE0 and c<0x100 or c>=0x100 else T.get(c,'?');p+=2
        elif x>=0xE0: o+='{%02X}'%x;p+=1
        else: o+=T.get(x,'{%02X}'%x);p+=1
    return o,p+1
out={}
for t,n in TABS.items():
    bank=t//0x4000;d={};lo=1e9;hi=0;seen={}
    for i in range(n):
        v=r[t+i*2]|r[t+i*2+1]<<8;off=bank*0x4000+v-0x4000
        s,e=sdec(off);lo=min(lo,off);hi=max(hi,e)
        if off in seen: continue
        seen[off]=i;d['%06X:%03d'%(t,i)]=s
    # free tail of bank
    end=(bank+1)*0x4000;j=end
    while r[j-1] in (0xFF,) and j>hi: j-=1
    out['%06X'%t]={'n':n,'lo':lo,'hi':hi,'tailfree':end-max(j,hi),'strs':d}
    print('%06X n=%d uniq=%d area=%d tail=%d'%(t,n,len(d),hi-lo,end-max(j,hi)))
json.dump(out,open('jp_tabs.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
