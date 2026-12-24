"""Choose the best take of every line, time the words, and make mouth shapes. usage: pick.py ids... -> cues.json"""
import json,sys,os,re,glob,numpy as np,soundfile as sf,librosa,cmudict
from faster_whisper import WhisperModel;from lines import L
D=cmudict.dict();TG=dict(M=113,X=150,N=100);EX={'emoji':['IH0','M','OW1','JH','IY0'],'wi-fi':['W','AY1','F','AY1'],'ohio':['OW0','HH','AY1','OW0'],'1920':[]}
# jaw, oo, wide, close
V=dict(AA=(.62,0,.1,0),AE=(.58,0,.35,0),AH=(.36,0,.08,0),AO=(.55,.45,0,0),AW=(.62,.35,0,0),AY=(.58,0,.35,0),EH=(.42,0,.3,0),ER=(.22,.4,0,0),EY=(.34,0,.5,0),IH=(.24,0,.32,0),IY=(.16,0,.6,0),OW=(.42,.8,0,0),OY=(.45,.7,0,0),UH=(.24,.55,0,0),UW=(.14,.9,0,0),
B=(0,0,0,1),P=(0,0,0,1),M=(0,0,0,1),F=(.07,0,.1,.45),V=(.07,0,.1,.45),W=(.08,.85,0,.1),R=(.16,.5,0,0),L=(.24,0,.12,0),T=(.12,0,.2,0),D=(.12,0,.2,0),N=(.12,0,.18,0),S=(.06,0,.4,0),Z=(.06,0,.4,0),SH=(.10,.5,0,0),CH=(.10,.5,0,0),JH=(.10,.45,0,0),ZH=(.1,.5,0,0),TH=(.16,0,.15,0),DH=(.16,0,.15,0),K=(.18,0,.12,0),G=(.18,0,.12,0),NG=(.18,0,.12,0),HH=(.26,0,.1,0),Y=(.12,0,.5,0))
norm=lambda s:re.sub(r"[^a-z']",'',s.lower())
FORCE={'206':'2'}
def main():
    m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=3);C=json.load(open('cues.json')) if os.path.exists('cues.json') else {}
    want=set(sys.argv[1:])
    for i,k,t in L:
        if want and i not in want: continue
        if not want and i in C: continue
        best=None
        for f in sorted(glob.glob(f'vo/{i}_{FORCE.get(i,"*")}.wav')):
            a,sr=sf.read(f);s,_=m.transcribe(librosa.resample(a.astype('f4'),orig_sr=sr,target_sr=16000),word_timestamps=True,initial_prompt='Milo. Walter. New York. Wi-Fi.');W=[w for q in s for w in q.words]
            A=[norm(x) for x in re.split(r'[\s-]+',t) if norm(x)];Bq=[norm(x) for w in W for x in re.split(r'[\s-]+',w.word) if norm(x)];import difflib;ok=difflib.SequenceMatcher(None,A,Bq).ratio()
            e=librosa.feature.rms(y=a.astype('f4'),frame_length=1024,hop_length=240)[0];on=np.where(e>.06*e.max())[0];on=on if len(on) else np.array([0,1]);s0,s1=max(0,on[0]*240/sr-.03),min(len(a)/sr,on[-1]*240/sr+.08)
            p=librosa.pyin(a.astype('f4'),fmin=65,fmax=450,sr=sr)[0];p=p[~np.isnan(p)];pm=float(np.median(p)) if len(p) else 0;rg=float(p.std()/pm) if len(p) else 9;dur=s1-s0
            score=ok*10-(rg*3 if k=='M' else 0)-(abs(np.log2(max(pm,40)/TG[k]))*6 if k in TG else 0)-abs(dur-len(A)*.38)*.3
            print(i,f[-5],k,'ok',round(ok,2),'dur',round(dur,2),'pitch',round(pm),'var',round(rg,2),'|',' '.join(Bq),flush=True)
            if best is None or score>best[0]: best=(score,f,s0,s1,W,pm)
        _,f,s0,s1,W,pm=best;a,sr=sf.read(f);e=librosa.feature.rms(y=a.astype('f4'),frame_length=960,hop_length=240)[0];e=e/np.percentile(e,95)
        T=[w for w in re.split(r'\s+',t)];n=len(T);tab=[(0,.02,0,0,.35)]
        # word times: trust the recognizer when it heard the same number of words, else spread by length
        if len(W)==n: ts=[(w.start,w.end) for w in W]
        else: ln=np.array([len(norm(x))+1.5 for x in T]);c=np.r_[0,np.cumsum(ln)]/ln.sum()*(s1-s0-.08)+s0;ts=list(zip(c,c[1:]))
        last=s0
        for x,(u,v) in zip(T,ts):
            u=max(u,s0);v=min(max(v,u+.1),s1)
            ph=[]
            for w in x.lower().split('-') if norm(x)!='wifi' else [x]:
                q=norm(w);r=EX.get(w.lower().strip('.,?!')) or EX.get(q) or (D.get(q) or [None])[0]
                if r is None: print('no phones',q);r=['AH1']
                ph+=[y for y in r]
            wt=np.array([1.6 if y[-1] in '12' else 1.15 if y[-1]=='0' else .75 for y in ph]);c=np.r_[0,np.cumsum(wt)]/wt.sum()
            if u-last>.16: tab+=[(last+.05-s0,.05,0,0,.2),(u-.05-s0,.04,0,0,.3)]
            for y,(p0,p1) in zip(ph,zip(c,c[1:])):
                mid=u+(v-u)*(p0+p1)/2;b=V[y.rstrip('012')];g=float(np.clip(e[min(len(e)-1,int(mid*sr/240))],.35,1.15));tab.append((mid-s0,b[0]*g,b[1],b[2],b[3]))
            last=v
        tab.append((s1-s0+.02,.02,0,0,.45));C[i]=dict(who=k,file=f,s0=round(s0,3),s1=round(s1,3),pitch=pm,text=t,words=[(round(max(0,u-s0),3),round(v-s0,3)) for u,v in ts],lips=[[round(float(z),3) for z in q] for q in tab])
        json.dump(C,open('cues.json','w'))
main()
