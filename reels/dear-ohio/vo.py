from kokoro_onnx import Kokoro
import soundfile as sf,numpy as np
k=Kokoro('models/kokoro.onnx','models/voices.bin')
L=[('n1','This is Milo. He is being arrested by a horse.',['bm_george','am_michael'],1.08),
('m1',"We've both said things.",['am_puck','am_liam'],1.0),
('n2','Yesterday, he was on a couch.',['bm_george','am_michael'],1.08),
('m2',"Oh, good. A new problem.",['am_puck','am_liam'],1.05),
('m3','Is this hell?',['am_puck','am_liam'],1.0),
('w1',"It's Ohio!",['af_sky','am_puck'],1.0),
('m4',"That wasn't a no.",['am_puck','am_liam'],1.0)]
for n,t,vs,sp in L:
    for v in vs:
        a,sr=k.create(t,voice=v,speed=sp,lang='en-gb' if v[0]=='b' else 'en-us')
        i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-240):i[-1]+1200]
        sf.write(f'vo/{n}_{v}.wav',a,sr);print(n,v,round(len(a)/sr,2))
