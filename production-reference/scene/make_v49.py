"""v48 세트를 열어 천(염색 천, 저고리, 방석, 청사초롱, 놀잇배 차일, 볕에 말리는 글씨)을 고치고 v49로 저장한다. v48은 건드리지 않는다.
실행: blender -b 경복궁_세트_v48.blend -P make_v49.py -- 저장할.blend   (먼저 python3 seohwa_v49.py로 글씨와 그림을 그려 둔다)
저장 없이 이어서 촬영 시험만 할 때: V49_TEST=1. PART=명주,저고리,초롱,차일,서화 가운데 골라 일부만 돌릴 수 있다"""
import bpy,bmesh,sys,os,pathlib,time,re,types,random
import numpy as np
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import cheon_v49 as T,sopum_mat_v46 as S
TEST=bool(os.environ.get('V49_TEST'));out=None if TEST else sys.argv[sys.argv.index('--')+1];assert TEST or (out.endswith('.blend') and not pathlib.Path(out).exists()),'저장할 이름이 없거나 이미 있는 파일'
t0=time.time();M,MT,O,A=bpy.data.meshes,bpy.data.materials,bpy.data.objects,np.asarray;PART=os.environ.get('PART','명주,저고리,초롱,차일,서화').split(',');say=lambda *a:print('v49',*a,round(time.time()-t0,1),'초',flush=True)
H={};src=(D/'make_v48.py').read_text();a,b=src.index('def comps(me)'),src.index('# ── 잡상 ──');exec(src[a:b],dict(np=np,bpy=bpy,bmesh=bmesh,M=M,O=O,MT=MT,A=A),H);globals().update(H)   # 덩어리 나누기·덜기·가벼운 메시 도구는 v48 것을 그대로 쓴다
for f in H.values():
    if isinstance(f,types.FunctionType):f.__globals__.update(H)
if '명주' in PART:
    new,old=T.silk(),MT['명주 v46'];n=0
    for me in M:
        for i,m in enumerate(me.materials):
            if m==old:me.materials[i]=new;n+=1
    say('명주',n)
if '저고리' in PART:
    s=(D/'sopum_v46.py').read_text();k='w=w*.75-.9*np.exp(-(cr/.055)**2)';assert s.count(k)==1;s=s.replace(k,'w=F49(p,seed,wn)*(.95 if seed in(10,12) else .42)');z='Z=z0+(h*(.80+.20*np.sin(pi*t))+wr*w)*r';assert s.count(z)==1;Q=types.ModuleType('sopum49');Q.__file__=str(D/'sopum_v46.py');Q.F49=T.folds;exec(compile(s,'sopum49','exec'),Q.__dict__)
    o=O['바느질 천'];old=o.data;bags=[S.Bag() for _ in range(6)];Q.sewing(*bags);me=bags[0].make('바느질 천 v49',MT.get('명주 v49') or MT['명주 v46'],None,link=False);lo=lambda m:A([v.co[:] for v in m.vertices]).min(0).round(2).tolist();print('저고리 자리',lo(old),lo(me),len(old.polygons),len(me.polygons));me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));o.data=me;say('저고리')
if '초롱' in PART:
    G=T.gauze();tot=0
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH' and '등 비단' in [m.name for m in o.data.materials if m] and o.name!='연등']:
        me=o.data;lo,hi,cn,inv=comps(me);tri=np.flatnonzero((cn==3)&(hi[:,2]-lo[:,2]<.03));L=[];K_=np.zeros(len(cn),bool)
        if not len(tri):continue
        c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3)[np.isin(inv,tri)];q,ct=np.unique(c.round(3),axis=0,return_counts=True)
        for x,y,z in q[ct>=50]:
            z-=.012;w=(np.hypot((lo[:,0]+hi[:,0])/2-x,(lo[:,1]+hi[:,1])/2-y)<.17)&(hi[:,2]<z+.02)&np.isin(cn,(3,112));K_|=w;h=z-lo[w][:,2].min();r=(hi[w][:,0]-lo[w][:,0]).max()/2;L.append((float(x),float(y),float(z),int(abs(x*31+y*17))%9973,float(min(h,1.2))*.985,.135*float(np.clip(r/.150,.6,1.4))))
        if not L:continue
        new=T.lamps(me.name+' v49',L,G);one=len(new.polygons)
        if (~K_).any():   # 초롱 말고 함께 들어 있던 조각(문 등 술, 매듭)은 남긴다
            drop(me,K_,inv);a_=O.new('임시a',new);b_=O.new('임시b',me);[bpy.context.scene.collection.objects.link(x) for x in(a_,b_)];bpy.context.view_layer.update()
            with bpy.context.temp_override(active_object=a_,selected_objects=[a_,b_],selected_editable_objects=[a_,b_],object=a_):bpy.ops.object.join()
            new=a_.data;O.remove(a_)
        o.data=lod(new,.30,.08);tot+=len(L);print('초롱',o.name,len(L),one,[round(v,2) for v in L[0][2:]])
    say('초롱',tot)
if '차일' in PART:
    m=T.awning();me=O['놀잇배 차일'].data;[me.materials.__setitem__(i,m) for i,x in enumerate(me.materials) if x and x.name=='깃발 비단'];say('차일',[x.name for x in me.materials],len(me.polygons))
