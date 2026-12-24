import bpy, sys, math, mathutils
D = bpy.path.abspath("//") or "."
mode = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.wm.obj_import(filepath="sample_0.obj")
t = bpy.context.selected_objects[0]; t.name = "Island"
for p in t.data.polygons: p.use_smooth = True
zs = [(t.matrix_world @ v.co) for v in t.data.vertices]
edge = sorted(v.z for v in zs if max(abs(v.x), abs(v.y)) > 0.45)
sea = edge[int(len(edge)*0.97)] + 0.004
mw = t.matrix_world.inverted()
for v in t.data.vertices:
    p = t.matrix_world @ v.co
    if max(abs(p.x), abs(p.y)) > 0.42 and p.z > sea - 0.01:
        p.z = sea - 0.01; v.co = mw @ p
print("SEA", sea, "MAX", max(v.z for v in zs))

def mat(name, color=None, rough=0.9, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    if color: b.inputs["Base Color"].default_value = color
    if tex:
        i = n.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(tex); i.extension = "EXTEND"
        g = n.new("ShaderNodeGamma"); g.inputs["Gamma"].default_value = 0.75
        m.node_tree.links.new(i.outputs["Color"], g.inputs["Color"])
        m.node_tree.links.new(g.outputs["Color"], b.inputs["Base Color"])
    return m
import os
t.data.materials.clear(); t.data.materials.append(mat("terrain", tex=os.path.abspath("sample_0_albedo.png")))

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (sea - 0.06) / 2))
w = bpy.context.object; w.name = "Sea"; w.scale = (0.998, 0.998, sea + 0.06)
w.data.materials.append(mat("water", (0.008, 0.19, 0.27, 1), 0.18))

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4.5; sun.data.color = (1, 0.88, 0.72); sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(58), 0, math.radians(-50))
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = next(x for x in wd.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.25, 0.36, 0.55, 1); bg.inputs["Strength"].default_value = 0.7
cam_bg = mathutils.Color((0.012, 0.015, 0.025))
# dark backdrop for camera rays, sky colour still lights the scene
nt = wd.node_tree; lp = nt.nodes.new("ShaderNodeLightPath"); b2 = nt.nodes.new("ShaderNodeBackground")
b2.inputs["Color"].default_value = (*cam_bg, 1); mix = nt.nodes.new("ShaderNodeMixShader")
out = next(x for x in nt.nodes if x.type == "OUTPUT_WORLD")
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1])
nt.links.new(b2.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])

piv = bpy.data.objects.new("Pivot", None); sc.collection.objects.link(piv); piv.location = (0, 0, sea)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 65; cam.location = (0, -2.35, 1.45 + sea); cam.parent = None
d = mathutils.Vector((0, 0, sea + 0.02)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
bpy.context.view_layer.update()
cam.parent = piv; cam.matrix_parent_inverse = piv.matrix_world.inverted()
N = 144
sc.frame_start, sc.frame_end = 1, N
for f in range(1, N + 2):
    piv.rotation_euler.z = math.radians(-30) + 2*math.pi*(f-1)/N; piv.keyframe_insert("rotation_euler", index=2, frame=f)

sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "METAL"; pr.get_devices()
    for dv in pr.devices: dv.use = True
    sc.cycles.device = "GPU"
except Exception as e: print(e)
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
if mode == "still":
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1440; sc.cycles.samples = 128
    sc.frame_set(1); sc.render.filepath = os.path.abspath("cover.png")
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("island.blend"))
    bpy.ops.render.render(write_still=True)
else:
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1080; sc.cycles.samples = 32
    sc.render.filepath = os.path.abspath("frames/f_")
    bpy.ops.render.render(animation=True)
