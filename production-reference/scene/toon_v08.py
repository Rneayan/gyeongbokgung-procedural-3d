"""v08 룩: 붓결 텍스처, 둥근 모서리, 금빛 해와 보랏빛 그림자, 안개, 꽃과 등불. 위쪽 표만 바꿔도 분위기가 달라진다."""
import bpy,math,random,pathlib,sys
import numpy as np
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import texmat,deungrong as DR;from lib import rgb,B;from mathutils import Vector
P=D.parent/'텍스처'/'붓'
# 붓 텍스처, 한 장 크기 m, 노말, 색 대비, 거칠기, 둥근 모서리 m, 채도, 밝기, 닳은 모서리
MAT={'화강암 v06':('돌',1.7,.9,.85,.72,.05,1.15,.62,.5),'사고석':('거친돌',1.5,1.0,.6,.8,.05,.55,1.3,.4),'전돌 바닥':('전돌',1.5,.9,.7,.75,.01,1.1,.62,.2),
 '마사토':('마사토',3.4,1.0,.5,.9,.0,.72,.64,.0),'단청 나무':('나무벗김',1.5,.8,.55,.55,.035,.92,.86,.45),'회벽':('회벽',2.0,.7,.9,.85,.02,1.1,.85,.2),
 '한지':('회벽',.9,.3,.6,.9,.0,1.05,.9,.0),'기와 v06':('기와',1.3,.9,.75,.5,.02,.62,1.0,.45),'박물관 화강암':('돌',2.0,.7,.7,.7,.04,1.2,.72,.4)}
LOOK=dict(elev=24,az=-.78,sun=12.5,col=(1,.72,.44),sky=.98,fill=1.05,haze=.74,h0=35,h1=1700,hc=(.92,.60,.48),expo=-.02,sat=1.16,glow=1.1,
 hor='ffc98f',low='f7a58f',mid='8b9fe2',top='3a74c6',lit='ffdcb4',shade='b48bc0',ao='4a2b52')
def links(m):
    N=m.node_tree.nodes;L=m.node_tree.links
    def nd(t,**k):
        n=N.new(t);[setattr(n,a,v) for a,v in k.items()];return n
    def put(s,x):
        if isinstance(x,bpy.types.NodeSocket):L.new(x,s)
        elif x is not None:s.default_value=x
    def ma(op,a,b=None,c=None,cl=False):
        n=nd('ShaderNodeMath',operation=op,use_clamp=cl);[put(n.inputs[i],x) for i,x in enumerate((a,b,c))];return n.outputs[0]
    def vm(op,a,b=None):
        n=nd('ShaderNodeVectorMath',operation=op);put(n.inputs[0],a);put(n.inputs['Scale' if op=='SCALE' else 1],b);return n.outputs['Value' if op=='DOT_PRODUCT' else 0]
    def mx(bl,f,a,b):
        n=nd('ShaderNodeMix',data_type='RGBA',blend_type=bl);put(n.inputs[0],f);put(n.inputs[6],a);put(n.inputs[7],b);return n.outputs[2]
    def rg(v,a,b,lo,hi):
        n=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');put(n.inputs[0],v);[put(n.inputs[k+1],x) for k,x in enumerate((a,b,lo,hi))];return n.outputs[0]
    return N,L,nd,ma,vm,mx,rg
