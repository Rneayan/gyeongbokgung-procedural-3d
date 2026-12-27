"""v15 도깨비풍 세트(담장 전체·자경전 꽃담과 십장생 굴뚝·장고·마당 바닥). 실행: blender -b ../경복궁_세트_v04.blend -P make_toon.py [-- 저장경로]"""
import bpy,sys,pathlib
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import lib;lib.V10=True;lib.DENS=.8;lib.ARC=[(u*1.3,h*1.4) for u,h in lib.ARC]
exec(compile((D/'make_detail.py').read_text(),str(D/'make_detail.py'),'exec'))
for o in bpy.data.objects:
    q=o.modifiers.get('모서리 마모')
    if q:q.width=.06;q.segments=3
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else str(D.parent/'경복궁_세트_v15.blend')
if 'geo' not in pathlib.Path(OUT).stem:
    import toon;toon.apply();toon.keytimes()
    for i in bpy.data.images:
        if i.filepath and not i.packed_file and i.users:i.pack()
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=OUT.endswith('v15.blend'));print('저장',OUT)
