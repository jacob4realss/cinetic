import cv2,glob,sys,numpy as np
F=[f for f in sorted(glob.glob(sys.argv[1]+'/f????.png'))]
if len(sys.argv)>4:F=[f for f in F if int(sys.argv[4])<=int(f[-8:-4])<=int(sys.argv[5])]
n=int(sys.argv[3]);I=[]
for f in F:
    a=cv2.imread(f);cv2.putText(a,f[-8:-4],(4,16),0,.45,(255,255,255),1);I.append(a)
while len(I)%n:I.append(I[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
