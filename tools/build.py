# 슈퍼로봇대전 링크배틀러 한글패치 빌드
import json,os,re,glob,collections,sys
W=os.path.dirname(os.path.abspath(__file__))
ORIG=os.path.join(W,'..','Super Robot Taisen - Link Battler (Japan) (SGB Enhanced) (GB Compatible).gbc')
OUT=os.path.join(W,'..','Super Robot Taisen - Link Battler (Korean).gbc')
r=open(ORIG,'rb').read()
rom=bytearray(r)+bytearray(b'\xff'*0x100000)   # 2MB
rom[0x148]=0x06
FONTBANK=0x40
FREEBANK=[0x41+i for i in range(0x3e)]          # 새 뱅크 할당 풀
def take_bank():
    return FREEBANK.pop(0)

# ---------------- 텍스트 읽기 ----------------
def read_ko(fn):
    d={};cur=None;buf=[]
    for line in open(fn,encoding='utf8').read().split('\n'):
        m=re.match(r'^#(U\d{4})\s*$',line)
        if m:
            if cur: d[cur]='\n'.join(buf)
            cur=m.group(1);buf=[]
        elif cur is not None: buf.append(line)
    if cur: d[cur]='\n'.join(buf)
    for k in d: d[k]=d[k].rstrip('\n')
    return d
KO={}
for fn in sorted(glob.glob(os.path.join(W,'ko','*.txt'))):
    KO.update(read_ko(fn))
STR={}   # 표 문자열: key -> text
for fn in sorted(glob.glob(os.path.join(W,'ko','tab_*.json'))):
    STR.update(json.load(open(fn,encoding='utf8')))

TAG=re.compile(r'\{([0-9A-F]{2})(?::([0-9A-F]{2}))?\}')
def chars_of(s):
    out=[];i=0
    while i<len(s):
        m=TAG.match(s,i)
        if m: i=m.end();continue
        if s[i]!='\n': out.append(s[i])
        i+=1
    return out

# ---------------- 문자 코드 배정 ----------------
FIXED={' ':0x20,'!':0x21,'"':0x22,'%':0x25,'&':0x26,"'":0x27,'(':0x28,')':0x29,'+':0x2B,',':0x2C,
       '-':0x2D,'.':0x2E,'/':0x2F,':':0x3A,';':0x3B,'=':0x3D,'>':0x3E,'?':0x3F,'~':0x7E,
       '「':0xA2,'·':0xA5,'」':0xA3,'・':0xA5,'<':0x32D,'*':0x32E,'♥':0x309,'…':0x28A,'Ⅱ':0x264,'Ⅲ':0x265,
       '▼':0x370,'●':0x32F,'■':0x325,'秒':0x7B,'人':0x40,'￣':0x10}
for i in range(10): FIXED[str(i)]=0x30+i
for i in range(26): FIXED[chr(65+i)]=0x41+i; FIXED[chr(97+i)]=0x61+i
freq=collections.Counter()
for t in list(KO.values())+list(STR.values()):
    for c in chars_of(t): freq[c]+=1
extra=set(c for c in freq if c not in FIXED and not ('가'<=c<='힣'))
if extra: print('미정의 문자:',''.join(sorted(extra)))
exec(open(os.path.join(W,'namegrid.py'),encoding='utf8').read())
NGH=[];[NGH.append(c) for pg in NG for row in pg for c in row if '가'<=c<='힣' and c not in NGH]
for c in NGH: freq[c]+=0
hang=NGH+[c for c,_ in freq.most_common() if '가'<=c<='힣' and c not in NGH]
used_fixed=set(FIXED[c] for c in freq if c in FIXED)-{0x3B}|set(v for v in FIXED.values() if v>=0x100)
one=[c for c in list(range(0x01,0x20))+[0x40,0x3B]+list(range(0x5B,0x61))+[0x7C,0x7D,0x7F]
     +list(range(0x80,0xA0))+[0xA0,0xA1,0xA4]+list(range(0xA6,0xE0)) if c not in used_fixed]
two=[c for c in range(0x100,0x600) if c not in used_fixed]+list(range(0xE0,0x100))
slots=one+two
if len(hang)>len(slots): sys.exit('한글 %d자 > 슬롯 %d'%(len(hang),len(slots)))
CODE=dict(FIXED)
for c,s in zip(hang,slots): CODE[c]=s
print('한글 %d자 (1바이트 %d)'%(len(hang),min(len(hang),len(one))))
assert all(CODE[c]<0xE0 for c in NGH),'이름판 1바이트 초과'
# 이름 입력판: 표시 텍스트(U1554~U1559)와 코드표(뱅크26 $44F8,$4543)
for p,base in ((0,0x984F8),(1,0x98544)):
    pg=NG[p];codes=bytearray()
    for row in range(5):
        for box in range(3):
            for c in pg[box*5+row]: codes.append(CODE[c])
    assert r[base-1]==0x0F and len(codes)==74 and r[base+74]==0xFF
    rom[base:base+74]=codes
    for box in range(3):
        KO['U%04d'%(1554+p*3+box)]='{FE}{FE}'.join(pg[box*5:box*5+5])
