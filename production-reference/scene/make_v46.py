"""v45 세트를 열어 향로·드므·앙부일구·옹기의 재질과 상차림·가마솥·채반·바느질 평상 등 소품을 새로 바꾸고 v46으로 저장한다. v45는 건드리지 않는다.
실행: blender -b 경복궁_세트_v45.blend -P make_v46.py -- 저장할.blend
저장하지 않고 이어서 촬영 시험만 할 때: V46_TEST=1 blender -b 경복궁_세트_v45.blend -P make_v46.py -P pv_촬영_v02.py -- 결과폴더 …"""
import bpy,sys,os,pathlib,time
import numpy as np
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import sopum_mat_v46 as S,sopum_v46 as P
TEST=bool(os.environ.get('V46_TEST'));out=None if TEST else sys.argv[sys.argv.index('--')+1];assert TEST or (out.endswith('.blend') and not pathlib.Path(out).exists()),'저장할 이름이 없거나 이미 있는 파일'
t0=time.time();M=bpy.data.meshes;MT=bpy.data.materials;O=bpy.data.objects;A=np.asarray
BG=S.bronze('청동 혼천의 v46',.40,(.115,.088,.050),(.215,.155,.080),.55)
BR,IR,IR2,YU,LQ,CY,ON,CL,WD,FD,EM=S.bronze(),S.iron(),S.iron('무쇠 녹 v46',.42,.0),S.yugi(),S.lacq(),S.clay(),S.onggi(),S.cloth(),S.wood(),S.food(),S.ember()
def comps(me):
    n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);lab=np.arange(n)
    while 1:
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]);q=lab.copy();np.minimum.at(q,e[:,0],m);np.minimum.at(q,e[:,1],m);q=q[q]
        if (q==lab).all():break
        lab=q
    u,inv=np.unique(lab,return_inverse=True);lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,inv,co);np.maximum.at(hi,inv,co);return inv,lo,hi,np.bincount(inv)
def cull(nm,*tests):
    """덩어리의 가운데(c), 밑(lo), 위(hi), 점 수(n)로 골라 지운다"""
    import bmesh
    o=O[nm];me=o.data;assert np.allclose(np.array(o.matrix_world),np.eye(4),atol=1e-5),nm;inv,lo,hi,n=comps(me);c=(lo+hi)/2;k=np.zeros(len(n),bool)
    for f in tests:q=f(c,lo,hi,n);k|=q;assert q.any(),(nm,'지울 덩어리를 못 찾음')
    b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bad=np.flatnonzero(k[inv]);bmesh.ops.delete(b,geom=[b.verts[int(i)] for i in bad],context='VERTS');b.to_mesh(me);b.free();me.update()
    for q in('먼1','먼2'):
        if q in me:del me[q]   # 옛 모양으로 만든 멀리용 메시는 더 쓰지 않는다
    print('덜어 냄',nm,int(k.sum()),'덩어리',len(bad),'점, 남음',len(me.vertices),flush=True);return o.users_collection[0].name
near=lambda x,y,r:(lambda c,lo,hi,n:np.hypot(c[:,0]-x,c[:,1]-y)<r)
AND=lambda *f:(lambda c,lo,hi,n:np.logical_and.reduce([g(c,lo,hi,n) for g in f]));OR=lambda *f:(lambda c,lo,hi,n:np.logical_or.reduce([g(c,lo,hi,n) for g in f]))
box=lambda x0,x1,y0,y1,z0=-9,z1=99:(lambda c,lo,hi,n:(c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1)&(c[:,2]>z0)&(c[:,2]<z1))
# ── 소주방: 수라상, 고임상, 부뚜막, 장작, 곶감 ──
SR=box(76.2,80.6,397.4,400.,.44);SX,SY=113.4,400.04;STK=((73.2,399.6,.30),(73.9,400.3,.26),(88.6,399.9,.30));RX=(101.4,105.2,124.0,127.8,72.6,76.4);PILE=box(116.8,118.65,399.85,401.,0,1.15)
SB=lambda c,lo,hi,n:(lo[:,2]>.425)&SR(c,lo,hi,n);RK=OR(*[box(x-1.95,x+1.95,388.4,389.4) for x in RX]);SV=lambda *z:OR(*[AND(near(SX+i*1.24,SY,.52),box(0,999,0,999,*z)) for i in(-1,0,1)])
CK=cull('소주방 나무',SB,OR(*[near(x,y,.40) for x,y,_ in STK]),AND(near(108.25,423.48,.32),lambda c,lo,hi,n:lo[:,2]>.41),OR(*[box(SX+i*1.24-.32,SX+i*1.24+.32,399.0,399.85,0,.5) for i in(-1,0,1)]),PILE,RK)
cull('소주방 음식',SR,lambda c,lo,hi,n:box(106.6,112.6,423.,425.6,.44)(c,lo,hi,n)&((c[:,1]>423.75)|(c[:,0]>109)),SV(.75,1.1),PILE)
cull('소주방 그릇과 과일',SR,box(106.6,112.6,423.75,425.6,.44),SV(.3,1.5),RK);cull('소주방 놋그릇',SR,box(106.6,112.6,423.75,425.6,.44))
B=lambda:S.Bag()
f,y,l,c=B(),B(),B(),B();P.sura(f,y,l,c);f.make('수라상 음식',FD,CK);y.make('수라상 유기',YU,CK);l.make('수라상 소반',LQ,CK);c.make('수라상 방석',CL,CK)
f,y,c=B(),B(),B();P.saeng(f,y,c);f.make('생물방 고임',FD,CK);y.make('생물방 굽접시',YU,CK);c.make('생물방 상보와 방석',CL,CK)
i_,f,q,w=B(),B(),B(),B();P.pots(i_,f,q,w);P.firewood(w);i_.make('가마솥',IR,CK);f.make('가마솥 떡국',FD,CK);q.make('부뚜막 솥전',CY,CK);w.make('장작과 주걱',WD,CK)
f,w=B(),B();P.racks(f,w);f.make('곶감',FD,CK);w.make('곶감 걸이',WD,CK)
l=B()
for i,(x,yy,R) in enumerate(STK):
    for k in range(3-i%2):P.soban(l,x+.015*((k*7+i)%3-1),yy+.015*((k*5+i)%3-1),P.G+.26+.29*k,R,.26,('5a1c10','6b2416','4c1a12')[k%3],rot=.4*k+i)
