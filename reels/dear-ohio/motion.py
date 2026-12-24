"""frame-to-frame change: finds freezes, pops and jitter. usage: motion.py dir"""
import cv2,glob,sys,numpy as np
F=sorted(glob.glob(sys.argv[1]+'/f????.png'));I={int(f[-8:-4]):cv2.resize(cv2.imread(f),(216,384),interpolation=cv2.INTER_AREA).astype('f4') for f in F}
k=sorted(I);d={b:abs(I[b]-I[a]).mean() for a,b in zip(k,k[1:]) if b==a+1}
cuts={105,186,246};print('frames',len(k),'missing',sorted(set(range(396))-set(k))[:9],'frozen',[f for f,x in d.items() if x<.05])
print('one-frame pops',[(f,round(x,1)) for f,x in d.items() if f not in cuts and f-1 in d and f+1 in d and f-1 not in cuts and f+1 not in cuts and x>2.2*max(d[f-1],d[f+1])+.4])
for a in range(0,396,24):print(a,' '.join(f'{d.get(f,0):.1f}' for f in range(a,min(a+24,396))))
