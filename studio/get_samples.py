"""Fetches the short clips of VocalSet that the singers' voices are based on (CC BY 4.0, see README)."""
from remotezip import RemoteZip
import os, re, time, struct, zlib, requests
U = 'https://zenodo.org/records/1442513/files/VocalSet1-2.zip?download=1'; SMP = os.environ.get('SAMPLES', '/w/samples'); os.makedirs(SMP, exist_ok=True); S = requests.Session()
def part(a, n):
    for t in range(6):
        r = S.get(U, headers={'Range': f'bytes={a}-{a + n - 1}'}, timeout=60)
        if r.status_code == 206: return r.content
        if r.status_code == 416: return b''
        time.sleep(3 + t * 3)
    raise IOError(r.status_code)
z = RemoteZip(U); names = [i for i in z.infolist() if i.filename.startswith('data_by_singer') and '/excerpts/' in i.filename and 'row' in i.filename and i.filename.endswith('.wav') and 'vibrato' not in i.filename]
for i in sorted(names, key=lambda i: ('spoken' in i.filename, i.filename)):
    g, k, s = re.search(r'(female|male)(\d+)/excerpts/(\w+)/', i.filename).groups(); o = f'{SMP}/{g[0]}{k}_{s}.wav'
    if os.path.exists(o): continue
    for a in (i.header_offset - 2 ** 32, i.header_offset): # the archive is over 4 GB and its index lost count, so try both places
        if a < 0: continue
        b = part(a, 30 + len(i.filename) + 400 + i.compress_size)
        if b[:4] == b'PK\3\4' and b[30:30 + len(i.filename)].decode('utf8', 'ignore') == i.filename:
            n, x = struct.unpack('<HH', b[26:30]); c = b[30 + n + x:][: i.compress_size]; open(o, 'wb').write(zlib.decompress(c, -15) if i.compress_type == 8 else c); print(o, flush=True); break
    else: print('not found', i.filename, flush=True)
print('done')
