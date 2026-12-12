import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100
n=34*sr
out=np.zeros((n,2))
rng=np.random.default_rng(1865)
def tone(t,m,v,d=4,p=.5,bell=False):
 i=int(t*sr);x=np.arange(min(n-i,int(d*sr)))/sr
 f=440*2**((m-69)/12)
 y=0
 for j,a in enumerate([1,.4,.21,.08,.03]):
  r=[1,2.01,2.41,3.04,4.15][j] if bell else (j+1)*(1+.0001*j*j)
  ph=x*2*np.pi*f*r
  y+=a*(np.sin(ph)+.52*np.sin(ph*1.002))*np.exp(-x*(.8+.37*j)*(.52 if bell else 1.3))
 y*=v*(1-np.exp(-130*x))*np.clip((x[-1]-x)*5,0,1)
 out[i:i+len(x)]+=y[:,None]*np.sqrt([1-p,p])
for t,m in [(.15,51),(1.3,58),(26.1,55),(28.1,58),(30.1,63)]:tone(t,m,.065,7,.43,True)
for j,ch in enumerate([[39,46,55,62,67],[34,46,53,62,65],[36,43,51,58,63],[32,44,51,60,63],[39,46,55,62,67],[41,48,56,63,68],[34,46,53,62,65],[36,43,55,63,67],[32,44,51,60,67],[34,41,53,60,65],[39,46,55,58,63]]):
 for i,l in enumerate([0,1,2,3,4,2] if j<10 else [0,1,2,3,4]):tone(.5+3*j+i*.5,ch[l],.068 if i==0 else .042,4,.26+.1*l)
 for i,m in enumerate([[70],[72,70],[67,63],[65,68],[70,75],[72,68],[65,62],[63,67],[68,72],[70,65],[63]][j]):tone(1+3*j+1.5*i,m,.067,4,.6)
x=np.arange(n)/sr
for c in range(2):
 z=np.arange(sr*2)/sr
 h=rng.normal(size=z.size)*np.exp(-3*z)
 out[:,c]+=.25*fftconvolve(out[:,c],h/np.linalg.norm(h))[:n]
 noise=rng.normal(size=n)
 out[:,c]+=sosfilt(butter(2,[100,750],fs=sr,btype='bandpass',output='sos'),noise)*(.017+.008*np.cos(x*1.2))
for t in np.arange(21,26,.56):
 z=np.arange(9000)/sr;i=int(t*sr)
 out[i:i+len(z)]+=(sosfilt(butter(2,1600,fs=sr,output='sos'),rng.normal(size=z.size))*np.exp(-z*26)*.14)[:,None]
out*=np.clip(np.minimum(x*5,(34-x)/2),0,1)[:,None]
write('work/score.wav',sr,(out/abs(out).max()*27500).astype('int16'))
