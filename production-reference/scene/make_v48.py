"""v47 세트를 열어 지붕 위 잡상과 취두·용두, 집옥재 용마루의 용, 소주방 옆벽과 앞벽, 행각의 기둥·주춧돌·바닥, 용 뒤편 숲, 밤하늘 구름을 고치고 v48로 저장한다. v47은 건드리지 않는다.
실행: blender -b 경복궁_세트_v47.blend -P make_v48.py -- 저장할.blend   (먼저 sky_v48.py로 하늘48_저녁·노을.exr을 구워 둔다)
저장하지 않고 이어서 촬영 시험만 할 때: V48_TEST=1 blender -b 경복궁_세트_v47.blend -P make_v48.py -P pv_촬영_v02.py -- 결과폴더 …
PART=잡상,취두,용,돌,벽,행각,숲,하늘 가운데 골라 일부만 돌릴 수 있다"""
import bpy,bmesh,sys,os,pathlib,time,math,re
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import japsang_v48 as J8,yong_v48 as Y8,chwidu_v48 as C8,buttumak_v47 as K,sopum_mat_v46 as S,real_v38 as V38
from jogak import V,bx,el,lat
TEST=bool(os.environ.get('V48_TEST'));out=None if TEST else sys.argv[sys.argv.index('--')+1];assert TEST or (out.endswith('.blend') and not pathlib.Path(out).exists()),'저장할 이름이 없거나 이미 있는 파일'
t0=time.time();M,MT,O,A=bpy.data.meshes,bpy.data.materials,bpy.data.objects,np.asarray;SM=K.SM
PART=os.environ.get('PART','잡상,취두,용,돌,벽,행각,숲,하늘').split(',');GR=MT['화강암 v06'];say=lambda *a:print(*a,round(time.time()-t0,1),'초',flush=True)
def comps(me):   # 이어진 덩어리마다 (작은 쪽, 큰 쪽, 점 수, 점→덩어리)
    n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);lab=np.arange(n)
    while 1:
        q=np.minimum(lab[e[:,0]],lab[e[:,1]]);l=lab.copy();np.minimum.at(l,e[:,0],q);np.minimum.at(l,e[:,1],q);l=l[l]
        if (l==lab).all():break
        lab=l
    _,inv=np.unique(lab,return_inverse=True);k=inv.max()+1;lo=np.full((k,3),1e9);hi=-lo;np.minimum.at(lo,inv,co);np.maximum.at(hi,inv,co);return lo,hi,np.bincount(inv),inv
def tint(me,inv,k):   # 덩어리마다 칠한 색(평균)
    q=me.color_attributes['Pigment'];b=np.empty(len(q.data)*4,'f');q.data.foreach_get('color',b);b=b.reshape(-1,4)[:,:3]
    if q.domain=='POINT':w=inv
    else:vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);w=inv[vi]
    return np.stack([np.bincount(w,b[:,i],k) for i in range(3)],1)/np.maximum(np.bincount(w,minlength=k),1)[:,None]
def drop(me,b,inv):   # 덩어리 b를 덜어 낸다
    q=bmesh.new();q.from_mesh(me);q.verts.ensure_lookup_table();bmesh.ops.delete(q,geom=[q.verts[int(i)] for i in np.flatnonzero(b[inv])],context='VERTS');q.to_mesh(me);q.free();me.update()
def deci(me,name,r):
    t=O.new('임시',me);bpy.context.scene.collection.objects.link(t);m=t.modifiers.new('줄이기','DECIMATE');m.ratio=r;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();n=M.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);O.remove(t);n.name=name;n.use_fake_user=True;assert 60<len(n.vertices)<len(me.vertices),name;return n
def lod(me,a,b):me['먼1'],me['먼2']=deci(me,me.name+' ·먼1',a).name,deci(me,me.name+' ·먼2',b).name;return me
def put(name,me,mw,cs):
    o=O.new(name,me);[c.objects.link(o) for c in cs];o.matrix_world=mw;return o
