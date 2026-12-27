"""Four EEVEE tracking shots. Run on the saved scene in background; no file modifications."""
import bpy, pathlib,json,sys,math,time
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parent
cfg=json.loads((D/'settings.json').read_text())
s=bpy.context.scene;rd=s.render
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'verify' in args:
 print('FILE',bpy.data.filepath, s.render.engine, len(bpy.data.meshes),len(bpy.data.cameras))
 print('EXTERNAL',[(i.name,i.filepath) for i in bpy.data.images if i.source=='FILE' and not i.packed_file and i.users])
 print('MISSING',bpy.utils.blend_paths(absolute=True,packed=False))
 s.camera=bpy.data.objects[[o.name for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM 1')][0]]
 s.frame_set(144);rd.resolution_percentage=50;s.eevee.taa_render_samples=5
 rd.filepath=str(D.parent/'gw_reopen.png');bpy.ops.render.render(write_still=True)
 sys.exit(0)
preview='test' in args
if hasattr(rd,'media_type'):rd.media_type='VIDEO'
# Blender 5 separates the image and video media selectors
try:rd.image_settings.file_format='FFMPEG'
except TypeError:
 if hasattr(rd.image_settings,'media_type'):rd.image_settings.media_type='VIDEO'
 else:raise
rd.ffmpeg.format='MPEG4';rd.ffmpeg.codec='H264';rd.ffmpeg.constant_rate_factor='HIGH';rd.ffmpeg.ffmpeg_preset='GOOD';rd.ffmpeg.gopsize=12
s.eevee.taa_render_samples=3 if preview else 12
rd.resolution_percentage=50 if preview else 100
rd.filepath=str(D.parent/'gw_video_test.mp4') if preview else str(D.parent/'광화문_산책_v01.mp4')
cam=s.camera;cam.animation_data_clear()
n=int(cfg['duration_seconds']*cfg['fps']/len(cfg['shots']))
s.frame_start=1;s.frame_end=4 if preview else n*len(cfg['shots'])
for idx,(v,end,target) in enumerate(cfg['shots']):
 name,start,aim,lens=cfg['views'][v]
 for fr,p,a in [(1+idx*n,start,aim),(n+idx*n,end,target)]:
  cam.location=p;cam.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=lens
  for k in ['location','rotation_euler']:cam.keyframe_insert(data_path=k,frame=fr)
  cam.data.keyframe_insert(data_path='lens',frame=fr)
for ob in [cam,cam.data]:
 ac=ob.animation_data.action
 for layer in ac.layers:
  for st in layer.strips:
   for ch in st.channelbags:
    for fc in ch.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
# The traffic stays in its own lane, slowing down on approach to the signal.
for ob in s.objects:
 if ob.name.startswith(('택시','승용차','간선버스')):
  for fr,y in [(1,1.62),(72,.64),(150,0),(s.frame_end,0)]:
   ob.location.y=y;ob.keyframe_insert(data_path='location',frame=fr)
s.frame_set(1)
t=time.time()
bpy.ops.render.render(animation=True)
print('MOVIE',rd.filepath,s.frame_end,round(time.time()-t,2))
