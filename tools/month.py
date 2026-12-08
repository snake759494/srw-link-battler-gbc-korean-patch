# 월 전환 화면의 큰 「月」(뱅크8 압축타일 0x222E9~, 6타일 16x24) -> 「월」
ART='''
................
.########...###.
.########...###.
.###..###.#####.
.###..###.#####.
.########...###.
.########...###.
............###.
###########.###.
###########.###.
....###.....###.
....###.....###.
............###.
..###########...
..###########...
...........###..
..###########...
..###########...
..###...........
..############..
..############..
................
................
................'''.strip('\n').split('\n')
assert len(ART)==24 and all(len(l)==16 for l in ART)
def mtile(tx,ty):
    t=bytearray(16)
    for y in range(8):
        v=0
        for x in range(8):
            if ART[ty*8+y][tx*8+x]=='#': v|=0x80>>x
        t[y*2]=v;t[y*2+1]=v
    return bytes(t)
MP=0x222E9;MEND=0x2232D
tiles=[mtile(tx,ty) for ty in range(3) for tx in range(2)]
base=sum(len(t_enc(t,0)[0]) for t in tiles);extra=(MEND-MP)-base;assert extra>=0,extra
out=b''
for t in tiles:
    e,extra2=t_enc(t,extra);used=extra-extra2;extra=extra2;out+=e
assert extra==0 and len(out)==MEND-MP,(extra,len(out))
rom[MP:MEND]=out
