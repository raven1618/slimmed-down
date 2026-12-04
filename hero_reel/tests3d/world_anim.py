# Style frame: inside the Orizon logo — white sphere with a gentle grid, job "ingredients" floating as 3D panels.
import bpy, sys, math, numpy as np
OUT = sys.argv[1]; ONE = int(sys.argv[2]) if len(sys.argv) > 2 else None
S = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/"; H = S + "hero/"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 12
sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.volume_bounces = 0
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, 100
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.6; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "Standard"

# grid texture for the sphere interior (soft grey lines on white)
W, Hh = 2048, 1024; g = np.ones((Hh, W, 4), np.float32)
for x in range(0, W, 32): g[:, x:x + 2, :3] = 0.89
for y in range(0, Hh, 32): g[y:y + 2, :, :3] = 0.89
img = bpy.data.images.new("grid", W, Hh, alpha=True); img.pixels = g[::-1].ravel()

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.3

def mat(name, color=(1, 1, 1, 1), rough=0.5, img=None, estr=0.0, emitc=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color; p.inputs["Roughness"].default_value = rough
    if img is not None:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img if not isinstance(img, str) else bpy.data.images.load(img)
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
        nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    if emitc: p.inputs["Emission Color"].default_value = emitc
    p.inputs["Emission Strength"].default_value = estr
    return m

# the sphere (seen from inside)
bpy.ops.mesh.primitive_uv_sphere_add(radius=14, segments=96, ring_count=48); sph = bpy.context.object
bpy.ops.object.shade_smooth(); m = bpy.data.materials.new("sph"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = 0.86
nt.links.new(t.outputs["Color"], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0]); sph.data.materials.append(m)
# soft floor glow / horizon line in Orizon cyan
bpy.ops.mesh.primitive_torus_add(major_radius=13.6, minor_radius=0.02, location=(0, 0, -1.6)); ring = bpy.context.object
ring.data.materials.append(mat("ringm", (0.24, 0.88, 1, 1), estr=3.0, emitc=(0.24, 0.88, 1, 1)))

import bmesh
def rrect(name, w, h, r, seg=16):
    # rounded rectangle in the XZ plane, facing -Y, with UVs fitted to its bounds (explicit arcs)
    pts = []
    for cx, cz, a0 in [(w/2 - r, -h/2 + r, -90), (w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, 90), (-w/2 + r, -h/2 + r, 180)]:
        for i in range(seg + 1):
            t = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(t), 0, cz + r * math.sin(t)))
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [list(range(len(pts)))])
    me.update(); uv = me.uv_layers.new()
    for l in me.loops:
        v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((v.x + w/2) / w, (v.z + h/2) / h)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if me.polygons[0].normal.y > 0: print("WARN normal", name)
    return o
def panel(name, path, h, loc, rot, frame=True):
    im = bpy.data.images.load(path); ar = im.size[0] / im.size[1]; w_ = h * ar
    m_ = 0.11; W_, H_ = w_ + 2 * m_, h + 2 * m_; R = min(W_, H_) * 0.12
    # liquid-glass slab: rounded rect, thick, pillowed edges that lens what is behind
    b = rrect(name + "_slab", W_, H_, R); b.location = loc; b.rotation_euler = rot
    so = b.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.14; so.offset = 0
    bv = b.modifiers.new("b", "BEVEL"); bv.width = 0.068; bv.segments = 10; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(60)
    for p_ in b.data.polygons: p_.use_smooth = True
    g_ = bpy.data.materials.new(name + "_glass"); g_.use_nodes = True; pb = g_.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (1, 1, 1, 1); pb.inputs["Roughness"].default_value = 0.06
    pb.inputs["Transmission Weight"].default_value = 1.0; pb.inputs["IOR"].default_value = 1.6
    pb.inputs["Coat Weight"].default_value = 1.0; pb.inputs["Coat Roughness"].default_value = 0.02
    b.data.materials.append(g_)
    # the content: a rounded card floating inside the glass
    p = rrect(name, w_, h, R * 0.7); p.parent = b; p.location = (0, 0.012, 0)
    m = bpy.data.materials.new(name + "_m"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; e = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(t.outputs["Color"], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0]); p.data.materials.append(m)
    return b

# soft key light from above-front: specular rims on the glass
ld = bpy.data.lights.new("key", "AREA"); ld.shape = "RECTANGLE"; ld.size = 8; ld.size_y = 0.25; ld.energy = 500; kl = bpy.data.objects.new("key", ld); sc.collection.objects.link(kl)
kl.location = (-2.5, -3.0, 6.0); kl.rotation_euler = (math.radians(35), 0, math.radians(-25))
# ingredients, arranged in depth around the camera path
panel("teaser", H + "sb/src_teaser.png", 1.1, (0.2, 5.0, 1.35), (math.radians(4), 0, math.radians(-4)))
panel("speaker", S + "cepede/close/cepede_photo_original.jpg", 1.5, (-1.35, 2.4, 0.25), (0, 0, math.radians(20)))
panel("archive", H + "sb2/src_roque.png", 1.1, (1.35, 2.2, -0.2), (0, 0, math.radians(-20)))
panel("pixelmap", H + "in_drive/phone_pixelmap.jpg", 1.3, (-0.9, 6.2, -0.55), (0, 0, math.radians(10)))
panel("uv", H + "sb/src_equi.png", 0.75, (1.9, 7.0, 0.55), (0, 0, math.radians(-25)))
panel("kv", S + "kv/kv_full.png", 1.0, (-2.4, 7.5, 1.2), (0, 0, math.radians(22)))

def key(o, attr, fv, interp):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    for f, v in fv: setattr(o, attr, v); o.keyframe_insert(attr, frame=f)
# panels float gently
for i, o in enumerate([x for x in sc.objects if x.name.endswith("_slab")]):
    r0 = tuple(o.rotation_euler); z0 = o.location.z
    key(o, "location", [(1, (o.location.x, o.location.y, z0 - 0.06)), (100, (o.location.x, o.location.y, z0 + 0.06 * (1 if i % 2 else -1)))], "SINE")
    key(o, "rotation_euler", [(1, r0), (100, (r0[0], r0[1] + math.radians(3 if i % 2 else -3), r0[2] + math.radians(-4 if i % 2 else 4)))], "SINE")
cd = bpy.data.cameras.new("cam"); cd.lens = 24; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"; cd.dof.focus_object = tgt
# speed ramp: fly in fast from the portal (sphere wall) and brake; slow drift; accelerate into the archive panel (next section)
key(cam, "location", [(1, (0.0, -13.2, 0.7)), (16, (0.35, -1.6, 0.35))], "EXPO")
key(cam, "location", [(47, (-0.9, -0.9, 0.55)), (78, (-0.35, 0.1, 0.0))], "SINE")
key(cam, "location", [(100, (0.95, 1.55, -0.18))], "EXPO")
key(tgt, "location", [(1, (0.0, 5.0, 1.0)), (16, (0.2, 5.0, 0.8)), (47, (0.6, 4.5, 0.6)), (78, (0.9, 3.2, 0.0))], "SINE")
key(tgt, "location", [(100, (1.35, 2.2, -0.2))], "EXPO")
def ease(o):
    pass
if ONE:
    sc.frame_set(ONE); sc.render.filepath = f"{OUT}/f{ONE:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = f"{OUT}/f"; bpy.ops.render.render(animation=True)