# 장면별 해(방위 az, 높이). 적지 않은 카메라는 LOOK을 쓴다. 동쪽을 보는 면은 아침 해로 비춘다
SUN={'37_고궁박물관':(1.83,25),'35_담장길':(1.75,30)}
C4=lambda h:(*rgb(h),1)
def material(name,s,g):
    m=bpy.data.materials[name];tex,size,nor,con,rough,bev,sat,val,wear=s;m.node_tree.nodes.clear();N,L,nd,ma,vm,mx,rg=links(m)
    p=nd('ShaderNodeBsdfPrincipled');o=nd('ShaderNodeOutputMaterial');L.new(p.outputs[0],o.inputs[0]);geo=nd('ShaderNodeNewGeometry');ri=geo.outputs['Random Per Island']
    f=nd('ShaderNodeGroup');f.node_tree=g;f.inputs[0].default_value=size;f.inputs[1].default_value=0 if name in('전돌 바닥','마사토') else 1
    def img(k):
        t=nd('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/f'{tex}_{k}.jpg'),check_existing=True)
        if k=='노말':t.image.colorspace_settings.name='Non-Color'
        L.new(f.outputs[0],t.inputs[0]);return t.outputs[0]
    # 색: 붓질을 물감 색에 곱한다(가운데 회색 0.214가 1배)
    pc=vm('SCALE',img('색'),1/.214);pc=mx('MIX',con,(1,1,1,1),pc);at=nd('ShaderNodeVertexColor',layer_name='Pigment');hs=nd('ShaderNodeHueSaturation');L.new(at.outputs[0],hs.inputs['Color']);hs.inputs['Saturation'].default_value=sat;hs.inputs['Value'].default_value=val
    L.new(rg(ri,0,1,.487,.513),hs.inputs['Hue']);c=mx('MULTIPLY',1.,hs.outputs[0],pc);c=mx('MULTIPLY',1.,c,rg(ri,0,1,.84,1.14))
    def noise(sc,sq=(1,1,1),det=3):
        q=nd('ShaderNodeMapping');q.inputs['Scale'].default_value=sq;L.new(geo.outputs['Position'],q.inputs[0]);t=nd('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;L.new(q.outputs[0],t.inputs['Vector']);return t.outputs[0]
    sz=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sz.inputs[0]);Z=sz.outputs[2]
    if name=='마사토':
        c=mx('MIX',rg(noise(.09,det=4),.45,.68,0,.55),c,C4('c99a72'));c=mx('MIX',rg(noise(.16,det=5),.6,.72,0,.5),c,C4('9aa06a'))
    if name in('화강암 v06','사고석','박물관 화강암'):   # 물 자국과 이끼
        c=mx('MIX',rg(noise(1.1,(1,1,.18),4),.52,.72,0,.34),c,C4('8d86a0'));c=mx('MIX',ma('MULTIPLY',rg(noise(.8,det=5),.55,.68,0,.6),rg(Z,.0,2.2,1,.12)),c,C4('7f9455'))
    if name=='기와 v06':
        fz=ma('FRACT',ma('MULTIPLY',Z,4.6));c=mx('MULTIPLY',1.,c,rg(fz,0,.16,.45,1));c=mx('MIX',rg(ri,.86,.9,0,.45),c,C4('7f8fae'));c=mx('MIX',rg(noise(.5,det=5),.56,.7,0,.5),c,C4('7d9468'))
    if name=='단청 나무':c=mx('MIX',rg(noise(1.3,(1,1,.4),4),.6,.75,0,.22),c,C4('d99a72'))
    # 노말: 둥근 모서리 + 붓결
    bn=geo.outputs['Normal'];edge=None
    if bev:
        b=nd('ShaderNodeBevel',samples=4);b.inputs[0].default_value=bev;bn=b.outputs[0];edge=rg(ma('SUBTRACT',1.,vm('DOT_PRODUCT',bn,geo.outputs['Normal'])),.02,.2,0,1)
    q=nd('ShaderNodeSeparateColor');L.new(img('노말'),q.inputs[0]);n=bn
    for ch,ax in((0,1),(1,2)):n=vm('ADD',n,vm('SCALE',f.outputs[ax],ma('MULTIPLY',ma('SUBTRACT',q.outputs[ch],.5),2*nor)))
    L.new(vm('NORMALIZE',n),p.inputs['Normal'])
    if edge and wear:c=mx('MIX',ma('MULTIPLY',edge,ma('MULTIPLY',rg(noise(3.5,det=4),.36,.6,.15,1),wear)),c,mx('ADD',1.,mx('MULTIPLY',1.,c,(1.55,1.5,1.4,1)),(.05,.042,.034,1)))
    ao=nd('ShaderNodeAmbientOcclusion',samples=4);ao.inputs['Distance'].default_value=.8;c=mx('MULTIPLY',rg(ao.outputs['AO'],.1,.8,.8,0),c,C4(LOOK['ao']))
    L.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.35
    if name=='한지':L.new(mx('MULTIPLY',1.,(1,.52,.2,1),pc),p.inputs['Emission Color']);L.new(rg(ri,0,1,LOOK['glow']*.55,LOOK['glow']*1.2),p.inputs['Emission Strength'])
def materials():
    g=bpy.data.node_groups.get('면 좌표') or texmat.group()
    for k,s in MAT.items():material(k,s,g)
    for n,(h,s,v) in {'나뭇잎':(.5,1.12,1.25),'산 지면':(.5,1.05,1.1),'단청 머리초':(.5,.95,.95),'궁 밖 벽':(.5,1.1,1.0),'Leaf':(.5,1.1,1.2)}.items():
        m=bpy.data.materials.get(n)
        if not m:continue
        for t in [x for x in m.node_tree.nodes if x.bl_idname in('ShaderNodeBsdfPrincipled','ShaderNodeBsdfTranslucent')]:
            k=t.inputs[0]
            if k.is_linked:
                a=k.links[0].from_socket;q=m.node_tree.nodes.new('ShaderNodeHueSaturation');q.inputs['Hue'].default_value,q.inputs['Saturation'].default_value,q.inputs['Value'].default_value=h,s,v;m.node_tree.links.new(a,q.inputs['Color']);m.node_tree.links.new(q.outputs[0],k)
def blossom(share=2):
    """활엽수 원형 일부를 벚꽃으로 바꾼다. 궁 안에 심긴 나무도 함께 바뀐다"""
    if bpy.data.materials.get('꽃나무'):return
    m=bpy.data.materials['나뭇잎'].copy();m.name='꽃나무'
    for x in m.node_tree.nodes:
        if x.bl_idname=='ShaderNodeHueSaturation' and x.inputs['Hue'].default_value==.5:x.inputs['Saturation'].default_value=.86;x.inputs['Value'].default_value=1.05
    g=bpy.data.collections['원형 활엽'];R=np.random.default_rng(4);L=sorted(g.objects,key=lambda o:o.name)
    for o in L[:share]:
        q=o.copy();q.data=o.data.copy();q.name='벚 '+o.name;g.objects.unlink(o);g.objects.link(q);a=q.data.color_attributes['Pigment'];n=len(a.data);c=np.empty(n*4,'f');a.data.foreach_get('color',c);c=c.reshape(-1,4);k=c[:,1]>c[:,0];t=np.clip(c[:,1]/c[k,1].max(),0,1)[:,None]**.6
        c[:,:3]=np.where(k[:,None],np.array(rgb('d98a9e'))*(1-t)+np.array(rgb('ffe2e4'))*t,c[:,:3]);a.data.foreach_set('color',c.ravel());q.data=fine(q.data,R);q.data.materials.clear();q.data.materials.append(m)
def fine(me,R,k=5,f=.46):
    """큰 잎 한 장을 작은 꽃잎 여러 장으로 나눈다"""
    n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);a=me.color_attributes['Pigment'];dom=a.domain;c=np.empty(len(a.data)*4,'f');a.data.foreach_get('color',c);c=c.reshape(-1,4)
    F=[tuple(p.vertices) for p in me.polygons];ls=[p.loop_start for p in me.polygons];col=[c[{'POINT':F[i][0],'CORNER':ls[i],'FACE':i}[dom]] for i in range(len(F))]
    cnt=np.zeros(n,int);[cnt.__setitem__(j,cnt[j]+1) for t in F for j in t];V=[];G=[];C=[]
    for t,q in zip(F,col):
        p=v[list(t)]
        if len(t)!=4 or cnt[list(t)].max()>1 or q[1]<.12:k0=len(V);V+=p.tolist();G.append(tuple(range(k0,k0+len(t))));C+=[q]*len(t);continue
        o=p.mean(0);s=np.linalg.norm(p-o,axis=1).max()
        for i in range(k):
            ax=R.normal(size=3);ax/=np.linalg.norm(ax);th=R.uniform(-1,1);d=(p-o)*f;d=d*np.cos(th)+np.cross(ax,d)*np.sin(th)+ax*(d@ax)[:,None]*(1-np.cos(th));k0=len(V);V+=(o+d+R.normal(0,.62*s,3)).tolist();G.append((k0,k0+1,k0+2,k0+3));C+=[np.r_[np.clip(q[:3]*R.uniform(.9,1.08),0,1),1]]*4
    x=bpy.data.meshes.new(me.name+' 잔꽃');x.from_pydata(V,[],G);y=x.color_attributes.new('Pigment','FLOAT_COLOR','POINT');y.data.foreach_set('color',np.array(C,'f').ravel());print('잔꽃',len(F),'→',len(G));return x
