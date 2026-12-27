"""본 렌더: 대표 장면 20곳을 아침·점심·저녁으로 찍는다(60장). 사진 이름 앞의 판 번호는 연 세트 파일에서 읽는다. 세트는 읽기만 하고 저장하지 않는다.
실행: blender -b ../경복궁_세트_v37.blend -P bon.py -- 저장폴더 크기% 샘플 갈래번호 갈래수 [카메라번호…]   이미 있는 사진은 건너뛴다."""
import bpy,sys,pathlib,time,os,re
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import toon;V=re.search(r'_(v\d+)\.blend$',bpy.data.filepath)[1]
L='230 233 38 107 106 139 92 120 122 62 226 208 183 47 99 177 193 84 221 213'.split();T=('저녁','점심','아침')
NEW={'230_난간 청룡':((21.45,278,4.53),(1,-.62,.10),2.15,48),'233_모서리 석수':((-26.9,256.1,1.85),(-.55,-1,.15),3.6,45)}   # (볼 곳, 카메라 쪽 방향, 거리, 렌즈)
for n,(g,v,d,f) in NEW.items():
    if n in bpy.data.objects:continue
    v=Vector(v).normalized();c=bpy.data.cameras.new(n);c.lens=f;c.clip_start=.02;c.clip_end=20000;c.dof.use_dof=True;c.dof.focus_distance=d-.15;c.dof.aperture_fstop=4;o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);o.location=Vector(g)+v*d;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
a=sys.argv[sys.argv.index('--')+1:];O=pathlib.Path(a[0]);O.mkdir(exist_ok=True);pct,smp,i,n=map(int,a[1:5]);toon.unkey();bpy.context.scene.render.use_persistent_data=os.environ.get('PERSIST')=='1'
for k,num in enumerate(a[5:] or L):
    if k%n!=i:continue
    c=next(o.name for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(num+'_'))
    for t in T:
        f=O/f'{V}_{c}_{t}.png'
        if f.exists():continue
        s=time.time();toon.settime(t);toon.render(str(f),c,pct,smp,t);print('BON',f.name,round(time.time()-s,1),flush=True)
