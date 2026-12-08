import json,sys
from jp_table import T
r=open('../tools/orig.gbc','rb').read()
U=json.load(open('units.json'))['units']
cov=bytearray(len(r))
for u in U:
    for i in range(u['off'],u['end']): cov[i]=1
cov[0x300a5:0x31f25]=b'\x01'*(0x31f25-0x300a5)
KANA=set(range(0x01,0x20))|set(range(0x80,0xA0))|set(range(0xA6,0xDE))
def good(c):
    return c in KANA or (0x100<=c<0x120) or (0x120<=c<0x3f0)
def run(p):
    out=[];q=p;sc=0;n=0
    while q<len(r):
        b=r[q]
        if 0xF0<=b<=0xF5: c=(b-0xF0)<<8|r[q+1];q+=2
        elif b<0xE0: c=b;q+=1
        else: break
        out.append(c);n+=1
        if good(c): sc+=1
        if n>40: break
    return out,q,sc
res=[];p=0
while p<len(r):
    if cov[p]: p+=1;continue
    o,q,sc=run(p)
    if len(o)>=3 and sc>=len(o)*0.7 and len(o)<=40 and q<len(r) and r[q] in (0xFF,0xFC,0xFA,0x00,0xE0):
        res.append((p,q,''.join(T.get(c,'?') for c in o),r[q]))
        p=q+1
    else: p+=1
with open('scan.txt','w',encoding='utf8') as f:
    for a,b,s,t in res: f.write('%06X %06X %02X %s\n'%(a,b,t,s))
print(len(res))