def sky():
    w=bpy.context.scene.world;N,L,nd,ma,vm,mx,rg=links(w);bg=N['Background'];env=N['Environment Texture'];tc=nd('ShaderNodeTexCoord');s=nd('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],s.inputs[0]);z=s.outputs[2]
    K=LOOK;c=mx('MIX',rg(z,.0,.13,0,1),C4(K['hor']),C4(K['low']));c=mx('MIX',rg(z,.09,.34,0,1),c,C4(K['mid']));c=mx('MIX',rg(z,.28,.8,0,1),c,C4(K['top']))
    h=nd('ShaderNodeSeparateColor',mode='HSV');L.new(env.outputs[0],h.inputs[0]);cl=rg(h.outputs[1],.62,.25,0,1);lt=rg(h.outputs[2],.35,1.1,0,1);cl=ma('MULTIPLY',cl,rg(z,.0,.10,0,.95));c=mx('MIX',cl,c,mx('MIX',lt,C4(K['shade']),C4(K['lit'])))
    sn=nd('ShaderNodeCombineXYZ',name='해 방향');sd=sn.outputs[0];gl=ma('POWER',ma('MAXIMUM',vm('DOT_PRODUCT',vm('NORMALIZE',tc.outputs['Generated']),sd),0.),7.);c=mx('ADD',ma('MULTIPLY',gl,.5),c,(1,.62,.3,1))
    L.new(c,bg.inputs[0]);lp=nd('ShaderNodeLightPath');L.new(ma('ADD',ma('MULTIPLY',lp.outputs['Is Camera Ray'],K['sky']-K['fill']),K['fill']),bg.inputs[1])
def sundir(az,elev):
    e=math.radians(elev);s=bpy.data.objects['해 · 직사광'];s.rotation_mode='XYZ';s.rotation_euler=(math.radians(90-elev),0,az)
    for i,v in enumerate((math.sin(az)*math.cos(e),-math.cos(az)*math.cos(e),math.sin(e))):bpy.context.scene.world.node_tree.nodes['해 방향'].inputs[i].default_value=v
def light():
    K=LOOK;sundir(K['az'],K['elev']);s=bpy.data.objects['해 · 직사광'];s.data.energy=K['sun'];s.data.color=K['col'];s.data.angle=math.radians(1.1);bpy.data.objects['푸른 하늘 · 반사광'].data.energy=0
def haze():
    K=LOOK;hg=bpy.data.node_groups.new('안개 거리','ShaderNodeTree');io=hg.nodes.new('NodeGroupOutput')
    for i,k in enumerate(('h0','h1')):hg.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat');v=hg.nodes.new('ShaderNodeValue');v.name=k;v.outputs[0].default_value=K[k];hg.links.new(v.outputs[0],io.inputs[i])
    for m in bpy.data.materials:
        if not m.node_tree or not m.users or m.node_tree.nodes.get('안개'):continue
        N,L,nd,ma,vm,mx,rg=links(m)
        for o in [x for x in N if x.bl_idname=='ShaderNodeOutputMaterial' and x.inputs[0].is_linked]:
            src=o.inputs[0].links[0].from_socket;cd=nd('ShaderNodeCameraData');lp=nd('ShaderNodeLightPath');em=nd('ShaderNodeEmission',name='안개');geo=nd('ShaderNodeNewGeometry');sz=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sz.inputs[0])
            t=nd('ShaderNodeMapRange');L.new(cd.outputs['View Distance'],t.inputs[0]);hd=nd('ShaderNodeGroup');hd.node_tree=hg;L.new(hd.outputs[0],t.inputs[1]);L.new(hd.outputs[1],t.inputs[2]);f=ma('POWER',t.outputs[0],.62);f=ma('MULTIPLY',f,rg(sz.outputs[2],0,330,K['haze'],K['haze']*.62));L.new(mx('MIX',rg(sz.outputs[2],10,300,0,1),(*K['hc'],1),C4(K['mid'])),em.inputs[0])
            x=nd('ShaderNodeMixShader');L.new(ma('MULTIPLY',f,lp.outputs['Is Camera Ray']),x.inputs[0]);L.new(src,x.inputs[1]);L.new(em.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0])
