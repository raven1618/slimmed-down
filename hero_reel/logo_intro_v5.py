# Orizon logo intro v2: beat-locked, springs with overshoot, squash & stretch, motion blur, comet trail, sparks,
# shockwaves, camera shake, chromatic aberration on hits, stepped zoom punches into the portal, whip with radial blur.
import numpy as np, cv2, subprocess, sys
from PIL import Image
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/"
W,H,FPS=1080,1920,30
NAVY=np.array([26,47,64],np.float32); AC=np.array([62,224,255],np.float32); WH=np.array([248,250,250],np.float32)
B=60/143.55; T0=0.10; bt=lambda n: T0+n*B          # beat grid (video time)
T_TOP=bt(0); T_TR0=bt(0); T_TR1=bt(2); T_CEN=bt(2.5); T_P0=bt(3); T_HIT=bt(4)   # 0.10, 0.94, 1.15, 1.35, 1.77
DUR=3.2; AUDIO_SS=28.46-T_HIT                       # the landing hits the track drop at 28.46 s
mk=cv2.imread(S+"brand/mark_white.png",cv2.IMREAD_UNCHANGED)[...,3].astype(np.float32)/255; mh,mw=mk.shape
CX,CY=464.0,528.5; RD=150.5; DOT=(461.0,150.5); RT=np.hypot(DOT[0]-CX,DOT[1]-CY); RIN,ROUT=319.0,471.0
Y,X=np.mgrid[0:mh,0:mw].astype(np.float32); R=np.hypot(X-CX,Y-CY); ANG=(np.arctan2(X-CX,-(Y-CY))%(2*np.pi))
ring=np.clip(np.minimum(R-RIN,ROUT-R)+0.5,0,1); exact_ring=mk*(R>RD+20); centre=mk*(R<=RD+20)
def cover(a,w,h):
    s=max(w/a.shape[1],h/a.shape[0]); a=cv2.resize(a,(int(a.shape[1]*s)+1,int(a.shape[0]*s)+1),interpolation=cv2.INTER_AREA)
    y=(a.shape[0]-h)//2; x=(a.shape[1]-w)//2; return a[y:y+h,x:x+w]
hook=cover(np.array(Image.open(S+"in_pixie/picks/experencia_014.jpg").convert("RGB")).astype(np.float32),W,H)
def cl(x): return float(np.clip(x,0,1))
def spring(u,f=2.6,z=0.32):                        # damped spring 0 -> 1 with overshoot
    if u<=0: return 0.0
    w=2*np.pi*f; return float(1-np.exp(-z*w*u)*(np.cos(w*np.sqrt(1-z*z)*u)+z/np.sqrt(1-z*z)*np.sin(w*np.sqrt(1-z*z)*u)))
def kick(t,t0,a=1.0,d=0.22):                       # sharp hit envelope
    u=t-t0; return a*np.exp(-u/d) if u>=0 else 0.0
