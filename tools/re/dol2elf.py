# Convert a GameCube/Wii DOL to a minimal big-endian ELF32 PPC (sections + PT_LOAD) for Ghidra.
import sys,struct
d=open(sys.argv[1],'rb').read()
off=struct.unpack_from('>18I',d,0); addr=struct.unpack_from('>18I',d,0x48); size=struct.unpack_from('>18I',d,0x90)
bss_a,bss_s,entry=struct.unpack_from('>3I',d,0xd8)
segs=[]
for i in range(18):
    if size[i]: segs.append(('.text%d'%i if i<7 else '.data%d'%(i-7), addr[i], d[off[i]:off[i]+size[i]], i<7))
for n,a,b,x in segs: print(n,hex(a),hex(len(b)))
print('bss',hex(bss_a),hex(bss_s),'entry',hex(entry))
# BSS overlaps the small-data sections: split it around them
bss=[]; lo=bss_a
for n,a,b,x in sorted(segs,key=lambda s:s[1]):
    if bss_a<=a<bss_a+bss_s:
        if a>lo: bss.append((lo,a-lo))
        lo=max(lo,a+len(b))
if lo<bss_a+bss_s: bss.append((lo,bss_a+bss_s-lo))
print('bss pieces',[(hex(a),hex(n)) for a,n in bss])
shstr=b'\0'+b''.join(n.encode()+b'\0' for n,_,_,_ in segs)+b''.join(b'.bss%d\0'%i for i in range(len(bss)))+b'.shstrtab\0'
nph=len(segs); nsh=len(segs)+len(bss)+2
hdr=0x34; ph_off=hdr; data_off=(ph_off+nph*32+0xff)&~0xff
blob=b''; offs=[]
for n,a,b,x in segs:
    offs.append(data_off+len(blob)); blob+=b+b'\0'*((-len(b))%32)
shstr_off=data_off+len(blob); sh_off=(shstr_off+len(shstr)+3)&~3
out=bytearray()
out+=b'\x7fELF\x01\x02\x01'+b'\0'*9
out+=struct.pack('>HHIIIIIHHHHHH',2,20,1,entry,ph_off,sh_off,0,0x34,32,nph,40,nsh,nsh-1)
for (n,a,b,x),o in zip(segs,offs): out+=struct.pack('>8I',1,o,a,a,len(b),len(b),5 if x else 6,32)
out+=b'\0'*(data_off-len(out))+blob+shstr; out+=b'\0'*(sh_off-len(out))
out+=b'\0'*40
pos=1
for (n,a,b,x),o in zip(segs,offs):
    out+=struct.pack('>10I',pos,1,6 if x else 3,a,o,len(b),0,0,32,0); pos+=len(n)+1
for i,(a,n) in enumerate(bss):
    out+=struct.pack('>10I',pos,8,3,a,0,n,0,0,32,0); pos+=len(b'.bss%d'%i)+1
out+=struct.pack('>10I',pos,3,0,0,shstr_off,len(shstr),0,0,1,0)
open(sys.argv[2],'wb').write(out); print('wrote',len(out))
