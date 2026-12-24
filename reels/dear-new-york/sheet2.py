import cv2,numpy as np,glob,sys
d,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; st=int(sys.argv[5]) if len(sys.argv)>5 else 1
F=[f for f in sorted(glob.glob(d+'/f????.png')) if a<=int(f[-8:-4])<b][::st]; I=[]
for f in F: i=cv2.resize(cv2.imread(f),(170,302),interpolation=cv2.INTER_AREA); cv2.putText(i,f[-8:-4],(3,14),0,.45,(255,255,255),1); I.append(i)
n=14; I+=[np.zeros_like(I[0])]*(-len(I)%n); cv2.imwrite(o,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)])); print(len(F))
