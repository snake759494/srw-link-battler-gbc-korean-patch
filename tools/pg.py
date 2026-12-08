import re,sys
def pages(f):
    d={};cur=None
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if l.startswith('#U'): cur=l[1:6]; d[cur]=[];continue
        d[cur].append(l)
    r={}
    for u,ls in d.items():
        t='\n'.join(ls); ps=t.split('{FB}')
        r[u]=max(len(p.split('\n'))+p.count('{FE}') for p in ps)
    return r
ko=pages(sys.argv[1]); jp={}
cur=None;buf={}
for l in open('jp_units.txt',encoding='utf8'):
    l=l.rstrip('\n')
    m=re.match(r'#(U\d+)',l)
    if m: cur=m.group(1);buf[cur]=[];continue
    if cur: buf[cur].append(l)
for u in ko:
    t='\n'.join(buf[u]).rstrip('\n'); ps=t.split('{FB}')
    j=max(len(p.split('\n'))+p.count('{FE}') for p in ps)
    if ko[u]>max(j,6): print(u,ko[u],j)