def lods(me):return [M[me[z]] for z in('먼1','먼2') if z in me and me[z] in M]
# ── 잡상 ──
if '잡상' in PART:
    TL=J8.tile();FG=[lod(J8.bake(J8.seonin(),'잡상 선인 v48',TL),.10,.012)]+[lod(J8.bake(J8.beast(i),f'잡상 짐승 {i} v48',TL),.10,.012) for i in range(3)];b=V((-.17,-.20,-.06),(.17,.22,.04),.006,'cfc6b4',seed=48);b.add(bx((0,.012,-.024),(.128,.168,.034),.018));b.wob(.05,.003);PD=J8.bake(b,'잡상 받침 회 v48',K.plaster())
    a=np.ones((len(PD.vertices),4),'f');a[:,:3]=S.lin('b9b0a0');PD.color_attributes['Pigment'].data.foreach_set('color',a.ravel());a[:,:3]=(.25,.35,0);PD.color_attributes['결47'].data.foreach_set('color',a.ravel());say('잡상 조각')
    g=np.random.default_rng(48);N=0
    for nm in('근정전 기와','광화문 지붕','근정문 지붕','흥례문 지붕','건춘문 문루 지붕','영추문 문루 지붕','신무문 문루 지붕','동십자각 지붕','경회루 기와'):
        o=O[nm];me=o.data;lo,hi,cn,inv=comps(me);c=(lo+hi)/2;d=hi-lo
        def near(P,r):return np.linalg.norm(c[:,:2]-P[:2],axis=1)<r
        bs=[i for i in np.flatnonzero((cn==34)&(np.abs(d[:,0]/np.maximum(d[:,1],1e-6)-1)<.03)&(np.abs(d[:,2]/np.maximum(d[:,0],1e-6)-.485)<.05)&(d[:,0]>.12)&(d[:,0]<.5)) if ((cn==12)&near(c[i],d[i,2]/.12*.26)&(np.abs(c[:,2]-c[i,2]-d[i,2]/.12*.10)<d[i,2]/.12*.05)).sum()>=2]
        rm=np.zeros(len(cn),bool);F=[];ctr=A([c[i,:2] for i in bs])
        for i in bs:
            k=d[i,2]/.12;leg=np.flatnonzero((cn==12)&near(c[i],k*.22)&(np.abs(c[:,2]-c[i,2]-.10*k)<.05*k));leg=leg[np.argsort(np.linalg.norm(c[leg,:2]-c[i,:2],axis=1))[:2]];v=c[leg].mean(0)[:2]-c[i,:2];dr=v/np.linalg.norm(v);assert len(leg)==2 and .05*k<np.linalg.norm(v)<.20*k,(nm,i,v,k)
            own=np.isin(cn,(34,20,12))&(np.linalg.norm(c[:,None,:2]-ctr[None],axis=2).argmin(1)==bs.index(i))&near(c[i],.24*k)&(lo[:,2]>c[i,2]-.075*k)&(hi[:,2]<c[i,2]+.62*k)&(d.max(1)<.32*k);rm|=own|(np.isin(cn,(34,20,12))&near(c[i],.30*k)&(lo[:,2]>c[i,2]-.075*k)&(hi[:,2]<c[i,2]+.66*k)&(d.max(1)<.32*k));F.append((c[i]+A((*(dr*.02*k),-.05*k)),dr,k,(own&(cn==20)).sum()==0,int(own.sum())))
        assert len(F)%4==0 and 16<=len(F)<=72 and sum(f[3] for f in F) in(4,8),(nm,len(F),sum(f[3] for f in F));P=A([f[0] for f in F]);W3=o.matrix_world;rz=W3.to_euler().z;seq=0
        for j,(p,dr,k,sn,q) in enumerate(F):
            t=(P-p)[:,:2];al=t@dr;ac=np.abs(t@A((-dr[1],dr[0])));m=(np.abs(al)>.2*k)&(np.abs(al)<.6*k)&(ac<.08*k)&(np.abs(P[:,2]-p[2])<.5*k);sl=float(np.median((P[m,2]-p[2])/al[m])) if m.any() else 0.;sl=float(np.clip(sl,-.7,.7));front=int(((al>.2*k)&(ac<.6*k)&(al<4*k)&(np.abs(P[:,2]-p[2])<2.2*k)).sum())
            yaw=math.atan2(dr[1],dr[0])+math.pi/2;R=Matrix.Rotation(yaw,4,'Z');tl=math.atan(sl);who=FG[0] if sn else FG[1+(front+2)%3];jit=Matrix.Rotation(g.normal(0,.030),4,'Z')@Matrix.Rotation(-tl*.45+g.normal(0,.010),4,'X')
            z=k*g.uniform(.97,1.03);T=W3@Matrix.Translation(Vector(p));N+=1;put(f'지붕 잡상 {N:03d}',who,T@R@Matrix.Translation((0,0,.006*k))@jit@Matrix.Scale(z,4),o.users_collection);put(f'지붕 잡상 받침 {N:03d}',PD,T@R@Matrix.Rotation(-tl,4,'X')@Matrix.Scale(k,4),o.users_collection)
        drop(me,rm,inv)
        for l in lods(me):   # 가벼운 메시에서도 옛 잡상을 덜어 낸다
            a,b_,c2,i2=comps(l);ce=(a+b_)/2;w=np.zeros(len(c2),bool)
            for p,dr,k,_,_ in F:w|=(np.linalg.norm(ce[:,:2]-p[:2],axis=1)<.24*k)&(a[:,2]>p[2]-.03*k)&((b_-a).max(1)<.36*k)
            if w.any():drop(l,w,i2)
        say('잡상',nm,len(F),'마리, 선인',sum(f[3] for f in F),'덜어 낸 덩어리',int(rm.sum()),'마리마다',sorted({f[4] for f in F}))
    assert 320<N<360,N
