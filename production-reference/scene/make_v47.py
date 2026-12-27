"""v46 세트를 열어 근정전 앞 청동 향로와 외소주방 부뚜막·앞벽·기둥을 새로 만들고 v47로 저장한다. v46은 건드리지 않는다.
실행: blender -b 경복궁_세트_v46.blend -P make_v47.py -- 저장할.blend
저장하지 않고 이어서 촬영 시험만 할 때: V47_TEST=1 blender -b 경복궁_세트_v46.blend -P make_v47.py -P pv_촬영_v02.py -- 결과폴더 …"""
import bpy,bmesh,sys,os,pathlib,time
import numpy as np
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import hyangno_v47 as H,buttumak_v47 as K,sopum_mat_v46 as S
TEST=bool(os.environ.get('V47_TEST'));out=None if TEST else sys.argv[sys.argv.index('--')+1];assert TEST or (out.endswith('.blend') and not pathlib.Path(out).exists()),'저장할 이름이 없거나 이미 있는 파일'
t0=time.time();M,MT,O,A=bpy.data.meshes,bpy.data.materials,bpy.data.objects,np.asarray;lin=S.lin
PART=os.environ.get('PART','향로,부뚜막,벽').split(',')
def link(name,me,coll,like=None):
    o=O.new(name,me);coll.objects.link(o)
    if like:o.matrix_world=like.matrix_world.copy()
    print('새 물건',name,len(me.vertices),flush=True);return o
def deci(me,name,r):   # 멀리서 볼 때 쓰는 가벼운 메시
    t=O.new('임시',me);bpy.context.scene.collection.objects.link(t);m=t.modifiers.new('줄이기','DECIMATE');m.ratio=r;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();n=M.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);O.remove(t);n.name=name;n.use_fake_user=True;assert 200<len(n.vertices)<len(me.vertices),name;return n
# ── 청동 향로 ──
if '향로' in PART:
    old=M['원형 청동 향로'];U=[o for o in O if o.data==old];me=H.mesh('원형 청동 향로 v47',H.bronze());a,b=deci(me,'원형 청동 향로 v47 ·먼1',.06),deci(me,'원형 청동 향로 v47 ·먼2',.009);me['먼1'],me['먼2']=a.name,b.name
    for o in U:o.data=me
    assert len(U)==3,len(U);print('향로',len(me.vertices),len(a.vertices),len(b.vertices),'쓰는 곳',len(U),round(time.time()-t0,1),'초',flush=True)
# ── 부뚜막 ──
GR=MT['화강암 v06'];GS=K.sooty(GR);WD=MT['마른 나무 v46']
if '부뚜막' in PART:
    CY=K.clay();o=O['부뚜막'];cn=o.users_collection[0];m,bd=K.body();o.data=m.make('부뚜막 흙 v47',CY);print('부뚜막 흙',len(o.data.vertices));link('부뚜막 돌',K.rocks().make('부뚜막 돌',GS),cn,o);s=K.straw(bd).make('부뚜막 여물',WD,cn.name);s.matrix_world=o.matrix_world.copy();e=O['부뚜막 솥전'].data;e.materials.clear();e.materials.append(CY)
    n=len(e.vertices);v=np.empty(n*3,'f');e.vertices.foreach_get('co',v);v=v.reshape(-1,3);yl=v[:,1]-400.;t=np.clip((-.485-yl)/.065,0,1);v[:,2]-=(.055*(1-np.sqrt(1-t*t))+.012*t).astype('f');e.vertices.foreach_set('co',v.ravel());e.update();r=np.min([np.hypot(v[:,0]-113.4-i,v[:,1]-400.04) for i in K.MX],0);k=np.ones((n,4),'f');k[:,0]=.62*(1-K.SM(r,.49,.575));k[:,1]=0;k[:,2]=.75;e.color_attributes.new('결47','FLOAT_COLOR','POINT').data.foreach_set('color',k.ravel())
    def drop(nm,f):   # 큰 물건에서 덩어리 몇 개만 덜어 낸다
        o=O[nm];me=o.data;n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);lab=np.arange(n);assert np.allclose(np.array(o.matrix_world),np.eye(4),atol=1e-5),nm
        while 1:
            q=np.minimum(lab[e[:,0]],lab[e[:,1]]);l=lab.copy();np.minimum.at(l,e[:,0],q);np.minimum.at(l,e[:,1],q);l=l[l]
            if (l==lab).all():break
            lab=l
        _,inv=np.unique(lab,return_inverse=True);k=inv.max()+1;lo=np.full((k,3),1e9);hi=-lo;np.minimum.at(lo,inv,co);np.maximum.at(hi,inv,co);b=f((lo+hi)/2,hi-lo);assert b.any(),nm;q=bmesh.new();q.from_mesh(me);q.verts.ensure_lookup_table();bmesh.ops.delete(q,geom=[q.verts[int(i)] for i in np.flatnonzero(b[inv])],context='VERTS');q.to_mesh(me);q.free();me.update()
        for z in('먼1','먼2'):
            if z in me:del me[z]
        print('덜어 냄',nm,int(b.sum()),'덩어리, 남음',len(me.vertices),flush=True)
    drop('소주방 등 비단',lambda c,d:(np.min([np.abs(c[:,0]-113.4-i) for i in K.MX],0)<.20)&(np.abs(c[:,1]-399.6)<.16)&(c[:,2]<.30)&(d.max(1)<.13));s=K.embers().make('아궁이 불씨',MT['숯불 v46'],cn.name);s.matrix_world=o.matrix_world.copy()
    CX,CYY=110.98,400.10;drop('소주방 받침돌',lambda c,d:(np.hypot(c[:,0]-CX,c[:,1]-CYY)<.20)&(c[:,2]<1.69)&(d[:,2]<.125)&(d[:,:2].max(1)<.50));q=O.new('외소주방 굴뚝 몸통',K.chimney().make('외소주방 굴뚝 몸통',K.plaster()));q.location=(CX,CYY,.05);cn.objects.link(q);print('굴뚝',len(q.data.vertices))
