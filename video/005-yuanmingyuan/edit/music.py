import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
rng=np.random.default_rng(1744)
sr=44100
n=sr*97
mix=np.zeros((n,2))
def clock(t):return np.arange(int(sr*t))/sr
def add(t,x,p=.5):
 i=int(t*sr);x=x[:n-i];mix[i:i+len(x)]+=x[:,None]*np.sqrt([1-p,p])
def noise(x,l,h):return sosfilt(butter(2,[l,h],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(x)))
tau=2*np.pi
def pluck(t,m,v,bend=0):
 x=clock(5);f=440*2**((m-69)/12)
 phase=tau*f*np.cumsum(1+bend*np.exp(-((x-.42)/.21)**2)+.0017*np.sin(tau*5*x)*np.minimum(1,x*2))/sr
 a=0
 for j,amp in enumerate([1,.61,.28,.16,.13,.049,.045,.017],1):
  a+=amp*np.sin(phase*j*(1+.000031*j*j))*np.exp(-x*(1.1+j*.46))
 add(t,v*(a+.16*noise(x,900,4700)*np.exp(-56*x))*np.minimum(x*480,1),rng.uniform(.27,.73))
def flute(t,m,d):
 x=clock(d);f=440*2**((m-69)/12)
 ph=tau*f*np.cumsum(1-.012*np.exp(-25*x)+.003*np.sin(31*x))/sr
 add(t,.038*(np.sin(ph)+.26*np.sin(2*ph)+.066*np.sin(3*ph)+.19*noise(x,1500,4200))*np.sin(np.pi*x/d)**.75,.62)
for k,ch in enumerate([[38,57],[43,59,62],[38,45,57,64,69],[35,54,62],[31,50,57,59],[33,52,57],[38,45,54,62],[43,50,59],[35,54,62,69],[31,50,57],[33,52,64],[38,57,62,69],[43,50,59,62],[35,54,62],[33,52,57],[38,45],[35],[31],[38,45],[33,52],[38,54,57],[43,50,62,64],[38,45,57,62]]):
 for j,m in enumerate(ch):pluck(1+4*k+[0,.78,1.48,2.54,2.83][j],m,.092 if j else .115,.025 if j==2 else 0)
for t,seq in [(10,[74,76,78,76]),(26,[71,69,66]),(35,[69,71,74]),(46,[78,81,78,76,74]),(82,[66,69,71,74])]:
 for j,m in enumerate(seq):flute(t+1.55*j,m,1.63 if j<len(seq)-1 else 2.65)
for t in [5,16,52,70,86]:
 x=clock(8);add(t,sum(np.sin(tau*f*x)*np.exp(-x*r) for f,r in [(293.66,.49),(588,.75),(705,.98),(1210,1.8)])*.032*np.minimum(1,x*100))
for c in range(2):
 z=clock(3);h=noise(z,170,5800)*np.exp(-2.7*z)
 mix[:,c]+=.32*fftconvolve(mix[:,c],h/np.linalg.norm(h))[:n]
x=clock(97)
for p in [.1,.9]:
 add(0,noise(x,110,1350)*(.012+.007*np.cos(1.6*x+p)),p)
 add(0,noise(x,2100,6800)*(.004+.015*np.exp(-((x-37)/3.4)**2)),p)
for t in [2,3,11,14,15,31,40,47,50,79,83,88]:
 for a in [0,.28]:
  z=clock(.24);add(t+a,.009*np.sin(tau*(2180*z+230*z*z+18*np.sin(z*26)))*np.sin(np.pi*z/.24)**2,rng.uniform(.1,.9))
mix*=np.clip(np.minimum(x,(97-x)/3),0,1)[:,None]
write('track.wav',sr,(mix/abs(mix).max()*26500).astype('int16'))