# ── 취두와 용두: 오려 낸 판을 덩어리로 뜬 조각으로 ──
if '취두' in PART:
    from collections import Counter
    TL=MT.get('잡상 기와흙 v48') or J8.tile();CW=lod(J8.bake(C8.chwidu(),'취두 v48',TL),.10,.015);YW=lod(J8.bake(C8.yongdu(),'용두 v48',TL),.10,.015);say('취두 조각',len(CW.vertices),len(YW.vertices));NC=NY=0;YS=[];gone=Counter();US={}
    for o in O:
        if o.type=='MESH' and not o.name.startswith('지붕 잡상') and re.search('지붕|기와',o.name) and 200<len(o.data.vertices)<2500000:US.setdefault(o.data.name,[]).append(o)
    for nm,us in US.items():
        me=M[nm];lo,hi,cn,inv=comps(me);cand=np.flatnonzero((cn==46)|(cn==48))
        if not len(cand):continue
        n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float);od=np.argsort(inv,kind='stable');st=np.r_[0,np.cumsum(cn)];F=[];rm=np.zeros(len(cn),bool);c=(lo+hi)/2;dm=(hi-lo).max(1)
        for i in cand:
            v=co[od[st[i]:st[i+1]]];h=len(v)//2;a=v[1]-v[0];L=np.linalg.norm(a);th=np.linalg.norm(v[h]-v[0])/max(L,1e-6);big=h==23;up,q,x0=(.22,.70,.40) if big else (.04,.76,.46);k=L/q
            if abs(a[2])>.02*L or k<.25 or not(.44<th<.53 if big else .33<th<.48) or abs((v[2]-v[1])[2]/k-up)>.02:continue
            d=a/L;P0=(v[0]+v[h])/2+d*x0*k;e=(c-P0)/k;x,y,z=e@d,np.abs(e@A((d[1],-d[0],0))),e[:,2];w=(np.abs(x)<.85)&(y>.07)&(y<.30)&(z>.02)&(z<1.25)&(dm<1.10*k)&(cn!=15);w[i]=True;gone.update(cn[w].tolist());rm|=w;F.append((P0,d,k,big))
        if not F:continue
        G=[]
        for P0,d,k,big in F:   # 물고 있는 마루의 반폭을 재서, 얼굴이 회벽에 묻히지 않게 두께를 맞춘다
            sd=A((d[1],-d[0],0));e=(c-P0)/k;x,z=e@d,e[:,2];q=np.flatnonzero(~rm&(np.abs(e@sd)<.08)&(x>(-2.6 if big else -1.8))&(x<(-.25 if big else .15))&(z>(.10 if big else -.05))&(z<.75)&(dm>.25*k));hw=0.
            for j in q:
                t=np.abs((co[od[st[j]:st[j+1]]]-P0)@sd).max()/k
                if t<.46:hw=max(hw,t)
            G.append(float(np.clip((hw+.030)/.150,1.,1.75)) if big else 1.)   # 용두는 몸이 마루 속에 묻히고 주둥이만 나오는 자리라 그대로 둔다
        YS+=G
        for o in us:
            for (P0,d,k,big),ys in zip(F,G):
                NC+=big;NY+=not big;put(f"지붕 {'취두' if big else '용두'} {NC if big else NY:03d}",CW if big else YW,o.matrix_world@Matrix.Translation(Vector(P0))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')@Matrix.Diagonal((k,k*ys,k,1)),o.users_collection)
        drop(me,rm,inv)
        for l in lods(me):
            a,b_,c2,i2=comps(l);ce=(a+b_)/2;w=np.zeros(len(c2),bool)
            for P0,d,k,_ in F:e=(ce-P0)/k;w|=(np.abs(e@d)<.62)&(np.abs(e@A((d[1],-d[0],0)))<.30)&(e[:,2]>.08)&(e[:,2]<1.2)&((b_-a).max(1)<1.35*k)&(a[:,2]>P0[2]-.10*k)
            if w.any():drop(l,w,i2)
    assert NC>=20 and NY>=40,(NC,NY);say('취두',NC,'용두',NY,'두께 배율',sorted({round(y,2) for y in YS}),'덜어 낸 덩어리 꼴',dict(gone.most_common(9)))
# ── 집옥재 용마루와 용 ──
if '용' in PART:
    o=O['집옥재 지붕'];me=o.data;lo,hi,cn,inv=comps(me);T=A(o.matrix_world.translation);L_,H_=lo+T,hi+T;d=hi-lo;b=(cn==8)&(d[:,0]>19)&(d[:,1]<.45)&(L_[:,2]>11.5)&(L_[:,2]<11.9);assert b.sum()==2,b.sum();low=np.flatnonzero((cn==8)&(d[:,0]>19)&(d[:,1]<.45)&(np.abs(L_[:,2]-11.23)<.03));assert len(low)==1;x0,x1=float(L_[low[0],0]),float(H_[low[0],0]);yc=float((L_[low[0],1]+H_[low[0],1])/2);ZT=11.90
    for v in np.flatnonzero(inv==low[0]):co=me.vertices[int(v)].co;co.y=yc-T[1]+(co.y+T[1]-yc)*.76;co.z=min(co.z,11.60-T[2])
    drop(me,b,inv)
    for l in lods(me):
        a,b_,c2,i2=comps(l);w=((b_-a)[:,0]>19)&((b_-a)[:,1]<.45)&(a[:,2]+T[2]>11.5)
        if w.any():drop(l,w,i2)
    U=sorted((q for q in O if q.name.startswith('용마루 용') and q.data.name=='석상 용마루 용'),key=lambda q:q.location.x);assert len(U)==2;bz=Y8.yong();me=J8.bake(bz,'용마루 용 v48',Y8.bronze());Y8.paint(me,bz);lod(me,.12,.02);bd=Y8.bed();be=J8.bake(bd,'용마루 용 강회 v48',K.plaster());a=np.ones((len(be.vertices),4),'f');a[:,:3]=S.lin('c6beae');be.color_attributes['Pigment'].data.foreach_set('color',a.ravel());a[:,:3]=(.18,.30,0);be.color_attributes['결47'].data.foreach_set('color',a.ravel());lod(be,.12,.03);say('용',len(me.vertices),len(be.vertices))
    KW=MT['기와 v06'];n=60;Lx=(x1-x0)/n;RD=[Y8.ridge(i,True,L=Lx).make(f'용마루 도막 v48 {i}',KW) for i in range(3)];RF=[Y8.ridge(9+i,False,L=Lx).make(f'용마루 도막 v48 덮개 없음 {i}',KW) for i in range(2)];g=np.random.default_rng(4801);cl=o.users_collection
    for q,e in zip(U,(-1,1)):
        q.data=me;q.location=(x1-1.690*1.36 if e>0 else x0+1.690*1.36,yc,ZT);put('용마루 용 강회 '+('동' if e>0 else '서'),be,q.matrix_basis.copy(),cl)
    for i in range(n):
        x=x0+(i+.5)*Lx;under=min(x-x0,x1-x)<(1.690+.62)*1.36;put(f'집옥재 용마루 기와 {i:02d}',(RF if under else RD)[g.integers(2 if under else 3)],Matrix.Translation((x,yc,ZT))@Matrix.Rotation(math.pi*g.integers(2) if under else 0,4,'Z'),cl)
    say('집옥재 용마루',n,'도막',round(x0,2),round(x1,2))
# ── 벽돌처럼 쌓은 돌: 나뭇결 재질을 화강암으로 ──
PL=K.plaster();PA=K.paint()
def fewer(name='칠한 나무 v48'):   # 행각 기둥처럼 관리한 칠: 금이 훨씬 드물다
    m=K.paint(name);q=[x for x in m.node_tree.nodes if x.bl_idname=='ShaderNodeMapRange' and abs(x.inputs[1].default_value-.612)<1e-4];assert len(q)==1;q[0].inputs[1].default_value,q[0].inputs[2].default_value=.690,.725;return m
if '돌' in PART:
    n1=n2=n3=0;seen=set()
    for o in list(O):
        if o.type!='MESH' or not o.name.split('.')[0].endswith('목조'):continue
        for me in [o.data]+lods(o.data):
            if me.name in seen or 'Pigment' not in me.color_attributes:continue
            seen.add(me.name);im=[i for i,m in enumerate(me.materials) if m and m.name=='단청 나무']
            if not im:continue
            lo,hi,cn,inv=comps(me);c=tint(me,inv,len(cn));d=np.sort(hi-lo,1);r=np.maximum(c[:,0],1e-4);g1,b1=c[:,1]/r,c[:,2]/r;st=(cn==8)&(g1>.75)&(g1<.88)&(b1>.56)&(b1<.76)&(c[:,0]>.22)&(c[:,0]<.72)&(d[:,0]>.10)&(d[:,0]<.24)&(d[:,1]>.13)&(d[:,1]<.32)&(d[:,2]<.75);jt=(cn==8)&(np.abs(c-A((.73,.67,.56))).max(1)<.03)&(d[:,2]>.7)&(d[:,1]>.4)&(d[:,0]<.2)
            if not st.any():continue
            pm=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',pm);pv=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',pv);ls=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',ls);pc=inv[pv[ls]];ok=np.isin(pm,im)
            for w,mt in((st,GR),(jt,PL)):
                if w.any():
                    if mt.name not in [m.name for m in me.materials if m]:me.materials.append(mt)
                    pm[ok&w[pc]]=[m.name if m else '' for m in me.materials].index(mt.name)
            me.polygons.foreach_set('material_index',pm);me.update();n1+=1;n2+=int(st.sum());n3+=int(jt.sum())
    assert n2>500,n2;say('돌벽 재질',n1,'메시, 돌',n2,'장, 줄눈',n3)
