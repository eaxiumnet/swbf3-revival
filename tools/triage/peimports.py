# Print the imports of selected DLLs for each PE: peimports.py dll1,dll2 file...
import sys, pefile
want = set(sys.argv[1].lower().split(','))
for p in sys.argv[2:]:
    pe = pefile.PE(p, fast_load=True); pe.parse_data_directories(directories=[1])
    print('==', p.split('\\')[-1])
    for e in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []):
        if e.dll.decode().lower() in want:
            print(' ', e.dll.decode(), sorted((i.name or b'#%d' % i.ordinal).decode() for i in e.imports))
