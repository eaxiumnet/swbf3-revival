# annotate objdump output: resolve rip-relative targets to strings / IAT names
import sys,re,struct,subprocess
exe,lo,hi=sys.argv[1],sys.argv[2],sys.argv[3]
d=open(exe,'rb').read()
RD_VA=0x14228a000; RD_RO=0x2289000; RD_SZ=0x32f529c
iat={}
for line in subprocess.run(['objdump','-p',exe],capture_output=True,text=True).stdout.splitlines():
    m=re.match(r'\s+([0-9a-f]{8})\s+<none>\s+[0-9a-f]{4}\s+(\S+)',line)
    if m: iat[0x140000000+int(m.group(1),16)]=m.group(2)
def s_at(va):
    if not (RD_VA<=va<RD_VA+RD_SZ): return None
    o=va-RD_VA+RD_RO; b=d[o:o+160]
    a=b.split(b'\0')[0]
    if len(a)>=4 and all(32<=c<127 or c in(9,10) for c in a): return repr(a.decode()[:110])
    try:
        w=b.decode('utf-16-le','ignore').split('\0')[0]
        if len(w)>=3 and all(32<=ord(c)<127 for c in w): return 'L'+repr(w[:110])
    except: pass
out=subprocess.run(['objdump','-d','--no-show-raw-insn','-M','intel',f'--start-address=0x{lo}',f'--stop-address=0x{hi}',exe],capture_output=True,text=True).stdout
for line in out.splitlines():
    m=re.search(r'# (0x)?([0-9a-f]{9,})',line)
    note=''
    if m:
        t=int(m.group(2),16)
        if t in iat: note='  ;IAT '+iat[t]
        else:
            s=s_at(t)
            if s: note='  ;'+s
    if sys.argv[4:] and sys.argv[4]=='notes' and not (note or 'call' in line): continue
    print(line+note)
