import bpy,sys,json
from mathutils import Vector
a=json.loads(sys.argv[sys.argv.index('--')+1]);S=bpy.context.scene;R=S.render
cam=bpy.data.objects.new('t',bpy.data.cameras.new('t'));S.collection.objects.link(cam);S.camera=cam;cam.data.clip_end=3000;cam.data.clip_start=.05
R.resolution_x,R.resolution_y=a.get('res',[1280,720]);R.resolution_percentage=100;S.eevee.taa_render_samples=a.get('n',16)
for n,(p,t,l) in a['v'].items():
    cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=l;R.filepath=a['out']+n+'.png';bpy.ops.render.render(write_still=True)