def post():
    S=bpy.context.scene;K=LOOK;S.view_settings.exposure=K['expo'];g=bpy.data.node_groups.new('후반 v07','CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N=g.nodes;r=N.new('CompositorNodeRLayers');gl=N.new('CompositorNodeGlare');h=N.new('CompositorNodeHueSat');o=N.new('NodeGroupOutput')
    for k,v in {'Type':'Bloom','Threshold':.95,'Strength':.22,'Size':.6,'Saturation':1.1,'Quality':'High'}.items():gl.inputs[k].default_value=v
    h.inputs['Saturation'].default_value=K['sat'];g.links.new(r.outputs[0],gl.inputs[0]);g.links.new(gl.outputs[0],h.inputs['Image']);g.links.new(h.outputs[0],o.inputs[0]);S.compositing_node_group=g;S.render.use_compositing=True
def emis(name,c,s):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=C4(c);p.inputs['Emission Color'].default_value=C4(c);p.inputs['Emission Strength'].default_value=s;return m
CN='15   꽃과 등불  /  Festival'
def props():
    """근정전 마당의 등불, 꽃잎. 연출용이며 실제 배치가 아니다"""
    if bpy.data.collections.get(CN):return
    random.seed(77);R=np.random.default_rng(77);S=bpy.context.scene;U=random.uniform
    from mathutils.bvhtree import BVHTree
    V=[];F=[];k0=0
    for o in bpy.data.objects:   # 마당·월대·근정전 지붕만 본다
        if o.type!='MESH' or not o.data.polygons or o.name.startswith(('북악','동네','청와대','궁 밖')) or not o.users_collection or not o.users_collection[0].name.startswith('10'):continue
        me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        ok=(np.abs(v[:,0])<40)&(v[:,1]>195)&(v[:,1]<300)
        if not ok.any():continue
        for p in me.polygons:
            t=p.vertices
            if ok[t[0]]:F.append([k0+i for i in t])
        V.append(v);k0+=len(v)
    bv=BVHTree.FromPolygons(np.concatenate(V).tolist(),F)
    def cast(x,y,z,d):return bv.ray_cast(Vector((x,y,z)),Vector(d))[0]
    emis('등불 빛','ffb867',1.9);DR.silk();w=B('등 틀','단청 나무',CN);g=B('등 유리','등불 빛',CN);b=B('청사초롱','등 비단',CN,smooth=True);st=B('등 받침돌','화강암 v06',CN)
    import palace_real as Q;yf=Q.GJ['y']-10.5;n=0;m=0
    for x in(-12.2,-9.2,-6.4,-3.4,0,3.4,6.4,9.2,12.2):   # 근정전 처마: 사각유리등
        p=cast(x,yf-2.2,5.2,(0,0,1))
        if p and p.z<14:DR.glassbox(w,g,b,x,yf-2.2,p.z-1.,p.z,1.,0,n);n+=1
    for e in(-1,1):   # 어도 양옆: 청사초롱
        for y in np.arange(200,262,6.2):
            x=e*4.6;p=cast(x,y,6,(0,0,-1))
            if not p or p.z>.9:continue
            DR.stand(w,st,b,x,y,p.z,e,m);m+=1
    def lamp(x,y,z,en):
        d=bpy.data.lights.new('등 빛','POINT');d.energy=en;d.color=(1,.6,.28);d.shadow_soft_size=.25;q=bpy.data.objects.new('등 빛',d);q.location=(x,y,z);bpy.data.collections[CN].objects.link(q)
    for y in np.arange(206,268,8.):DR.glassbox(w,g,b,-52.9,y,3.6,4.4,1.,0,n);n+=1   # 서행각: 사각유리등
    # 강녕전 앞마당
    cx,cy,T,W,y0=DR.court(CN)
    for e in(-1,1):
        for y in(cy-1.2,cy-6.2):DR.stand(w,st,b,cx+e*3.1,y,.05,e,m);m+=1
    s=B('어도 단차 메움','화강암 v06',CN)   # 가운데 길과 옆길 사이의 검은 줄을 메운다
    [s.box(e*1.475,y,.13,.13,2.36,.13,'b5ada0') for e in(-1,1) for y in np.arange(200,253,2.4)];s.done();print('사각유리등',n,'청사초롱',m);[q.done() for q in(w,g,b,st)]
    for y in np.arange(206,268,8.):lamp(-52.9,y,2.95,170)
    m=bpy.data.materials.get('꽃잎') or bpy.data.materials['꽃나무'].copy();m.name='꽃잎'
    def petals(name,T,size):
        k=len(T);a=R.normal(size=(k,3));fl=T[:,3]>0;a[fl]=a[fl]*[.25,.25,0]+[0,0,1];a/=np.linalg.norm(a,axis=1)[:,None];u=np.cross(a,R.normal(size=(k,3)));u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(a,u);s=(size*R.uniform(.7,1.3,k))[:,None];c=T[:,:3];up=a*s*.35
        V=np.stack([c-u*s+up,c-u*s*.2-v*s*.62,c+u*s*.9-v*s*.3+up,c+u*s*.72,c+u*s*.9+v*s*.3+up,c-u*s*.2+v*s*.62],1).reshape(-1,3);me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],np.arange(6*k).reshape(-1,6).tolist());t=np.repeat(R.random(k),6)[:,None];q=np.c_[np.array(rgb('ef8fa6'))*(1-t)+np.array(rgb('ffdfe2'))*t,np.ones(6*k)];x=me.color_attributes.new('Pigment','FLOAT_COLOR','POINT');x.data.foreach_set('color',q.astype('f').ravel());me.materials.append(m);o=bpy.data.objects.new(name,me);bpy.data.collections[CN].objects.link(o)
    k=4200;air=np.c_[R.uniform(-34,34,k),R.uniform(205,285,k),R.uniform(.3,13,k),np.zeros(k)];petals('날리는 꽃잎',air,.042);k=700;petals('강녕전 날리는 꽃잎',np.c_[R.uniform(-20,24,k),R.uniform(373,394,k),R.uniform(.3,8,k),np.zeros(k)],.036)
    G=[];cl=np.c_[R.uniform(-30,30,60),R.uniform(200,262,60)]
    for i in range(16000):
        x,y=cl[R.integers(60)]+R.normal(0,2.4,2) if i%3 else (R.uniform(-34,34),R.uniform(200,262));p=cast(x,y,5,(0,0,-1))
        if p:G.append((*p[:2],p.z+.015,1))
    petals('떨어진 꽃잎',np.array(G),.034);k=2600;c=np.c_[R.uniform(-18,24,24),R.uniform(372,385,24)][R.integers(24,size=k)]+R.normal(0,1.6,(k,2));c=c[c[:,1]<cy-.2];petals('강녕전 떨어진 꽃잎',np.c_[c,np.where(abs(c[:,0]-cx)<2.05,.145,.062),np.ones(len(c))],.032)
    # 앞쪽 나무: 화면 가장자리를 감싼다
    pr=[o for o in bpy.data.collections['원형 활엽'].objects if o.name.startswith('벚')]
    for i,(x,y,k,r) in enumerate(((-16.5,235,1.05,.4),(-31,252,1.05,2.2),(18.5,238,1.05,1.1),(33,254,1.05,3.),(-37,268,.95,4.),(23,401,1.05,.8),(-22,408,1.,2.))):
        o=bpy.data.objects.new(f'마당 벚나무 {i}',pr[i%len(pr)].data);o.location=(x,y,.05);o.scale=(k,)*3;o.rotation_euler[2]=r;bpy.data.collections[CN].objects.link(o)
