import numpy as np, soundfile as sf, subprocess
from tr import CUTS, IMPACTS, D, SIGNS, NOFF, T_TOP, T_BOT, T_DIAG, T_VERT, T_ZIG0, T_ZIG1, T_TIRA, T_RM, T_C0, T_C1, T_CTA
SR=44100; N=int(D*SR); t=np.arange(N)/SR
subprocess.run("ffmpeg -loglevel error -y -i narr/narracao.wav -ar 44100 -ac 1 narr44.wav",shell=True,check=True)
nar,_=sf.read("narr44.wav",dtype="float32"); mix=np.zeros(N)
def add(sig,t0,vol=1.0):
    i=int(t0*SR)
    if i<0: sig=sig[-i:]; i=0
    j=min(N,i+len(sig))
    if j>i: mix[i:j]+=sig[:j-i]*vol
add(nar,NOFF,1.0)
def env(n,a=0.01,r=0.1):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR); e[:na]=np.linspace(0,1,na); e[-nr:]=np.linspace(1,0,nr); return e
rng=np.random.default_rng(11)
bpm=136; beat=60/bpm; mus=np.zeros(N)
prog=[[57,60,64],[55,59,62],[53,57,60],[55,59,62]]
f=lambda m:440*2**((m-69)/12)
k=0; tt=0.0
while tt<D:
    ch=prog[(k//8)%4]; note=ch[[0,2,1,2,0,1,2,1][k%8]]+12
    n=int(beat/2*SR); x=np.arange(n)/SR
    sq=np.sign(np.sin(2*np.pi*f(note)*x))*0.5*np.exp(-x*9)
    if k%8==0:
        nb=int(beat*4*SR); xb=np.arange(nb)/SR; bass=(2/np.pi)*np.arcsin(np.sin(2*np.pi*f(ch[0]-12)*xb))*0.8*env(nb,0.01,0.3)
        i=int(tt*SR); j=min(N,i+nb); mus[i:j]+=bass[:j-i]
    if k%2==0:
        nh=int(0.03*SR); hh=rng.standard_normal(nh)*np.exp(-np.arange(nh)/SR*120)*0.25
        i=int(tt*SR); j=min(N,i+nh); mus[i:j]+=hh[:j-i]
    i=int(tt*SR); j=min(N,i+n); mus[i:j]+=sq[:j-i]; tt+=beat/2; k+=1
mus=np.convolve(mus,np.ones(6)/6,"same")
fade=np.minimum(1,t/0.2)*np.minimum(1,(D-t)/1.0); mix+=mus*fade*0.085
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
n3=int(0.3*SR); al=np.sign(np.sin(2*np.pi*(660+220*np.sign(np.sin(2*np.pi*8*t[:n3])))*t[:n3]))
add(al,0,0.10); add(whoosh(),0.0,0.2)
for c in CUTS: add(whoosh(),c-0.18,0.2)
for i_ in IMPACTS: add(impact(),i_,0.75 if i_==T_C1 else 0.45)
add(crack(),T_RM,0.4); add(crack(),T_C0+0.1,0.35); add(crack(),T_C1,0.4)
add(riser(T_C1-T_C0),T_C0,0.22); add(riser(0.6),T_ZIG1-0.6,0.15)
for (t0,*_r) in SIGNS: add(pop(),t0,0.5)
add(pop(),T_CTA,0.5); add(pop(),T_DIAG,0.5); add(pop(),T_VERT,0.4)
for tb in np.arange(T_ZIG0,T_ZIG1-0.1,0.26): add(blip(700+300*((tb-T_ZIG0)/(T_ZIG1-T_ZIG0))),tb,0.10)
for tb in np.arange(T_TIRA,T_RM,0.2): add(blip(1200,0.05),tb,0.10)
sf.write("mix.wav",mix.astype(np.float32),SR)
