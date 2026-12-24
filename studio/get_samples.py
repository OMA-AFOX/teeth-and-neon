"""Fetches the short clips of VocalSet that the singers' voices are based on (CC BY 4.0, see README)."""
from remotezip import RemoteZip
import os, re, time
U = 'https://zenodo.org/records/1442513/files/VocalSet1-2.zip?download=1'; SMP = os.environ.get('SAMPLES', '/w/samples'); os.makedirs(SMP, exist_ok=True); z = None
while z is None:
    try: z = RemoteZip(U)
    except Exception as e: print('waiting', str(e)[:60], flush=True); time.sleep(3)
N = sorted([x for x in z.namelist() if x.startswith('data_by_singer') and '/excerpts/' in x and 'row' in x and x.endswith('.wav') and 'vibrato' not in x], key=lambda n: ('spoken' in n, n))
for n in N:
    g, k, s = re.search(r'(female|male)(\d+)/excerpts/(\w+)/', n).groups(); o = f'{SMP}/{g[0]}{k}_{s}.wav'
    if os.path.exists(o): continue
    for t in range(5):
        try:
            if z is None: z = RemoteZip(U)
            open(o, 'wb').write(z.read(n)); print(o, flush=True); break
        except Exception as e:
            print('retry', n, str(e)[:60], flush=True); z = None; time.sleep(3)
            if os.path.exists(o): os.remove(o)
print('done')
