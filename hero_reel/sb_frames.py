# block storyboard frames, 9:16, Orizon UI mock over real project material
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/"; H=S+"hero/"; O=H+"sb/"
W,Hh=540,960; BG=(15,15,26); OR=(232,84,26); FG=(240,240,240); MU=(163,163,184); LN=(37,37,64)
F=lambda k,s: ImageFont.truetype(S+f"drive-dl/GothamCondensed-{k}.otf",s)
def load(p): return Image.open(p).convert("RGB")
def cover(im,w,h,fx=0.5,fy=0.5):
    s=max(w/im.width,h/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
def canvas(): return Image.new("RGB",(W,Hh),BG)
def window(c,box,title="ORIZON STUDIO"):
    d=ImageDraw.Draw(c); x0,y0,x1,y1=box
    d.rounded_rectangle(box,14,fill=(18,18,30),outline=LN,width=2)
    d.text((x0+14,y0+10),title,font=F("Black",20),fill=FG)
    for i,cl in enumerate([(70,70,90)]*3): d.ellipse((x1-18-i*16,y0+15,x1-8-i*16,y0+25),fill=cl)
    d.line((x0,y0+40,x1,y0+40),fill=LN,width=2)
def chip(c,xy,txt,big=False):
    d=ImageDraw.Draw(c); f=F("Bold",24 if big else 19); tw=d.textlength(txt+"  +",font=f); x,y=xy; h=40 if big else 32
    d.rounded_rectangle((x,y,x+tw+28,y+h),h//2,fill=OR); d.text((x+14,y+(h-f.size)//2-1),txt+"  +",font=f,fill=(255,255,255))
    cursor(c,(x+tw+10,y+h-6))
def glass(c,xy,txt):
    d=ImageDraw.Draw(c,"RGBA"); f=F("Medium",20); tw=d.textlength(txt,font=f); x,y=xy
    d.rounded_rectangle((x,y,x+tw+56,y+40),10,fill=(15,15,26,170),outline=(255,255,255,60)); d.rectangle((x+12,y+12,x+28,y+28),outline=OR,width=2); d.text((x+40,y+9),txt,font=f,fill=FG)
def cursor(c,xy):
    d=ImageDraw.Draw(c); x,y=xy; p=[(x,y),(x,y+26),(x+7,y+19),(x+12,y+30),(x+17,y+28),(x+12,y+17),(x+21,y+17)]
    d.polygon(p,fill=(255,255,255),outline=(0,0,0))
def timeline(c,y,seg=(0.35,0.55)):
    d=ImageDraw.Draw(c); d.rounded_rectangle((20,y,W-20,y+34),6,fill=(24,24,40))
    for i in range(14): d.rectangle((26+i*35,y+6,26+i*35+30,y+28),fill=(40,40,62))
    a,b=seg; d.rounded_rectangle((20+(W-40)*a,y+3,20+(W-40)*b,y+31),5,outline=OR,width=3); d.line((20+(W-40)*b,y-8,20+(W-40)*b,y+42),fill=FG,width=2)
def tag(c,xy,t,col=FG,bg=(0,0,0)):
    d=ImageDraw.Draw(c); f=F("Bold",17); tw=d.textlength(t,font=f); x,y=xy; d.rectangle((x,y,x+tw+14,y+24),fill=bg); d.text((x+7,y+2),t,font=f,fill=col)
def handle(c): ImageDraw.Draw(c).text((24,Hh-40),"@ORIZON",font=F("Bold",18),fill=MU)
out={}
# 1 hook
c=cover(load(O+"src_hook.png"),W,Hh); d=ImageDraw.Draw(c)
for i,(t,s,col) in enumerate([("DE UN GUION",78,FG),("A 5 PANTALLAS",78,OR)]): d.text((28,720+i*80),t,font=F("Black",s),fill=col)
handle(c); out[1]=c
# 2 brief
c=canvas(); window(c,(16,120,W-16,820)); d=ImageDraw.Draw(c)
d.text((34,180),"BRIEF",font=F("Black",34),fill=FG); d.text((34,218),"Convención de Operadores 2026",font=F("Medium",20),fill=MU)
cards=[(load(H+"in_drive/phone_pixelmap.jpg"),"PIXEL MAP · ESCENARIO"),(load(H+"in_drive/pixelmap_sphere.jpg"),"ESFERA · UV 2688×1297"),(load(S+"cepede/close/cepede_photo_original.jpg"),"FOTOS · 7 SPEAKERS")]
for i,(im,t) in enumerate(cards):
    x=34+i*160; c.paste(cover(im,148,250),(x,270)); tag(c,(x,530),t.split(" · ")[0],FG,OR)
d.rounded_rectangle((34,580,W-34,700),10,fill=(24,24,40)); d.text((50,594),"GUION · BRICK",font=F("Bold",20),fill=OR)
for k in range(3): d.rectangle((50,630+k*20,W-60-k*60,640+k*20),fill=(60,60,85))
chip(c,(34,740),"Crear proyecto"); handle(c); out[2]=c
# 3 input -> final
c=canvas(); window(c,(16,120,W-16,820),"ORIZON STUDIO · FOTO A KEY ART")
a=cover(load(S+"cepede/close/cepede_photo_original.jpg"),252,520,0.5,0.2); b=cover(load(O+"src_final.png"),252,520,0.45,0.3)
c.paste(a,(18,170)); c.paste(b,(270,170)); tag(c,(26,178),"INPUT"); tag(c,(278,178),"FINAL",(255,255,255),OR)
chip(c,(34,730),"Recortar + iluminar",True); handle(c); out[3]=c
# 4 animate
c=cover(load(O+"src_walk.png"),W,Hh,0.5,0.3); glass(c,(28,140),"Animar · walk-in"); timeline(c,860,(0.2,0.6)); handle(c); out[4]=c
# 5 variants
c=canvas(); window(c,(16,120,W-16,820),"ORIZON STUDIO · ESCENAS 360°")
for i,n in enumerate(["F1","F2","F3","F4"]):
    im=cover(load(S+f"esfera_in/fisheye/{n}.png"),236,236); x=26+(i%2)*252; y=180+(i//2)*252; c.paste(im,(x,y))
    if i==2: ImageDraw.Draw(c).rectangle((x-4,y-4,x+240,y+240),outline=OR,width=5)
chip(c,(34,720),"Generar 4 variantes",True); handle(c); out[5]=c
# 6 motion design layers
c=canvas(); d=ImageDraw.Draw(c); d.text((28,120),"MOTION DESIGN",font=F("Black",40),fill=FG)
layers=[cover(load(S+"esfera_in/fisheye/F2.png"),360,220),cover(load(O+"full_Roque27.png").crop((0,0,1600,1344)),360,220,0.5,0.3),cover(load(O+"full_Roque27.png"),360,220,0.5,0.5)]
names=["PLATE IA","SPEAKER","KV + TEXTO"]
for i,(L,n) in enumerate(zip(layers,names)):
    a=np.array(L); h,w=a.shape[:2]; src=np.float32([[0,0],[w,0],[w,h],[0,h]]); dst=np.float32([[40,30],[w,0],[w,h],[40,h-30]])
    a=cv2.warpPerspective(a,cv2.getPerspectiveTransform(src,dst),(w,h),borderValue=(15,15,26)); im=Image.fromarray(a)
    x=70+i*40; y=230+i*190; c.paste(im,(x,y)); ImageDraw.Draw(c).rectangle((x+40,y,x+w,y+h),outline=OR if i==2 else LN,width=3); tag(c,(x+50,y+8),n)
timeline(c,860,(0.4,0.7)); handle(c); out[6]=c

def lower(c,y,name,role):
    d=ImageDraw.Draw(c); d.rectangle((0,y,W,y+86),fill=(15,15,26)); d.rectangle((0,y,10,y+86),fill=OR)
    d.text((26,y+8),name,font=F("Black",40),fill=FG); d.text((28,y+54),role,font=F("Medium",20),fill=MU)
# 7 Roque + Paulo
c=canvas(); window(c,(16,120,W-16,860),"ORIZON STUDIO · LEYENDAS")
T=load(O+"full_Roque27.png"); c.paste(cover(T.crop((1450,0,5850,1344)),W-52,160),(26,170)); tag(c,(34,178),"TEASER",(255,255,255),OR)
c.paste(cover(load(H+"in_pixie/picks/conferencia_137.jpg"),(W-60)//2,360,0.5,0.3),(26,350)); c.paste(cover(load(H+"in_pixie/picks/conferencia_141.jpg"),(W-60)//2,360,0.5,0.3),(34+(W-60)//2,350))
tag(c,(34,358),"EN VIVO"); lower(c,720,"ROQUE + PAULO","Roque Santa Cruz · Paulo da Silva"); handle(c); out[7]=c
# 8 Manuel
c=canvas(); window(c,(16,120,W-16,860),"ORIZON STUDIO · SPEAKERS")
M=load(O+"full_Manuel_Ferreira.png"); a=cover(M.crop((61,0,1503,1344)),252,500,0.5,0.3); b=cover(load(H+"in_pixie/picks/conferencia_077.jpg"),252,500,0.5,0.4)
c.paste(a,(18,170)); c.paste(b,(270,170)); tag(c,(26,178),"TEASER",(255,255,255),OR); tag(c,(278,178),"EN VIVO")
lower(c,700,"MANUEL FERREIRA","Ex ministro de Economía"); handle(c); out[8]=c
# 7 mapping stage
c=canvas(); window(c,(16,120,W-16,820),"ORIZON STUDIO · MAPEO PANTALLA")
c.paste(cover(load(H+"in_drive/resolume_cepede_x.jpg"),W-52,300,0.5,0.6),(26,170)); tag(c,(34,178),"MEDIDO EN SITIO",(255,255,255),OR)
c.paste(cover(load(H+"in_drive/stage_cepede_wide.jpg"),W-52,300,0.5,0.6),(26,480)); tag(c,(34,488),"7296 × 1344 · FINAL")
chip(c,(34,740),"Ajustar a la máscara real"); handle(c); out[9]=c
# 8 sphere
c=canvas(); window(c,(16,120,W-16,820),"ORIZON STUDIO · ESFERA LED")
c.paste(cover(load(O+"src_equi.png"),W-52,240),(26,170)); tag(c,(34,178),"UV 2688 × 1296")
c.paste(cover(load(H+"in_pixie/picks/experencia_014.jpg"),W-52,330,0.5,0.55),(26,420)); tag(c,(34,428),"FINAL",(255,255,255),OR)
glass(c,(300,760),"Envolver en 3D"); handle(c); out[10]=c
# 9 payoff
c=canvas(); ims=["conferencia_119","conferencia_073","conferencia_131","sociales_249"]
for i,n in enumerate(ims): c.paste(cover(load(H+f"in_pixie/picks/{n}.jpg"),W//2-3,Hh//2-3),((i%2)*(W//2+3),(i//2)*(Hh//2+3)))
out[11]=c
# 10 end
c=canvas(); d=ImageDraw.Draw(c); d.text((40,300),"ORIZON",font=F("Black",110),fill=FG); d.text((44,420),"Contenido con IA para eventos",font=F("Medium",28),fill=MU)
for i,(n,t) in enumerate([("5","pantallas"),("7","teasers de speakers"),("1","esfera LED 360°")]): d.text((44,500+i*58),n,font=F("Black",48),fill=OR); d.text((100,512+i*58),t,font=F("Bold",28),fill=FG)
d.text((44,700),"Roque Santa Cruz · Paulo da Silva",font=F("Bold",24),fill=FG); d.text((44,732),"Manuel Ferreira",font=F("Bold",24),fill=FG); d.text((44,800),"Con HighBTL · Guion BRICK · Puma Energy",font=F("Medium",20),fill=MU); handle(c); out[12]=c
for k,im in out.items(): im.save(O+f"f{k:02d}.jpg",quality=86)
print("ok",len(out))