P.soban(l,108.25,423.48,.415+.224,.26,.224,'4c1a12');l.make('포개 둔 소반',LQ,CK)
def attr(nm,at,mat):   # 남은 옛 물건에도 결 값을 넣는다
    o=O[nm];me=o.data;n=len(me.vertices);me.color_attributes.new('결46','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile(A(at,'f'),n));me.materials.clear();me.materials.append(mat)
attr('소주방 그릇과 과일',(.80,.30,.12,0),FD);attr('소주방 놋그릇',(0,0,0,0),YU)
for me in[m for m in M if m.name.startswith('원형 부뚜막')]:me.materials.clear();me.materials.append(CY)
# ── 장고: 고추 채반 ──
TR=((-86.6,623.0,.66),(-85.2,621.9,.60),(-84.9,625.0,.62),(-83.6,623.2,.56),(-87.6,644.6,.60));CJ=cull('장고 나무',OR(*[near(x,yy,R*1.12) for x,yy,R in TR]));cull('장고 고추',OR(*[near(x,yy,R*1.05) for x,yy,R in TR]))
f,w=B(),B();tr=P.trays(f,w);f.make('채반 고추',FD,CJ);w.make('채반 다리',WD,CJ);me=P.chaeban().make('원형 채반',WD,CJ,link=False)
for x,yy,z,s in tr:o=O.new('채반',me);o.location=(x,yy,z);o.scale=(s,)*3;o.rotation_euler[2]=x*3.7;bpy.data.collections[CJ].objects.link(o)
# ── 자경전 앞 바느질 평상, 비단 널기, 물감 독 ──
VT=OR(near(17.0,489.6,.42),near(18.5,489.0,.42),near(16.6,491.2,.42));RIG=lambda c,lo,hi,n:box(15.4,27.2,489.2,496.4)(c,lo,hi,n)&~VT(c,lo,hi,n)
CV=cull('내전 뜰 나무 살림',VT,RIG,AND(box(86.6,90.4,476.5,478.7),lambda c,lo,hi,n:lo[:,2]>.47),near(89.883,477.598,.30))
o=O['내전 뜰 비단과 소품'];old=o.data;c,w,r=B(),B(),B();P.silk(c,w,r,20.6,493.9,.03,7.6,2);P.silk(c,w,r,22.0,491.0,-.05,5.8,5);new=c.make('내전 뜰 비단과 소품 v46',CL,CV,link=False);o.data=new;print('비단 면',len(new.polygons));w.make('내전 뜰 나무 살림 걸대',WD,CV);r.make('걸대 새끼줄',WD,CV)
V_=[];E_=[]   # 렌더에는 안 보이는 막이 선: 촬영 코드가 천이 흔들리는 폭을 여기까지로 잡는다
for x,yy,a,L in((20.6,493.9,.03,7.6),(22.0,491.0,-.05,5.8)):
    for v in(-.50,.50):
        for z in(.50,1.55):
            n=len(V_);V_+=[(x+k*L/2*np.cos(a)-v*np.sin(a),yy+k*L/2*np.sin(a)+v*np.cos(a),z) for k in(-1,0,1)];E_+=[(n,n+1),(n+1,n+2)]
for v in(-.33,.33):   # 맨 왼쪽 천은 비스듬히 보여서 덜 비틀리게 더 바짝 잡는다
    for z in(.50,1.05,1.60):
        n=len(V_);V_+=[(20.6+k*np.cos(.03)-v*np.sin(.03),493.9+k*np.sin(.03)+v*np.cos(.03),z) for k in(-3.74,-2.92)];E_+=[(n,n+1)]
me=M.new('내전 뜰 나무 살림 천 막이');me.from_pydata(V_,E_,[]);bpy.data.collections[CV].objects.link(O.new(me.name,me))
on,f,w=B(),B(),B();P.vats(on,f,w);on.make('물감 독',ON,CV);f.make('물감 독 물',FD,CV);w.make('물감 독 막대',WD,CV)
c,w,l,i_,e,r=B(),B(),B(),B(),B(),B();P.sewing(c,w,l,i_,e,r);c.make('바느질 천',CL,CV);w.make('바느질 나무',WD,CV);l.make('반짇고리',LQ,CV);i_.make('화로',IR,CV);e.make('화로 숯불',EM,CV);r.make('화로 재',CY,CV)
# ── 재질만 바꾸는 것: 향로·앙부일구·드므·측우기, 옹기와 화분 ──
def remat(me,a,b):
    for i,m in enumerate(me.materials):
        if m and m.name==a:me.materials[i]=b
for me in[m for m in M if '청동 향로' in m.name]:   # 향로 다리: 꺾인 무릎과 발목을 둥글게 푼다
    n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);L=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1).mean();w=(np.clip((v[:,2]-.10)/.14,0,1)*np.clip((.74-v[:,2])/.14,0,1))[:,None];dg=np.bincount(e.ravel(),minlength=n)[:,None].clip(1);o=v.copy()
    for _ in range(int(min(260,(.085/L)**2*2.2))):q=np.zeros_like(v);np.add.at(q,e[:,0],v[e[:,1]]);np.add.at(q,e[:,1],v[e[:,0]]);v=v+w*.55*(q/dg-v)
    d=o-v;q=np.linalg.norm(d,axis=1);me.vertices.foreach_set('co',v.astype('f').ravel());me.update();print('다리 둥글게',me.name,n,'점 간격',round(L,4),'가장 많이 움직인 거리',round(float(q.max()),3))
