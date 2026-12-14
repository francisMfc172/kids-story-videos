import numpy as np, soundfile as sf, sys
sr=44100; dur=float(sys.argv[1]); out=sys.argv[2]
n=int(sr*dur); y=np.zeros(n); bpm=100; beat=60/bpm
def note(m): return 440*2**((m-69)/12)
prog=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]  # Am F C G
rng=np.random.default_rng(2)
nb=int(dur/beat)
for b in range(nb):
    t0=int(b*beat*sr); bar=(b//4)%4; ch=prog[bar]
    # bass on beats 1 and 3
    if b%2==0:
        L=int(beat*sr*0.9); tt=np.arange(min(L,n-t0))/sr
        y[t0:t0+len(tt)]+=0.35*np.exp(-tt*3)*np.sin(2*np.pi*note(ch[0]-12)*tt)
    # pluck arpeggio on eighths
    for h in range(2):
        s0=t0+int(h*beat/2*sr); L=int(0.6*sr)
        if s0>=n: break
        tt=np.arange(min(L,n-s0))/sr; m=ch[1+((b*2+h)%3)]+12
        y[s0:s0+len(tt)]+=0.12*np.exp(-tt*7)*(np.sin(2*np.pi*note(m)*tt)+0.3*np.sin(4*np.pi*note(m)*tt))
    # soft hat on offbeat
    s0=t0+int(beat/2*sr); L=int(0.05*sr)
    if s0+L<n: y[s0:s0+L]+=0.04*rng.standard_normal(L)*np.exp(-np.arange(L)/sr*80)
y/=np.abs(y).max(); y*=0.9
f=int(2*sr); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f)
sf.write(out,np.stack([y,y],1),sr)
