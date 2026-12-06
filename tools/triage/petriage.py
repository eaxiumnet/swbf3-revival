# Static PE triage: header, signature presence, imports grouped by risk, and interesting strings.
import sys, re, pefile, hashlib

RISKY = {
    'net': ['WinHttp', 'InternetOpen', 'InternetConnect', 'HttpSend', 'URLDownload', 'WSAStartup', 'connect', 'socket', 'getaddrinfo', 'WSASocket', 'send', 'recv'],
    'proc': ['CreateProcess', 'ShellExecute', 'WinExec', 'CreateRemoteThread', 'WriteProcessMemory', 'OpenProcess', 'VirtualAllocEx', 'NtCreateThreadEx'],
    'persist': ['RegSetValue', 'RegCreateKey', 'CreateService', 'StartService', 'SHSetValue'],
    'crypto': ['CryptEncrypt', 'BCryptEncrypt', 'CryptProtectData', 'CryptUnprotectData'],
    'evasion': ['IsDebuggerPresent', 'CheckRemoteDebuggerPresent', 'NtQueryInformationProcess', 'SetWindowsHookEx', 'GetAsyncKeyState'],
}
STR = re.compile(rb'(https?://[\x21-\x7e]{4,}|[\x20-\x7e]{0,40}(?:discord|telegram|pastebin|webhook|token|password|\.onion|powershell|cmd\.exe|AppData|Startup|wallet|cookies|Login Data)[\x20-\x7e]{0,60})', re.I)

def triage(path):
    data = open(path, 'rb').read()
    pe = pefile.PE(data=data)
    print('==', path)
    print('  sha256', hashlib.sha256(data).hexdigest(), 'size', len(data))
    print('  machine', hex(pe.FILE_HEADER.Machine), 'timestamp', pe.FILE_HEADER.TimeDateStamp,
          'signed', pe.OPTIONAL_HEADER.DATA_DIRECTORY[4].Size > 0)
    print('  sections', [(s.Name.rstrip(b'\0').decode(errors='replace'), round(s.get_entropy(), 2)) for s in pe.sections])
    dlls, hits = [], {k: [] for k in RISKY}
    for e in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []):
        dlls.append(e.dll.decode())
        for i in e.imports:
            n = (i.name or b'').decode()
            for k, pats in RISKY.items():
                if any(n.startswith(p) for p in pats):
                    hits[k].append(n)
    print('  dlls', sorted(set(d.lower() for d in dlls)))
    for k, v in hits.items():
        if v:
            print('  ', k, sorted(set(v)))
    seen = set()
    for m in STR.finditer(data):
        s = m.group(0).decode('latin1').strip()
        if s not in seen and len(seen) < 40:
            seen.add(s); print('   str:', s[:140])

if __name__ == '__main__':
    for p in sys.argv[1:]:
        triage(p)
