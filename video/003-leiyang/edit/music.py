import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
rng=np.random.default_rng(79)
sr=44100
N=52*sr
s=np.zeros((N,2))
def add(t,w,p=.5):
 i=int(t*sr); w=w[:N-i];s[i:i+len(w)]+=w[:,None]*np.sqrt([1-p,p])
def clock(d):return np.arange(int(sr*d))/sr
def band(t,l,h):return sosfilt(butter(3,[l,h],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))
tau=np.pi*2
def key(t,m,v):
 x=clock(6);f=440*2**((m-69)/12)
 y=0
 for k,a in enumerate([1,.37,.18,.073,.035,.018],1):
  ph=tau*k*f*(1+.00009*k*k)*x
  y+=a*(np.sin(ph)+.52*np.sin(ph*1.0013))*np.exp(-x*(.54+.18*k+.004*(m-55)))
 add(t,y*v*(1-np.exp(-x*95)),.29+(m-36)*.011)
seq=[[38,45,54,62,69],[33,45,52,59,64],[35,42,50,57,62],[31,43,50,57,59],[38,45,54,64,69],[33,40,52,57,62],[35,47,54,62,66],[31,43,50,59,64],[40,47,55,62,66],[33,45,52,59,64],[31,43,50,57,62],[38,45,54,62,64]]
mel=[[69,74,76],[73,69],[66,71,74],[71,67],[69,76,78],[76,73],[74,71],[67,69],[71,74,76],[76,73,69],[71,69],[62,74]]
for j,ch in enumerate(seq):
 t=1+j*4
 for m,dt,v in zip(ch,[0,.38,.81,1.94,2.51],[.053,.03,.04,.029,.023]):key(t+dt,m,v)
 for m,dt in zip(mel[j],[.1,1.55,2.96]):key(t+dt,m,.056*rng.uniform(.8,1.1))
for c in range(2):
 x=clock(2.4);ir=band(x,200,5100)*np.exp(-3*x);ir/=np.linalg.norm(ir)
 s[:,c]+=.17*fftconvolve(s[:,c],ir)[:N]
x=clock(52)
for p in [.13,.87]:
 add(0,band(x,120,1500)*.019,p)
 for a in np.arange(0,50,5):
  z=clock(5);add(a,band(z,4100,5600)*.011*np.sin(z*np.pi/5)**2*(1+.25*np.sin(150*z)),p)
for t in [2.1,2.39,11,11.31,11.63,35,35.34,44,44.28]:
 z=clock(.21);add(t,.023*np.sin(tau*(2450*z+700*z*z+25*np.sin(z*18)))*np.sin(z*np.pi/.21)**2,.23)
for t in [36.52,37.33,38.25]:
 z=clock(2);add(t,.038*(np.sin(tau*780*z)+.5*np.sin(tau*1211*z)+.39*np.sin(tau*2030*z))*np.exp(-2.1*z)*np.minimum(1,z*500),.72)
for t in np.arange(0.5,6.8,.54):
 z=clock(.33);add(t,(band(z,70,240)*1.2+band(z,680,3000)*.12)*np.exp(-23*z)*np.minimum(1,z*400),.45)
for t in [31.42,32.12,33.86,34.59]:
 z=clock(.18);add(t,.049*(np.sin(990*z)+.7*np.sin(2320*z)+.3*band(z,700,2400))*np.exp(-31*z),.68)
s*=np.clip(np.minimum(x/.9,(52-x)/2.6),0,1)[:,None]
write("track.wav",sr,(s*28000/np.max(abs(s))).astype('int16'))
