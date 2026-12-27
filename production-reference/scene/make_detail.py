"""v06: v05 배치 그대로, 재질·기와·단청·담장·기단·박물관을 자세하게.
실행: blender -b ../경복궁_세트_v04.blend -P make_detail.py [-- 저장경로]   (v04·v05 파일은 바꾸지 않는다)"""
import bpy,sys,pathlib,time
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));t=time.time()
import lib,texmat;lib.DETAIL=True;MATS=texmat.build()
exec(compile((D/'make_real.py').read_text(),str(D/'make_real.py'),'exec'))
cb=B('잔디 경계석','Granite',Q.CP)
for p in lawns:
    q=p if p[0]==p[-1] else p+[p[0]]
    for a,c in zip(q,q[1:]):
        L=math.dist(a,c);n=max(1,round(L/1.0));an=math.atan2(c[1]-a[1],c[0]-a[0])
        for i in range(n if L>.25 else 0):cb.box(a[0]+(c[0]-a[0])*(i+.5)/n,a[1]+(c[1]-a[1])*(i+.5)/n,.08,L/n-.01,.13,.16,mul('c2b9aa',U(.85,1.05)),an)
cb.done()
import museum;museum.build();print('박물관',round(time.time()-t))
texmat.assign(MATS)
for o in bpy.data.objects:   # 박물관 벽은 매끈한 판석
    if o.type=='MESH' and o.name.startswith(('고궁박물관','민속박물관')) and o.data.materials[0].name=='화강암 v06':o.data.materials[0]=MATS['박물관 화강암']
CAM2={'17_고궁박물관':((-92,104,3.4),(-133,64,6.2),27),'18_민속박물관':((146,528,3.2),(161,600,12.5),30),'19_근정전 가까이':((-13,252,4.6),(2,284,10),32),'22_경회루 담장길':((-62,376,1.8),(-80,425,7),28),'23_강녕전 뜰':((-15,371,1.8),(3,398,4.6),30),'24_근정전 행각':((-51.6,212,2.4),(-46,262,3.4),26)}
for n,(l,g,f) in CAM2.items():
    d=bpy.data.cameras.new(n);d.lens=f;d.clip_end=20000;d.clip_start=.1;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(g)-Vector(l)).to_track_quat('-Z','Y').to_euler()
for i in bpy.data.images:
    if i.filepath and not i.packed_file and i.users:i.pack()
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else str(D.parent/'경복궁_세트_v06.blend')
if lib.DENS==1:bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=OUT.endswith('v06.blend'));print('저장',OUT,round(time.time()-t),'초, 면',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