# ── 외소주방 앞벽 ──
if '벽' in PART:
    o=O['외소주방 목조'];me=o.data;n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);lab=np.arange(n)
    while 1:
        q=np.minimum(lab[e[:,0]],lab[e[:,1]]);l=lab.copy();np.minimum.at(l,e[:,0],q);np.minimum.at(l,e[:,1],q);l=l[l]
        if (l==lab).all():break
        lab=l
    _,inv=np.unique(lab,return_inverse=True);k=inv.max()+1;lo=np.full((k,3),1e9);hi=-lo;np.minimum.at(lo,inv,co);np.maximum.at(hi,inv,co);cn=np.bincount(inv);b=np.empty(n*4,'f');me.color_attributes['Pigment'].data.foreach_get('color',b);b=b.reshape(-1,4)[:,:3];col=np.stack([np.bincount(inv,b[:,i],k) for i in range(3)],1)/cn[:,None];pm=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',pm);pv=np.array([p.vertices[0] for p in me.polygons]);mm=np.zeros(k,int);mm[inv[pv]]=pm;mm=np.array([me.materials[i].name for i in range(len(me.materials))])[mm]
    d=hi-lo;c=(lo+hi)/2;ty=402.75-o.matrix_world.translation.y;front=(q:=lo[:,1][(mm=='회벽')&(cn==8)])[np.abs(q-ty).argmin()];assert abs(front-ty)<.4,front;S_=(np.abs(c[:,1]-front)<.45)&(d[:,0]<3)&(hi[:,2]<2.95+.3)&(lo[:,2]<2.6)&np.isin(mm,('단청 나무','회벽'))&np.isin(cn,(8,16));print('앞벽 조각',S_.sum(),'앞면 y',round(front,3),'범위',lo[S_].min(0).round(2),hi[S_].max(0).round(2))
    st,mo,pl,wd=(K.Mesh() for _ in range(4));g=np.random.default_rng(47);cnt={};base=lo[S_&(cn==16),2].min();X31=113.4-o.matrix_world.translation.x;done=np.zeros(k,bool)
    for i in np.flatnonzero(S_):
        L,Hh,C,D_=lo[i],hi[i],col[i],d[i];sd=int(4000+i);kind='기둥' if cn[i]==16 else '회벽' if mm[i]=='회벽' else '줄눈' if C[2]>.5 and D_[0]>1 else '돌' if C[1]>.6*C[0] and C[0]>.2 else '나무';cnt[kind]=cnt.get(kind,0)+1;done[i]=1
        if kind=='돌':   # 사고석: 한 장씩 크기와 나온 정도가 조금씩 다르다
            j=g.uniform(-.006,.006,4);v=C.mean();q=v*A((1.10,1.02,.90))*g.uniform(.92,1.10)*(A((1.04,.98,.93)) if g.random()<.22 else 1);a=L+A((j[0]+.002,g.uniform(-.010,.006),j[2]+.002));h=Hh-A((-j[1]+.002,0,-j[3]+.002));h[1]=a[1]+.10;K.stone(st,a,h,q,sd,.013,.010,.0040,.012,skip=((1,1),))
        elif kind in('줄눈','회벽'):   # 앞면만 촘촘한 판으로. 줄눈은 돌 앞면 가까이까지 채운다
            y=L[1];nx,nz=int(D_[0]/.016),int(D_[2]/.016);P,Q=np.meshgrid(np.linspace(L[0]-.13,Hh[0]+.13,nx),np.linspace(L[2],Hh[2]-.012,nz),indexing='ij');v=np.stack([P,np.full_like(P,y),Q],-1).reshape(-1,3);w=K.wn(v,sd,1.1);x=K.wn(v,sd+1,9.);ix=np.arange(nx*nz).reshape(nx,nz);f=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],-1).reshape(-1,4)
            if kind=='줄눈':zf=np.median(lo[(col[:,1]>.6*col[:,0])&(col[:,0]>.2)&(cn==8)&(d[:,0]<.6)&S_,1]);v[:,1]=zf+.0125-.0030*x-.0016*K.wn(v,sd+2,30.);du=1-K.SM(v[:,2],base+.02,base+.34);mo.add(v,f,A((.66,.61,.52)),np.stack([0*du,.55*du,0*du],1))
            else:v[:,1]+=.0035*w+.0012*x;du=.35*(1-K.SM(v[:,2],L[2]+.0,L[2]+.10));near=np.exp(-((v[:,0]-X31)/2.6)**2);pl.add(v,f,C,np.stack([(.20+.42*near)*K.SM(v[:,2],L[2],Hh[2]),du,0*du],1))
        elif kind=='기둥':
            R=D_[0]/2*.985;t=np.linspace(0,2*np.pi,73)[:-1];z=np.linspace(L[2]+.085,Hh[2],150);T,Z=np.meshgrid(t,z);w=K.wn(np.stack([np.cos(T),np.sin(T),Z*.22],-1),sd,.9);r=R*(1+.010*w-.012*(1-K.SM(Z,base+.08,base+.16)));v=np.stack([c[i,0]+r*np.cos(T),c[i,1]+r*np.sin(T),Z],-1);ix=np.arange(v.shape[0]*72).reshape(-1,72);jx=np.roll(ix,-1,1);f=np.stack([ix[:-1],jx[:-1],jx[1:],ix[1:]],-1).reshape(-1,4);zz=Z.ravel()-base;wd.add(v.reshape(-1,3),f,C,np.stack([.62*(1-K.SM(zz,.08,.62))+.10,.95*(1-K.SM(zz,.05,.42)),0*zz],1),np.stack([Z,R*T,.3*R*np.cos(T)],-1).reshape(-1,3))
            K.stone(st,(c[i,0]-R-.062,c[i,1]-R-.060,base-.03),(c[i,0]+R+.062,c[i,1]+R*.5,base+.095),A((.47,.43,.375))*g.uniform(.92,1.06),sd,.020,.012,.0045,.018)   # 주춧돌
        else:
            ax=int(np.argmax(D_));big=D_[0]>1.5 and D_[2]>1.5;v,f,N,e_=K.block(L,Hh,.0055 if min(D_)<.06 else .009,.05 if not big else .06);v=v+N*(.0010*K.wn(v,sd,3.))[:,None];u=np.stack([v[:,ax],v[:,(ax+1)%3],v[:,(ax+2)%3]],1)
            if big:u=np.stack([v[:,2],v[:,0],v[:,1]],1)
            zz=v[:,2]-base;wd.add(v,f,C,np.stack([.16*e_+.42*(1-K.SM(zz,.05,.45))+.06,.85*(1-K.SM(zz,.0,.38)),0*zz],1),u)
    assert {'돌','줄눈','회벽','기둥','나무'}<=set(cnt),cnt;print('앞벽',cnt)
    q=bmesh.new();q.from_mesh(me);q.verts.ensure_lookup_table();bmesh.ops.delete(q,geom=[q.verts[int(i)] for i in np.flatnonzero(done[inv])],context='VERTS');q.to_mesh(me);q.free();me.update()
    for z in('먼1','먼2'):
        if z in me:del me[z]
    cl=o.users_collection[0];PL=K.plaster();PA=K.paint()
    for nm,x,mt in(('외소주방 앞벽 돌',st,GR),('외소주방 앞벽 줄눈',mo,PL),('외소주방 앞벽 회벽',pl,PL),('외소주방 앞벽 나무',wd,PA)):link(nm,x.make(nm,mt),cl,o)
print('v47 준비',round(time.time()-t0,1),'초',flush=True)
if not TEST:bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True);print('저장',out,round(time.time()-t0),'초',flush=True)
