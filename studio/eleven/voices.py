"""Checks that the words light up when they are sung: python3 studio/eleven/voices.py <folder of downloads>
For each sixth of a song, prints which shift in seconds best lines the words up with the voice. The first number should be close to 0 all the way through."""
import os, sys; import build as B, numpy as np, json
from scipy.signal import butter,sosfiltfilt
raw=open(os.path.join(B.ROOT, 'album.js')).read(); A={x['id']:x for x in json.loads(raw[raw.index('['):raw.rindex(';')])}
for id in A:
  if not os.path.exists(f'{sys.argv[1]}/{id}.mp3'): continue
  x=B.read(f'{sys.argv[1]}/{id}.mp3'); mid=x.mean(1); side=(x[:,0]-x[:,1])/2
  n,h=2048,441; W=np.hanning(n); f=lambda z:np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(z,n)[::h]*W,axis=1))
  M,Sd=f(mid),f(side); fr=np.arange(M.shape[1])*B.SR/n; band=(fr>250)&(fr<3500); V=np.log1p(20*np.maximum(M-1.5*Sd,0))[:,band]
  on=np.maximum(np.diff(V,axis=0),0).mean(1); on/=on.std(); t0=n/2/B.SR
  # line-initial and word starts: which shift makes them match vocal onsets best, by part of the song
  W_=np.array([w for l in A[id]['words'] for w in l['w']]); L=A[id]['length']; sh=np.arange(-1.6,1.61,.02)
  sm=np.convolve(on,np.hanning(9)/np.hanning(9).sum(),'same')
  print(id)
  for a in np.arange(0,L,L/6):
    w=W_[(W_>=a)&(W_<a+L/6)]
    if len(w)<8: continue
    v=np.array([sm[np.clip(np.round((w+s-t0)*100).astype(int),0,len(sm)-1)].mean() for s in sh]); o=np.argsort(-v)[:4]; print('  ',round(a),len(w),[(round(float(sh[i]),2),round(float(v[i]),2)) for i in o],'at 0:',round(float(v[80]),2),'mean',v.mean().round(2))
