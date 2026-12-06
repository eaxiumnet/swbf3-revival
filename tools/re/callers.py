import sys,struct,bisect
d=open(sys.argv[1],'rb').read()
PD=[struct.unpack_from('<III',d,0x55c6400+i*12) for i in range(0x5b698//12)]; st=[p[0] for p in PD]
def fn(va):
    r=va-0x140000000; i=bisect.bisect_right(st,r)-1
    return 0x140000000+PD[i][0] if i>=0 and PD[i][0]<=r<PD[i][1] else None
t=d[0x400:0x400+0x2288bc6]; B=0x140001000
tg={int(a,16) for a in sys.argv[2:]}
for i in range(len(t)-5):
    if t[i] in (0xe8,0xe9):
        v=B+i+5+struct.unpack_from('<i',t,i+1)[0]
        if v in tg: print(hex(v),'<-',('call' if t[i]==0xe8 else 'jmp'),hex(B+i),'in',hex(fn(B+i) or 0))
    # also lea of function address (callbacks / thread procs)
    if t[i] in(0x48,0x4c) and t[i+1]==0x8d and (t[i+2]&0xc7)==5:
        v=B+i+7+struct.unpack_from('<i',t,i+3)[0]
        if v in tg: print(hex(v),'<- lea',hex(B+i),'in',hex(fn(B+i) or 0))