cnt={}
for me in M:
    k='청동' if '청동 향로' in me.name or '앙부일구' in me.name and '과학기구' not in me.name else '무쇠' if '드므' in me.name and '받침' not in me.name else '옹기' if any(m and m.name=='옹기' for m in me.materials) else None
    if not k:continue
    if k=='무쇠' and any(m and m.name=='단청 나무' for m in me.materials):me.materials.clear();me.materials.append(IR2)   # 강녕전 드므는 나무 재질로 되어 있었다
    else:remat(me,'옹기',{'청동':BR,'무쇠':IR2,'옹기':ON}[k])
    cnt.setdefault(k,[]).append(me.name)
for me in M:   # 혼천의: 매끈한 금빛에서 손때 묻은 청동으로
    if me.name.startswith('석상 혼천의'):remat(me,'놋',BG);cnt.setdefault('혼천의',[]).append(me.name)
me=O['앞마당 분과 측우기'].data;me.materials.append(BR);inv,lo,hi,n=comps(me);k=np.hypot((lo+hi)[:,0]/2+98.4,(lo+hi)[:,1]/2-58.6)<.3;pv=np.array([p.vertices[0] for p in me.polygons]);mi=np.zeros(len(me.polygons),'i');mi[k[inv[pv]]]=len(me.materials)-1;me.polygons.foreach_set('material_index',mi);print('측우기 면',int((mi>0).sum()))
for k,v in cnt.items():print('재질',k,len(v),v[:14])
# 화분: 옆모습이 각지지 않게 한 번 나눈다
for old in sorted({o.data for o in O if o.type=='MESH' and (o.data.name.endswith('화분') or o.name in('앞마당 분과 측우기','소주방 놋그릇'))},key=lambda m:m.name):
    t=O.new('임시',old);bpy.context.scene.collection.objects.link(t);m=t.modifiers.new('둥글게','SUBSURF');m.levels=m.render_levels=2;m.subdivision_type='CATMULL_CLARK';bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();nw=bpy.data.meshes.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);O.remove(t);assert len(nw.vertices)>len(old.vertices),(old.name,'둥글리기 실패');nm=old.name;U=[o for o in O if o.data==old]
    for q in old.keys():nw[q]=old[q]
    for o in U:o.data=nw
    old.name=nm+' v45';nw.name=nm;nw.polygons.foreach_set('use_smooth',[True]*len(nw.polygons));print('둥글게',nm,len(old.vertices),'→',len(nw.vertices),'쓰는 곳',len(U),[m.name for m in nw.materials])
tot=0
for x in bpy.data.objects:
    if x.type=='MESH' and x.data.attributes.get('자리46'):tot+=len(x.data.vertices);print('새 물건',x.name,len(x.data.vertices),[round(v,2) for v in x.dimensions])
print('v46 준비',round(time.time()-t0,1),'초, 새 점',tot,flush=True)
if not TEST:bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True);print('저장',out,round(time.time()-t0),'초',flush=True)
