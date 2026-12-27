"""v38 실시간: 멀리 있는 것은 가벼운 모양으로 바꾸고, 화면에 안 드는 풀과 작은 물건은 그리지 않는다.
build()  세트에 한 번: 먼 모양(LOD) 메시를 만들고 풀 심기 노드에 거리 자르기를 단다.
view(카메라)  컷마다 한 번(카메라가 10m 넘게 움직였을 때도): 그 자리에 맞게 켜고 끈다. EEVEE와 Cycles 모두 같다."""
import bpy,re,time
import numpy as np
from mathutils import Vector
TREE=re.compile('나뭇잎');CEN='풀 중심'
# 흩뿌린 것마다 보이는 거리(m)와 남기는 비율. 잔디결은 가까이·중간·멀리 세 겹
SCAT={'잔디결':(38,.55),'풀':(55,.8),'잔돌':(32,.9)}
def arr(me,a,k,t,n):
    v=np.empty(n,t);getattr(me,a).foreach_get(k,v);return v
def labels(nv,e):
    """이어진 조각 번호"""
    lab=np.arange(nv)
    for _ in range(300):
        a=lab[e];m=a.min(1);new=lab.copy();np.minimum.at(new,e[:,0],m);np.minimum.at(new,e[:,1],m);new=new[new]
        if (new==lab).all():break
        lab=new
    return lab
def subset(me,name,keep,grow,leafmat=None):
    """조각(잎) 가운데 keep 비율만 남기고 grow배 키운다. leafmat이 있으면 그 재질만 솎고 나머지는 줄인다"""
    nv=len(me.vertices);co=arr(me,'vertices','co','f',nv*3).reshape(-1,3);e=arr(me,'edges','vertices','i',len(me.edges)*2).reshape(-1,2);lab=labels(nv,e);u,inv=np.unique(lab,return_inverse=True);cnt=np.bincount(inv);cen=np.stack([np.bincount(inv,co[:,i])/cnt for i in range(3)],1)
    lt=arr(me,'polygons','loop_total','i',len(me.polygons));ls=arr(me,'polygons','loop_start','i',len(me.polygons));vi=arr(me,'loops','vertex_index','i',len(me.loops));mi=arr(me,'polygons','material_index','i',len(me.polygons));pv=inv[vi[ls]];leaf=np.zeros(len(u),bool)
    leaf[pv[mi==leafmat] if leafmat is not None else pv]=True;r=np.random.default_rng(5).random(len(u));ok=~leaf|(r<keep);c2=co.copy();L=leaf[inv];c2[L]=cen[inv[L]]+(co[L]-cen[inv[L]])*grow
    P=np.flatnonzero(ok[pv]);vk=ok[inv];ix=np.cumsum(vk)-1;nl=lt[P];tot=nl.sum();st=np.concatenate([[0],np.cumsum(nl)[:-1]]);li=np.repeat(ls[P]-st,nl)+np.arange(tot)
    m=bpy.data.meshes.new(name);m.vertices.add(int(vk.sum()));m.vertices.foreach_set('co',c2[vk].astype('f').ravel());m.loops.add(int(tot));m.loops.foreach_set('vertex_index',ix[vi[li]].astype('i'));m.polygons.add(len(P));m.polygons.foreach_set('loop_start',st.astype('i'))
    [m.materials.append(x) for x in me.materials];m.polygons.foreach_set('material_index',mi[P]);sh=np.zeros(len(me.polygons),bool);me.polygons.foreach_get('use_smooth',sh);m.polygons.foreach_set('use_smooth',sh[P]);m.update(calc_edges=True)
    q=me.color_attributes.get('Pigment')
    if q:
        w=np.empty(len(q.data)*4,'f');q.data.foreach_get('color',w);w=w.reshape(-1,4);w=w[vk] if q.domain=='POINT' else w[li];m.color_attributes.new('Pigment',q.data_type,q.domain).data.foreach_set('color',w.ravel())
    return m
