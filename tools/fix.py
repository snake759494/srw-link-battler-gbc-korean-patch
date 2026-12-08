import sys
fn=sys.argv[1];rep=eval(open(sys.argv[2],encoding='utf8').read())
s=open(fn,encoding='utf8').read()
for a,b in rep:
    if a not in s: print('없음:',a);continue
    s=s.replace(a,b)
open(fn,'w',encoding='utf8').write(s)