CAM={'39_청사초롱':((1.9,208.6,1.6),(4.6,212.7,1.72),38,4.35),'40_사각유리등':((-50.6,212.6,2.75),(-52.9,214.05,3.42),50,2.75),
 '30_근정전 도깨비':((0,211,1.75),(0,290,11.0),26,66),
 '31_근정전 가까이':((-13,252,4.6),(2,284,10),32,34),'32_행각':((-51.6,212,2.4),(-46,262,3.4),26,24),'33_경회루':((-186,352,4.2),(-97,424,8.5),30,110),'34_강녕전 뜰':((-9.5,370.9,1.9),(1.8,392,4.1),25,20),'35_담장길':((-62,376,1.8),(-80,425,7),28,7),'36_민속박물관':((146,528,3.2),(161,600,12.5),30,70),'37_고궁박물관':((-92,104,3.4),(-133,64,6.2),27,50),'38_궁 전경':((8,-300,135),(0,360,34),33,500)}
def cams():
    S=bpy.context.scene
    for n,(l,g,f,fo) in CAM.items():
        if n in bpy.data.objects:continue
        d=bpy.data.cameras.new(n);d.lens=f;d.clip_end=20000;d.clip_start=.05;d.dof.use_dof=True;d.dof.focus_distance=fo;d.dof.aperture_fstop=.34 if fo>40 else .6 if fo>8 else 1.;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(g)-Vector(l)).to_track_quat('-Z','Y').to_euler()
