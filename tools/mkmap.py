import sys
r=open('../tools/orig.gbc','rb').read()
def bdf(fn):
    G={};cur=None;bm=None
    for l in open(fn,encoding='latin1'):
        t=l.split()
        if not t: continue
        if t[0]=='ENCODING': enc=int(t[1])
        elif t[0]=='BBX': bb=list(map(int,t[1:]))
        elif t[0]=='BITMAP': bm=[]
        elif t[0]=='ENDCHAR':
            # place into 8x8: bdf BBX w h xoff yoff, baseline at row 7 (descent 1)
            w,h,xo,yo=bb;rows=[0]*8
            top=6-(yo+h)
            for i,v in enumerate(bm):
                y=top+i
                if 0<=y<8: rows[y]=(v>>(0))>>xo if False else (v>>xo)
            G[enc]=tuple(rows);bm=None
        elif bm is not None: bm.append(int(t[0],16))
    return G
import codecs
def jis2u(j):
    try:
        b=bytes([ (j>>8)|0x80,(j&0xff)|0x80]);return b.decode('euc_jp')
    except: return None
G={}
for fn in ['dl/misaki_gothic.bdf','dl/misaki_gothic_2nd.bdf']:
    for k,v in bdf(fn).items():
        u=chr(k)
        if u: G.setdefault(u,[]).append(v)
def pc(x):return bin(x).count('1')
def dist(a,b):return sum(pc(x^y) for x,y in zip(a,b))
def shifts(g):
    out=[]
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            rows=[0]*8
            for y in range(8):
                sy=y-dy
                if 0<=sy<8:
                    v=g[sy];rows[y]=((v>>dx) if dx>=0 else (v<<-dx))&0xff
            out.append(tuple(rows))
    return out
cands=[(u,s) for u,l in G.items() for g in l for s in shifts(g)]
out=open('auto_map.txt','w',encoding='utf8')
for c in range(0x3f0):
    gl=tuple(r[0x300a5+c*8:0x300a5+c*8+8])
    if not any(gl): out.write('%03X\t \t0\n'%c);continue
    best=sorted(((dist(gl,s),u) for u,s in cands))[:3]
    out.write('%03X\t%s\t%d\t%s\n'%(c,best[0][1],best[0][0],' '.join(u+str(d) for d,u in best[1:])))