# ── 외소주방 옆벽·앞벽 ──
if '벽' in PART:
    o=O['외소주방 목조'];me=o.data;T=A(o.matrix_world.translation);lo,hi,cn,inv=comps(me);k=len(cn);col=tint(me,inv,k);pm=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',pm);pv=A([p.vertices[0] for p in me.polygons]);mm=np.zeros(k,int);mm[inv[pv]]=pm;mm=A([m.name for m in me.materials])[mm];d=hi-lo;L_,H_=lo+T,hi+T;done=np.zeros(k,bool);g=np.random.default_rng(48);WM=('단청 나무','회벽','화강암 v06','회벽 v47')
    def kind(i,dx):C=col[i];return '기둥' if cn[i]==16 else '회벽' if mm[i]=='회벽' else '줄눈' if C[2]>.5 and dx>1 else '돌' if C[1]>.6*C[0] and C[0]>.2 else '나무'
    def build(tag,Q,rot,base):
        """Q=[(작은 쪽, 큰 쪽, 색, 종류, 씨앗)]. 벽이 -y를 보는 자리로 돌려 놓고 만든 뒤 되돌린다"""
        st,mo,pl,wd=(K.Mesh() for _ in range(4));cnt={};zs=[q[0][1] for q in Q if q[3]=='돌'];zf=np.median(zs) if zs else 0
        for L,Hh,C,kd,sd in Q:
            D_=Hh-L;cnt[kd]=cnt.get(kd,0)+1;cx,cy=(L[0]+Hh[0])/2,(L[1]+Hh[1])/2
            if kd=='돌':j=g.uniform(-.006,.006,4);v=C.mean();q=v*A((1.10,1.02,.90))*g.uniform(.92,1.10)*(A((1.04,.98,.93)) if g.random()<.22 else 1);a=L+A((j[0]+.002,g.uniform(-.010,.006),j[2]+.002));h=Hh-A((-j[1]+.002,0,-j[3]+.002));h[1]=a[1]+.10;K.stone(st,a,h,q,sd,.013,.010,.0040,.012,skip=((1,1),))
            elif kd in('줄눈','회벽'):
                y=L[1];nx,nz=int(D_[0]/.016),int(D_[2]/.016);X,Z=np.meshgrid(np.linspace(L[0]-.13,Hh[0]+.13,nx),np.linspace(L[2],Hh[2]-.012,nz),indexing='ij');v=np.stack([X,np.full_like(X,y),Z],-1).reshape(-1,3);w=K.wn(v,sd,1.1);x=K.wn(v,sd+1,9.);ix=np.arange(nx*nz).reshape(nx,nz);f=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],-1).reshape(-1,4)
                if kd=='줄눈':v[:,1]=zf+.0125-.0030*x-.0016*K.wn(v,sd+2,30.);du=1-SM(v[:,2],base+.02,base+.34);mo.add(v,f,A((.66,.61,.52)),np.stack([0*du,.55*du,0*du],1))
                else:v[:,1]+=.0035*w+.0012*x;du=.35*(1-SM(v[:,2],L[2],L[2]+.10));pl.add(v,f,C,np.stack([.16*SM(v[:,2],L[2],Hh[2]),du,0*du],1))
            elif kd=='기둥':
                R=D_[0]/2*.985;t=np.linspace(0,2*np.pi,73)[:-1];z=np.linspace(L[2]+.085,Hh[2],150);TT,Z=np.meshgrid(t,z);w=K.wn(np.stack([np.cos(TT),np.sin(TT),Z*.22],-1),sd,.9);r=R*(1+.010*w-.012*(1-SM(Z,base+.08,base+.16)));v=np.stack([cx+r*np.cos(TT),cy+r*np.sin(TT),Z],-1);ix=np.arange(v.shape[0]*72).reshape(-1,72);jx=np.roll(ix,-1,1);f=np.stack([ix[:-1],jx[:-1],jx[1:],ix[1:]],-1).reshape(-1,4);zz=Z.ravel()-base;wd.add(v.reshape(-1,3),f,C,np.stack([.55*(1-SM(zz,.08,.62))+.10,.90*(1-SM(zz,.05,.42)),0*zz],1),np.stack([Z,R*TT,.3*R*np.cos(TT)],-1).reshape(-1,3))
                K.stone(st,(cx-R-.062,cy-R-.060,base-.03),(cx+R+.062,cy+R+.055,base+.095),A((.47,.43,.375))*g.uniform(.92,1.06),sd,.020,.012,.0045,.018)
            else:
                ax=int(np.argmax(D_));big=D_[0]>1.5 and D_[2]>1.5;v,f,N_,e_=K.block(L,Hh,.0055 if min(D_)<.06 else .009,.06 if big else .05);v=v+N_*(.0010*K.wn(v,sd,3.))[:,None];u=np.stack([v[:,2],v[:,0],v[:,1]],1) if big else np.stack([v[:,ax],v[:,(ax+1)%3],v[:,(ax+2)%3]],1);zz=v[:,2]-base;wd.add(v,f,C,np.stack([.16*e_+.42*(1-SM(zz,.05,.45))+.06,.85*(1-SM(zz,.0,.38)),0*zz],1),u)
        for m,nm,mt in((st,'돌',GR),(mo,'줄눈',PL),(pl,'회벽',PL),(wd,'목재',PA)):   # 이름에 '나무'가 들면 촬영 때 바람에 흔들린다
            if not m.v:continue
            if rot:m.v=[np.stack([v[:,1],-v[:,0],v[:,2]],1) for v in m.v]
            x=m.make(f'외소주방 {tag} {nm}',mt);[c.objects.link(q:=O.new(x.name,x)) for c in o.users_collection[:1]];q.matrix_world=o.matrix_world.copy()
        print('벽',tag,cnt,flush=True)
    def turn(L,Hh):return A((-Hh[1],L[0],L[2])),A((-L[1],Hh[0],Hh[2]))
    c=(L_+H_)/2;okm=np.isin(mm,WM)&np.isin(cn,(8,16))
    s_=okm&(np.abs(L_[:,1]-390.5)<.20)&(np.abs(c[:,1]-390.58)<.16)&(d[:,0]<3)&(H_[:,2]<3.25);base=lo[s_&(cn==16),2].min();assert s_.sum()>60;done|=s_;Q=[(lo[i],hi[i],col[i],kind(i,d[i,0]),int(9000+i)) for i in np.flatnonzero(s_)];build('남쪽 벽',Q,0,base)
    bay=[i for i in np.flatnonzero(s_&(cn==8)&(c[:,0]>106.2)&(c[:,0]<108.72))];x0,x1=106.32,108.60;kk={kind(i,d[i,0]) for i in bay};assert {'돌','줄눈','회벽','나무'}<=kk,kk
    for t,(y0,y1),bxl in(('남서 옆벽',(390.71,393.31),23.8),('북서 옆벽',(402.90,405.72),27.8)):
        i=np.flatnonzero((cn==8)&(np.abs(d[:,0]-bxl)<.06)&(d[:,1]>2.4)&(d[:,2]>2.5));assert len(i)==1,(t,i);vs=np.flatnonzero(inv==i[0])
        for v in vs:
            if me.vertices[int(v)].co.x<lo[i[0],0]+.01:me.vertices[int(v)].co.x+=.16
        fx=106.01-390.43;Q=[];sc=(y1-y0)/(x1-x0)   # 남쪽 벽 첫 칸을 그대로 옆으로 돌려 세운다
        for j in bay:
            a=A((-(y1)+(L_[j,0]-x0)*sc,L_[j,1]+fx,L_[j,2]));b=A((-(y1)+(H_[j,0]-x0)*sc,H_[j,1]+fx,H_[j,2]));Q.append((a-A((-T[1],T[0],T[2])),b-A((-T[1],T[0],T[2])),col[j],kind(j,d[j,0]),int(12000+j+int(y0))))
        cs=np.flatnonzero((cn==16)&(np.abs(c[:,0]-106.145)<.03)&(np.abs(c[:,1]-(y1+.14))<.06));Q+=[(*turn(lo[q],hi[q]),col[q],'기둥',int(13000+q)) for q in cs];done[cs]=1;build(t,Q,1,base)
    w_=okm&(np.abs(c[:,0]-106.27)<.11)&(d[:,1]<3)&(d[:,0]<.45)&(c[:,1]>394.8)&(c[:,1]<401.4)&(H_[:,2]<3.0);done|=w_;Q=[(*turn(lo[i],hi[i]),col[i],kind(i,d[i,1]),int(14000+i)) for i in np.flatnonzero(w_)];build('서쪽 벽',Q,1,base)
    drop(me,done,inv)
    for z in('먼1','먼2'):
        if z in me:del me[z]
    O['외소주방 앞벽 나무'].name='외소주방 앞벽 목재'
    say('소주방 벽',int(done.sum()),'덩어리를 바꿈')
