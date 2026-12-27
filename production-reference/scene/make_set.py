"""v02를 읽어 v04 세트로 저장한다. v02 파일은 바꾸지 않는다."""
import bpy,sys,pathlib,time
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from lib import *;import palace
S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith('안뜰의 회랑'): bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.data.objects:
    if '능선' in o.name: o.location.y+=390;o.scale=(1.25,1,1.5)
t=time.time();palace.build_palace();palace.build_pavilion();palace.build_alley();palace.plant();palace.lawn();palace.materials()
print('SET',round(time.time()-t,1))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D.parent/'경복궁_세트_v04.blend'),compress=True)
