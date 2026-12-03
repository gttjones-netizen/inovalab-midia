import numpy as np, soundfile as sf, subprocess, random
from vp import CUTS, IMPACTS, DN, SIGNS, warp
D=DN
I=lambda x: warp(x, True)
CUTS=[I(x) for x in CUTS]; IMPACTS=[I(x) for x in IMPACTS]; SIGNS=[(I(q[0]),) for q in SIGNS]
SR=44100; N=int(D*SR); t=np.arange(N)/SR
nar,_=sf.read("el_cut.wav",dtype="float32"); nar=nar/np.abs(nar).max()*0.89; nar=np.pad(nar,(0,max(0,N-len(nar))))[:N]
mix=nar.copy()
def add(sig,t0,vol=1.0):
    i=int(t0*SR)
    if i<0: sig=sig[-i:]; i=0
    j=min(N,i+len(sig)); mix[i:j]+=sig[:j-i]*vol
def env(n,a=0.01,r=0.1):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR); e[:na]=np.linspace(0,1,na); e[-nr:]=np.linspace(1,0,nr); return e
rng=np.random.default_rng(7)
# trilha 8-bit própria (instrumental)
bpm=128; beat=60/bpm; mus=np.zeros(N)
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
f=lambda m:440*2**((m-69)/12)
k=0; tt=0.0
while tt<D:
    ch=prog[(k//8)%4]; note=ch[[0,1,2,1,0,2,1,2][k%8]]+12
    n=int(beat/2*SR); x=np.arange(n)/SR
    sq=np.sign(np.sin(2*np.pi*f(note)*x))*0.5*np.exp(-x*9)
    if k%8==0:
        nb=int(beat*4*SR); xb=np.arange(nb)/SR; bass=(2/np.pi)*np.arcsin(np.sin(2*np.pi*f(ch[0]-12)*xb))*0.8*env(nb,0.01,0.3)
        i=int(tt*SR); j=min(N,i+nb); mus[i:j]+=bass[:j-i]
    if k%2==0:
        nh=int(0.03*SR); hh=rng.standard_normal(nh)*np.exp(-np.arange(nh)/SR*120)*0.25
        i=int(tt*SR); j=min(N,i+nh); mus[i:j]+=hh[:j-i]
    i=int(tt*SR); j=min(N,i+n); mus[i:j]+=sq[:j-i]; tt+=beat/2; k+=1
ker=np.ones(6)/6; mus=np.convolve(mus,ker,"same")
fade=np.minimum(1,t/0.2)*np.minimum(1,(D-t)/1.2); mix+=mus*fade*0.085
def whoosh():
    n=int(0.4*SR); x=rng.standard_normal(n); x=np.convolve(x,np.ones(8)/8,"same"); x=x-np.convolve(x,np.ones(60)/60,"same"); return x*env(n,0.2,0.2)
def impact():
    n=int(0.5*SR); x=np.cumsum(rng.standard_normal(n)); x=x-np.convolve(x,np.ones(2000)/2000,"same"); x/=np.abs(x).max(); tt=np.arange(n)/SR
    return (x*0.7+np.sin(2*np.pi*(90-60*tt)*tt)*0.8)*np.exp(-tt*8)
def blip(fr=880,d=0.1):
    tt=np.arange(int(d*SR))/SR; return np.sign(np.sin(2*np.pi*fr*tt))*np.exp(-tt*30)
def pop():
    tt=np.arange(int(0.12*SR))/SR; return 0.6*np.sin(2*np.pi*880*tt)*np.exp(-40*tt)
def crack():
    n=int(0.25*SR); return rng.standard_normal(n)*np.exp(-np.arange(n)/SR*18)
def riser(d=0.75):
    tt=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(180+520*tt)*tt)*np.linspace(0,1,len(tt))
al=np.sign(np.sin(2*np.pi*(660+220*np.sign(np.sin(2*np.pi*8*t[:int(0.3*SR)])))*t[:int(0.3*SR)]))
add(al,0,0.10); add(whoosh(),0.0,0.2)
for c in CUTS: add(whoosh(),c-0.18,0.2)
for i_ in IMPACTS: add(impact(),i_,0.5)
add(crack(),0.36,0.3); add(crack(),I(16.3),0.35); add(crack(),I(16.54),0.4)
add(riser(),I(14.37)-0.77,0.22); add(riser(0.9),I(27.95),0.2)
for (t0,*_r) in SIGNS: add(pop(),t0,0.5)
add(pop(),I(16.5),0.5); add(pop(),I(27.95),0.5)
for tb in (6.6,12.2,17.9,20.5,20.85,21.2,21.55,25.3,26.4): add(blip(990),I(tb),0.12)
sf.write("mix.wav",mix.astype(np.float32),SR)