def trace_angle(t):                               # speed ramp: snappy start, carve the bottom, whip back, overshoot and settle on top
    u=(t-T_TR0)/(T_TR1-T_TR0)
    if u<=0: return 0.0
    if u<1: x=u; e=x*x*(3-2*x); e=0.5*(e+ (1-(1-x)**3)) ; return 2*np.pi*(0.92*e+0.08*x**4)
    return 2*np.pi+0.22*np.exp(-(t-T_TR1)*7)*np.sin((t-T_TR1)*26)   # overshoot past the top, settles
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
bg0=NAVY*np.clip(1-0.6*((XX-W/2)**2+(YY-H/2)**2)/(W*W*0.9),0.3,1)[...,None]
rng=np.random.default_rng(7); PART=rng.uniform([0,0],[W,H],(140,2)); PV=rng.normal(0,1,(140,2)); PS=rng.uniform(1,3,140)
def logo_alpha(t,s,ox,oy,th,dotscale,stretch,cenS,cenA):
    M=np.float32([[s,0,ox-CX*s],[0,s,oy-CY*s]])
    if th<2*np.pi: a=cv2.warpAffine(ring*(ANG<th),M,(W,H))
    else: a=cv2.warpAffine(exact_ring,M,(W,H))
    if cenA>0:
        Mc=np.float32([[s*cenS,0,ox-CX*s*cenS],[0,s*cenS,oy-CY*s*cenS]]); a=np.maximum(a,cv2.warpAffine(centre,Mc,(W,H))*cenA)
    ang=min(th,2*np.pi+0.3); dx=CX+RT*np.sin(ang); dy=CY-RT*np.cos(ang); px,py=ox+(dx-CX)*s,oy+(dy-CY)*s
    r=RD*s*dotscale
    if r>0.5:
        tx,ty=np.cos(ang),np.sin(ang)                       # tangent direction (clockwise motion)
        u=(XX-px)*tx+(YY-py)*ty; v=-(XX-px)*ty+(YY-py)*tx
        d=np.sqrt((u/(r*stretch))**2+(v/(r/np.sqrt(stretch)))**2)*r
        a=np.maximum(a,np.clip(r+0.8-d,0,1))
    return np.clip(a,0,1),px,py,ang