def tris(me):return len(me.loops)-2*len(me.polygons)
def tidy(me):
    """면이 쓰지 않는 점을 버린다. 줄이기 모디파이어가 남긴 점이 파일과 메모리를 몇 배로 키운다"""
    nv=len(me.vertices);u=np.zeros(nv,bool)
    if not nv or not me.polygons:return 0
    vi=arr(me,'loops','vertex_index','i',len(me.loops));u[vi]=True;k=nv-int(u.sum())
    if k<nv*.05:return 0
    import bmesh
    if nv<3e6:
        b=bmesh.new();b.from_mesh(me);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');b.to_mesh(me);b.free()
    else:   # 구운 숲: 삼각형뿐이라 바로 다시 짠다
        co=arr(me,'vertices','co','f',nv*3).reshape(-1,3)[u];q=me.color_attributes['Pigment'];c=np.empty(nv*4,'f');q.data.foreach_get('color',c);c=c.reshape(-1,4)[u];ix=np.cumsum(u)-1;f=len(me.polygons);mi=arr(me,'polygons','material_index','i',f);mt=list(me.materials);me.clear_geometry();me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(f*3);me.loops.foreach_set('vertex_index',ix[vi].astype('i'));me.polygons.add(f);me.polygons.foreach_set('loop_start',np.arange(0,f*3,3,'i'));me.polygons.foreach_set('material_index',mi);me.update(calc_edges=True)
        a=me.color_attributes.get('Pigment');a and me.color_attributes.remove(a);me.color_attributes.new('Pigment','BYTE_COLOR','POINT').data.foreach_set('color',c.ravel())
    return k
def deci(me,name,ratio):
    q=bpy.data.scenes.get('줄임 작업') or bpy.data.scenes.new('줄임 작업');o=bpy.data.objects.new('줄임',me);q.collection.objects.link(o);d=o.modifiers.new('줄임','DECIMATE');d.ratio=ratio;v=q.view_layers[0];v.update();m=bpy.data.meshes.new_from_object(o.evaluated_get(v.depsgraph));m.name=name;bpy.data.objects.remove(o);tidy(m);return m   # 빈 장면에서 줄여야 큰 세트를 매번 다시 계산하지 않는다
