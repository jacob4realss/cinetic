import torch,soundfile as sf;from lines import *;from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4);m=Qwen3TTSModel.from_pretrained('m',device_map='cpu',dtype=torch.float32,attn_implementation='sdpa')
for k,(t,d) in DES.items():
    torch.manual_seed(7);w,sr=m.generate_voice_design(text=t,language='English',instruct=d);sf.write(f'ref/{k}.wav',w[0],sr);print(k,len(w[0])/sr,flush=True)
