# Music cut from the user's track (bar-aligned splices) + synthesized SFX layer; music sits far back, SFX lead.
import numpy as np, json, subprocess, soundfile as sf
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/"
SR=48000; BPM=143.55; B=60/BPM; BAR=4*B; T0=1.70
raw=subprocess.run(["ffmpeg","-v","error","-i",S+"music/track.mp3","-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout
y=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
bt=lambda k: T0+k*BAR
# (source start, source end): build into drop 1, groove, break, drop 2, outro hit
segs=[(28.45-1.76,bt(16)),(bt(16),bt(24)),(bt(29),bt(32)),(bt(32),bt(40)),(bt(81),bt(83)+1.2)]
XF=int(0.012*SR); out=np.zeros((0,2),np.float32); marks=[]
for a,b in segs:
    s=y[int(a*SR):int(b*SR)].copy()
    if len(out):
        r=np.linspace(0,1,XF)[:,None]; out[-XF:]=out[-XF:]*(1-r)+s[:XF]*r; s=s[XF:]
    marks.append(round(len(out)/SR,3)); out=np.vstack([out,s])
n=len(out); t=np.arange(n)/SR
fade=np.clip((t[-1]-t)/1.2,0,1)[:,None]; out*=fade
music=out*10**(-17/20)                                    # far in the background
DUR=n/SR
# ---- SFX synth
rng=np.random.default_rng(3)
def env(n,a,d): e=np.ones(n); A=int(a*SR); e[:A]=np.linspace(0,1,A) if A else 1; e*=np.exp(-np.arange(n)/(d*SR)); return e
def lp(x,c):  # one-pole lowpass, c in Hz (array or scalar)
    c=np.broadcast_to(np.asarray(c,float),x.shape); a=np.exp(-2*np.pi*c/SR); o=np.zeros_like(x); p=0.0
    for i in range(len(x)): p=(1-a[i])*x[i]+a[i]*p; o[i]=p
    return o
def whoosh(d=0.45,up=True):
    N=int(d*SR); x=rng.normal(0,1,N); u=np.linspace(0,1,N); c=300+6000*(u if up else 1-u)**2
    e=np.sin(np.pi*u)**1.5; return lp(x,c)*e*0.55
def impact(d=1.2):
    N=int(d*SR); u=np.arange(N)/SR; f=55*np.exp(-u*3)+38; ph=2*np.pi*np.cumsum(f)/SR
    body=np.sin(ph)*np.exp(-u*3.2); crack=lp(rng.normal(0,1,N),2500)*np.exp(-u*30)*0.6
    return (body+crack)*0.9
def click(): N=int(0.05*SR); u=np.arange(N)/SR; return (np.sin(2*np.pi*2400*u)*np.exp(-u*160)+rng.normal(0,1,N)*np.exp(-u*400)*0.3)*0.5
def pop(): N=int(0.25*SR); u=np.arange(N)/SR; f=900*np.exp(-u*18)+180; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*14)*0.6
def riser(d):
    N=int(d*SR); u=np.linspace(0,1,N); x=lp(rng.normal(0,1,N),200+7000*u**2)*u**2*0.5
    tone=np.sin(2*np.pi*np.cumsum(200+900*u**2)/SR)*u**3*0.15; return x+tone
def shimmer(d=0.8): N=int(d*SR); u=np.arange(N)/SR; return sum(np.sin(2*np.pi*f*u) for f in (1760,2637,3520))*np.exp(-u*4)*0.08
sfx=np.zeros(n)
def put(sig,at,g=1.0):
    i=int(at*SR); j=min(n,i+len(sig)); 
    if i<n: sfx[i:j]+=sig[:j-i]*g
d0=marks[1]; grooveEnd=marks[2]; dropB=marks[3]; outro=marks[4]
cut=lambda k: d0+k*BAR/2                                   # cuts every 2 beats in the groove
# 01 intro (logo v5 timing): spark, dot pop, trace whoosh, centre pop, portal punch, whip, landing
put(riser(1.7),0.06,0.8); put(pop(),0.10,1.0); put(whoosh(0.8,True),0.12,0.6); put(pop(),1.15,1.1); put(whoosh(0.35,True),1.35,0.9); put(impact(),d0,1.0); put(shimmer(),d0,1.0)
SHOTS={}
seq=["02 hook","03 brief","03 brief","04 key art","05 archive","06 drone","07 truck-ship","07 truck-ship"]
for k,name in enumerate(seq):
    a=d0+k*BAR
    if k>0: put(whoosh(0.35,k%2==0),a-0.17,0.8)
    SHOTS.setdefault(name,a)
for k,at in enumerate([d0+BAR+0.15,d0+BAR+0.45,d0+BAR+0.75,d0+BAR+1.05]): put(click(),at,0.8)   # brief cards drop
put(click(),d0+2*BAR-0.2,1.0); put(pop(),d0+2*BAR-0.18,0.6)                                     # "Crear proyecto"
put(click(),d0+3*BAR+0.3,1.0); put(whoosh(0.5,True),d0+3*BAR+0.3,0.5)                           # INPUT->FINAL wipe
# break: variants grid + motion design layers
put(whoosh(0.4,False),grooveEnd-0.2,0.8)
for k in range(4): put(click(),grooveEnd+0.2+k*0.12,0.7)
put(click(),grooveEnd+1.2,1.0); put(pop(),grooveEnd+1.22,0.7)
for k in range(3): put(whoosh(0.3,True),grooveEnd+1.9+k*0.35,0.5)
put(riser(dropB-(grooveEnd+3.2)),grooveEnd+3.2,0.9)
# drop 2: mapping, sphere, event montage — one cut per bar, hit on each
put(impact(),dropB,1.0)
for k in range(1,8): put(whoosh(0.3,k%2==1),dropB+k*BAR-0.15,0.6); put(impact(0.5),dropB+k*BAR,0.35)
# closing: reverse portal, final hit
put(whoosh(0.9,False),outro-0.45,0.9); put(impact(1.6),outro,1.1); put(pop(),outro+1.2,1.0); put(shimmer(1.4),outro+1.2,1.3)
sfx=sfx/np.max(np.abs(sfx))*10**(-4/20)
mix=music+sfx[:,None]
pk=np.max(np.abs(mix)); mix=mix/pk*10**(-1/20)
O=S+"audio/"
sf.write(O+"music_cut.wav",music/np.max(np.abs(music))*0.9,SR); sf.write(O+"sfx.wav",sfx,SR); sf.write(O+"hero_mix.wav",mix,SR)
json.dump({"duration":DUR,"section_starts":{"intro":0,"drop1":d0,"break":grooveEnd,"drop2":dropB,"outro":outro},"bar":BAR,"source_segments":segs},open(O+"audio_map.json","w"),indent=1)
print("dur",round(DUR,2),"sections",marks)