# ── 행각 ──
def jeondol(name='전돌 v48',w=.42):
    """네모난 전돌을 깐 바닥: 장마다 색과 높이가 조금씩 다르고, 줄눈에는 흙이 끼고, 사람이 다니는 자리는 닳아 매끈하다"""
    k=S.start(name);nd,ma,mx,rg,ns,P,L=(k[i] for i in('nd','ma','mx','rg','ns','P','L'));C4=S.C4;s=nd('ShaderNodeSeparateXYZ');a,b,c,g_=ns(P,.55,4,.3),ns(P,6.,6),ns(P,42.,6),ns(P,210.,3);L.new(P,s.inputs[0])
    wob=ma('MULTIPLY',ma('SUBTRACT',ns(P,9.,3),.5),.010);x,y=(ma('DIVIDE',ma('ADD',s.outputs[i],wob),w) for i in(0,1));f=[ma('FRACT',q) for q in(x,y)];e=ma('MULTIPLY',ma('MINIMUM',*(ma('MINIMUM',q,ma('SUBTRACT',1.,q)) for q in f)),w);cc=nd('ShaderNodeCombineXYZ');L.new(ma('FLOOR',x),cc.inputs[0]);L.new(ma('FLOOR',y),cc.inputs[1]);wn=nd('ShaderNodeTexWhiteNoise',noise_dimensions='3D');L.new(cc.outputs[0],wn.inputs['Vector']);r=wn.outputs['Value'];sc=nd('ShaderNodeSeparateColor');L.new(wn.outputs['Color'],sc.inputs[0]);r2=sc.outputs[1]
    e2=ma('ADD',e,ma('MULTIPLY',ma('SUBTRACT',c,.5),.010));jo=rg(e2,.0030,.0085,1,0);ed=rg(e2,.006,.030,1,0);col=mx('MIX',r,C4((.118,.114,.108)),C4((.215,.206,.192)));col=mx('MIX',ma('MULTIPLY',rg(r2,.86,.92,0,1),.40),col,C4((.200,.150,.115)));col=k['vm']('SCALE',col,ma('MULTIPLY',ma('MULTIPLY',rg(b,.3,.7,.80,1.14),rg(c,.3,.7,.86,1.12)),rg(a,.3,.7,.86,1.10)))
    col=mx('MIX',ma('MULTIPLY',ed,.22),col,C4((.27,.25,.22)));pit=rg(c,.66,.72,0,1);col=mx('MIX',ma('MULTIPLY',pit,.45),col,C4((.055,.050,.045)));col=mx('MIX',ma('MULTIPLY',rg(a,.48,.70,0,1),.30),col,C4((.30,.255,.19)));col=mx('MIX',ma('MULTIPLY',jo,.92),col,C4((.300,.262,.205)))
    k['set']('Base Color',col);k['set']('Roughness',ma('ADD',ma('ADD',rg(b,.3,.7,.56,.74),ma('MULTIPLY',jo,.20)),ma('MULTIPLY',ma('SUBTRACT',r2,.5),.08)));k['set']('Specular IOR Level',.34);h=ma('ADD',ma('ADD',ma('MULTIPLY',jo,-1.6),ma('MULTIPLY',ed,-.18)),ma('ADD',ma('MULTIPLY',r,.42),ma('ADD',ma('MULTIPLY',c,.30),ma('ADD',ma('MULTIPLY',g_,.10),ma('MULTIPLY',pit,-.30)))));k['set']('Normal',k['bump'](h,.80,.0065));V38.finish(k['m'],k['p'].outputs[0]);return k['m']
