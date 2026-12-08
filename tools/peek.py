import sys
from jp_table import T
r=open('../tools/orig.gbc','rb').read()
a=int(sys.argv[1],16);b=int(sys.argv[2],16)
p=a;o=''
while p<b:
    x=r[p]
    if 0xF0<=x<=0xF5: o+=T.get((x-0xF0)<<8|r[p+1],'?');p+=2
    elif x<0xE0: o+=T.get(x,'?');p+=1
    else: o+='{%02X}'%x+('\n' if x in(0xFF,0xFC) else '');p+=1
print(o)
