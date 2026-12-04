# Style frame: inside the Orizon logo — white sphere with a gentle grid, job "ingredients" floating as 3D panels.
import bpy, sys, math, numpy as np
OUT = sys.argv[1]
S = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/"; H = S + "hero/"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"

# grid texture for the sphere interior (soft grey lines on white)
W, Hh = 2048, 1024; g = np.ones((Hh, W, 4), np.float32)
for x in range(0, W, 32): g[:, x:x + 1, :3] = 0.86
for y in range(0, Hh, 32): g[y:y + 1, :, :3] = 0.86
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
bpy.ops.object.shade_smooth(); sph.data.materials.append(mat("sph", img=img, rough=0.9, estr=0.85))
# soft floor glow / horizon line in Orizon cyan
bpy.ops.mesh.primitive_torus_add(major_radius=13.6, minor_radius=0.02, location=(0, 0, -1.6)); ring = bpy.context.object
ring.data.materials.append(mat("ringm", (0.24, 0.88, 1, 1), estr=3.0, emitc=(0.24, 0.88, 1, 1)))

def panel(name, path, h, loc, rot, frame=True):
    im = bpy.data.images.load(path); ar = im.size[0] / im.size[1]; w_ = h * ar
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); b = bpy.context.object; b.name = name + "_slab"
    b.scale = (w_ + 0.08, 0.05, h + 0.08); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = b.modifiers.new("b", "BEVEL"); bev.width = 0.04; bev.segments = 5; bpy.ops.object.shade_smooth()
    b.data.materials.append(mat(name + "_slabm", (0.97, 0.98, 1, 1), rough=0.15, estr=0.4, emitc=(0.24, 0.88, 1, 1)))
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.name = name
    p.scale = (w_, h, 1); p.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    p.parent = b; p.location = (0, -0.03, 0)
    p.data.materials.append(mat(name + "_m", img=im, rough=0.6, estr=0.12))
    return b

# ingredients, arranged in depth around the camera path
panel("teaser", H + "sb/src_teaser.png", 0.9, (0.3, 6, 1.9), (math.radians(4), 0, math.radians(-4)))          # long screen frame
panel("speaker", S + "cepede/close/cepede_photo_original.jpg", 1.6, (-2.1, 3.2, 0.3), (0, 0, math.radians(18)))
panel("archive", H + "sb2/src_roque.png", 1.1, (2.2, 2.6, -0.2), (0, 0, math.radians(-20)))
panel("pixelmap", H + "in_drive/phone_pixelmap.jpg", 1.3, (-1.0, 7.5, -0.6), (0, 0, math.radians(10)))
panel("uv", H + "sb/src_equi.png", 0.8, (2.6, 8.5, 0.6), (0, 0, math.radians(-25)))
panel("kv", S + "kv/kv_full.png", 1.0, (-3.0, 9.0, 1.4), (0, 0, math.radians(22)))
panel("brief", H + "b3d/out/f0100.png", 1.5, (1.9, 1.0, -1.3), (math.radians(-6), 0, math.radians(-22)))

cd = bpy.data.cameras.new("cam"); cd.lens = 24; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; cd.dof.focus_distance = 5.4
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.2, -2.2, 0.35); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
