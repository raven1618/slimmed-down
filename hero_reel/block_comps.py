# Block comps: one card per shot (frame + camera move + transition + source), and visual-prompt comps for every shot that needs generation.
import json, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/"; P=S+"in_pixie/picks/"; F=S+"sb2/"
OUT="/home/user/slimmed-down/hero_reel/blocks/"
IF="/usr/share/fonts/opentype/inter/"; f=lambda k,s: ImageFont.truetype(IF+{"b":"Inter-Bold.otf","m":"Inter-Medium.otf","k":"InterDisplay-Black.otf"}[k],s)
NAVY=(26,47,64); AC=(62,224,255); WH=(250,250,248); MU=(150,170,188); GEN=(255,170,60); CODE=(62,224,255); CLIP=(130,220,120)
# timing on the track: video 0 = audio 26.69 s; drop at 1.77; then 4-bar sections of 6.69 s
SH=[
 # id, start, end, title, frame source, kind, camera move, transition out
 (1,0.00,1.77,"Intro logo + portal",F+"f02.jpg","CODE","Top dot pops, traces ring, centre pops; 1 zoom punch into the portal","Whip zoom + radial blur through the ring, white flash on the drop"),
 (2,1.77,3.50,"Hook: sphere + title",P+"experencia_014.jpg","GEN","Slow push-in 1.00→1.12 with a slight orbit right; LEDs alive","Hard cut on beat; title DE UN GUION / A 5 PANTALLAS slams"),
 (3,3.50,6.00,"Brief in the interface",F+"f05.jpg","CODE","UI window scales in (spring); cards drop in staggered; cursor clicks Crear proyecto","Click → result zooms to full screen"),
 (4,6.00,8.46,"Photo → key art",F+"f06.jpg","CODE","INPUT/FINAL wipe left→right on the click; punch-in on FINAL","Whip pan right on the 8.46 hit"),
 (5,8.46,10.69,"Camera 1: archive",F+"f07.jpg","CLIP","Roque archive animation (handheld) + timeline segment 1","Whip pan right with motion blur"),
 (6,10.69,12.92,"Camera 2: drone fly-by",F+"f08.jpg","CLIP","Oil-rig aerial orbit + timeline segment 2","Whip pan right"),
 (7,12.92,15.15,"Camera 3: truck → ship",F+"f09.jpg","CLIP","Truck spins into the tanker, one continuous shot + timeline segment 3","Push-through into the grid on the 15.15 hit"),
 (8,15.15,18.00,"360° scene variants",F+"f10.jpg","CODE","Grid of 4 fisheye variants staggers in; cursor picks one; it expands","Selected tile scales up to fill the frame"),
 (9,18.00,21.84,"Motion design layers",F+"f11.jpg","CODE","Teaser layers explode apart in 3D (parallax), then snap together","Final frame slides into the stage screen"),
 (10,21.84,25.00,"Mapping to the stage",P+"conferencia_000.jpg","GEN","Operator screen (UI) → real stage: slow dolly forward toward the screen","Match cut: stage screen → flat sphere UV"),
 (11,25.00,28.53,"The sphere",P+"experencia_015.jpg","GEN","UV frame wraps onto a 3D sphere (code) → match cut to the real sphere: orbit left","Hard cut on the 28.53 hit"),
 (12,28.53,29.90,"Event 1: speaker + teaser",P+"conferencia_032.jpg","GEN","Lateral truck left→right, slight push","Cut on beat"),
 (13,29.90,31.25,"Event 2: Roque on the panel",P+"conferencia_119.jpg","GEN","Slow push-in on the face, tiny handheld drift","Cut on beat"),
 (14,31.25,32.60,"Event 3: Manuel's talk",P+"conferencia_073.jpg","GEN","Push-in with a slight tilt up","Cut on beat"),
 (15,32.60,33.95,"Event 4: guest + sphere",P+"sociales_249.jpg","GEN","Slow orbit right around the sphere","Cut on beat"),
 (16,33.95,35.20,"Event 5: full panel",P+"conferencia_131.jpg","GEN","Pull-back (dolly out) revealing the stage","Ring forms around the frame: portal exit"),
 (17,35.20,38.00,"Closing: portal out + logo",F+"f16.jpg","CODE","Event shrinks inside the ring; centre closes into the dot; top dot settles; wordmark + AI STUDIO","End"),
]
def cover(im,w,h,fx=0.5,fy=0.5):
    s=max(w/im.width,h/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
def arrow(d,a,b,col,w=6):
    d.line([a,b],fill=col,width=w); ang=np.arctan2(b[1]-a[1],b[0]-a[0]); L=22
    d.polygon([b,(b[0]-L*np.cos(ang-0.45),b[1]-L*np.sin(ang-0.45)),(b[0]-L*np.cos(ang+0.45),b[1]-L*np.sin(ang+0.45))],fill=col)
def move_glyph(d,box,move):
    x0,y0,x1,y1=box; cx,cy=(x0+x1)/2,(y0+y1)/2; w,h=x1-x0,y1-y0; m=move.lower()
    if "push-in" in m or "dolly forward" in m:
        r=0.16; d.rectangle([cx-w*r,cy-h*r,cx+w*r,cy+h*r],outline=GEN,width=4)
        for sx,sy in [(-1,-1),(1,-1),(-1,1),(1,1)]: arrow(d,(cx+sx*w*0.42,cy+sy*h*0.42),(cx+sx*w*r,cy+sy*h*r),GEN,4)
    elif "pull-back" in m or "dolly out" in m:
        r=0.16
        for sx,sy in [(-1,-1),(1,-1),(-1,1),(1,1)]: arrow(d,(cx+sx*w*r,cy+sy*h*r),(cx+sx*w*0.42,cy+sy*h*0.42),GEN,4)
    elif "orbit" in m:
        sgn=1 if "right" in m else -1
        d.arc([cx-w*0.35,cy+h*0.18,cx+w*0.35,cy+h*0.42],0,180,fill=GEN,width=5); arrow(d,(cx-sgn*w*0.1,cy+h*0.42),(cx+sgn*w*0.3,cy+h*0.33),GEN,5)
    elif "truck" in m or "lateral" in m:
        arrow(d,(x0+w*0.15,y1-h*0.12),(x1-w*0.15,y1-h*0.12),GEN,6)
def card(sh):
    i,t0,t1,title,src,kind,move,trans=sh; W,H=420,980
    c=Image.new("RGB",(W,H),(14,27,38)); d=ImageDraw.Draw(c)
    fr=cover(Image.open(src).convert("RGB"),W-24,(W-24)*16//9); c.paste(fr,(12,96))
    col={"GEN":GEN,"CODE":CODE,"CLIP":CLIP}[kind]
    d.text((14,10),f"{i:02d}",font=f("k",44),fill=WH); d.text((86,14),title,font=f("b",19),fill=WH)
    d.text((86,42),f"{t0:05.2f}–{t1:05.2f} s · {t1-t0:.2f} s",font=f("m",16),fill=MU)
    d.rounded_rectangle((W-96,12,W-12,40),12,fill=col); d.text((W-82,15),kind,font=f("b",17),fill=NAVY)
    if kind=="GEN": move_glyph(d,(12,96,W-12,96+(W-24)*16//9),move)
    y=96+(W-24)*16//9+12
    def para(lbl,txt,y):
        d.text((14,y),lbl,font=f("b",14),fill=AC); y+=20; line=""
        for w_ in txt.split():
            if d.textlength(line+" "+w_,font=f("m",15))>W-28: d.text((14,y),line.strip(),font=f("m",15),fill=WH); y+=20; line=""
            line+=" "+w_
        d.text((14,y),line.strip(),font=f("m",15),fill=WH); return y+26
    y=para("CAMERA / MOVE",move,y); y=para("TRANSITION OUT",trans,y)
    return c
cards=[card(s) for s in SH]
for k in range(0,len(cards),6):
    row=cards[k:k+6]; sheet=Image.new("RGB",(sum(c.width for c in row)+8*(len(row)+1),cards[0].height+16),(6,12,18))
    x=8
    for c in row: sheet.paste(c,(x,8)); x+=c.width+8
    sheet.save(OUT+f"block_comps_{k//6+1}.jpg",quality=88)
# visual-prompt comps for the GEN shots: start frame (exact source) + target end framing drawn on it
for s in SH:
    if s[5]!="GEN": continue
    im=Image.open(s[4]).convert("RGB"); im=cover(im,1080,1920); d=ImageDraw.Draw(im); m=s[6].lower()
    if "push-in" in m or "dolly forward" in m: r=0.89 if "push" in m else 0.8
    elif "pull-back" in m: r=1.0
    else: r=0.92
    if "pull-back" in m:
        d.rectangle([150,267,930,1653],outline=GEN,width=8); d.text((160,280),"START framing",font=f("b",40),fill=GEN); d.text((30,30),"END framing = full image",font=f("b",40),fill=GEN)
    else:
        w,h=1080*r,1920*r; ox=(1080-w)/2+(60 if "right" in m else -60 if "left" in m and "orbit" in m else 0); oy=(1920-h)/2-(40 if "tilt up" in m else 0)
        d.rectangle([ox,oy,ox+w,oy+h],outline=GEN,width=8); d.text((ox+14,oy+10),"END framing",font=f("b",40),fill=GEN)
    move_glyph(d,(0,0,1080,1920),s[6])
    im.save(OUT+f"gen_{s[0]:02d}_start.jpg",quality=90)
json.dump([dict(id=s[0],start=s[1],end=s[2],title=s[3],source=s[4].split("/")[-1],kind=s[5],camera=s[6],transition=s[7]) for s in SH],open(OUT+"shot_list.json","w"),indent=1,ensure_ascii=False)
print("ok",len(cards),"cards;",sum(1 for s in SH if s[5]=="GEN"),"gen shots")
