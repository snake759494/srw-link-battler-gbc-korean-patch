# 표 문자열 배치 (build.py 에서 exec)
JT=json.load(open(os.path.join(W,'jp_tabs.json'),encoding='utf8'))
regions=collections.defaultdict(list)   # bank -> [ [start,end) ]
for t,info in JT.items():
    T=int(t,16);regions[T//0x4000].append([info['lo'],info['hi']])
for b in list(regions):
    e=(b+1)*0x4000;j=e
    while r[j-1]==0xFF: j-=1
    regions[b].append([j+1,e])
regions[0x0C].append([0x300A5,0x300A5+0x3F0*8])   # 옛 폰트 자리
for b in regions:
    rs=sorted(regions[b]);m=[]
    for s,e in rs:
        if m and s<=m[-1][1]: m[-1][1]=max(m[-1][1],e)
        else: m.append([s,e])
    regions[b]=m
    for s,e in m: rom[s:e]=b'\xff'*(e-s)
placed={}
def alloc(b,data):
    key=(b,data)
    if key in placed: return placed[key]
    for reg in regions[b]:
        if reg[1]-reg[0]>=len(data):
            p=reg[0];rom[p:p+len(data)]=data;reg[0]+=len(data);placed[key]=p;return p
    sys.exit('뱅크 %02X 공간 부족'%b)
for t,info in JT.items():
    T=int(t,16);b=T//0x4000
    for i in range(info['n']):
        s=STR['%s:%03d'%(t,i)]
        p=alloc(b,enc(s,b'\xff'))
        v=p-b*0x4000+0x4000;rom[T+i*2]=v&0xFF;rom[T+i*2+1]=v>>8
for b in sorted(regions): print('뱅크 %02X 남은 공간 %d'%(b,sum(e-s for s,e in regions[b])))
