"""Officer horse's framed portrait -> horse_photo.png"""
from rig import *
from horse import Horse
import cv2
s=reset(470,640,40); s.render.threads_mode='FIXED'; s.render.threads=2; w=s.world.node_tree.nodes['Background'].inputs; w[0].default_value=(.10,.09,.08,1); w[1].default_value=1
bx((0,1.8,0),(3,.05,3),mat('bk','6b6258',.95),0); H=Horse(); H.root.rotation_mode='XYZ'; H.root.rotation_euler=(math.radians(6),0,math.radians(24)); H.pose(look=(-14,2),blink=.12)
light('AREA',(-1.4,-2,1.2),130,'ffffff',.7,target=(0,-.2,0)); light('AREA',(1.6,-1,.6),30,'ffffff',1,target=(0,-.2,0)); light('AREA',(.8,1.4,1.4),60,'ffffff',.5,target=(0,0,0))
camera((0,-3.3,.10),(.04,-.1,-.10),70,8); shot('hp.png'); i=cv2.imread('hp.png').astype('f4')/255; g=(i@np.array([.114,.587,.299],'f4'))[...,None]; r=np.random.RandomState(1); g=np.clip((g-.04)*1.15,0,1)**.9; g=g+r.randn(*g.shape)*.02
c=g*np.array([.70,.86,1.0])*.92+np.array([.06,.09,.12])*(1-g); h_,w_=g.shape[:2]; yy,xx=np.mgrid[0:h_,0:w_]; c=c*(1-.35*np.clip(np.hypot((xx-w_/2)/w_,(yy-h_/2)/h_)*1.6-.45,0,1))[...,None]; cv2.imwrite('horse_photo.png',(c.clip(0,1)*255).astype('u1'))
