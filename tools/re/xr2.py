import sys,struct,re,subprocess
exe=sys.argv[1]; d=open(exe,'rb').read()
iat={}
for line in subprocess.run(['objdump','-p',exe],capture_output=True,text=True).stdout.splitlines():
    m=re.match(r'\s+([0-9a-f]{8})\s+<none>\s+[0-9a-f]{4}\s+(\S+)',line)
    if m: iat[m.group(2)]=0x140000000+int(m.group(1),16)
PD=[struct.unpack_from('<III',d,0x55c6400+i*12) for i in range(0x5b698//12)]
import bisect; starts=[p[0] for p in PD]
def fn(va):
    r=va-0x140000000; i=bisect.bisect_right(starts,r)-1
    return hex(0x140000000+PD[i][0]) if i>=0 and PD[i][0]<=r<PD[i][1] else '?'
tg={}
for a in sys.argv[2:]:
    if a in iat: tg[iat[a]]=a
    else:
        b=a.encode(); i=d.find(b)
        while i>0 and d[i-1]!=0: i-=1
        tg[i-0x2289000+0x14228a000]=a
t=d[0x400:0x400+0x2288bc6]; B=0x140001000
for i in range(len(t)-7):
    if t[i]==0xff and t[i+1]==0x15: L=6;dp=struct.unpack_from('<i',t,i+2)[0]
    elif t[i] in(0x48,0x4c) and t[i+1] in(0x8d,0x8b) and (t[i+2]&0xc7)==5: L=7;dp=struct.unpack_from('<i',t,i+3)[0]
    else: continue
    v=B+i+L+dp
    if v in tg: print(tg[v],'@',hex(B+i),'in',fn(B+i))
