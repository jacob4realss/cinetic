import cv2,numpy as np,onnxruntime as ort,sys
o=ort.SessionOptions();o.intra_op_num_threads=1
s=ort.InferenceSession('models/sr.onnx',o);i=s.get_inputs()[0];print(i.name,i.shape,i.type)
f=sys.argv[1];im=cv2.imread(f'img/{f}.png');h,w=im.shape[:2]
T,P=128,12
if isinstance(i.shape[2],int):T=i.shape[2]-2*P
out=np.zeros((h*4,w*4,3),'f4')
pad=cv2.copyMakeBorder(im,P,P+T,P,P+T,cv2.BORDER_REFLECT)[:,:,::-1].astype('f4')/255
for y in range(0,h,T):
  for x in range(0,w,T):
    r=s.run(None,{i.name:pad[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)[P*4:-P*4,P*4:-P*4]
    hh,ww=min(T,h-y)*4,min(T,w-x)*4
    out[y*4:y*4+hh,x*4:x*4+ww]=r[:hh,:ww]
out=(out[:,:,::-1].clip(0,1)*255).astype('u1')
b=cv2.resize(im,(w*4,h*4),interpolation=cv2.INTER_CUBIC)
out=cv2.addWeighted(out,.75,b,.25,0)
cv2.imwrite(f'hi/{f}.png',cv2.resize(out,(w*3,h*3),interpolation=cv2.INTER_AREA))
