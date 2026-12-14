import numpy as np, soundfile as sf, sys
sr=44100; dur=float(sys.argv[1]); out=sys.argv[2]
t=np.arange(int(sr*dur))/sr
def note(f): return 440*2**((f-69)/12)
chords=[[48,55,60,64],[45,52,57,60],[41,48,53,57],[43,50,55,59]]  # C Am F G
seg=8.0; y=np.zeros_like(t)
for i in range(int(dur/seg)+1):
    ch=chords[i%4]; s0=int(i*seg*sr); n=int((seg+3)*sr); s1=min(len(t),s0+n)
    if s0>=len(t): break
    tt=np.arange(s1-s0)/sr
    env=np.minimum(1,tt/2.5)*np.minimum(1,np.maximum(0,(seg+3-tt)/3))
    for m in ch:
        f=note(m); y[s0:s1]+=env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*f*1.003*tt)+0.12*np.sin(4*np.pi*f*tt))*0.1
rng=np.random.default_rng(1); pent=[72,74,76,79,81,84]
for k in np.arange(2.0,dur-2,2.6):   # music-box notes
    if rng.random()<0.55:
        f=note(rng.choice(pent)); s0=int(k*sr); n=int(2.5*sr); s1=min(len(t),s0+n); tt=np.arange(s1-s0)/sr
        y[s0:s1]+=0.08*np.exp(-tt*2.2)*(np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*2*f*tt))
y/=np.abs(y).max(); y*=0.9
fade=int(4*sr); y[:fade]*=np.linspace(0,1,fade); y[-fade:]*=np.linspace(1,0,fade)
sf.write(out,np.stack([y,y],1),sr)
