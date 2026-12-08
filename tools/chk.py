import re,sys,glob,os
TAG=re.compile(r'\{[0-9A-F]{2}(?::[0-9A-F]{2})?\}')
for fn in sorted(glob.glob('ko/*.txt')):
    b=os.path.basename(fn)
    L=13 if re.match(r'T1_0[1-9]',b) else 18
    cur=None
    for line in open(fn,encoding='utf8').read().split('\n'):
        if line.startswith('#U'): cur=line;continue
        for seg in re.split(r'\{F[BDEF]\}',line):
            n=len(TAG.sub('',seg.replace('{E7}','@@@@@@')))
            if n>L: print(b,cur,n,seg)
