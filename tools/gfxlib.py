# 압축 타일 스트림 공용 함수 (build.py에서 rom/t_dec/t_enc 정의 후 exec)
def run_dec(b,s,n):
    p=b*0x4000+s-0x4000;T=[]
    for k in range(n): t,p=t_dec(p);T.append(t)
    return T,b*0x4000+s-0x4000,p
def tiles2img(T,cols):
    rows=len(T)//cols;px=[[0]*(cols*8) for _ in range(rows*8)]
    for k,t in enumerate(T):
        X=(k%cols)*8;Y=(k//cols)*8
        for y in range(8):
            for x in range(8): px[Y+y][X+x]=((t[y*2]>>(7-x))&1)|(((t[y*2+1]>>(7-x))&1)<<1)
    return px
def img2tiles(px,cols):
    rows=len(px)//8;T=[]
    for ty in range(rows):
        for tx in range(cols):
            d=bytearray(16)
            for y in range(8):
                lo=hi=0
                for x in range(8):
                    c=px[ty*8+y][tx*8+x];lo|=(c&1)<<(7-x);hi|=(c>>1)<<(7-x)
                d[y*2]=lo;d[y*2+1]=hi
            T.append(bytes(d))
    return T
FREE=[0x70*0x4000]
def run_write(b,s,T,refs=True):
    _,P,E=run_dec(b,s,len(T));L=E-P
    base=sum(len(t_enc(t,0)[0]) for t in T)
    if base<=L:
        ex=L-base;out=b''
        for t in T: e,ex=t_enc(t,ex);out+=e
        assert ex==0 and len(out)==L;rom[P:E]=out;return 'inplace'
    out=b''.join(t_enc(t,0)[0] for t in T)
    np=FREE[0]
    if np//0x4000!=(np+len(out)-1)//0x4000: np=(np//0x4000+1)*0x4000
    rom[np:np+len(out)]=out;FREE[0]=np+len(out)
    nb=np//0x4000;ns=np%0x4000+0x4000;cnt=0
    for i in range(1,len(rom)-6):
        if rom[i]==b and rom[i+1]==s&255 and rom[i+2]==s>>8 and 0<rom[i-1]<=128 and 0x80<=rom[i+4]<0x98:
            rom[i]=nb;rom[i+1]=ns&255;rom[i+2]=ns>>8;cnt+=1
    assert cnt>0,('no ref',hex(b),hex(s))
    return 'reloc%d'%cnt
