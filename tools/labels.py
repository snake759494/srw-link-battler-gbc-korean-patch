# 전투 커맨드 라벨 그래픽 (32x16, 2bpp, 0xB0046부터 128바이트씩) 한글로 다시 그리기
from PIL import Image,ImageDraw,ImageFont
LBASE=0xB0046
LAB={1:'공격',2:'격투',3:'사격',4:'방어',5:'회피',6:'전진',7:'후퇴',8:'돌격',9:'이탈',10:'정신',11:'조준',
12:'저력',13:'실드',14:'베기',15:'분신',16:'배리어',17:'변형',24:'패스',25:'사랑',26:'각성',27:'교란',28:'은신',
29:'가속',30:'기합',31:'격려',32:'행운',33:'근성',34:'재동',35:'자폭',36:'집중',37:'신뢰',38:'탈력',39:'혼',
40:'도발',41:'정찰',42:'수가감',43:'철벽',44:'도근성',45:'노력',46:'열혈',47:'필중',48:'번뜩임',49:'부활',
50:'보급',51:'대타',52:'우정',53:'기도',54:'기적',55:'요정',56:'1회전',57:'2회전',58:'3회전',59:'4회전',60:'5회전',61:'6회전',63:'충전',64:'후퇴'}
FNT=os.path.join(W,'..','NanumSquareNeo-cBd.ttf')
def tile_get(o):
    px=[[0]*32 for _ in range(16)]
    for t in range(8):
        d=rom[o+t*16:o+t*16+16];tx=(t%4)*8;ty=(t//4)*8
        for y in range(8):
            for x in range(8):
                px[ty+y][tx+x]=((d[y*2]>>(7-x))&1)|(((d[y*2+1]>>(7-x))&1)<<1)
    return px
def tile_put(o,px):
    for t in range(8):
        tx=(t%4)*8;ty=(t//4)*8
        for y in range(8):
            lo=hi=0
            for x in range(8):
                c=px[ty+y][tx+x];lo|=(c&1)<<(7-x);hi|=(c>>1)<<(7-x)
            rom[o+t*16+y*2]=lo;rom[o+t*16+y*2+1]=hi
def gl(ch):
    if '가'<=ch<='힣': return glyph_ko(ch),7
    bb,bm=BDF[ord(ch)];w,h,xo,yo=bb;rows=[0]*8;top=8-yo-h
    for n,v in enumerate(bm):
        if 0<=top+n<8: rows[top+n]=v
    return bytes(rows),w+1
def render(s,w,h):
    gs=[gl(c) for c in s];n=len(s)
    bold=False
    adv=[(a+2 if bold else a) for g,a in gs]
    gap=4 if n==2 else (1 if n==3 and sum(adv)+2<=w else 0)
    W_=sum(adv)+gap*(n-1)
    im=Image.new('L',(W_,8),0);x=0
    for (g,a),ad in zip(gs,adv):
        for y in range(8):
            for b in range(8):
                if g[y]>>(7-b)&1:
                    im.putpixel((x+b,y),255)
                    if bold and x+b+1<W_: im.putpixel((x+b+1,y),255)
        x+=ad+gap
    return im.crop(im.getbbox())
for k,s in LAB.items():
    o=LBASE+(k-1)*128;px=tile_get(o)
    # 안쪽 영역: 테두리 2px 제외
    from collections import Counter
    inner=Counter(px[y][x] for y in range(3,13) for x in range(3,29))
    bg=inner.most_common(1)[0][0];fg=[c for c,_ in inner.most_common() if c!=bg][0]
    for y in range(2,14):
        for x in range(2,30): px[y][x]=bg
    im=None
    for sz in range(11 if s in ('혼','후퇴','부활','배리어','돌격') else 12,8,-1):
        f=ImageFont.truetype(FNT,sz);bb=f.getbbox(s)
        if bb[2]-bb[0]<=28 and bb[3]-bb[1]<=12:
            im=Image.new('L',(40,20),0);ImageDraw.Draw(im).text((-bb[0]+2,-bb[1]+2),s,font=f,fill=255)
            im=im.point(lambda v:255 if v>127 else 0);im=im.crop(im.getbbox());break
    if im is None: im=render(s,26,11)
    ox=2+(28-im.width)//2;oy=2+(12-im.height)//2
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x,y)): px[oy+y][ox+x]=fg
    tile_put(o,px)

# 전투 타임라인 상단 「レンジ」(뱅크2B 압축 타일 2개, 0xACDB0) -> 「거리」
def t_dec(p):
    out=bytearray(16);m=[rom[p],rom[p+1]];p+=2
    for pl in range(2):
        a=m[pl];b=m[pl]
        for row in range(8):
            if b&1: a=rom[p];p+=1
            b=(b>>1)|((b&1)<<7)
            out[row*2+pl]=a
    return bytes(out),p
def t_enc(tile,extra):
    hdr=[];body=[]
    for pl in range(2):
        rows=[tile[i*2+pl] for i in range(8)];m=1;prev=rows[0];data=[rows[0]]
        for i in range(1,8):
            if rows[i]!=prev or extra>0:
                if rows[i]==prev: extra-=1
                m|=1<<i;data.append(rows[i]);prev=rows[i]
        hdr.append(m);body.append(data)
    return bytes(hdr+body[0]+body[1]),extra
P=0xACDB0;_,e1=t_dec(P);_,e2=t_dec(e1);L=e2-P
def glyph2(ch):
    g=glyph_ko(ch);return bytes(x for y in g for x in (y,y))
new=[glyph2('거'),glyph2('리')]
base=sum(len(t_enc(t,0)[0]) for t in new);extra=L-base;assert extra>=0
a,ex=t_enc(new[0],extra);b,ex=t_enc(new[1],ex);assert ex==0 and len(a+b)==L
rom[P:P+L]=a+b
assert t_dec(P)[0]==new[0] and t_dec(e1 if False else P+len(a))[0]==new[1]