if '서화' in PART:
    o=O['춘방 책과 서화'];me=o.data;lo,hi,cn,inv=comps(me);sh=np.flatnonzero((cn==45)&(hi[:,2]-lo[:,2]>.9));c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3).astype(float);bad=np.zeros(len(cn),bool);N=['글씨1','난초1','매화1','글씨2','난초2','매화2'];MM=[T.picture(n) for n in N];B=[S.Bag() for _ in N];rows=[];wd=O['춘방 나무 살림'];wl,wh,wc,wi=comps(wd.data);wt=tint(wd.data,wi,len(wc));wb=np.zeros(len(wc),bool);UV=[[] for _ in N];RC=[]
    for s in sh:   # 그림 종류는 붙어 있던 획으로 알아본다
        k=((lo>=lo[s]-.05)&(hi<=hi[s]+.05)).all(1);k[s]=True;bad|=k;g=c[inv==s].reshape(9,5,3);rows.append((g,int(k.sum())))
        w=((wl>=lo[s]-.07)&(wh<=hi[s]+.07)).all(1)&(wh[:,2]-wl[:,2]<.06)&(wc<=40);wb|=w;RC.append(wt[w].mean(0) if w.any() else S.lin('6a4a2c'))
    drop(me,bad,inv);drop(wd.data,wb,wi);print('서화',len(rows),'장, 획',int(bad.sum()),'봉',int(wb.sum()));rod=S.Bag();sm=lambda q,n:np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(q)),q[...,i].reshape(len(q),-1)[:,j]) for i in range(3) for j in range(1)],-1)
    ids=[];cnt={0:0,1:0,2:0}
    for q,(g,ns_) in enumerate(rows):
        t=q%3;j=t+3*(cnt[t]%2);cnt[t]+=1;ids.append(N[j]);b=B[j];nu,nv=26,66;r=random.Random(q*7+3);uu,vv=np.linspace(0,1,nu),np.linspace(0,1,nv)
        G1=np.stack([np.stack([np.interp(uu,np.linspace(0,1,5),g[v,:,i]) for i in range(3)],-1) for v in range(9)]);X=np.stack([np.stack([np.interp(vv,np.linspace(0,1,9),G1[:,u,i]) for i in range(3)],-1) for u in range(nu)],1);d=g[0,4]-g[0,0];W=np.linalg.norm(d);d/=W;nr=np.cross(d,(0,0,1.));Hh=g[0,0,2]-g[8,0,2];U_,V_=uu[None],vv[:,None];ph=r.uniform(0,6);am=np.sin(np.pi*np.clip(V_,0,1))**.7
        rip=.010*np.sin(7.*U_+ph+1.5*V_)*(.3+V_)+.006*np.sin(15.*U_+2*ph+2.*np.sin(3*V_))*am+.016*np.sin(3.4*V_+ph)*V_+.012*(np.abs(U_-.5)*2)**4*np.sin(5*V_+ph)*am;X=X+nr*rip[...,None];X[...,2]+=.004*np.sin(9*U_+ph)*V_
        b.grid(X,(1.,1.,1.),(.2,.5,.3,0),u=np.stack([U_*W*np.ones_like(V_)+q*1.3,V_*Hh*np.ones_like(U_),0*V_*U_],-1));UV[j].append(np.stack(np.broadcast_arrays(U_,1-V_),-1).reshape(-1,2))
        for e,(vi,rr) in enumerate(((0,.0085),(-1,.0125))):   # 위아래 족자봉: 천에 붙어 함께 흔들린다
            p=X[vi]+(0,0,(0,.0105)[e]);ax=(p[-1]-p[0])/np.linalg.norm(p[-1]-p[0]);L0=np.linspace(-.022,1.022,14)[:,None]*np.linalg.norm(p[-1]-p[0])*ax+p[0];th=np.linspace(0,np.pi*2,13)[:-1];n2=np.cross(ax,(0,0,1.));n2/=np.linalg.norm(n2);n3=np.cross(n2,ax);pr=np.r_[.05,1.25,1.3,np.ones(8),1.3,1.25,.05]*rr;rod.grid(L0[:,None]+pr[:,None,None]*(np.cos(th)[None,:,None]*n2+np.sin(th)[None,:,None]*n3),RC[q]*.8,(.35,.35,0,0),wrap=True)
    v=[];f=[];cc=[];at=[];uv=[];mi=[];uvs=[];base=0
    for j,b in enumerate(B+[rod]):
        if not b.n:continue
        a_=b.arr();v.append(a_[0]);f.append(a_[1]+base);cc.append(a_[2]);at.append(a_[3]);uv.append(a_[4]);mi.append(np.full(len(a_[1]),j));uvs.append(np.concatenate(UV[j]) if j<len(B) else np.zeros((len(a_[0]),2)));base+=len(a_[0])
    v,f,cc,at,uv,mi,uvs=(np.concatenate(x) for x in(v,f,cc,at,uv,mi,uvs));n=T.mesh('춘방 널은 글씨',v,f,cc,uv,MM[0],'자리46');n.materials.clear();[n.materials.append(m) for m in MM+[MT['마른 나무 v46'] if MT.get('마른 나무 v46') else MT['단청 나무']]];n.polygons.foreach_set('material_index',mi.astype('i'));n.color_attributes.new('결46','FLOAT_COLOR','POINT').data.foreach_set('color',at.astype('f').ravel());l=np.empty(len(n.loops),'i');n.loops.foreach_get('vertex_index',l);n.uv_layers.new(name='UV서화').data.foreach_set('uv',uvs[l].astype('f').ravel());n.update();put('춘방 널은 글씨',n,o.matrix_world,o.users_collection);say('서화',len(rows),ids[:7])
bpy.context.view_layer.update();say('준비')
if not TEST:bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True);print('저장',out,round(time.time()-t0),'초',flush=True)