def render(out,cam,pct=50,smp=32):
    far=cam.endswith('전경')   # 공중 장면은 안개를 멀리서 시작한다
    for k,v in(('h0',420 if far else LOOK['h0']),('h1',4200 if far else LOOK['h1'])):bpy.data.node_groups['안개 거리'].nodes[k].outputs[0].default_value=v
    sundir(*SUN.get(cam,(LOOK['az'],LOOK['elev'])))
    import time;S=bpy.context.scene;S.camera=bpy.data.objects[cam];p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    S.render.engine='CYCLES';c=S.cycles;c.device='GPU';c.samples=smp;c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.transparent_max_bounces=8;c.sample_clamp_indirect=5
    S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1920,1080,pct;S.render.image_settings.file_format='PNG';S.render.filepath=out;t=time.time();bpy.ops.render.render(write_still=True);print('DONE',cam,round(time.time()-t),'s')
def apply():
    import time
    for f in(materials,blossom,props,cams,sky,light,haze,post):t=time.time();f();print('단계',f.__name__,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]   # 접두어 크기% 샘플 카메라…
    if not bpy.data.materials['화강암 v06'].node_tree.nodes.get('안개'):apply()
    for c in a[3:]:render(a[0]+c+'.png',c,int(a[1]),int(a[2]))
