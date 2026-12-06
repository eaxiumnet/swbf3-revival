import sys,struct
d=open(sys.argv[1],'rb').read()
pe=struct.unpack_from('<I',d,0x3c)[0]; ns=struct.unpack_from('<H',d,pe+6)[0]; so=struct.unpack_from('<H',d,pe+20)[0]
secs=[]
for i in range(ns):
    o=pe+24+so+i*40; name=d[o:o+8].rstrip(b'\0').decode(); vs,va,rs,ro=struct.unpack_from('<IIII',d,o+8); secs.append((name,va,rs,ro))
def va(off):
    for n,v,rs,ro in secs:
        if ro<=off<ro+rs: return 0x140000000+v+off-ro,n
for s in sys.argv[2:]:
    for enc in ('ascii','utf-16-le'):
        b=s.encode(enc); i=d.find(b)
        while i!=-1:
            print(s,enc,hex(va(i)[0]),va(i)[1]); i=d.find(b,i+1)
