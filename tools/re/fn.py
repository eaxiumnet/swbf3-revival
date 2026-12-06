import sys,struct
d=open(sys.argv[1],'rb').read()
PD_RO=0x55c6400; n=0x5b698//12
for a in sys.argv[2:]:
    v=int(a,16)-0x140000000
    for i in range(n):
        b,e,u=struct.unpack_from('<III',d,PD_RO+i*12)
        if b<=v<e: print(a,'func',hex(0x140000000+b),hex(0x140000000+e),'size',e-b); break
