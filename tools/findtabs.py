import json
from jp_table import T
r=open('../tools/orig.gbc','rb').read()
def sdec(p,lim=60):
    o='';n=0
    while r[p]!=0xFF and n<lim:
        x=r[p]
        if 0xF0<=x<=0xF5: o+=T.get((x-0xF0)<<8|r[p+1],'?');p+=2
        elif x<0xE0: o+=T.get(x,'?');p+=1
        else: return None,p
        n+=1
    if r[p]!=0xFF: return None,p
    return o,p
def isstart(p):
    s,e=sdec(p)
    return s is not None and len(s)>=1
found=[]
for bank in range(1,64):
    base=bank*0x4000;i=base
    while i<base+0x4000-16:
        ps=[];j=i
        while j<base+0x4000-1:
            v=r[j]|r[j+1]<<8
            if not(0x4000<=v<0x8000): break
            off=base+v-0x4000
            if not(r[off-1]==0xFF or off==j+2 or ps==[]) : break
            s,e=sdec(off)
            if s is None: break
            ps.append((v,s));j+=2
        if len(ps)>=6:
            good=sum(1 for v,s in ps if any(0x80<=ord(c) for c in s))
            if good>=len(ps)*0.6:
                found.append((i,len(ps),ps));i=j;continue
        i+=1
with open('tabs.txt','w',encoding='utf8') as f:
    for i,n,ps in found:
        f.write('TAB %06X n=%d\n'%(i,n))
        for v,s in ps: f.write('  %04X %s\n'%(v,s))
print([(hex(i),n) for i,n,ps in found])
