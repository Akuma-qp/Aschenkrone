"""Hängt einzelne Teile aus bau.py an ein vorhandenes modelle/bau.bin an (gleichnamige werden ersetzt), ohne alles neu zu rechnen.
Aufruf: python3 bau_dazu.py <teile.bin von: bau.py teile.bin name name_1 ...> <bau.bin>"""
import json, struct, sys
def lies(p):
    b = open(p, 'rb').read(); k = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + k]); o = 8 + k; return h, b[o:o + 20 * h['v']], b[o + 20 * h['v']:]
hn, vn, xn = lies(sys.argv[1]); h, v, x = lies(sys.argv[2])
V, I, R, nv, ni = [], [], {}, 0, 0
for H, a, c in ((h, v, x), (hn, vn, xn)):
    for k, (i0, n, p0, m) in H['r'].items():
        if H is h and k in hn['r']: continue
        R[k] = [ni, n, nv, m]; V.append(a[20 * p0:20 * (p0 + m)]); I.append(c[2 * i0:2 * (i0 + n)]); nv += m; ni += n
k = json.dumps(dict(v=nv, i=ni, s=h['s'], r=R), separators=(',', ':')).encode(); k += b' ' * ((4 - len(k) % 4) % 4)
open(sys.argv[2], 'wb').write(b'AKB1' + struct.pack('<I', len(k)) + k + b''.join(V) + b''.join(I)); print(len(R), 'Teile', nv, 'Punkte')
