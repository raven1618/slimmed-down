# Rough edit v1 (540x960, 30 fps) on the audio map; stills marked PLACEHOLDER where the UI/motion pieces are not built yet.
import subprocess, json, os
S="/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/"; H=S+"hero/"; E=H+"edit/"
R="/home/user/slimmed-down/hero_reel/"
A=json.load(open(H+"audio/audio_map.json")); d0=A["section_starts"]["drop1"]; BAR=A["bar"]; brk=A["section_starts"]["break"]; d2=A["section_starts"]["drop2"]; out=A["section_starts"]["outro"]; END=A["duration"]
FONT="/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"; FB="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
V=lambda f: ["-i",f]
FIT="scale=540:960:force_original_aspect_ratio=increase,crop=540:960,setsar=1,fps=30"
def tag(t): return f",drawtext=fontfile={FB}:text='{t}':fontsize=18:fontcolor=white@0.85:box=1:boxcolor=black@0.5:boxborderw=6:x=14:y=14"
# (name, start, end, source, kind, args)
SH=[
 ("01_intro",0,d0,R+"tests/Orizon_intro_v5.mp4","clip",dict(ss=0)),
 ("02_hook",d0,d0+BAR,H+"in_drive2/reel4.mp4","clip",dict(ss=0.0,title=True)),
 ("03_brief",d0+BAR,d0+3*BAR,H+"sb2/f05.jpg","still",dict(tag="PLACEHOLDER UI")),
 ("04_keyart",d0+3*BAR,d0+4*BAR,H+"sb2/f06.jpg","still",dict(tag="PLACEHOLDER UI")),
 ("05_archive",d0+4*BAR,d0+5*BAR,S+"roque_haedo/clips/R1.mp4","clip",dict(ss=3.0)),
 ("06_drone",d0+5*BAR,d0+6*BAR,S+"formento/dl_rig/rig4k.mp4","clip",dict(ss=1.0)),
 ("07_truck_ship",d0+6*BAR,brk,S+"esfera_in/fisheye/J1J2_spin.mp4","slow",dict(ss=0)),
 ("08_variants",brk,brk+BAR,H+"sb2/f10.jpg","still",dict(tag="PLACEHOLDER UI")),
 ("09_motion",brk+BAR,d2,H+"sb2/f11.jpg","still",dict(tag="PLACEHOLDER MOTION")),
 ("10_stage",d2,d2+BAR,H+"in_drive2/img0881.mov","clip",dict(ss=9.0)),
 ("11_sphere",d2+BAR,d2+2*BAR,H+"in_drive2/reel4.mp4","clip",dict(ss=8.0)),
 ("12_cepede",d2+2*BAR,d2+3*BAR,H+"gen/g12.mp4","clip",dict(ss=1.0)),
 ("13_roque",d2+3*BAR,d2+4*BAR,H+"gen/g13.mp4","clip",dict(ss=0.8)),
 ("14_manuel",d2+4*BAR,d2+5*BAR,H+"gen/g14.mp4","clip",dict(ss=0.2)),
 ("15_sphere_crowd",d2+5*BAR,d2+6*BAR,H+"in_drive2/reel4.mp4","clip",dict(ss=12.0)),
 ("16_panel",d2+6*BAR,d2+7*BAR,H+"gen/g16.mp4","clip",dict(ss=1.0)),
 ("16b_tunnel",d2+7*BAR,out,H+"in_drive2/reel1.mp4","clip",dict(ss=0.0)),
 ("17_close_portal",out,out+1.76,R+"tests/Orizon_intro_v5.mp4","rev",dict(ss=0)),
 ("17b_logo",out+1.76,END,H+"sb2/f16.jpg","still",dict(tag="")),
]
parts=[]
for name,a,b,src,kind,o in SH:
    d=b-a; f=E+name+".mp4"; vf=FIT
    if kind=="clip": cmd=["ffmpeg","-v","error","-y","-ss",str(o["ss"]),"-i",src,"-t",f"{d:.3f}"]
    elif kind=="slow":
        src_d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
        cmd=["ffmpeg","-v","error","-y","-i",src]; vf=f"setpts={d/src_d:.4f}*PTS,"+FIT+",pad=540:960:(ow-iw)/2:(oh-ih)/2:color=0x0E1B26"; vf=f"setpts={d/src_d:.4f}*PTS,scale=540:-2,pad=540:960:(ow-iw)/2:(oh-ih)/2:color=0x0E1B26,setsar=1,fps=30"
        cmd+=["-t",f"{d:.3f}"]
    elif kind=="rev": cmd=["ffmpeg","-v","error","-y","-i",src,"-t",f"{d:.3f}"]; vf=FIT+",reverse"
    else:
        n=int(round(d*30)); cmd=["ffmpeg","-v","error","-y","-loop","1","-i",src,"-t",f"{d:.3f}"]
        vf=f"scale=1080:1920,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=540x960:fps=30,setsar=1"
    if o.get("tag"): vf+=tag(o["tag"])
    if o.get("title"):
        vf+=(f",drawtext=fontfile={FONT}:text='DE UN GUION':fontsize=64:fontcolor=white:x=34:y=h*0.66:enable='gte(t,0.15)'"
             f",drawtext=fontfile={FONT}:text='A 5 PANTALLAS':fontsize=64:fontcolor=0x3EE0FF:x=34:y=h*0.66+70:enable='gte(t,0.35)'")
    cmd+=["-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30",f]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print("FAIL",name,r.stderr[-400:]); raise SystemExit
    parts.append((name,f,d))
open(E+"list.txt","w").write("".join(f"file '{f}'\n" for _,f,_ in parts))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",E+"list.txt","-i",H+"audio/hero_mix_loud.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",R+"edit/Orizon_hero_reel_rough_v1.mp4"],check=True)
for n,_,d in parts: print(f"{n:18s} {d:5.2f}s")
