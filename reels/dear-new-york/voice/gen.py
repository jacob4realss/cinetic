import torch,soundfile as sf,sys,time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
m=Qwen3TTSModel.from_pretrained('m',device_map='cpu',dtype=torch.float32,attn_implementation='sdpa')
MILO="Male, early thirties, American, light baritone with a slightly nasal edge. Tired, dry, sarcastic sitcom delivery. Underplays everything, as if this is only the latest inconvenience in a bad week. Natural conversational rhythm with real pauses, small breath before lines, falling intonation, never sounds like an announcer."
WAL="A cheerful nine-year-old American farm boy, high clear child voice, bright, proud and sincere, a little out of breath, big smile in the voice."
J=[('milo',"Oh, good... A new problem.",MILO+" He has just noticed something impossible and is mildly annoyed."),
('milo',"Oh, good. A new problem. ... ... Is this hell? ... ... That... wasn't a no.",MILO),
('walter',"Nope! It's Ohio!",WAL)]
torch.manual_seed(int(sys.argv[1]))
for s in range(3):
    for i,(n,t,ins) in enumerate(J):
        a=time.time();w,sr=m.generate_voice_design(text=t,language='English',instruct=ins);sf.write(f'{n}{i}_{sys.argv[1]}_{s}.wav',w[0],sr);print(n,i,s,round(len(w[0])/sr,2),round(time.time()-a),flush=True)
