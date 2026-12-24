import cv2,numpy as np,onnxruntime as ort
s=ort.InferenceSession('models/depth.onnx');n=s.get_inputs()[0].name
for f in ['horse','couch','galaxy','street']:
    im=cv2.imread(f'img/{f}.png');h,w=im.shape[:2]
    x=cv2.resize(im,(518,924))[:,:,::-1]/255.
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
    d=s.run(None,{n:x})[0].squeeze();d=(d-d.min())/(d.max()-d.min())
    cv2.imwrite(f'depth/{f}.png',(cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*65535).astype('u2'))
