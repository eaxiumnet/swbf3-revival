# Compare two directory trees by sha1: prints counts plus added/removed/changed lists (top-level dir summary).
import sys, os, hashlib, collections
def walk(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f); r = os.path.relpath(p, root).replace('\\', '/').lower()
            out[r] = hashlib.sha1(open(p, 'rb').read()).hexdigest()
    return out
a, b, sub = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ''
A, B = walk(os.path.join(a, sub)), walk(os.path.join(b, sub))
add = sorted(set(B) - set(A)); rem = sorted(set(A) - set(B)); chg = sorted(k for k in set(A) & set(B) if A[k] != B[k])
print(f'{sub}: old {len(A)} new {len(B)} added {len(add)} removed {len(rem)} changed {len(chg)}')
def summ(lst, tag):
    c = collections.Counter('/'.join(k.split('/')[:4]) for k in lst)
    for k, n in c.most_common(25): print(f'  {tag} {n:5} {k}')
summ(add, '+'); summ(rem, '-'); summ(chg, '~')
if len(sys.argv) > 4:
    open(sys.argv[4], 'w').write('\n'.join([f'+ {k}' for k in add] + [f'- {k}' for k in rem] + [f'~ {k}' for k in chg]) + '\n')
