# Orizon logo intro (Dr Manhattan order): top circle appears with a pulse, traces the ring it sits on and returns,
# then the centre circle appears with a pulse; the centre opens as a portal into the Puma world, synced to the track's hits.
import numpy as np, cv2, subprocess, sys
from PIL import Image
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/"
W,H,FPS=1080,1920,30
NAVY=np.array([64,47,26],np.float32)[::-1]; AC=np.array([62,224,255],np.float32); WH=np.array([248,250,250],np.float32)
NAVY=np.array([26,47,64],np.float32)
# track hits (librosa, 143.6 BPM): 1.70 first hit, bar = 1.672 s; 8.39 next big hit
T_TOP, T_TRACE_END, T_CENTER, T_PORTAL0, T_HIT = 1.70, 1.70+2*1.672, 1.70+2*1.672, 1.70+3*1.672, 8.39
DUR=9.6
mk=cv2.imread(S+"brand/mark_white.png",cv2.IMREAD_UNCHANGED)[...,3].astype(np.float32)/255; mh,mw=mk.shape
CX,CY=464.0,528.5; RD=150.5; DOT=(461.0,150.5); RT=np.hypot(DOT[0]-CX,DOT[1]-CY)   # centre-dot centre, dot radius, top-dot orbit radius
Y,X=np.mgrid[0:mh,0:mw].astype(np.float32); R=np.hypot(X-CX,Y-CY)
ANG=(np.arctan2(X-CX,-(Y-CY))%(2*np.pi))                                  # 0 at top, clockwise
RIN,ROUT=319.0,471.0
ring=np.clip(np.minimum(R-RIN,ROUT-R)+0.5,0,1)                              # clean geometric ring (the drawn trace)
centre=mk*(R<=RD+20)
hook=np.array(Image.open(S+"in_pixie/picks/experencia_014.jpg").convert("RGB")).astype(np.float32)
def cover(a,w,h):
    s=max(w/a.shape[1],h/a.shape[0]); a=cv2.resize(a,(int(a.shape[1]*s)+1,int(a.shape[0]*s)+1),interpolation=cv2.INTER_AREA)
    y=(a.shape[0]-h)//2; x=(a.shape[1]-w)//2; return a[y:y+h,x:x+w]
hook=cover(hook,W,H)
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def ein(x): x=np.clip(x,0,1); return x**3
def pulse(t,t0,d=0.45):
    u=(t-t0)/d
    if u<0: return 0.0,0.0
    sc=1+0.22*np.sin(np.pi*min(u,1))*np.exp(-2*u) if u<1 else 1.0
    return min(1,u*4), sc
BASE=620/mw                                                                   # mark width on screen
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
bg=NAVY*np.ones((H,W,3),np.float32); vg=np.clip(1-0.55*((XX-W/2)**2+(YY-H/2)**2)/(W*W*0.9),0.35,1)[...,None]; bg=bg*vg
def frame(t):
    s=BASE; ox,oy=W/2,H/2-40
    zoom=1.0
    if t>T_PORTAL0: zoom=1+28*ein((t-T_PORTAL0)/(T_HIT-T_PORTAL0))
    s*=zoom
    M=np.float32([[s,0,ox-CX*s],[0,s,oy-CY*s]])
    th=2*np.pi*ease((t-T_TOP-0.15)/(T_TRACE_END-T_TOP-0.15))
    a_ring=cv2.warpAffine(ring*(ANG<th),M,(W,H),flags=cv2.INTER_LINEAR)
    a_c,sc_c=pulse(t,T_CENTER); a_cen=cv2.warpAffine(centre,M,(W,H))*a_c
    if sc_c!=1.0:
        Mc=np.float32([[s*sc_c,0,ox-CX*s*sc_c],[0,s*sc_c,oy-CY*s*sc_c]]); a_cen=cv2.warpAffine(centre,Mc,(W,H))*a_c
    # top dot: rides the ring at angle th
    a_t,sc_t=pulse(t,T_TOP); dx=CX+RT*np.sin(th); dy=CY-RT*np.cos(th)
    px,py=ox+(dx-CX)*s,oy+(dy-CY)*s; r=RD*s*sc_t
    a_dot=np.clip(r+0.8-np.hypot(XX-px,YY-py),0,1)*a_t
    A=np.clip(np.maximum(np.maximum(a_ring,a_cen),a_dot),0,1)
    k=ease((t-T_TRACE_END+0.05)/0.2)
    if k>0:
        exact=cv2.warpAffine(mk*(R>RD+20),M,(W,H)); A=np.maximum(A*(1-k)+np.maximum(exact,a_cen)*k,a_cen)
    img=bg.copy()
    # portal: inside the ring's inner radius the Puma world shows through
    if t>T_PORTAL0-0.4:
        k=ease((t-(T_PORTAL0-0.4))/0.5); rin=(RD+175)*s; hole=np.clip(rin-np.hypot(XX-ox,YY-oy),0,1)[...,None]*k
        zz=1.25-0.25*ein((t-T_PORTAL0)/(T_HIT-T_PORTAL0)); hz=cv2.warpAffine(hook,np.float32([[zz,0,W/2*(1-zz)],[0,zz,H/2*(1-zz)]]),(W,H))
        img=img*(1-hole)+hz*hole; A=A*(1-hole[...,0]*(np.hypot(XX-ox,YY-oy)<RD*s*1.02))
    # glow: cyan bloom from the white shapes, hottest at the drawing head and on the pulses
    g=cv2.GaussianBlur(A,(0,0),22)*0.9+cv2.GaussianBlur(A,(0,0),60)*0.5
    head=np.exp(-((XX-px)**2+(YY-py)**2)/(2*(70*s/BASE*0.9)**2))*(0.9 if T_TOP<t<T_TRACE_END else 0.25)*a_t
    boost=1+1.6*np.exp(-((t-T_TOP)/0.18)**2)+1.6*np.exp(-((t-T_CENTER)/0.18)**2)
    img=img+(g*boost+head)[...,None]*AC*0.55
    # shockwaves on the two pulses
    for t0,(cx_,cy_,r0) in ((T_TOP,(px,py,RD*s)),(T_CENTER,(ox,oy,RD*s))):
        u=t-t0
        if 0<u<0.7: rr=r0*(1+3.2*u); w=6+20*u; img+=(np.exp(-((np.hypot(XX-cx_,YY-cy_)-rr)/w)**2)*(1-u/0.7)*0.9)[...,None]*AC
    img=img*(1-A[...,None])+WH*A[...,None]
    if abs(t-T_HIT)<0.12: img=img+(255-img)*(1-abs(t-T_HIT)/0.12)*0.8
    if t>T_HIT: img=hook*1.0
    img+=np.random.default_rng(int(t*FPS)).normal(0,2.2,(H,W,1))
    return np.clip(img,0,255).astype(np.uint8)
if __name__=="__main__":
    if len(sys.argv)>1:
        for tt in [float(x) for x in sys.argv[1].split(",")]: cv2.imwrite(S+f"anim/still_{tt:05.2f}.jpg",frame(tt)[...,::-1])
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-ss","0","-t",str(DUR),"-i",S+"music/track.mp3",
        "-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest",S+"anim/Orizon_intro_test.mp4"],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print("done")
