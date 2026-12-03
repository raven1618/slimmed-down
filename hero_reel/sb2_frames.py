# Orizon hero reel, block storyboard v2 (Orizon brand universe, Higgsfield-style energy)
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/"; H=S+"hero/"; O=H+"sb2/"; B=H+"brand/"; P=H+"in_pixie/picks/"
W,Hh=540,960; NAVY=(26,47,64); DEEP=(14,27,38); WH=(250,250,248); MU=(150,170,188); AC=(62,224,255); LN=(44,70,92)
IF="/usr/share/fonts/opentype/inter/"
def F(k,s): return ImageFont.truetype(IF+{"slam":"InterDisplay-BlackItalic.otf","black":"InterDisplay-Black.otf","bold":"Inter-Bold.otf","med":"Inter-Medium.otf"}[k],s)
def load(p): return Image.open(p).convert("RGB")
def cover(im,w,h,fx=0.5,fy=0.5):
    s=max(w/im.width,h/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
def canvas(c=NAVY): return Image.new("RGB",(W,Hh),c)
def logo(c,name,xy,w,alpha=255):
    L=Image.open(B+name).convert("RGBA"); h=int(L.height*w/L.width); L=L.resize((w,h),Image.LANCZOS)
    if alpha<255: L.putalpha(L.getchannel("A").point(lambda v:v*alpha//255))
    c.paste(L,xy,L)
def window(c,box,title):
    d=ImageDraw.Draw(c); x0,y0,x1,y1=box
    d.rounded_rectangle(box,16,fill=DEEP,outline=LN,width=2); logo(c,"mark_white.png",(x0+14,y0+11),20)
    d.text((x0+42,y0+11),title,font=F("bold",17),fill=WH); d.line((x0,y0+44,x1,y0+44),fill=LN,width=2)
def cursor(c,xy):
    d=ImageDraw.Draw(c); x,y=xy; d.polygon([(x,y),(x,y+26),(x+7,y+19),(x+12,y+30),(x+17,y+28),(x+12,y+17),(x+21,y+17)],fill=WH,outline=(0,0,0))
def chip(c,xy,txt,big=True):
    d=ImageDraw.Draw(c); f=F("bold",22 if big else 18); tw=d.textlength(txt,font=f); x,y=xy; h=44 if big else 34
    d.rounded_rectangle((x,y,x+tw+60,y+h),h//2,fill=WH); d.text((x+18,y+(h-f.size)//2-3),txt,font=f,fill=NAVY)
    cx=x+tw+38; d.ellipse((cx-12,y+h/2-12,cx+12,y+h/2+12),fill=AC); d.text((cx-7,y+h/2-15),"+",font=F("black",24),fill=NAVY); cursor(c,(x+tw+30,y+h-8))
def glass(c,xy,txt,sub=None):
    d=ImageDraw.Draw(c,"RGBA"); f=F("bold",20); tw=d.textlength(txt,font=f); x,y=xy; h=46 if not sub else 64
    d.rounded_rectangle((x,y,x+tw+64,y+h),14,fill=(14,27,38,190),outline=(255,255,255,70))
    d.ellipse((x+14,y+13,x+34,y+33),outline=AC,width=3); d.ellipse((x+20,y+19,x+28,y+27),fill=AC)
    d.text((x+46,y+11),txt,font=f,fill=WH)
    if sub: d.text((x+46,y+36),sub,font=F("med",15),fill=MU)
def timeline(c,y,seg):
    d=ImageDraw.Draw(c); d.rounded_rectangle((18,y,W-18,y+36),8,fill=DEEP)
    for i in range(13): d.rounded_rectangle((24+i*38,y+6,24+i*38+33,y+30),3,fill=LN)
    a,b=seg; d.rounded_rectangle((18+(W-36)*a,y+2,18+(W-36)*b,y+34),7,outline=AC,width=3); d.line((18+(W-36)*b,y-10,18+(W-36)*b,y+46),fill=WH,width=2)
def tag(c,xy,t,inv=False):
    d=ImageDraw.Draw(c); f=F("bold",15); tw=d.textlength(t,font=f); x,y=xy
    d.rounded_rectangle((x,y,x+tw+16,y+24),12,fill=AC if inv else (14,27,38)); d.text((x+8,y+3),t,font=f,fill=NAVY if inv else WH)
def slam(c,lines,y,size=74):
    d=ImageDraw.Draw(c)
    for t,col in lines:
        f=F("slam",size)
        if col=="out": d.text((26,y),t,font=f,fill=None,stroke_width=2,stroke_fill=WH)
        else: d.text((26,y),t,font=f,fill=col)
        y+=size*0.98
def handle(c): logo(c,"word_white.png",(24,Hh-44),96,200)
out={}
# 1 hook: official sphere photo, punch-in
c=cover(load(P+"experencia_014.jpg"),W,Hh,0.5,0.55); glass(c,(24,90),"Puma Energy · Convención 2026"); handle(c); out[1]=c
# 2 title slam
c=cover(load(P+"experencia_014.jpg"),W,Hh,0.5,0.55).point(lambda v:v*0.35)
logo(c,"mark_white.png",(170,170),200); slam(c,[("ORIZON",WH),("AI STUDIO",AC)],420,90)
d=ImageDraw.Draw(c); d.rounded_rectangle((26,640,330,686),23,fill=WH); d.text((44,648),"DE UN GUION A 5 PANTALLAS",font=F("bold",19),fill=NAVY); out[2]=c
# 3 brief in UI
c=canvas(); window(c,(16,110,W-16,830),"Orizon AI Studio · Nuevo proyecto"); d=ImageDraw.Draw(c)
d.text((34,172),"Brief",font=F("black",34),fill=WH); d.text((34,214),"Puma Energy · Convención de Operadores",font=F("med",17),fill=MU)
for i,(p,t) in enumerate([(H+"in_drive/phone_pixelmap.jpg","Pixel map"),(H+"in_drive/pixelmap_sphere.jpg","Esfera UV"),(S+"cepede/close/cepede_photo_original.jpg","7 speakers")]):
    x=34+i*160; c.paste(cover(load(p),148,250),(x,256)); tag(c,(x+6,264),t)
d.rounded_rectangle((34,540,W-34,660),12,fill=(20,38,52)); d.text((52,556),"Guion · BRICK",font=F("bold",18),fill=AC)
for k in range(3): d.rounded_rectangle((52,592+k*20,W-70-k*70,601+k*20),4,fill=LN)
chip(c,(34,720),"Crear proyecto"); handle(c); out[3]=c
# 4 input / final
c=canvas(); window(c,(16,110,W-16,830),"Orizon AI Studio · Foto → key art")
c.paste(cover(load(S+"cepede/close/cepede_photo_original.jpg"),250,520,0.5,0.2),(20,160)); c.paste(cover(load(H+"sb/src_final.png"),250,520,0.45,0.3),(272,160))
tag(c,(28,168),"INPUT"); tag(c,(280,168),"FINAL",True); chip(c,(34,720),"Recortar + iluminar"); handle(c); out[4]=c
# 5a/5b/5c camera dynamics
c=cover(load(O+"src_roque.png"),W,Hh,0.42,0.3); glass(c,(24,96),"Animar foto de archivo","Foto de archivo · cámara en mano"); timeline(c,880,(0.05,0.33)); out[5]=c
c=cover(load(O+"src_rig.png"),W,Hh,0.45,0.5); glass(c,(24,96),"Drone fly-by","Plataforma petrolera · órbita aérea"); timeline(c,880,(0.33,0.66)); out[6]=c
c=canvas(DEEP); ims=[load(O+f"src_spin_{t}.png") for t in ("0.3","1.1","1.9")]
for i,im in enumerate(ims): c.paste(cover(im,300,300),(120,60+i*290))
glass(c,(24,880-120),"Transición camión → barco","Un solo plano continuo"); timeline(c,880,(0.66,0.95)); out[7]=c
# 8 variants grid
c=canvas(); window(c,(16,110,W-16,830),"Orizon AI Studio · Escenas 360°")
for i,n in enumerate(["F1","F2","F3","F4"]):
    x=24+(i%2)*250; y=170+(i//2)*250; c.paste(cover(load(S+f"esfera_in/fisheye/{n}.png"),236,236),(x,y))
    if i==2: ImageDraw.Draw(c).rounded_rectangle((x-5,y-5,x+241,y+241),10,outline=AC,width=5)
chip(c,(34,720),"Generar 4 variantes"); handle(c); out[8]=c
# 9 motion design layers
c=canvas(); slam(c,[("MOTION",WH),("DESIGN","out")],110,66)
for i,(L,n) in enumerate([(cover(load(S+"esfera_in/fisheye/F2.png"),360,210),"Plate IA"),(cover(load(S+"cepede/close/Cepede_ENDFRAME_21x9_3840x1648.png"),360,210,0.8,0.4),"Speaker"),(cover(load(H+"sb/src_teaser.png"),360,210),"KV + texto")]):
    a=np.array(L); h,w=a.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([[40,30],[w,0],[w,h],[40,h-30]]))
    im=Image.fromarray(cv2.warpPerspective(a,M,(w,h),borderValue=NAVY)); x=70+i*40; y=270+i*180; c.paste(im,(x,y))
    ImageDraw.Draw(c).rectangle((x+40,y,x+w,y+h),outline=AC if i==2 else LN,width=3); tag(c,(x+50,y+8),n,i==2)
timeline(c,880,(0.4,0.7)); out[9]=c
# 10 mapping
c=canvas(); window(c,(16,110,W-16,830),"Orizon AI Studio · Mapeo pantalla")
c.paste(cover(load(H+"in_drive/resolume_cepede_x.jpg"),W-48,300,0.5,0.6),(24,160)); tag(c,(32,168),"Medido en sitio",True)
c.paste(cover(load(P+"conferencia_000.jpg"),W-48,300,0.5,0.5),(24,470)); tag(c,(32,478),"7296 × 1344 · final")
chip(c,(34,772),"Ajustar a la máscara",False); out[10]=c
# 11 sphere
c=canvas(); window(c,(16,110,W-16,830),"Orizon AI Studio · Esfera LED")
c.paste(cover(load(H+"sb/src_equi.png"),W-48,230),(24,160)); tag(c,(32,168),"UV 2688 × 1296")
c.paste(cover(load(P+"experencia_015.jpg"),W-48,330,0.5,0.55),(24,400)); tag(c,(32,408),"Final",True)
glass(c,(250,750),"Envolver en 3D"); out[11]=c
# 12 event montage (animated official photos)
c=canvas(DEEP); ims=["conferencia_032","conferencia_119","conferencia_073","sociales_249"]
for i,n in enumerate(ims): c.paste(cover(load(P+f"{n}.jpg"),W//2-3,Hh//2-3),((i%2)*(W//2+3),(i//2)*(Hh//2+3)))
out[12]=c
# 13 outro
c=canvas(); logo(c,"mark_white.png",(170,230),200); logo(c,"word_white.png",(110,470),320)
d=ImageDraw.Draw(c); t="Contenido con IA para eventos"; f=F("med",24); d.text(((W-d.textlength(t,font=f))/2,540),t,font=f,fill=MU)
d.rounded_rectangle((150,620,390,666),23,fill=WH); d.text((176,629),"5 pantallas · 1 esfera",font=F("bold",18),fill=NAVY)
t="Con HighBTL · Guion BRICK · Puma Energy"; f=F("med",16); d.text(((W-d.textlength(t,font=f))/2,880),t,font=f,fill=MU); out[13]=c

# ---- portal open / close built on the mark's own geometry (ring centre, inner radius, orbit dot)
MK=np.array(Image.open(B+"mark_white.png").convert("RGBA"))[...,3].astype(np.float32)/255; MH,MW=MK.shape; MCX,MCY,RIN,ROUT=468,535,318,468
def mark_layer(scale,cx,cy,reveal=1.0,inner=None,glow=0.0):
    """render the mark at scale centred on (cx,cy); reveal = angular draw-on 0..1; inner = image shown through the ring's inner hole"""
    k=scale; m=cv2.resize(MK,(int(MW*k),int(MH*k)),interpolation=cv2.INTER_AREA); h,w=m.shape
    ox,oy=int(cx-MCX*k),int(cy-MCY*k)
    canvas_=np.zeros((Hh,W),np.float32); x0,y0=max(0,ox),max(0,oy); x1,y1=min(W,ox+w),min(Hh,oy+h)
    if x1>x0 and y1>y0: canvas_[y0:y1,x0:x1]=m[y0-oy:y1-oy,x0-ox:x1-ox]
    Y,X=np.mgrid[0:Hh,0:W]; ang=(np.arctan2(X-cx,-(Y-cy))%(2*np.pi))/(2*np.pi); canvas_*=(ang<=reveal)
    base=np.full((Hh,W,3),NAVY,np.float32)
    if inner is not None:
        r=np.hypot(X-cx,Y-cy); hole=(r<RIN*k)
        base[hole]=np.array(inner.resize((W,Hh)),np.float32)[hole]
        canvas_[hole & (r<150*k)]=0                      # the centre dot becomes the portal opening
    if glow>0:
        g=cv2.GaussianBlur(canvas_,(0,0),18)*glow; base+=g[...,None]*np.array(AC,np.float32)
    out=base*(1-canvas_[...,None])+np.array(WH,np.float32)*canvas_[...,None]
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
hookimg=cover(load(P+"experencia_014.jpg"),W,Hh,0.5,0.55); montage=out[12]
P1=mark_layer(0.42,W/2,Hh/2,reveal=0.62,glow=0.6); d=ImageDraw.Draw(P1); d.text((26,860),"La línea dibuja el anillo",font=F("med",16),fill=MU)
P2=mark_layer(0.42,W/2,Hh/2,reveal=1.0,glow=1.0)
P3=mark_layer(0.95,W/2,Hh/2+40,reveal=1.0,inner=hookimg,glow=0.9)
C1=mark_layer(0.8,W/2,Hh/2+20,reveal=1.0,inner=montage,glow=0.7)
C2=canvas(); logo(C2,"lockup_white.png",(130,170),280); d=ImageDraw.Draw(C2); t="AI STUDIO"; f=F("slam",40); d.text(((W-d.textlength(t,font=f))/2,570),t,font=f,fill=AC)
t="Contenido con IA para eventos"; f=F("med",22); d.text(((W-d.textlength(t,font=f))/2,630),t,font=f,fill=MU)
t="Con HighBTL · Guion BRICK · Puma Energy"; f=F("med",16); d.text(((W-d.textlength(t,font=f))/2,880),t,font=f,fill=MU)
order=[P1,P2,P3,out[1],out[2],out[3],out[4],out[5],out[6],out[7],out[8],out[9],out[10],out[11],out[12],C1,C2]
import glob,os
for f_ in glob.glob(O+"f??.jpg"): os.remove(f_)
for k,im in enumerate(order,1): im.save(O+f"f{k:02d}.jpg",quality=86)
print("ok",len(order))
