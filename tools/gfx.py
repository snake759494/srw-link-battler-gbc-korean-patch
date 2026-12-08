# 압축 그래픽 속 일본어 글자 그래픽 한글화
exec(open(os.path.join(W,'gfxlib.py'),encoding='utf8').read())
from PIL import Image,ImageDraw,ImageFont
def FN(n):return os.path.join(W,'..',n+'.ttf')
def mask(s,font,size,w,h,th=128,sp=0):
    f=ImageFont.truetype(FN(font),size)
    im=Image.new('L',(w*3,h*3),0);d=ImageDraw.Draw(im);x=4
    fd=ImageFont.truetype(FN('NanumSquareNeo-bRg'),size)
    for ch in s:
        ff=fd if ch.isdigit() and font.endswith('aLt') else f
        d.text((x,4),ch,font=ff,fill=255);x+=ff.getlength(ch)+sp
    im=im.point(lambda v:255 if v>=th else 0);bb=im.getbbox();im=im.crop(bb)
    assert im.width<=w and im.height<=h,(s,im.size,w,h)
    ox=(w-im.width)//2;oy=(h-im.height)//2
    return [[1 if 0<=x-ox<im.width and 0<=y-oy<im.height and im.getpixel((x-ox,y-oy)) else 0 for x in range(w)] for y in range(h)]
def dil(M,r=1,cross=False):
    h=len(M);w=len(M[0])
    return [[1 if any(0<=y+dy<h and 0<=x+dx<w and M[y+dy][x+dx] for dy in range(-r,r+1) for dx in range(-r,r+1) if not cross or dx==0 or dy==0) else 0 for x in range(w)] for y in range(h)]
def pair_img(T):
    n=len(T)//2;px=[[0]*(n*8) for _ in range(16)]
    for k,t in enumerate(T):
        X=(k//2)*8;Y=(k%2)*8
        for y in range(8):
            for x in range(8): px[Y+y][X+x]=((t[y*2]>>(7-x))&1)|(((t[y*2+1]>>(7-x))&1)<<1)
    return px
def img_pair(px):
    n=len(px[0])//8;T=[]
    for k in range(n*2):
        X=(k//2)*8;Y=(k%2)*8;d=bytearray(16)
        for y in range(8):
            lo=hi=0
            for x in range(8):
                c=px[Y+y][X+x];lo|=(c&1)<<(7-x);hi|=(c>>1)<<(7-x)
            d[y*2]=lo;d[y*2+1]=hi
        T.append(bytes(d))
    return T
GLOG=[]
# 1) 타이틀전 배너 10개 (24:6D26~, 각 16x2타일 행 우선): 외곽선3, 획1, 배경0
BAN=['스피릿츠배','오픈 이어배','팀1배','팀3배','팀5배','웨폰배','셀렉트 컵','소녀배','변형배','명인전']
T,_,_=run_dec(0x24,0x6D26,320);NT=[]
for i,s in enumerate(BAN):
    M=mask(s,'NanumSquareNeo-aLt',13,124,13,th=60,sp=4)
    M=[[0]*124]+M+[[0]*124]*2;M=[[0,0]+r+[0,0] for r in M]  # 128x16
    O=dil(M,cross=True);px=[[ (1 if M[y][x] else 3 if O[y][x] else 0) for x in range(128)] for y in range(16)]
    NT+=img2tiles(px,16)
GLOG.append(('banner',run_write(0x24,0x6D26,NT)))
# 2) 필살기 컷인 한자 (16x16, 8x16 스프라이트 순서) 검정 글자
def cells(b,s,n,start,text,size=14):
    T,_,_=run_dec(b,s,n);T=list(T)
    for i,ch in enumerate(text):
        k=start+i*4
        if ch==' ':continue
        M=mask(ch,'NanumSquareNeo-dEb',size,16,16,th=120)
        px=[[3 if M[y][x] else 0 for x in range(16)] for y in range(16)]
        T[k:k+4]=img_pair(px)
    GLOG.append((text,run_write(b,s,T)))
cells(0x0F,0x4EDB,104,48,'진유성호접검')
# 27:4F4A: 天馬翔覇(64) 地神斧(80) 鳳凰光(112)
T0,_,_=run_dec(0x27,0x4F4A,128)
cells(0x27,0x4F4A,128,64,'천마소파지신부')
cells(0x27,0x4F4A,128,110,'봉황굉')
# 3) 時間切れ引き分け / サドンデス (8x16 순서, 두꺼운 외곽선+띠 채색)
def band(b,s,n,npairs,text,size):
    T,_,_=run_dec(b,s,n);T=list(T);w=npairs*8
    M=mask(text,'NanumSquareNeo-eHv',size,w-4,12,th=120)
    M=[[0]*(w-4)]*2+M+[[0]*(w-4)]*2;M=[[0,0]+r+[0,0] for r in M]
    O=dil(M,1);O2=dil(O,1)
    def fc(y): return 2 if y<6 or y>=10 else 1
    px=[[ (fc(y) if M[y][x] else 3 if O2[y][x] else 0) for x in range(w)] for y in range(16)]
    T[0:npairs*2]=img_pair(px)
    GLOG.append((text,run_write(b,s,T)))
band(0x32,0x698A,32,16,'시간초과 무승부',12)
band(0x32,0x6B51,32,10,'서든데스',12)
# 4) 통신 대전 「あいての入力をまちます」 상자 (2B:4D9C 스트림, 위 109..122 / 아래 123..136)
T,_,_=run_dec(0x2B,0x4D9C,160);T=list(T)
top=tiles2img(T[109:123],14);bot=tiles2img(T[123:137],14);px=top+bot
for y in range(2,14):
    for x in range(9,111): px[y][x]=1
M=mask('상대 입력 대기 중','NanumSquareNeo-cBd',11,100,11,th=127)
for y in range(11):
    for x in range(100):
        if M[y][x]: px[3+y][10+x]=3
NT=img2tiles(px,14);T[109:137]=NT[0:14]+NT[14:28]
GLOG.append(('wait',run_write(0x2B,0x4D9C,T)))
print(GLOG)
# 5) 접속 화면 미니 글자 타일 「センター」 -> 「센터」 (24:4491, 타일 23~26)
T,_,_=run_dec(0x24,0x4491,32);T=list(T)
def mini(ch):
    g=glyph_ko(ch) if ch!=' ' else bytes(8)
    px=[[2]*8]+[[0 if (g[y]>>(7-x))&1 else 2 for x in range(8)] for y in range(1,8)]
    return img2tiles(px,1)[0]
T[23]=mini('센');T[24]=mini('터');T[25]=mini(' ');T[26]=mini(' ')
GLOG.append(('center',run_write(0x24,0x4491,T)))
print(GLOG[-1])
