# Audio v2: same bar-cut music far back + licensed Epidemic Sound SFX (via Higgsfield), placed by their peaks, restrained levels.
import numpy as np, json, subprocess, soundfile as sf
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/"; SR=48000
def load(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
music=load(S+"audio/music_cut.wav"); n=len(music)
A=json.load(open(S+"audio/audio_map.json")); d0=A["section_starts"]["drop1"]; BAR=A["bar"]; brk=A["section_starts"]["break"]; d2=A["section_starts"]["drop2"]; outro=A["section_starts"]["outro"]
K={k:load(S+f"sfx_pro/{k}.mp3") for k in ["click_glassy","click_confirm","whoosh_tech","swish_fast","impact_deep","impact_sub","riser_clean","shimmer"]}
def peak(x): e=np.abs(x).max(1); return int(np.argmax(np.convolve(e,np.ones(480)/480,"same")))
def onset(x): e=np.abs(x).max(1); return int(np.argmax(e>e.max()*0.2))
sfx=np.zeros((n,2),np.float32)
def put(k,at,db,align="onset",trim=None):
    x=K[k]
    if trim: x=x[:int(trim*SR)]*np.linspace(1,0,int(trim*SR))[:,None]**0.5
    off=peak(x) if align=="peak" else (len(x) if align=="end" else onset(x))
    i=int(at*SR)-off; a=max(0,i); b=min(n,i+len(x))
    if b>a: sfx[a:b]+=x[a-i:b-i]*10**(db/20)
# intro (logo v5 timing): glassy tick on the dot, confirm on the centre, clean riser into the landing, deep hit on the drop
put("click_glassy",0.10,-8); put("click_confirm",1.15,-9); put("riser_clean",d0,-14,"end"); put("impact_deep",d0,-6)
# groove: one transition sound per cut, alternating, aligned on the whoosh peak
for k in range(1,8):
    put("whoosh_tech" if k%2 else "swish_fast", d0+k*BAR, -13,"peak")
for k in range(4): put("click_glassy",d0+BAR+0.15+k*0.30,-16)      # brief cards
put("click_confirm",d0+2*BAR-0.2,-11)                               # Crear proyecto
put("click_confirm",d0+3*BAR+0.3,-12)                               # INPUT -> FINAL
# break: variants + motion design, riser into drop 2
put("swish_fast",brk,-12,"peak")
for k in range(4): put("click_glassy",brk+0.2+k*0.12,-17)
put("click_confirm",brk+1.2,-12); put("whoosh_tech",brk+BAR,-13,"peak")
put("riser_clean",d2,-12,"end"); put("impact_deep",d2,-5)
# drop 2: event montage, light swish on every other cut
for k in range(1,8):
    if k%2==0: put("swish_fast",d2+k*BAR,-17,"peak")
# closing: whoosh into the portal, sub hit, shimmer on the logo
put("whoosh_tech",outro,-11,"peak"); put("impact_sub",outro,-7,trim=4.5); put("shimmer",outro+1.76,-15,trim=2.6)
mix=music*10**(-17/20)+sfx
sf.write(S+"audio/_m2.wav",music*10**(-17/20),SR); sf.write(S+"audio/_s2.wav",sfx,SR)
sf.write(S+"audio/hero_mix_v2_raw.wav",mix/np.max(np.abs(mix))*0.89,SR)
print("ok")
