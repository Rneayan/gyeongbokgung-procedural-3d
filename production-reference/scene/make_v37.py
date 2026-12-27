"""v37 글자를 공개 글꼴로. v36 세트를 열어 현판과 새긴 글자를 바꾸고 집옥재 현판 앞 등 하나를 옮겨 새 파일로 저장한다(v36은 그대로 둔다).
실행: blender -b ../경복궁_세트_v36.blend -P make_v37.py [-- 저장경로]"""
import bpy,sys,pathlib,time
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));t=time.time()
import geulja
assert geulja.apply()>30
# 집옥재 현판 앞면에서 15cm에 붙어 있던 저녁 등을 1.2m 앞으로 뺀다. 글씨가 네온처럼 번지던 까닭이다
from mathutils import Vector
l,h=bpy.data.objects['집옥재 처마 빛.002'],bpy.data.objects['집옥재 목조'];l.matrix_world.translation+=h.matrix_world.to_3x3()@Vector((0,-1.2,0));bpy.context.view_layer.update()
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else str(D.parent/'경복궁_세트_v37.blend')
assert not pathlib.Path(OUT).exists(),'이미 있는 파일은 덮어쓰지 않는다'
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('저장',OUT,round(time.time()-t))
