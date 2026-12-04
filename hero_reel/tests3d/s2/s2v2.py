# Section 2 (video 5.10-8.44 s): Roque archive card -> keyed on green -> widens to the wing format -> animates -> cropped to the slot -> lands on the 3D long screen.
import bpy, sys, math
B = "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/hero/b3d/"
src = open(B + "world_anim.py").read(); exec(src[:src.index("# ingredients")])   # same world: grid sphere, horizon ring, key light, rrect()
D = B + "../s2/"
def key(o, attr, fv, interp, idx=-1):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    for f, v in fv: setattr(o, attr, v); o.keyframe_insert(attr, frame=f)
def shaped(name, w0, w1, h, r):
    o = rrect(name, w0, h, r); o2 = rrect(name + "_w", w1, h, r)
    o.shape_key_add(name="base"); k = o.shape_key_add(name="wide")
    for i, v in enumerate(o2.data.vertices): k.data[i].co = v.co
    bpy.data.objects.remove(o2); return o, k
def emit_mat(name, img_node_setup, alpha_key=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    col, alpha = img_node_setup(nt)
    e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(col, e.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); return m
def glass(name):
    g = bpy.data.materials.new(name); g.use_nodes = True; nt = g.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Roughness"].default_value = 0.06; pb.inputs["Transmission Weight"].default_value = 1.0; pb.inputs["IOR"].default_value = 1.6
    pb.inputs["Coat Weight"].default_value = 1.0; pb.inputs["Coat Roughness"].default_value = 0.02
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pb.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    return g, mx.inputs[0]
def slabify(o):
    so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.14; so.offset = 0
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.068; bv.segments = 10; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(60)
    for p_ in o.data.polygons: p_.use_smooth = True
    wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.mode = "FACE_AREA"; wn.weight = 100; wn.keep_sharp = True   # flat faces stay optically flat (no lensing across text)

ring.hide_render = True   # horizon line would cut across the card
# ---- the card (content 1.0 high; 1.542 -> 2.333 wide)
H0, WN, WW = 1.0, 1.358, 2.333; M = 0.11; R = (H0 + 2 * M) * 0.12
card = bpy.data.objects.new("card", None); sc.collection.objects.link(card)
slab, sk_s = shaped("card_slab", WN + 2 * M, WW + 2 * M, H0 + 2 * M, R); slab.parent = card; slabify(slab)
gm, gfac = glass("card_glass"); slab.data.materials.append(gm)
cp, sk_c = shaped("card_img", WN, WW, H0, R * 0.7); cp.parent = card; cp.location = (0, -0.076, 0)   # on the glass front face: true colours, no haze
cimg = bpy.data.images.load(D + "card2/c0001.png"); cimg.source = "SEQUENCE"
def card_tex(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    u = nt.nodes.new("ShaderNodeMath"); u.operation = "MULTIPLY_ADD"; u.inputs[1].default_value = 1 / WW; u.inputs[2].default_value = 0.5; nt.links.new(sp.outputs[0], u.inputs[0])
    v = nt.nodes.new("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"; v.inputs[1].default_value = 1 / H0; v.inputs[2].default_value = 0.5; nt.links.new(sp.outputs[2], v.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(u.outputs[0], cb.inputs[0]); nt.links.new(v.outputs[0], cb.inputs[1])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = cimg; t.extension = "CLIP"; t.image_user.frame_duration = 100; t.image_user.frame_start = 1; t.image_user.use_auto_refresh = True
    nt.links.new(cb.outputs[0], t.inputs[0]); return t.outputs["Color"], t.outputs["Alpha"]
cp.data.materials.append(emit_mat("card_m", card_tex))
sk_s.value = sk_c.value = 0
for k in (sk_s, sk_c): key(k, "value", [(28, 0.0), (42, 1.0)], "EXPO")
key(gm.node_tree.nodes["Mix Shader"].inputs[0], "default_value", [(68, 1.0), (72, 0.0)], "SINE")

# ---- the long screen (5.43 x 1.0), receding to the right; slot = its left 2.333
TH = math.radians(32); PS = (-0.6, 2.4, 0.0); LWd = 3840 / 708
ct = (PS[0] + (LWd / 2 - WW / 2) * math.cos(TH), PS[1] + (LWd / 2 - WW / 2) * math.sin(TH), PS[2])
ls = rrect("ls_slab", LWd + 2 * M, H0 + 2 * M, R); ls.location = ct; ls.rotation_euler = (0, 0, TH); slabify(ls); ls.data.materials.append(glass("ls_glass")[0])
lp = rrect("ls_img", LWd, H0, R * 0.7); lp.parent = ls; lp.location = (0, -0.076, 0)   # on the front face: no refraction over the teaser text
iph = bpy.data.images.load(D + "ls2_placeholder.png"); ild = bpy.data.images.load(D + "ls2_landed.png")
def ls_tex(nt):
    t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = iph; t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = ild
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.name = "swap"; mx.inputs[0].default_value = 0
    nt.links.new(t1.outputs["Color"], mx.inputs[1]); nt.links.new(t2.outputs["Color"], mx.inputs[2])
    one = nt.nodes.new("ShaderNodeValue"); one.outputs[0].default_value = 1.0; return mx.outputs[0], one.outputs[0]
lm = emit_mat("ls_m", ls_tex); lp.data.materials.append(lm)
key(lm.node_tree.nodes["swap"].inputs[0], "default_value", [(96, 0.0), (97, 1.0)], "LINEAR")
key(cp, "hide_render", [(1, False), (97, True)], "CONSTANT")
key(slab, "hide_render", [(1, False), (73, True)], "CONSTANT")   # dissolved glass removed (no overlap with the screen glass)

# ---- card motion: settle, then the cropped piece flies into the slot (lands f94)
card.location = (0, 0, 0)
key(card, "location", [(1, (0, 0, -0.02)), (84, (0, 0, 0.02))], "SINE")
key(card, "location", [(96, (PS[0] + 0.004 * math.sin(TH), PS[1] - 0.004 * math.cos(TH), PS[2]))], "EXPO")   # a hair in front of the screen
key(card, "rotation_euler", [(1, (0, 0, 0)), (84, (0, 0, 0))], "SINE")
key(card, "rotation_euler", [(96, (0, 0, TH))], "EXPO")

# ---- camera (28 mm): close on the still, dolly back as it widens, slow push while it animates, swing to the long screen
cd = bpy.data.cameras.new("cam"); cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"; cd.dof.focus_object = tgt
nx, ny = math.sin(TH), -math.cos(TH)
CE = (PS[0] + 3.0 * nx - 2.0 * math.cos(TH), PS[1] + 3.0 * ny - 2.0 * math.sin(TH), 0.3)
key(cam, "location", [(1, (0.05, -2.45, 0.05)), (28, (0, -2.6, 0.0))], "SINE")
key(cam, "location", [(42, (0, -3.7, 0.0))], "EXPO")
key(cam, "location", [(70, (0.12, -3.35, 0.06)), (84, (0.05, -3.5, 0.06))], "SINE")
key(cam, "location", [(97, CE), (100, CE)], "EXPO")
key(tgt, "location", [(1, (0, 0, 0)), (84, (0, 0, 0))], "SINE")
key(tgt, "location", [(96, (PS[0] + 0.35 * math.cos(TH), PS[1] + 0.35 * math.sin(TH), 0)), (100, (PS[0] + 0.25 * math.cos(TH), PS[1] + 0.25 * math.sin(TH), 0))], "EXPO")
if ONE and ONE > 0:
    sc.frame_set(ONE); sc.render.filepath = f"{OUT}/f{ONE:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    sc.frame_start = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    sc.render.filepath = f"{OUT}/f"; bpy.ops.render.render(animation=True)
