"""Portable demonstration using the original early palace geometry helpers.
Run in Blender: blender -b --factory-startup --python src/demo.py -- output
"""
import bpy
import pathlib
import sys
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib
import palace

args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out = pathlib.Path(args[0] if args else HERE.parent / "output").resolve()
out.mkdir(parents=True, exist_ok=True)
if (out / "palace-demo.blend").exists():
    raise FileExistsError("Choose a new output directory to preserve the existing scene.")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def pigment_material(name, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    attr = nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Pigment"
    link.new(attr.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = roughness
    return mat

for name, rough in [("Granite", .78), ("Dancheong", .55), ("Blue tile", .62)]:
    pigment_material(name, rough)

# Original gate and courtyard modeling routines from the studio's early palace experiment.
# The standalone demo intentionally leaves out font-dependent plaques.
palace.gate(0, 0, 10.5, 5.0, "Palace gate", hanja=None)
ground = lib.B("Courtyard", "Granite", palace.CP)
ground.box(0, 0, -.17, 100, 100, .2, "c9bba3")
ground.done()

world = bpy.data.worlds.new("Daylight")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (.54, .68, .9, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = .4
scene.world = world
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 3
sun.angle = .12
ob = bpy.data.objects.new("Sun", sun)
scene.collection.objects.link(ob)
ob.rotation_euler = (0.48, -0.54, -0.4)

camera = bpy.data.cameras.new("Camera")
ob = bpy.data.objects.new("Camera", camera)
scene.collection.objects.link(ob)
ob.location = (30, -43, 16)
ob.rotation_euler = (Vector((0, 0, 7)) - ob.location).to_track_quat("-Z", "Y").to_euler()
camera.lens = 42
scene.camera = ob
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 60
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(out / "palace-demo.png")
bpy.ops.wm.save_as_mainfile(filepath=str(out / "palace-demo.blend"), compress=True)
bpy.ops.render.render(write_still=True)
print("DEMO_OK", sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH"))