KO['U1560']='ABCDEFGHIJKLM{FE}{FE}NOPQRSTUVWXYZ{FE}{FE}abcdefghijklm{FE}{FE}nopqrstuvwxyz{FE}{FE}1234567890-'

def enc(s,term=b'\xfc',strtab=False):
    out=bytearray();i=0
    while i<len(s):
        m=TAG.match(s,i)
        if m:
            out.append(int(m.group(1),16))
            if m.group(2): out.append(int(m.group(2),16))
            i=m.end();continue
        c=s[i];i+=1
        if c=='\n': out.append(0xFA);continue
        v=CODE[c]
        if v<0xE0: out.append(v)
        else: out+=bytes([0xF0|(v>>8),v&0xFF])
    return bytes(out)+(term or b'')

# ---------------- 폰트 ----------------
def load_bdf(fn):
    G={};enc_=None;bm=None
    for l in open(fn,encoding='utf8'):
        t=l.split()
        if not t: continue
        if t[0]=='ENCODING': enc_=int(t[1])
        elif t[0]=='BBX': bb=list(map(int,t[1:]))
        elif t[0]=='BITMAP': bm=[]
        elif t[0]=='ENDCHAR':
            G[enc_]=(bb,bm);bm=None
        elif bm is not None: bm.append(int(t[0],16))
    return G
BDF=load_bdf(os.path.join(W,'dl','Galmuri7.bdf'))
def glyph_ko(ch):
    bb,bm=BDF[ord(ch)];w,h,xo,yo=bb
    nb=(w+7)//8
    rows=[0]*8
    top=8-yo-h           # 베이스라인=8행 아래
    for i,v in enumerate(bm):
        y=top+i
        if 0<=y<8:
            v=v>>(nb*8-8) if nb>1 else v
            rows[y]=(v>>max(0,xo))&0xFF if xo>=0 else (v<<-xo)&0xFF
    return bytes(rows)
font=bytearray(0x4000)
for c in range(0x3F0): font[c*8:c*8+8]=r[0x300A5+c*8:0x300A5+c*8+8]
for ch,v in CODE.items():
    if '가'<=ch<='힣': font[v*8:v*8+8]=glyph_ko(ch)
rom[FONTBANK*0x4000:FONTBANK*0x4000+0x4000]=font

# 글리프 루틴 패치: 0C:407C -> jp $3FA0
rom[0x3007C:0x3007F]=bytes([0xC3,0xA0,0x3F])
helper=bytes([
 0xE5,                    # push hl (dest)
 0x6B,0x62,               # ld l,e ; ld h,d
 0x29,0x29,0x29,          # add hl,hl x3
 0x11,0x00,0x40,0x19,     # ld de,$4000 ; add hl,de
 0xD1,                    # pop de
 0xF0,0x80,0xF5,          # ldh a,($80) ; push af
 0x3E,FONTBANK,0xE0,0x80,0xEA,0x00,0x21,   # ld a,FB ; ldh ($80),a ; ld ($2100),a
 0xFA,0xD2,0xC4,0x4F,     # ld a,($C4D2) ; ld c,a
 0x06,0x08,               # ld b,8
 0x7E,0xCB,0x41,0x20,0x01,0xAF,0x12,0x13,   # loop
 0x2A,0xCB,0x49,0x20,0x01,0xAF,0x12,0x13,
 0x05,0x20,0xED,          # dec b ; jr nz,loop
 0xF1,0xE0,0x80,0xEA,0x00,0x21,0x6B,0x62,  # pop af ; restore bank ; ld hl,de
 0xC9])
assert all(b==0xFF for b in r[0x3FA0:0x3FA0+len(helper)])
rom[0x3FA0:0x3FA0+len(helper)]=helper

# ---------------- 스크립트 재배치 ----------------
UJ=json.load(open(os.path.join(W,'units.json')))
units={u['id']:u for u in UJ['units']}
tables={t['name']:t for t in UJ['tables']}
order=[u['id'] for u in UJ['units']]
def tab_units(t):
    lo=t['tab'];hi=lo+t['n']*2
    return [u for u in UJ['units'] if any(lo<=p<hi for p in u['ptrs'])]
def unit_bytes(u):
    if u['id'] in KO:
        return enc(KO[u['id']],None if u['fall'] else b'\xfc')
    return bytes(r[u['off']:u['end']])     # 미번역: 원문 유지(폰트가 바뀌므로 깨짐)
