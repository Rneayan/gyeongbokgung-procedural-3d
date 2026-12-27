"""v36 석상 얼굴과 가까이 볼 때의 결. v35 세트를 열어 바뀐 것만 얹고 새 파일로 저장한다(v35는 그대로 둔다).
실행: blender -b ../경복궁_세트_v35.blend -P make_v36.py [-- 저장경로]"""
import bpy,sys,pathlib,time
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));t=time.time()
import lib;lib.V10=True;lib.DETAIL=True
import toon,seoksang,choejeok
seoksang.apply();toon.bark();g=bpy.data.node_groups['면 좌표'];done=[]
for k,v in toon.MAT.items():
    if k in bpy.data.materials:toon.material(k,v,g);done.append(k)
toon.haze()   # 다시 만든 재질에 먼 안개를 다시 잇는다
print('재질',len(done),'안개 없는 재질',[k for k in done if not bpy.data.materials[k].node_tree.nodes.get('안개')])
choejeok.slim()
for i in bpy.data.images:
    if i.filepath and not i.packed_file and i.users:i.pack()
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else str(D.parent/'경복궁_세트_v36.blend')
assert not pathlib.Path(OUT).exists(),'이미 있는 파일은 덮어쓰지 않는다'
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('저장',OUT,round(time.time()-t))