if '행각' in PART:
    o=O['행각 목조'];me=o.data;lo,hi,cn,inv=comps(me);d=hi-lo;c=(lo+hi)/2;p=(cn==24)&(np.abs(d[:,0]-.39)<.02)&(d[:,2]>3.3)&(d[:,2]<3.7);z=(cn==24)&(np.abs(d[:,0]-.58)<.02)&(np.abs(d[:,2]-.16)<.02);assert p.sum()==z.sum()==552,(p.sum(),z.sum());FL=float(np.median(lo[p,2]));HT=float(np.median(d[p,2]));CP=tint(me,inv,len(cn))[p][0]
    BS=[]
    for i in range(3):   # 네모 받침 위에 둥근 주좌를 깎아 올린 주춧돌
        b=V((-.40,-.40,-.05),(.40,.40,.19),.0075,'b3aa9c',seed=4800+i);b.add(bx((0,0,.0),(.335-.006*i,.335,.044),.012)).add(lat([(0,.0),(.300,.0),(.296,.060),(.270,.100),(.252,.142),(.244,.150),(0,.150)]),None,.012);b.wob(.13,.0050).wob(.030,.0022);m=J8.bake(b,f'행각 주춧돌 v48 {i}',GR);a=np.ones((len(m.vertices),4),'f');a[:,:3]=A((.47,.43,.375))*(.94+.07*i);m.color_attributes['Pigment'].data.foreach_set('color',a.ravel());BS.append(lod(m,.12,.02))
    CO=[];PC=fewer()
    for i in range(4):
        R=.195;t=np.linspace(0,2*np.pi,73)[:-1];zz=np.linspace(.130,HT,170);TT,Z=np.meshgrid(t,zz);w=K.wn(np.stack([np.cos(TT),np.sin(TT),Z*.22],-1),480+i,.9);r=R*(1+.008*w);v=np.stack([r*np.cos(TT),r*np.sin(TT),Z],-1);ix=np.arange(v.shape[0]*72).reshape(-1,72);jx=np.roll(ix,-1,1);f=np.stack([ix[:-1],jx[:-1],jx[1:],ix[1:]],-1).reshape(-1,4);q=Z.ravel()-.13;m=K.Mesh();m.add(v.reshape(-1,3),f,CP,np.stack([.36*(1-SM(q,.03,.55))+.05,.60*(1-SM(q,.0,.36)),0*q],1),np.stack([Z+i*4.1,R*TT,.3*R*np.cos(TT)],-1).reshape(-1,3));CO.append(lod(m.make(f'행각 기둥 v48 {i}',PC),.16,.03))
    g=np.random.default_rng(4848);n=0
    for i in np.flatnonzero(p):
        n+=1;T=Matrix.Translation((c[i,0],c[i,1],FL));put(f'행각 기둥 {n:03d}',CO[g.integers(4)],o.matrix_world@T@Matrix.Rotation(g.uniform(0,6.28),4,'Z'),o.users_collection);put(f'행각 주춧돌 {n:03d}',BS[g.integers(3)],o.matrix_world@T@Matrix.Rotation(math.pi/2*g.integers(4)+g.normal(0,.012),4,'Z'),o.users_collection)
    P0=A([(c[i,0],c[i,1],FL) for i in np.flatnonzero(p)]);drop(me,p|z,inv)
    for l in lods(me):
        a,b_,c2,i2=comps(l);ce=(a+b_)/2;h=b_-a;w=(h[:,0]<.62)&(h[:,1]<.62)&((h[:,2]>3.2)|(b_[:,2]<FL+.25))&(a[:,2]>FL-.1)
        if w.any():print('가벼운 행각에서 덜어 냄',l.name,int(w.sum()));drop(l,w,i2)
        for i,m in enumerate(l.materials):
            if m and m.name=='회벽':l.materials[i]=PL
    for i,m in enumerate(me.materials):
        if m and m.name=='회벽':me.materials[i]=PL
    JD=jeondol()
    for q in [O['행각 기단'].data]+lods(O['행각 기단'].data):
        for i,m in enumerate(q.materials):
            if m and m.name=='전돌 바닥':q.materials[i]=JD
    say('행각 기둥·주춧돌',n)
