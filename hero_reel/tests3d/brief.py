# Shot 03 "Brief" in 3D: floating glass window, brief cards drop in with overshoot, cursor clicks "Crear proyecto".
# Usage: python brief.py <out_dir> [frame]   (no frame = full animation)
import bpy, sys, math
from mathutils import Vector
OUT = sys.argv[1]; ONE = int(sys.argv[2]) if len(sys.argv) > 2 else None
S = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/"
FONT = "/usr/share/fonts/opentype/inter/"
NAVY = (0.010, 0.028, 0.052, 1); DEEP = (0.004, 0.011, 0.020, 1); CYAN = (0.05, 0.75, 1.0, 1); WHITE = (0.95, 0.95, 0.93, 1)
FPS, N = 30, 100

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.film_transparent = False

# world: deep navy with a soft cyan glow from above
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.006, 0.016, 0.030, 1); bg.inputs[1].default_value = 1.0

def mat(name, color, rough=0.4, emit=None, estr=0.0, metal=0.0, img=None, alpha_img=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color; p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img)
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = estr
        if alpha_img: nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    elif emit:
        p.inputs["Emission Color"].default_value = emit; p.inputs["Emission Strength"].default_value = estr
    return m

def rbox(name, size, loc, m, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 6; b.limit_method = "NONE"
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def text(name, body, font, size, loc, m, parent=None, align="LEFT"):
    c = bpy.data.curves.new(name, "FONT"); c.body = body; c.font = bpy.data.fonts.load(FONT + font); c.size = size
    c.align_x = align; c.extrude = 0.004
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def img_plane(name, path, h, loc, estr=0.25):
    im = bpy.data.images.load(path); ar = im.size[0] / im.size[1]
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.name = name
    o.scale = (h * ar, h, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = mat(name + "_m", WHITE, 0.5, img=path, estr=estr); o.data.materials.append(m); return o

def key(o, attr, frames_vals, interp="BACK", easing="EASE_OUT"):
    # Blender 5 slotted actions: set the interpolation type for new keys through the preference, then insert
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    for f, v in frames_vals:
        setattr(o, attr, v); o.keyframe_insert(attr, frame=f)

# ---- window (dark glass slab with cyan rim) ----
M_PANEL = mat("panel", (0.012, 0.03, 0.05, 1), 0.25, metal=0.2)
M_RIM = mat("rim", CYAN, 0.3, emit=CYAN[:3] + (1,), estr=6.0)
M_TXT = mat("txt", WHITE, 0.5, emit=(1, 1, 1, 1), estr=1.2)
M_MUTED = mat("muted", (0.5, 0.58, 0.66, 1), 0.5, emit=(0.5, 0.58, 0.66, 1), estr=0.6)
M_CARD = mat("card", (0.03, 0.07, 0.10, 1), 0.3)
M_BTN = mat("btn", WHITE, 0.3, emit=(1, 1, 1, 1), estr=0.8)
M_BTNTXT = mat("btntxt", NAVY, 0.5)
M_CY = mat("cy", CYAN, 0.3, emit=CYAN[:3] + (1,), estr=4.0)

root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
panel = rbox("panel", (2.6, 0.08, 4.0), (0, 0, 0), M_PANEL, 0.12); panel.parent = root
rim = rbox("rim", (2.64, 0.06, 4.04), (0, 0.03, 0), M_RIM, 0.13); rim.parent = root
hdr = rbox("hdr", (2.6, 0.02, 0.005), (0, -0.05, 1.62), M_MUTED, 0.0); hdr.parent = root
text("t_hdr", "Nuevo proyecto", "Inter-SemiBold.otf", 0.13, (-1.12, -0.06, 1.72), M_MUTED, root)
text("t_brief", "Brief", "InterDisplay-Black.otf", 0.34, (-1.12, -0.06, 1.18), M_TXT, root)
text("t_sub", "Puma Energy · Convención 2026", "Inter-Medium.otf", 0.12, (-1.12, -0.06, 0.98), M_MUTED, root)

# ---- cards: drop from above, staggered, overshoot ----
cards = [("c1", S + "hero/in_drive/phone_pixelmap.jpg", "Pixel map", -0.82),
         ("c2", S + "hero/in_drive/pixelmap_sphere.jpg", "Esfera UV", 0.0),
         ("c3", S + "cepede/close/cepede_photo_original.jpg", "7 speakers", 0.82)]
for i, (n, p, label, x) in enumerate(cards):
    holder = bpy.data.objects.new(n, None); sc.collection.objects.link(holder); holder.parent = root
    back = rbox(n + "_bg", (0.74, 0.03, 1.2), (0, 0, 0), M_CARD, 0.05); back.parent = holder
    pl = img_plane(n + "_img", p, 0.95, (0, -0.02, 0.08)); pl.parent = holder
    # crop wide images to card width
    sx = min(1.0, 0.66 / pl.dimensions.x); pl.scale = (sx, 1, 1)
    t = text(n + "_t", label, "Inter-SemiBold.otf", 0.08, (-0.32, -0.025, -0.52), M_TXT, holder)
    f0 = 12 + i * 5
    key(holder, "location", [(1, (x, -0.25, 3.6)), (f0, (x, -0.25, 3.6)), (f0 + 14, (x, -0.12, 0.15))])
    key(holder, "rotation_euler", [(f0, (0, math.radians(-25), math.radians(20 - 15 * i))), (f0 + 14, (0, 0, 0))])

# script card
sc_card = rbox("script", (2.3, 0.03, 0.55), (0, -0.1, -0.95), M_CARD, 0.05); sc_card.parent = root
M_CY2 = mat("cy2", CYAN, 0.3, emit=CYAN[:3] + (1,), estr=2.5)
text("t_script", "Guion · BRICK", "Inter-SemiBold.otf", 0.1, (-1.0, -0.03, 0.15), M_CY2, sc_card)
for k, wdt in enumerate([1.9, 1.5, 1.1]):
    ln = rbox(f"ln{k}", (wdt, 0.01, 0.035), (0, 0, 0), M_MUTED, 0.01); ln.parent = sc_card; ln.location = (-1.0 + wdt / 2, -0.03, -0.02 - k * 0.09)
key(sc_card, "location", [(1, (0, -0.1, -3.5)), (30, (0, -0.1, -3.5)), (44, (0, -0.1, -0.95))])

# ---- button + cursor ----
btn = rbox("btn", (1.35, 0.08, 0.32), (-0.55, -0.12, -1.55), M_BTN, 0.15); btn.parent = root
text("t_btn", "Crear proyecto", "Inter-Bold.otf", 0.11, (-0.55, -0.17, -1.59), M_BTNTXT, root, align="CENTER")
plus = rbox("plus", (0.2, 0.06, 0.2), (0.0, -0.17, -1.55), M_CY, 0.1); plus.parent = root
key(btn, "scale", [(1, (1, 1, 1)), (78, (1, 1, 1)), (81, (0.92, 0.92, 0.92)), (86, (1.0, 1.0, 1.0))], "BACK", "EASE_OUT")
key(M_CY.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", [(78, 4.0), (81, 30.0), (95, 4.0)], "EXPO", "EASE_OUT")
cur_m = mat("cur", WHITE, 0.4, emit=(1, 1, 1, 1), estr=1.5)
me = bpy.data.meshes.new("cur"); verts = [(0, 0, 0), (0, 0, -0.3), (0.08, 0, -0.22), (0.14, 0, -0.34), (0.19, 0, -0.32), (0.13, 0, -0.2), (0.23, 0, -0.2)]
me.from_pydata(verts, [], [list(range(7))]); cur = bpy.data.objects.new("cursor", me); sc.collection.objects.link(cur)
cur.data.materials.append(cur_m); s = cur.modifiers.new("s", "SOLIDIFY"); s.thickness = 0.02; cur.parent = root
key(cur, "location", [(1, (2.4, -0.3, -3.2)), (55, (2.4, -0.3, -3.2)), (77, (0.05, -0.3, -1.5)), (80, (0.04, -0.28, -1.52)), (84, (0.05, -0.3, -1.5))], "CUBIC", "EASE_IN_OUT")

# ---- window entrance: tilt + rise, then slow drift ----
key(root, "location", [(1, (0, 0.6, -0.4)), (14, (0, 0, 0))], "BACK", "EASE_OUT")
key(root, "rotation_euler", [(1, (math.radians(-18), 0, math.radians(14))), (16, (math.radians(-4), 0, math.radians(6))), (N, (math.radians(2), 0, math.radians(-5)))], "SINE", "EASE_IN_OUT")
key(root, "scale", [(1, (0.82, 0.82, 0.82)), (14, (1, 1, 1))], "BACK", "EASE_OUT")

# ---- lights ----
def area(loc, rot, e, col, size):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.color = col; l.size = size
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
area((-3, -4, 4), (math.radians(55), 0, math.radians(-35)), 900, (0.75, 0.9, 1.0), 4)
area((3.5, -2, -2), (math.radians(100), 0, math.radians(55)), 500, (0.1, 0.8, 1.0), 3)
area((0, 3, 2), (math.radians(-60), 0, 0), 600, (0.2, 0.6, 1.0), 5)

# ---- camera: slow push in with a slight orbit, shallow DOF on the window ----
cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt); tgt.location = (0, 0, -0.1)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cd.dof.focus_object = tgt
key(cam, "location", [(1, (1.4, -11.0, 0.6)), (N, (0.5, -9.0, 0.2))], "SINE", "EASE_IN_OUT")

if ONE:
    sc.frame_set(ONE); sc.render.filepath = f"{OUT}/f{ONE:03d}.png"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = f"{OUT}/f"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(animation=True)
