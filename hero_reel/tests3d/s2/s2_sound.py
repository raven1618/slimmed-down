# Sounds for section 2 (Roque build), placed on the animation's own keyframes (30 fps), music far back from the reel cut.
import numpy as np, subprocess, soundfile as sf
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/"; SR=48000; F=30; N=100
def load(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
n=int(N/F*SR); out=np.zeros((n,2),np.float32)
def onset(x): e=np.abs(x).max(1); return int(np.argmax(e>e.max()*0.2))
def peak(x): e=np.abs(x).max(1); return int(np.argmax(np.convolve(e,np.ones(480)/480,"same")))
def put(x,frame,db,align="onset",pan=0.0):
    off=peak(x) if align=="peak" else onset(x); i=int(frame/F*SR)-off; a=max(0,i); b=min(n,i+len(x))
    g=10**(db/20)*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
    if b>a: out[a:b]+=x[a-i:b-i]*g
G=load(S+"sfx_pro/click_glassy.mp3"); W=load(S+"sfx_pro/whoosh_soft.mp3"); X=load(S+"sfx_pro/swish_fast.mp3")
K=load(S+"sfx_pro/click_confirm.mp3"); T=load(S+"sfx_pro/whoosh_tech.mp3"); C=load(S+"sfx_pro/card_place.mp3")
put(G,10,-9)                    # green key scan starts
put(W,20,-16,"peak")            # scan line crosses the card
put(X,35,-11,"peak")            # card widens to the wing format
put(K,73,-9)                    # crop: slot mask cuts in
put(T,90,-9,"peak",pan=-0.2)    # cropped piece flies to the long screen
put(C,96,-7,"peak",pan=-0.3)    # lands in its slot
m=load(S+"audio/music_cut.wav"); a=int(5.10*SR); mus=m[a:a+n]*10**(-17/20)
mix=out+mus; mix=mix/np.max(np.abs(mix))*0.89
sf.write(S+"b3d/s2_audio.wav",mix,SR); print("ok")