# ── 용 뒤편 숲 ──
if '숲' in PART:
    C0=A((-92.57,820.21));TD=O['북악산 · 실제 지형'];me=TD.data;bv=BVHTree.FromObject(TD,bpy.context.evaluated_depsgraph_get());Wi=TD.matrix_world.inverted();g=np.random.default_rng(4842)
    KN=[M[f'솔 v45 {i}'] for i in range(4)]+[M['느티 v45'],M['느티.001 v45'],M['느티.002 v45'],M['단풍 v45'],M['단풍.001 v45']];pw=A([.15]*4+[.11,.11,.08,.06,.04]);pw/=pw.sum()
    X,Y=np.meshgrid(np.arange(-330,-40,6.6),np.arange(862,1130,6.6));q=np.c_[X.ravel(),Y.ravel()]+g.uniform(-2.6,2.6,(X.size,2));u=q-C0;r=np.hypot(*u.T);an=np.degrees(np.arctan2(u[:,0],u[:,1]));q=q[(r>62)&(r<330)&(an>-50)&(an<0)]
    B=[]
    for o in O:   # 건물이나 길 위에는 심지 않는다
        if o.type!='MESH' or o is TD or re.search('숲|지형|강|하늘',o.name) or o.hide_render:continue
        w=A([o.matrix_world@Vector(v) for v in o.bound_box]);a,b=w.min(0),w.max(0)
        if (b-a)[:2].max()<140 and b[0]>-340 and a[0]<-30 and b[1]>850 and a[1]<1140:B.append((a[0]-4.5,b[0]+4.5,a[1]-4.5,b[1]+4.5))
    if B:B=A(B);q=q[~((q[:,None,0]>B[None,:,0])&(q[:,None,0]<B[None,:,1])&(q[:,None,1]>B[None,:,2])&(q[:,None,1]<B[None,:,3])).any(1)]
    cl=O['구운 숲 청와대 숲'].users_collection;n=0;mt=TD.matrix_world;PT=[]
    for x,y in q:
        h=bv.ray_cast(Wi@Vector((x,y,900.)),(Wi.to_3x3()@Vector((0,0,-1))).normalized())
        if h[0] is None:continue
        z=(mt@h[0]).z;s=g.uniform(.80,1.30);n+=1;i=g.choice(len(KN),p=pw);put(f'뒷산 숲 {n:04d}',KN[i],Matrix.Translation((x,y,z-.12))@Matrix.Rotation(g.uniform(0,6.28),4,'Z')@Matrix.Diagonal((s*g.uniform(.92,1.08),s,s*g.uniform(.92,1.15),1)),cl);PT.append((x,y))
    assert 250<n<2200,n;f=O['구운 숲 청와대 숲'];lo,hi,cn,inv=comps(f.data);c=(lo+hi)/2;W4=A(f.matrix_world);c=c@W4[:3,:3].T+W4[:3,3];PT=A(PT);near=np.zeros(len(cn),bool)
    for i in range(0,len(c),4000):near[i:i+4000]=np.hypot(c[i:i+4000,None,0]-PT[None,:,0],c[i:i+4000,None,1]-PT[None,:,1]).min(1)<7.
    if near.any():drop(f.data,near,inv)
    say('뒷산 나무',n,'그루, 비킨 건물',len(B),'옛 잎 뭉치',int(near.sum()))
# ── 밤하늘 ──
if '하늘' in PART:
    for t in('저녁','노을'):   # 촬영 스크립트는 '하늘42_○○.exr'이라는 이름으로 찾는다. 그 이름에 새 그림을 물려 둔다
        f=D.parent/'텍스처'/'실사'/f'하늘48_{t}.exr';assert f.exists(),f;nm=f'하늘42_{t}.exr';i=bpy.data.images.get(nm) or bpy.data.images.load(str(f));i.name=nm;i.filepath=f'//텍스처/실사/하늘48_{t}.exr';i.use_fake_user=True;assert i.name==nm
    say('하늘')
bpy.context.view_layer.update();say('v48 준비')
if not TEST:bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True);print('저장',out,round(time.time()-t0),'초',flush=True)