def lods():
    U={}
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data and not o.modifiers and '먼' not in o:U.setdefault(o.data,[]).append(o)
    n=a=b=0;t=time.time()
    for me,L in list(U.items()):
        T=tris(me);tree=any(m and TREE.search(m.name) for m in me.materials);size=max(max(o.dimensions) for o in L)
        if T<2600 or size>30 and T<20000 or '먼1' in me or re.search('지형|구운 숲|북악|인왕',me.name) or any('·먼' in o.data.name for o in L):continue
        if tree and T>6000:
            k=next(i for i,m in enumerate(me.materials) if m and TREE.search(m.name));m1=subset(me,me.name[:50]+' ·먼1',.30,1.75,k);m2=subset(me,me.name[:50]+' ·먼2',.075,3.3,k);tr=len(m2.polygons)
            if tris(m2)>14000:m2=deci(m2,me.name[:50]+' ·먼2',max(.25,9000/tris(m2)))
        elif size>30:m1=deci(me,me.name[:50]+' ·먼1',.28);m2=deci(me,me.name[:50]+' ·먼2',.07)
        else:m1=deci(me,me.name[:50]+' ·먼1',max(.12,min(.4,2400/T)));m2=deci(me,me.name[:50]+' ·먼2',max(.02,min(.15,420/T)))
        me['먼1']=m1.name;me['먼2']=m2.name;m1.use_fake_user=m2.use_fake_user=True;n+=1;a+=T*len(L);b+=tris(m2)*len(L)
    print('먼 모양',n,'종  원래',a//1000,'k → 가장 먼 모양',b//1000,'k 삼각형',round(time.time()-t),'초',flush=True)
def scat():
    """풀 심기 노드: 중심에서 먼 점을 미리 버린다. 숲은 가벼운 나무로 바꾸고 한 덩어리로 굳힌다"""
    c=bpy.data.objects.get(CEN) or bpy.data.objects.new(CEN,None);c.name not in bpy.context.scene.collection.objects and bpy.context.scene.collection.objects.link(c);c.empty_display_size=2;done=set();far=bpy.data.collections.get('원형 먼 숲')
    for g in list(bpy.data.node_groups):
        if g.bl_idname!='GeometryNodeTree':continue
        N,L=g.nodes,g.links;p=next((x for x in N if x.bl_idname=='GeometryNodeMeshToPoints'),None);ci=next((x for x in N if x.bl_idname=='GeometryNodeCollectionInfo'),None);ip=next((x for x in N if x.bl_idname=='GeometryNodeInstanceOnPoints'),None)
        if not(p and ci and ip) or N.get('자르기'):continue
        k=ci.inputs['Collection'].default_value;k=k.name if k else '';kind=next((x for x in('잔디결','잔돌','풀') if x in k),None)
        if '숲' in k:
            if not far:
                far=bpy.data.collections.new('원형 먼 숲');src=bpy.data.collections['원형 숲']
                for o in src.objects:q=bpy.data.objects.new(o.name+' 먼',deci(o.data,o.data.name+' 먼',.024));far.objects.link(q)
                src_ex=bpy.context.view_layer.layer_collection.children.get('원형 숲');bpy.context.scene.collection.children.link(far);lc=bpy.context.view_layer.layer_collection.children['원형 먼 숲']
                for o in far.objects:o.hide_render=o.hide_viewport=False;o.location=next(x for x in src.objects if o.name.startswith(x.name)).location+Vector((0,0,-4000))
            ci.inputs['Collection'].default_value=far;out=next(x for x in N if x.bl_idname=='NodeGroupOutput');r=N.new('GeometryNodeRealizeInstances');r.name='자르기';s=out.inputs[0].links[0].from_socket;L.new(s,r.inputs[0]);L.new(r.outputs[0],out.inputs[0]);print('숲',g.name,sum(tris(o.data) for o in far.objects));continue
        if not kind:print('건너뜀',g.name,k);continue
        R,keep=SCAT[kind];oi=N.new('GeometryNodeObjectInfo');oi.transform_space='ORIGINAL';oi.inputs[0].default_value=c;so=N.new('GeometryNodeSelfObject');s2=N.new('GeometryNodeObjectInfo');s2.transform_space='ORIGINAL';L.new(so.outputs[0],s2.inputs[0]);ps=N.new('GeometryNodeInputPosition');ad=N.new('ShaderNodeVectorMath');ad.operation='ADD';L.new(ps.outputs[0],ad.inputs[0]);L.new(s2.outputs['Location'],ad.inputs[1]);fl=N.new('ShaderNodeVectorMath');fl.operation='SUBTRACT';L.new(ad.outputs[0],fl.inputs[0]);L.new(oi.outputs['Location'],fl.inputs[1]);ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L.new(fl.outputs[0],ln.inputs[0])
        rv=N.new('FunctionNodeRandomValue');rv.data_type='FLOAT';dv=N.new('ShaderNodeMapRange');dv.interpolation_type='LINEAR';L.new(ln.outputs['Value'],dv.inputs[0]);dv.inputs[1].default_value=R*.18;dv.inputs[2].default_value=R;dv.inputs[3].default_value=keep;dv.inputs[4].default_value=.0
        lt=N.new('FunctionNodeCompare');lt.data_type='FLOAT';lt.operation='LESS_THAN';lt.name='자르기';L.new(rv.outputs[0],lt.inputs[0]);L.new(dv.outputs[0],lt.inputs[1]);L.new(lt.outputs[0],p.inputs['Selection']);done.add(g.name)
    print('거리 자르기',len(done),flush=True)
def forest(keep=.55,grow=1.3,goal=44):
    """산의 숲을 자리·모양·물감 색만 가진 가벼운 메시로 굽는다. 노드로 굳히면 딸린 속성 때문에 17GB를 쓴다"""
    bpy.context.view_layer.update();J=[(o,m) for o in bpy.data.objects for m in o.modifiers if m.type=='NODES' and '숲' in m.node_group.name and '박물관' not in m.node_group.name]
    for g in {m.node_group for o,m in J}:
        r=g.nodes.get('자르기')
        if r and r.bl_idname=='GeometryNodeRealizeInstances':g.links.new(r.inputs[0].links[0].from_socket,next(x for x in g.nodes if x.bl_idname=='NodeGroupOutput').inputs[0]);g.nodes.remove(r)
    dg=bpy.context.evaluated_depsgraph_get();X={}
    for i in dg.object_instances:
        if i.is_instance and i.parent and any(i.parent.original==o for o,m in J):X.setdefault(i.parent.original.name,{}).setdefault(i.instance_object.original.data.name,[]).append(np.array(i.matrix_world))
    rng=np.random.default_rng(8);low={}
    for o,m in J:
        if o.name not in X:print('숲 없음',o.name);continue
        V,F,C,MI=[],[],[],[];nv=0;mats=[]
        for dn,ML in X[o.name].items():
            if dn not in low:
                src=bpy.data.meshes[dn];q=deci(src,'숲 작은 '+dn[:30],min(1,goal/tris(src))) if tris(src)>goal else src;t=[tuple(p.vertices) for p in q.polygons];tri=[(p[0],p[k],p[k+1]) for p in t for k in range(1,len(p)-1)];mi=[p.material_index for p in q.polygons for k in range(1,len(p.vertices)-1)];co=np.array([v.co for v in q.vertices],'f');ca=q.color_attributes.get('Pigment');col=np.full((len(co),4),.5,'f')
                if ca:
                    for lp in q.loops:col[lp.vertex_index]=ca.data[lp.index if ca.domain=='CORNER' else lp.vertex_index].color
                low[dn]=(co,np.array(tri,'i'),np.array(mi,'i'),col,list(q.materials))
            co,tri,mi,col,mt=low[dn];A=np.array(ML,'f');A=A[rng.random(len(A))<keep];k=len(A)
            if not k:continue
            for x in mt:x in mats or mats.append(x)
            w=np.einsum('kij,vj->kvi',A[:,:3,:3],co*grow)+A[:,None,:3,3];V.append(w.reshape(-1,3));F.append((tri[None]+np.arange(k)[:,None,None]*len(co)+nv).reshape(-1,3));C.append(np.tile(col,(k,1)));MI.append(np.tile(np.array([mats.index(x) for x in mt],'i')[mi],k));nv+=k*len(co)
        V=np.concatenate(V).astype('f');F=np.concatenate(F).astype('i');n=len(F);me=bpy.data.meshes.new('구운 숲');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(n*3);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,'i'));[me.materials.append(x) for x in mats];me.polygons.foreach_set('material_index',np.concatenate(MI));me.update(calc_edges=True);me.color_attributes.new('Pigment','BYTE_COLOR','POINT').data.foreach_set('color',np.concatenate(C).ravel());b=bpy.data.objects.new('구운 숲 '+o.name,me);o.users_collection[0].objects.link(b)
        base=len(o.evaluated_get(dg).data.polygons);m.show_viewport=m.show_render=False
        if base==0 or base!=len(o.data.polygons):o.hide_viewport=o.hide_render=True
        print('구운 숲',o.name,'삼각형',n//1000,'k 원래 면',base,len(o.data.polygons),flush=True)
def slim():
    """잔디결 한 포기 4,600삼각형 → 잎을 솎고 넓혀 약 1,000"""
    for n in('원형 잔디결',):
        for o in bpy.data.collections[n].objects:
            if tris(o.data)>2000:o.data['원래']=1;o.data=subset(o.data,o.data.name+' 솎음',.22,1.0)
def build():
    slim();lods();scat();forest();q=bpy.data.scenes.get('줄임 작업')
    if q:bpy.data.scenes.remove(q)
def prep():
    """view()가 쓰는 자리·크기 표를 한 번만 만든다"""
    O=[o for o in bpy.data.objects if o.type=='MESH' and o.data and not o.hide_render and not o.modifiers and not any(c.name.startswith('원형') for c in o.users_collection)];C=np.array([sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8 for o in O]);S=np.array([(o.matrix_world.to_3x3()@o.dimensions.__class__([o.dimensions[i]/(o.scale[i] or 1) for i in range(3)])).length if 0 else o.dimensions.length for o in O])
    base=[o.data if not o.data.get('원본') else o.data for o in O];return O,C,S,base
T_=None;G_=None
def grove(cam,q,on):
    """흩어 심은 나무: 원형마다 카메라에서 가장 가까운 한 그루까지의 거리로 모양을 고른다"""
    global G_
    if G_ is None:
        P={}
        for i in bpy.context.evaluated_depsgraph_get().object_instances:
            if i.is_instance and i.object.type=='MESH':
                o=i.instance_object.original
                if '먼1' in o.data and any(m and TREE.search(m.name) for m in o.data.materials):P.setdefault(o.name,[]).append(tuple(i.matrix_world.translation))
        G_=[(bpy.data.objects[k],bpy.data.objects[k].data,np.array(v)) for k,v in P.items()]
    p=np.array(cam.matrix_world.translation)
    for o,me,X in G_:
        d=np.linalg.norm(X-p,axis=1).min()/q/(cam.data.lens/35);w=me if not on or d<7 else bpy.data.meshes[me['먼1'] if d<45 else me['먼2']]
        if o.data!=w:o.data=w
def view(cam,q=1.,cull=.0045,cone=False,on=True):
    """q를 키우면 더 멀리까지 원래 모양을 쓴다(본 렌더 2~3, 실시간 1). on=False면 모두 되돌린다"""
    global T_
    if T_ is None:T_=prep()
    O,C,S,base=T_;grove(cam,q,on);M=cam.matrix_world;p=np.array(M.translation);f=cam.data.lens/24.;d=np.maximum(np.linalg.norm(C-p,axis=1)-S*.5,.1);k=d/np.maximum(S,.05)/(f*q);D=bpy.data.meshes;n=[0,0,0,0]
    fw=-np.array(M.col[2][:3]);v=C-p;ang=v@fw;tn=18/cam.data.lens*1.22;lat=np.sqrt(np.maximum((v**2).sum(1)-ang**2,0));back=(lat>np.maximum(ang,0)*tn+S*.75+45) if cone else np.zeros(len(O),bool)   # 화면 옆·뒤로 45m 넘게 벗어난 것
    for i,o in enumerate(O):
        me=base[i];hid=on and (k[i]>1/cull or back[i] and d[i]>45);w=me
        if on and '먼1' in me:
            a,b=(1.6,5.) if S[i]>30 else (4.5,13.) if S[i]>6 else (9.,26.);w=D[me['먼2']] if k[i]>b else D[me['먼1']] if k[i]>a else me
        hid=bool(hid)
        if o.hide_viewport!=hid:o.hide_viewport=hid;o.hide_render=hid
        if o.data!=w:o.data=w
        n[3 if hid else 2 if w is not me and w.name==me['먼2'] else 1 if w is not me else 0]+=1
    c=bpy.data.objects[CEN];c.location=M.translation+Vector((fw[0],fw[1],0))*min(14.,.45*SCAT['잔디결'][0]);bpy.context.view_layer.update();return dict(원래=n[0],먼1=n[1],먼2=n[2],숨김=n[3])
