import torch,soundfile as sf,os,sys,time;from lines import *;from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4);m=Qwen3TTSModel.from_pretrained('mb',device_map='cpu',dtype=torch.float32,attn_implementation='sdpa')
P={k:m.create_voice_clone_prompt(ref_audio=f,ref_text=t or DES[k][0]) for k,(f,t) in REF.items()}
PRE=os.environ.get('PRE','')
for s in map(int,sys.argv[1:]):
    for i,k,t in L:
        if not i.startswith(tuple(PRE.split(','))):continue
        o=f'vo/{i}_{s}.wav'
        if os.path.exists(o):continue
        a=time.time();torch.manual_seed(100*s+int(i));w,sr=m.generate_voice_clone(text=t,language='English',voice_clone_prompt=P[k],max_new_tokens=220);sf.write(o,w[0],sr);print(i,s,round(len(w[0])/sr,2),round(time.time()-a),flush=True)
