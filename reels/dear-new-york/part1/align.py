"""Exact word times by CTC forced alignment of the known text on the picked take -> align.json (seconds from s0)"""
import json,re,numpy as np,soundfile as sf,librosa,torch
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
torch.set_num_threads(2);M='facebook/wav2vec2-large-960h-lv60-self'
p=Wav2Vec2Processor.from_pretrained(M);m=Wav2Vec2ForCTC.from_pretrained(M).eval();v=p.tokenizer.get_vocab()
C=json.load(open('cues.json'));out={}
SPELL={'1920':'NINETEEN TWENTY','wi-fi':'WIFI'}
for i,c in C.items():
    a,sr=sf.read(c['file']);x=librosa.resample(a.astype('f4'),orig_sr=sr,target_sr=16000);pad=8000;x=np.r_[np.zeros(pad,'f4'),x,np.zeros(pad,'f4')]
    with torch.no_grad(): lp=torch.log_softmax(m(p(x,sampling_rate=16000,return_tensors='pt').input_values).logits,-1)[0].numpy()
    hop=len(x)/16000/len(lp);W=c['text'].replace('...','.').split();T=[];own=[]
    for k,w in enumerate(W):
        s=re.sub(r"[^A-Z']",'',SPELL.get(w.lower().strip('.,?!'),w).upper())
        if k: T.append(v['|']);own.append(-1)
        for ch in s: T.append(v[ch]);own.append(k)
    S=[0];O=[-1]
    for t,o in zip(T,own): S+=[t,0];O+=[o,-1]
    n=len(lp);K=len(S);D=np.full((n,K),-1e9);B=np.zeros((n,K),int);D[0,0]=lp[0,S[0]];D[0,1]=lp[0,S[1]]
    for t in range(1,n):
        for s in range(K):
            q=[D[t-1,s],D[t-1,s-1] if s else -1e9,D[t-1,s-2] if s>1 and S[s]!=0 and S[s]!=S[s-2] else -1e9];b=int(np.argmax(q));D[t,s]=q[b]+lp[t,S[s]];B[t,s]=b
    s=K-1 if D[-1,-1]>D[-1,-2] else K-2;path=[]
    for t in range(n-1,-1,-1): path.append(s);s-=B[t,s]
    path=path[::-1];r=[]
    for k in range(len(W)):
        f=[t for t in range(n) if O[path[t]]==k];r.append([(f[0])*hop-.5-c['s0'],(f[-1]+1)*hop-.5-c['s0']])
    ch=[]
    for s_ in range(1,K,2):
        f=[t for t in range(n) if path[t]==s_];ch.append([O[s_],p.tokenizer.convert_ids_to_tokens(S[s_]),round(f[0]*hop-.5-c['s0'],3)])
    out[i]=dict(words=[[round(a,3),round(b,3)] for a,b in r],chars=ch,score=round(float(D[-1].max()/n),3))
    dd=[a-b[0] for (a,_),b in zip(r,c['words'])];print(i,c['who'],'score',out[i]['score'],'late/early by',[round(q,2) for q in dd],'MISMATCH' if len(W)!=len(c['words']) else '',flush=True)
json.dump(out,open('align.json','w'))
