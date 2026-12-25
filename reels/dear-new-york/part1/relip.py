"""Mouth shapes from exact word times. Only 'lips' changes, so no shot length moves."""
import json,re,numpy as np,soundfile as sf,librosa
s=open('pick.py').read().replace("from faster_whisper import WhisperModel;","");s=s[:s.rindex('main()')];exec(s)
A=json.load(open('align.json'));C=json.load(open('cues.json'));new={}
for i in ('202','401','402','403','409','410','411','501','502','503','504','601'):
    c=C[i];s0,s1=c['s0'],c['s1'];a,sr=sf.read(c['file']);e=librosa.feature.rms(y=a.astype('f4'),frame_length=960,hop_length=240)[0];e=e/np.percentile(e,95)
    ws=A[i]['words'];ts=[]
    for k,(u,v) in enumerate(ws):
        u=max(0,u-.045);v=min(v+.10,ws[k+1][0]-.045 if k+1<len(ws) else s1-s0);ts.append((u+s0,max(v,u+.09)+s0))
    tab=[(0,.02,0,0,.35)];last=s0
    for x,(u,v) in zip(c['text'].split(),ts):
        ph=[]
        for w in x.lower().split('-') if norm(x)!='wifi' else [x]:
            q=norm(w);r=EX.get(w.lower().strip('.,?!')) or EX.get(q) or (D.get(q) or [None])[0];assert r,w;ph+=list(r)
        wt=np.array([1.6 if y[-1] in '12' else 1.15 if y[-1]=='0' else .75 for y in ph]);cc=np.r_[0,np.cumsum(wt)]/wt.sum()
        if u-last>.16: tab+=[(last+.05-s0,.05,0,0,.2),(u-.05-s0,.04,0,0,.3)]
        for y,(p0,p1) in zip(ph,zip(cc,cc[1:])):
            mid=u+(v-u)*(p0+p1)/2;b=V[y.rstrip('012')];g=float(np.clip(e[min(len(e)-1,int(mid*sr/240))],.35,1.15));tab.append((mid-s0,b[0]*g,b[1],b[2],b[3]))
        last=v
    tab.append((s1-s0+.02,.02,0,0,.45));t=[q[0] for q in tab];assert all(b>a for a,b in zip(t,t[1:])),(i,t)
    new[i]=[[round(float(z),3) for z in q] for q in tab]
for d in ('r2','r3','r4','film'):
    P=f'../{d}/cues.json';K=json.load(open(P));old=json.dumps({i:{q:z for q,z in c.items() if q!='lips'} for i,c in K.items()})
    for i in new:
        if i in K and K[i]['file']==C[i]['file']: K[i]['lips']=new[i]
        else: print(d,i,'different take, left' )
    assert old==json.dumps({i:{q:z for q,z in c.items() if q!='lips'} for i,c in K.items()});json.dump(K,open(P,'w'))
print('ok')