missing=[u['id'] for u in UJ['units'] if u['id'] not in KO and u['id']!='U0021']
print('미번역 유닛:',len(missing))
def place(tabname_list, n_override=None):
    """여러 테이블(같은 유닛 집합 공유 X)을 새 뱅크들에 배치, 테이블별 (bank,addr) 반환"""
    res={}
    for tn in tabname_list:
        t=tables[tn];us=tab_units(t)
        bank=take_bank();base=bank*0x4000
        ptab=bytearray(t['n']*2);pos=t['n']*2;blob=bytearray()
        loc={}
        for u in us:
            b=unit_bytes(u);loc[u['off']]=0x4000+pos+len(blob);blob+=b
        if pos+len(blob)>0x4000: sys.exit('%s 뱅크 초과 %d'%(tn,pos+len(blob)))
        for i in range(t['n']):
            v=r[t['tab']+i*2]|r[t['tab']+i*2+1]<<8
            off=t['bank']*0x4000+v-0x4000
            a=loc[off];ptab[i*2]=a&0xFF;ptab[i*2+1]=a>>8
        rom[base:base+pos]=ptab;rom[base+pos:base+pos+len(blob)]=blob
        res[tn]=(bank,0x4000,pos+len(blob))
    return res
done={}
T1=['T1_%02d'%k for k in range(17) if k not in (13,14,15)]
done.update(place(T1))
for k in range(17):
    tn='T1_%02d'%k
    if k in (13,14,15): tn='T1_02'
    b,a,_=done[tn];rom[0x1A06+k*3]=b;rom[0x1A07+k*3]=a&0xFF;rom[0x1A08+k*3]=a>>8
done.update(place(['T2']))
b,a,_=done['T2'];rom[0x3657]=b;rom[0x365A]=a&0xFF;rom[0x365B]=a>>8
# T3: 82+36 엔트리, T3a 는 둘로 분할 -> 새 테이블을 뱅크0 $3F00 에
def place_split(tn,parts):
    t=tables[tn];us=tab_units(t);out=[]
    per=(t['n']+parts-1)//parts
    for p in range(parts):
        idx=list(range(p*per,min(t['n'],(p+1)*per)))
        bank=take_bank();base=bank*0x4000
        n=len(idx);pos=n*2;blob=bytearray();loc={}
        offs=set()
        for i in idx:
            v=r[t['tab']+i*2]|r[t['tab']+i*2+1]<<8;offs.add(t['bank']*0x4000+v-0x4000)
        # 이 파트의 진입점부터 시작해 fall 체인 포함
        need=[];seen=set()
        for u in us:
            if u['off'] in offs or (need and need[-1]['fall'] and u is not None and u['off']==need[-1]['end']):
                if u['id'] not in seen: need.append(u);seen.add(u['id'])
        for u in need:
            b=unit_bytes(u);loc[u['off']]=0x4000+pos+len(blob);blob+=b
        if pos+len(blob)>0x4000: sys.exit('%s part %d 초과'%(tn,p))
        pt=bytearray()
        for i in idx:
            v=r[t['tab']+i*2]|r[t['tab']+i*2+1]<<8;a=loc[t['bank']*0x4000+v-0x4000];pt+=bytes([a&0xFF,a>>8])
        rom[base:base+pos]=pt;rom[base+pos:base+pos+len(blob)]=blob
        out.append((n,bank))
    return out
t3=place_split('T3a',2)+place_split('T3b',1)
tb=bytearray()
for i,(n,bank) in enumerate(t3):
    tb+=bytes([n if i<len(t3)-1 else 0xFF,bank,0x00,0x40])
assert all(x==0xFF for x in r[0x3F00:0x3F00+len(tb)])
rom[0x3F00:0x3F00+len(tb)]=tb
rom[0x36B2]=0x00;rom[0x36B3]=0x3F

# 기본 팀 이름 (16비트 코드 4자) ヒーロー -> 히어로
assert r[0xFC2E:0xFC36]==bytes([0xcb,0,0x2d,0,0xdb,0,0x2d,0])
for i,c in enumerate('히어로 '):
    v=CODE[c];rom[0xFC2E+i*2]=v&0xFF;rom[0xFC2E+i*2+1]=v>>8
exec(open(os.path.join(W,'title.py'),encoding='utf8').read())
exec(open(os.path.join(W,'labels.py'),encoding='utf8').read())
exec(open(os.path.join(W,'gfx.py'),encoding='utf8').read())
exec(open(os.path.join(W,'month.py'),encoding='utf8').read())
# ---------------- 표 문자열 ----------------
exec(open(os.path.join(W,'strtabs.py'),encoding='utf8').read())

# ---------------- 체크섬 ----------------
def fix(rom):
    c=0
    for i in range(0x134,0x14D): c=(c-rom[i]-1)&0xFF
    rom[0x14D]=c
    s=(sum(rom)-rom[0x14E]-rom[0x14F])&0xFFFF
    rom[0x14E]=s>>8;rom[0x14F]=s&0xFF
fix(rom)
open(OUT,'wb').write(rom)
json.dump({k:v for k,v in CODE.items()},open(os.path.join(W,'codes.json'),'w',encoding='utf8'),ensure_ascii=False)
print('OK',OUT)
