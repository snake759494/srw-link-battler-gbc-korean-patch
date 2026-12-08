# 스크립트 추출: 포인터 테이블 -> 문자열 목록 (json)
import json,sys
r=open('../tools/orig.gbc','rb').read()
def rom(bank,addr): return bank*0x4000+(addr-0x4000) if addr>=0x4000 else addr
ARG1={0xE8,0xE9,0xEC}
def parse(off):
    """FC 까지 토큰 목록, 끝 오프셋"""
    toks=[];p=off
    while True:
        b=r[p]
        if b<0xE0: toks.append(('c',b));p+=1
        elif 0xF0<=b<=0xF5: toks.append(('c',(b-0xF0)<<8|r[p+1]));p+=2
        elif b in ARG1: toks.append(('x',b,r[p+1]));p+=2
        else:
            toks.append(('x',b));p+=1
            if b==0xFC: return toks,p
        if p-off>20000: return None,p
def ptab(bank,addr,n=None):
    base=rom(bank,addr);ps=[];i=0;lo=0x10000
    while True:
        if n is not None and i>=n: break
        a=base+i*2
        if n is None and (a>=rom(bank,lo) ): break
        v=r[a]|r[a+1]<<8
        if not(0x4000<=v<0x8000): break
        ps.append(v);lo=min(lo,v);i+=1
    return ps
groups=[]
# T1
for k in range(17):
    b=r[0x1a06+k*3];a=r[0x1a07+k*3]|r[0x1a08+k*3]<<8
    groups.append(('T1_%02d'%k,b,a,None))
groups.append(('T2',8,0x6949,None))
groups.append(('T3a',0x28,0x4000,0x52))
groups.append(('T3b',0x2A,0x4000,None))
if __name__=='__main__':
    out=[];seen={}
    for name,b,a,n in groups:
        ps=ptab(b,a,n)
        print(name,hex(b),hex(a),len(ps),file=sys.stderr)
        for i,v in enumerate(ps):
            off=rom(b,v)
            if off in seen: out.append({'id':'%s_%03d'%(name,i),'ref':seen[off]});continue
            toks,end=parse(off)
            seen[off]='%s_%03d'%(name,i)
            out.append({'id':'%s_%03d'%(name,i),'bank':b,'ptr':rom(b,a)+i*2,'off':off,'end':end,'toks':toks})
    json.dump(out,open('script_raw.json','w'))
