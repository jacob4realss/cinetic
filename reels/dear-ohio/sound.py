import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample
from puppet import VO,S2,S3,S4,END
SR=48000;N=int((END+.05)*SR);R=np.random.RandomState(2);mix=np.zeros((N,2))
def flt(x,k,f):return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def put(b,x,t,g=1,p=0):
    i=int(t*SR);x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*min(1,1-p);b[i:i+len(x),1]+=x*g*min(1,1+p)
T=lambda d:np.arange(int(d*SR))/SR
def pluck(f,d=.5):
    t=T(d);return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(7+4*h))/h**1.3 for h in range(1,7))*np.minimum(1,t*300)
def clar(f,d):
    t=T(d);v=f*t+.0025*f/5*np.sin(2*np.pi*5*t);return sum(np.sin(2*np.pi*h*v)*a for h,a in((1,1),(3,.35),(5,.12)))*np.minimum(1,t*40)*np.minimum(1,(d-t)*14)
def kbd(f,d=2):
    t=T(d);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)*np.exp(-t*3))*np.exp(-t*1.6)*np.minimum(1,t*60)
def whoosh(d,up=True):
    x=R.randn(int(d*SR));p=np.linspace(0,1,len(x));e=p**2*(1-p)**.4 if up else (1-p)**2*p**.3
    return (flt(x,'bandpass',[400,1600])*(1-p)+flt(x,'bandpass',[1200,5000])*p)*e
mid=lambda m:440*2**((m-69)/12)
mus=np.zeros_like(mix);fx=np.zeros_like(mix);b=60/126
def ragtime(t0,t1,seed):   # cheeky oom-pah with a clarinet
    prog=[(48,(60,64,67)),(43,(59,62,65)),(45,(60,64,69)),(43,(59,62,67))];mel=[76,79,None,76,74,None,71,74,72,76,None,81,79,None,74,71]
    i=0;t=t0
    while t<t1-.05:
        B,C=prog[(i//4)%4]
        if i%2==0:put(mus,pluck(mid(B if i%4==0 else B-5)),t,.24)
        else:
            for k,c in enumerate(C):put(mus,pluck(mid(c),.22),t,.085,.3*(k-1))
        m=mel[(i+seed)%16]
        if m:put(mus,clar(mid(m),b*.42),t,.032,-.25)
        i+=1;t+=b/2*1.0
ragtime(.02,S2-.12,0);ragtime(S4+.95,END-.75,4)
for k,(m,t) in enumerate([(52,S2+.1),(59,S2+.45),(64,S2+.8),(55,S2+1.15),(62,S2+1.5)]):put(mus,kbd(mid(m),1.6),t,.10,.15*(-1)**k)
d=S4-S3;t=T(d);pad=sum(np.sin(2*np.pi*mid(m)*(1+.002*np.sin(t*3+m))*t+m) for m in(49,56,61,65,70))*np.minimum(1,t*3)*(.4+.9*(t/d)**2);put(mus,pad,S3,.035)
for i in range(16):put(mus,kbd(mid([73,77,80,85][i%4]+12*(i//8)),.5),S3+i*d/17,.03,.7*np.sin(i*2))
put(fx,whoosh(.65),1.72,.35);put(fx,whoosh(.3),S2-.27,.25);put(fx,whoosh(.55),S4-.6,1.0)
t=T(.6);thud=np.sin(2*np.pi*(45*t+30*(1-np.exp(-t*14))/14))*np.exp(-t*9);put(fx,thud,2.40,.4);put(fx,thud,S4,.95);put(fx,flt(R.randn(int(.5*SR)),'lowpass',900)*np.exp(-T(.5)*9),S4,.5)
def snort(d=.42):
    t=T(d);return flt(R.randn(len(t)),'bandpass',[250,1900])*(.55+.45*np.sin(2*np.pi*34*t))*np.sin(np.pi*np.minimum(1,t/d))**.7
put(fx,snort(),2.48,.55,.35);put(fx,snort(.26),4.02,.28,.35);put(fx,snort(.32),END-.62,.6,.2)
t=T(.13);sq=np.sin(2*np.pi*(1500*t+2500*t*t))*np.sin(np.pi*t/.13);put(fx,sq,.75,.03,.3)
air=flt(R.randn(N),'bandpass',[300,2500])*.006;tt=np.arange(N)/SR;fx+=np.stack([air]*2,1)*((tt<S2)|(tt>S4))[:,None];fx+=(np.sin(2*np.pi*60*tt)*.006*((tt>S2)&(tt<S3)))[:,None]
vo=np.zeros_like(mix)
for k,(f,s,who,_) in VO.items():
    a,sr=sf.read(f'vo/{f}.wav');n=int(len(a)*SR/sr/(1.13 if who=='W' else 1));a=resample(a,n);a=flt(a,'highpass',85);a/=np.sqrt(np.mean(a[abs(a)>.02]**2));a=np.tanh(a*.42)/2.1
    put(vo,a,s,{'N':.95,'M':1.05,'W':.95}[who],{'N':0,'M':-.08,'W':.1}[who])
e=flt(np.abs(vo).max(1),'lowpass',6);duck=1-.62*np.clip(e*9,0,1)
mix=vo+mus*1.25*duck[:,None]+fx*(1-.25*np.clip(e*9,0,1))[:,None]
mix*=np.minimum(1,(END-tt)*14).clip(0,1)[:,None];sf.write('mix.wav',mix/np.abs(mix).max()*.85,SR)
for n,x in(('vo',vo),('music ducked',mus*1.25*duck[:,None]),('fx',fx)):print(n,round(20*np.log10(np.sqrt(np.mean(x**2))+1e-9),1))