def render(t):
    # camera: zoom punches into the portal on every beat, then the whip on the hit
    s=620/mw; ox,oy=W/2,H/2-40; zoom=1.0
    if t>T_P0:
        hb=B/2; n=int((t-T_P0)/hb); steps=[1.0,2.0,40.0]
        z0=steps[min(n,1)]; z1=steps[min(n+1,2)]; u=(t-T_P0-n*hb)/hb
        e=spring(u*0.8,f=4.0,z=0.45) if n<1 else (u**3)
        zoom=z0+(z1-z0)*e
    breathe=1+0.05*kick(t,T_CEN,1,0.1)
    s*=zoom*breathe
    shake=kick(t,T_TOP,14)+kick(t,T_TR1,9)+kick(t,T_CEN,16)+kick(t,bt(3),8,0.08)+kick(t,bt(3.5),8,0.08)+kick(t,T_HIT,22)
    ox+=shake*np.sin(t*91); oy+=shake*np.cos(t*77)
    th=trace_angle(t)
    dotS=spring((t-T_TOP+0.06)/1.0,f=2.4,z=0.3) if t>=T_TOP-0.06 else 0.0
    if T_TOP-0.1<t<T_TOP-0.06: dotS=0.12          # anticipation spark
    vel=abs(trace_angle(t+0.02)-trace_angle(t-0.02))/0.04
    stretch=1+min(0.9,vel*0.06)
    cenS=spring(t-T_CEN+0.04,f=2.8,z=0.28) if t>=T_CEN-0.04 else 0.0
    if T_CEN-0.16<t<T_CEN-0.04: cenS=0.0
    A,px,py,ang=logo_alpha(t,s,ox,oy,th,dotS,stretch,max(cenS,0.001),1.0 if cenS>0 else 0.0)
    img=bg0.copy()
    # drifting particles, pushed outward by the hits
    push=kick(t,T_TOP,1)+kick(t,T_CEN,1.4)
    P=PART+PV*t*12+(PART-[W/2,H/2])*push*0.08
    for (x,y),sz in zip(P,PS):
        if 0<x<W and 0<y<H: cv2.circle(img,(int(x),int(y)),int(sz),(AC*0.35).tolist(),-1,cv2.LINE_AA)
    # portal interior
    if t>T_P0:
        k=cl((t-T_P0)/0.12); rin=RIN*s; hole=np.clip(rin-np.hypot(XX-ox,YY-oy),0,1)*k
        hz=hook
        img=img*(1-hole[...,None])+hz*hole[...,None]; A=A*(1-hole*(np.hypot(XX-ox,YY-oy)<RD*s*1.02))
    # comet trail behind the drawing head + sparks
    trail=np.zeros((H,W),np.float32)
    if T_TR0<t<T_TR1+0.2:
        for j in range(1,14):
            a2=max(0,ang-j*0.07); qx=ox+RT*np.sin(a2)*s; qy=oy-RT*np.cos(a2)*s
            cv2.circle(trail,(int(qx),int(qy)),int(RD*s*(1-j/16)),float(0.55*(1-j/14)),-1,cv2.LINE_AA)
        for j in range(10):
            sp=rng.normal(0,1,2)*40*s/0.66; cv2.circle(trail,(int(px+sp[0]),int(py+sp[1])),2,1.0,-1,cv2.LINE_AA)
    glow=cv2.GaussianBlur(A,(0,0),18)*0.8+cv2.GaussianBlur(A,(0,0),55)*0.55+cv2.GaussianBlur(trail,(0,0),10)
    hit=1+2.2*(kick(t,T_TOP,1,0.15)+kick(t,T_CEN,1,0.15)+kick(t,T_TR1,0.6,0.15))
    img+=(glow*hit)[...,None]*AC*0.6
    for t0,(cx_,cy_,r0),n in ((T_TOP,(px,py,RD*s),2),(T_CEN,(ox,oy,RD*s),3),(T_TR1,(px,py,RD*s),1)):
        u=t-t0
        for m in range(n):
            uu=u-m*0.07
            if 0<uu<0.6: rr=r0*(1+4.5*uu**0.7); w_=4+16*uu; img+=(np.exp(-((np.hypot(XX-cx_,YY-cy_)-rr)/w_)**2)*(1-uu/0.6)*1.1)[...,None]*AC
    img=img*(1-A[...,None])+WH*A[...,None]
    # radial blur on the whip
    if T_HIT-B/2<t<T_HIT:
        st=cl((t-(T_HIT-B/2))/(B/2))**2*0.2; acc=img.copy()
        for q in range(1,7):
            z=1+st*q/6; acc+=cv2.warpAffine(img,np.float32([[z,0,ox*(1-z)],[0,z,oy*(1-z)]]),(W,H))
        img=acc/7
    if t>=T_HIT:
        u=t-T_HIT; z=1+0.18*(1-spring(u,f=1.6,z=0.5)); img=cv2.warpAffine(hook,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H))
        sh=kick(t,T_HIT,20); img=np.roll(img,(int(sh*np.cos(t*60)),int(sh*np.sin(t*70))),(0,1))
    fl=kick(t,T_HIT,0.95,0.12)+kick(t,T_TOP,0.35,0.06)+kick(t,T_CEN,0.4,0.06)
    img=img+(255-img)*min(fl,1)
    ca=int(kick(t,T_TOP,10)+kick(t,T_CEN,12)+kick(t,T_HIT,18)+kick(t,bt(3),5,0.08)+kick(t,bt(3.5),5,0.08))
    if ca>0: img[...,0]=np.roll(img[...,0],ca,1); img[...,2]=np.roll(img[...,2],-ca,1)
    img+=np.random.default_rng(int(t*1000)).normal(0,2.5,(H,W,1))
    return img
def frame(t):
    fast=(T_TR0-0.05<t<T_TR1+0.3) or (T_P0-0.1<t<T_HIT+0.4)
    if not fast: return np.clip(render(t),0,255).astype(np.uint8)
    n=4; acc=sum(render(t+(i/n-0.5)/FPS*0.8) for i in range(n))/n     # motion blur (shutter 0.8 frame)
    return np.clip(acc,0,255).astype(np.uint8)
if __name__=="__main__":
    if len(sys.argv)>1:
        for tt in [float(x) for x in sys.argv[1].split(",")]: cv2.imwrite(S+f"anim/v5_{tt:05.2f}.jpg",frame(tt)[...,::-1])
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-ss",str(AUDIO_SS),"-t",str(DUR),"-i",S+"music/track.mp3",
        "-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest","/home/user/slimmed-down/hero_reel/tests/Orizon_intro_v5.mp4"],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print("done")
