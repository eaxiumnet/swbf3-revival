# find RIP-relative LEA/MOV references in .text to target VAs (string starts found by walking back to NUL)
import sys,struct
d=open(sys.argv[1],'rb').read()
TEXT_RO=0x400; TEXT_VA=0x140001000; TEXT_SZ=0x2288bc6
RD_VA=0x14228a000; RD_RO=0x2289000
def start(va,wide):
    o=va-RD_VA+RD_RO
    if wide:
        while d[o-2:o]!=b'\0\0': o-=2
    else:
        while d[o-1]!=0: o-=1
    return o-RD_RO+RD_VA
targets={}
for a in sys.argv[2:]:
    w=a.endswith('w'); v=int(a.rstrip('w'),16); s=start(v,w); targets[s]=a
    o=s-RD_VA+RD_RO; print(hex(s), d[o:o+120].decode('utf-16-le' if w else 'latin1','replace').split('\0')[0][:100])
t=d[TEXT_RO:TEXT_RO+TEXT_SZ]
for i in range(len(t)-7):
    if t[i] in (0x48,0x4c) and t[i+1] in (0x8d,0x8b) and (t[i+2]&0xc7)==0x05:
        disp=struct.unpack_from('<i',t,i+3)[0]; tgt=TEXT_VA+i+7+disp
        if tgt in targets: print('xref',targets[tgt],'from',hex(TEXT_VA+i))
