"""v09 룩: 붓결 텍스처, 둥근 모서리, 금빛 해와 보랏빛 그림자, 안개, 등불, 네 가지 시간대. 위쪽 표만 바꿔도 분위기가 달라진다."""
import bpy,math,random,pathlib,sys
import numpy as np
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import texmat,glow,deungrong as DR,nature9 as NT;from lib import rgb,B;from mathutils import Vector
P=D.parent/'텍스처'/'붓'
# 붓 텍스처, 한 장 크기 m, 노말, 색 대비, 거칠기, 둥근 모서리 m, 채도, 밝기, 닳은 모서리
MAT={'화강암 v06':('돌',1.7,1.25,.95,.70,.05,1.15,.62,.5),'사고석':('거친돌',1.5,1.0,.6,.8,.05,.55,1.3,.4),'전돌 바닥':('전돌',1.5,.9,.7,.75,.01,1.1,.62,.2),
 '화강암 조각':('돌',1.7,.9,.6,.72,.0,1.15,.62,.0),'마사토':('마사토',3.4,1.0,.5,.9,.0,.74,.47,.0),'옹기':('회벽',1.6,.30,.16,.34,.0,1.0,1.0,.0),'깃발 비단':('회벽',1.1,.22,.10,.72,.0,1.0,1.06,.0),'북 칠':('회벽',1.4,.26,.16,.42,.0,1.0,1.05,.0),'단청 나무':('나무벗김',1.5,.95,.55,.50,.035,.92,.86,.45),'회벽':('회벽',2.0,.7,.55,.85,.02,1.08,1.0,.12),
 '나무 껍질':('돌',1.5,.5,.45,.86,.0,.95,1.12,.0),'한지':('회벽',.9,.3,.6,.9,.0,.55,1.12,.0),'기와 v06':('기와',1.3,1.1,.8,.50,.025,.50,.86,.40),'박물관 화강암':('돌',2.0,.7,.7,.7,.04,1.2,.72,.4)}
COAT={'옹기':(.55,.12),'북 칠':(.30,.22),'단청 나무':(.16,.30),'기와 v06':(.10,.34)}   # 기름 먹인 단청과 기와의 얇은 광택
P2=D.parent/'텍스처'/'가까이'
# 가까이 볼 때만 드러나는 결: 결 텍스처, 한 장 크기 m, 노말, 색. 카메라에서 7m부터 흐려져 26m에서 사라진다
GY={'화강암 v06':('돌',.62,.42,.60),'화강암 조각':('돌',.46,.62,.85),'사고석':('거친돌',.70,.70,.70),'박물관 화강암':('돌',.60,.35,.50),'전돌 바닥':('전돌',.45,.45,.6),'기와 v06':('기와',.40,.40,.55),'회벽':('회벽',.70,.40,.55),'한지':('한지',.42,.22,.55),
 '나무 껍질':('껍질',.62,1.25,1.0),'깃발 비단':('비단',.13,.30,.55),'옹기':('옹기',.55,.28,.45),'북 칠':('회벽',.45,.14,.25),'단청 나무':('회벽',.42,.16,.32),'마사토':('마사토',.60,.75,.75)}
LOOK=dict(expo=-.02,sat=1.12)
# 시간대. az·elev 해 방향(라디안, 도), sun 세기, col 해 색 / fill 주변빛, sky 보이는 하늘 밝기 / haze 안개 양, h0~h1 안개 거리, hc·hf 가까운·먼 안개색
# hor→low→mid→top 하늘 아래에서 위로, lit·shade 구름 밝은·어두운 쪽, ao 구석 그늘색 / glow 창호 불빛, lamp 유리등, silk 청사초롱, pt 점조명 배율, city 동네 창, star 별
TIME={
 '아침':dict(amb=.05,az=1.72,elev=21,sun=11.5,col=(1,.83,.62),expo=.06,fill=.76,sky=.98,haze=.58,h0=60,h1=2600,hc='e6d6c6',hf='b9c8e0',hor='ffe6c4',low='f3d5cc',mid='a6c3ea',top='4b84cf',lit='fff3e2',shade='b9b4d2',ao='45405f',sg=.55,sgc='ffc48a',glow=.35,lamp=.7,silk=.16,pt=.12,city=0.,star=0.,gl=.80,gt=1.25,df=.14,mi=.009),
 '점심':dict(amb=.13,az=-.45,elev=56,sun=8.4,col=(1,.93,.82),expo=-.38,fill=1.02,sky=.95,haze=.38,h0=120,h1=4200,hc='c3d6e8',hf='9dbce2',hor='dcebf6',low='b3d2f0',mid='6ea5e2',top='2c69bf',lit='ffffff',shade='a9b9d6',ao='5a5f80',sg=.12,sgc='fff2d8',glow=.12,lamp=.35,silk=.08,pt=0.,city=0.,star=0.,gl=.40,gt=1.7,df=.10,mi=.004),
 '노을':dict(amb=.04,az=-.97,elev=16.5,sun=16.5,col=(1,.60,.32),expo=.02,fill=.70,sky=.98,haze=.55,h0=80,h1=2800,hc='eebd98',hf='b69ac4',hor='ffc07a',low='f79a7c',mid='8f93d6',top='3a63b4',lit='ffd0a0',shade='9f78b0',ao='4a2b52',sg=.75,sgc='ff9a4a',glow=1.2,lamp=1.9,silk=.36,pt=.45,city=.5,star=0.,gl=.70,gt=1.25,df=.12,mi=.005),
 '저녁':dict(amb=0.,az=.75,elev=38,sun=.85,col=(.60,.72,1),expo=.75,fill=.25,sky=.30,haze=.6,h0=80,h1=3200,hc='4a5590',hf='3b4684',hor='f2a078',low='9a6f9c',mid='46568c',top='1f2c4a',lit='8f86b4',shade='34407a',ao='20234a',sg=0.,sgc='ffffff',glow=1.75,lamp=3.4,silk=.62,pt=1.,city=2.2,star=1.,gl=1.5,gt=.65,df=.18,mi=.0225)}
NOW='노을'
FL=('amb','fill','sky','haze','h0','h1','sg','glow','lamp','silk','city','star');CO=('hc','hf','hor','low','mid','top','lit','shade','ao','sgc')
def tgroup():
    """모든 재질과 하늘이 함께 읽는 값 묶음. 이 값만 바꾸면 시간대가 바뀐다"""
    g=bpy.data.node_groups.get('시간 빛')
    if g:return g
    g=bpy.data.node_groups.new('시간 빛','ShaderNodeTree');o=g.nodes.new('NodeGroupOutput')
    for k in FL+CO:
        g.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat' if k in FL else 'NodeSocketColor');n=g.nodes.new('ShaderNodeValue' if k in FL else 'ShaderNodeRGB');n.name=k;g.links.new(n.outputs[0],o.inputs[k])
    n=g.nodes.new('ShaderNodeCombineXYZ');n.name='해 방향';g.interface.new_socket('sd',in_out='OUTPUT',socket_type='NodeSocketVector');g.links.new(n.outputs[0],o.inputs['sd']);return g
def TV(tree):
    n=tree.nodes.get('시간')
    if not n:n=tree.nodes.new('ShaderNodeGroup');n.node_tree=tgroup();n.name='시간'
    return n.outputs
def settime(name,key=None):
    T=TIME[name];g=tgroup().nodes;S=bpy.context.scene;s=bpy.data.objects['해 · 직사광'];e=math.radians(T['elev']);a=T['az'];s.rotation_mode='XYZ'
    for k in FL:g[k].outputs[0].default_value=T[k]
    for k in CO:g[k].outputs[0].default_value=C4(T[k])
    for i,v in enumerate((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))):g['해 방향'].inputs[i].default_value=v
    s.rotation_euler=(math.pi/2-e,0,a);s.data.energy=T['sun'];s.data.color=T['col'];S.view_settings.exposure=T['expo'];L=[l for l in bpy.data.lights if l.get('밤 세기')]
    for l in L:l.energy=l['밤 세기']*T['pt']
    glow.setvals(T,key)
    if key:
        for k in FL+CO:g[k].outputs[0].keyframe_insert('default_value',frame=key)
        for i in range(3):g['해 방향'].inputs[i].keyframe_insert('default_value',frame=key)
        s.keyframe_insert('rotation_euler',frame=key);s.data.keyframe_insert('energy',frame=key);s.data.keyframe_insert('color',frame=key);S.view_settings.id_data.keyframe_insert('view_settings.exposure',frame=key)
        for l in L:l.keyframe_insert('energy',frame=key)
def keytimes():
    """타임라인 1~4 프레임에 아침·점심·노을·저녁을 넣는다"""
    S=bpy.context.scene;S.frame_start,S.frame_end=1,4
    for i,k in enumerate(TIME,1):settime(k,i);S.timeline_markers.new(k,frame=i)
    S.frame_set(3)
def unkey():
    for x in [tgroup(),bpy.context.scene,bpy.data.objects['해 · 직사광'],*bpy.data.lights]:x.animation_data_clear()
    glow.unkey()
C4=lambda h:(*rgb(h),1)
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
BOX=('화강암 조각',)
def material(name,s,g):
    m=bpy.data.materials[name];tex,size,nor,con,rough,bev,sat,val,wear=s;m.node_tree.nodes.clear();N,L,nd,ma,vm,mx,rg=links(m)
    p=nd('ShaderNodeBsdfPrincipled');o=nd('ShaderNodeOutputMaterial');L.new(p.outputs[0],o.inputs[0]);geo=nd('ShaderNodeNewGeometry');ri=geo.outputs['Random Per Island']
    f=nd('ShaderNodeGroup');f.node_tree=g;f.inputs[0].default_value=size;f.inputs[1].default_value=0 if name in('전돌 바닥','마사토') else 1
    if name in BOX:
        oi=nd('ShaderNodeObjectInfo');vt=nd('ShaderNodeVectorTransform',vector_type='VECTOR',convert_from='OBJECT',convert_to='WORLD');vt.inputs[0].default_value=(0,0,1);ln=nd('ShaderNodeVectorMath',operation='LENGTH');L.new(vt.outputs[0],ln.inputs[0]);oc=nd('ShaderNodeTexCoord').outputs['Object'];sc_=nd('ShaderNodeVectorMath',operation='SCALE');L.new(oc,sc_.inputs[0]);L.new(ln.outputs['Value'],sc_.inputs['Scale']);BP=vm('ADD',sc_.outputs[0],vm('SCALE',(7.3,3.1,5.7),oi.outputs['Random']))
    def img(k):
        t=nd('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/f'{tex}_{k}.jpg'),check_existing=True)
        if name=='화강암 조각':t.projection='BOX';t.projection_blend=.4;L.new(vm('SCALE',BP,1/size),t.inputs[0]);return t.outputs[0]   # 잘게 나뉜 조각 면은 상자 투영으로 이어 붙인다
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
        c=mx('MIX',rg(noise(.33,det=6),.54,.70,0,.42),c,C4('dcbb8c'));c=mx('MIX',rg(noise(.75,det=5),.56,.70,0,.30),c,C4('8a6a4e'))   # 마른 자리와 젖은 자리
        # 비질 자국: 자리마다 중심이 다른 활 모양 결
        v=nd('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=.42;v.inputs['Randomness'].default_value=1.;L.new(geo.outputs['Position'],v.inputs['Vector']);wv=nd('ShaderNodeVectorMath',operation='DISTANCE');L.new(vm('ADD',v.outputs['Position'],vm('SCALE',vm('SUBTRACT',v.outputs['Color'],(.5,.5,.5)),4.2)),wv.inputs[0]);L.new(geo.outputs['Position'],wv.inputs[1])
        dd=ma('ADD',wv.outputs['Value'],ma('MULTIPLY',noise(2.2,det=2),.10));arc=ma('MULTIPLY',ma('ADD',ma('SINE',ma('MULTIPLY',dd,88.)),ma('SINE',ma('MULTIPLY',dd,151.))),rg(noise(.28,det=3),.42,.60,0,.5));c=mx('MULTIPLY',1.,c,rg(arc,-.8,.8,.90,1.06))
        # 잔돌: 성글게 박힌 자갈
        pb=nd('ShaderNodeTexVoronoi');pb.inputs['Scale'].default_value=11.;L.new(geo.outputs['Position'],pb.inputs['Vector']);pc_=nd('ShaderNodeSeparateColor');L.new(pb.outputs['Color'],pc_.inputs[0]);dome=ma('MULTIPLY',rg(pb.outputs['Distance'],.10,.34,1,0),ma('GREATER_THAN',pc_.outputs[0],ma('SUBTRACT',1.02,rg(noise(.6,det=3),.40,.70,.05,.34))));c=mx('MIX',ma('MULTIPLY',dome,.8),c,mx('MIX',pc_.outputs[1],C4('8c8078'),C4('d6c6ae')));relief=ma('ADD',ma('MULTIPLY',arc,.16),dome)
    if name in('화강암 v06','사고석','박물관 화강암'):   # 물 자국과 이끼
        c=mx('MIX',rg(noise(1.1,(1,1,.18),4),.52,.72,0,.34),c,C4('8d86a0'));c=mx('MIX',ma('MULTIPLY',rg(noise(.8,det=5),.55,.68,0,.6),rg(Z,.0,2.2,1,.12)),c,C4('7f9455'))
    if name=='화강암 조각':   # 빗물이 흘러내린 자국과 낮은 곳의 이끼, 따뜻한 돌빛
        c=mx('MULTIPLY',1.,c,(1.05,1.,.93,1));c=mx('MIX',rg(noise(1.6,(1,1,.22),4),.52,.72,0,.26),c,C4('8d86a0'));c=mx('MIX',rg(noise(2.4,det=5),.58,.72,0,.30),c,C4('c9a987'));c=mx('MIX',ma('MULTIPLY',rg(noise(1.3,det=5),.56,.70,0,.42),rg(ma('SUBTRACT',vm('DOT_PRODUCT',geo.outputs['Normal'],(0,0,1)),0.),.1,.8,.12,1)),c,C4('7f9455'))
    if name=='기와 v06':
        fz=ma('FRACT',ma('MULTIPLY',Z,4.6));c=mx('MULTIPLY',1.,c,rg(fz,0,.16,.45,1));c=mx('MIX',rg(ri,.88,.92,0,.28),c,C4('6f7c94'));c=mx('MIX',rg(noise(.5,det=5),.60,.74,0,.26),c,C4('6f8260'))
    if name=='단청 나무':c=mx('MIX',rg(noise(1.3,(1,1,.4),4),.6,.75,0,.22),c,C4('d99a72'))
    # 노말: 둥근 모서리 + 붓결
    bn=geo.outputs['Normal'];edge=None
    if bev:
        b=nd('ShaderNodeBevel',samples=4);b.inputs[0].default_value=bev;bn=b.outputs[0];edge=rg(ma('SUBTRACT',1.,vm('DOT_PRODUCT',bn,geo.outputs['Normal'])),.02,.2,0,1)
    q=nd('ShaderNodeSeparateColor');L.new(img('노말'),q.inputs[0]);n=bn
    for ch,ax in((0,1),(1,2)) if name!='화강암 조각' else ():n=vm('ADD',n,vm('SCALE',f.outputs[ax],ma('MULTIPLY',ma('SUBTRACT',q.outputs[ch],.5),2*nor)))
    gy=None
    if name in GY:   # 언리얼에서는 디테일 텍스처(월드 정렬)로 같은 이미지를 얹는다
        gt,gs,gn,gc=GY[name];t=nd('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P2/f'{gt}_결.png'),check_existing=True);t.image.colorspace_settings.name='Non-Color'
        if name in BOX:t.projection='BOX';t.projection_blend=.3;L.new(vm('SCALE',BP,1/gs),t.inputs[0])
        else:L.new(vm('SCALE',f.outputs[0],size/gs),t.inputs[0])
        g3=nd('ShaderNodeSeparateColor');L.new(t.outputs[0],g3.inputs[0]);near=rg(nd('ShaderNodeCameraData').outputs['View Distance'],7,26,1,0)
        for ch,ax in((0,1),(1,2)):n=vm('ADD',n,vm('SCALE',f.outputs[ax],ma('MULTIPLY',ma('MULTIPLY',ma('SUBTRACT',g3.outputs[ch],.5),2*gn),near)))
        gy=ma('ADD',1.,ma('MULTIPLY',ma('MULTIPLY',ma('SUBTRACT',g3.outputs[2],.5),2*gc),near));c=vm('SCALE',c,gy)
    n=vm('NORMALIZE',n)
    if name=='마사토':bp=nd('ShaderNodeBump');bp.inputs['Strength'].default_value=.75;bp.inputs['Distance'].default_value=.02;L.new(relief,bp.inputs['Height']);L.new(n,bp.inputs['Normal']);n=bp.outputs[0]
    L.new(n,p.inputs['Normal'])
    if edge and wear:c=mx('MIX',ma('MULTIPLY',edge,ma('MULTIPLY',rg(noise(3.5,det=4),.36,.6,.15,1),wear)),c,mx('ADD',1.,mx('MULTIPLY',1.,c,(1.55,1.5,1.4,1)),(.05,.042,.034,1)))
    ao=nd('ShaderNodeAmbientOcclusion',samples=4);ao.inputs['Distance'].default_value=.8;c=mx('MULTIPLY',rg(ao.outputs['AO'],.03,.62,.62,0),c,TV(m.node_tree)['ao'])
    if name=='마사토':a2=nd('ShaderNodeAmbientOcclusion',samples=4);a2.inputs['Distance'].default_value=2.6;c=mx('MULTIPLY',rg(a2.outputs['AO'],.35,.95,.50,0),c,C4('8f7068'))   # 담과 기단 밑이 천천히 어두워진다
    L.new(c,p.inputs['Base Color']);
    if name!='한지':L.new(c,p.inputs['Emission Color']);L.new(TV(m.node_tree)['amb'],p.inputs['Emission Strength']);m.cycles.emission_sampling='NONE'   # 그늘 색: 낮에 회랑 안과 처마 밑이 까맣게 죽지 않고 제 색을 띤다
    L.new(ma('MULTIPLY',rough,rg(pc,.55,1.5,1.18,.72)),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.5   # 붓결을 따라 광택이 달라진다
    if name in COAT:p.inputs['Coat Weight'].default_value,p.inputs['Coat Roughness'].default_value=COAT[name]
    if name=='한지':   # 방 안 등불이 비친 창호지: 창 한 칸마다 가운데가 밝고 노랗고, 가장자리로 갈수록 부드럽게 어둡고 붉다
        q=nd('ShaderNodeSeparateXYZ');L.new(nd('ShaderNodeAttribute',attribute_name='창').outputs['Vector'],q.inputs[0]);u,v,r=q.outputs
        dx=ma('MULTIPLY',ma('SUBTRACT',u,rg(r,0,1,-.22,.22)),.60);dy=ma('MULTIPLY',ma('SUBTRACT',v,.44),1.15);k=rg(ma('SQRT',ma('ADD',ma('MULTIPLY',dx,dx),ma('MULTIPLY',dy,dy))),0,.92,1,0)
        L.new(mx('MULTIPLY',1.,mx('MIX',k,(1,.44,.135,1),(1,.60,.27,1)),mx('MIX',.35,(1,1,1,1),pc)),p.inputs['Emission Color']);L.new(ma('MULTIPLY',ma('MULTIPLY',rg(r,0,1,.93,1.05),ma('ADD',.46,ma('MULTIPLY',k,.56))),TV(m.node_tree)['glow']),p.inputs['Emission Strength'])
def bays():
    """창호지 면을 창 한 칸씩 묶어 칸 안의 자리를 적는다. '창' = (가로 -1~1, 세로 0~1, 칸마다 다른 수)"""
    n=0
    for o in bpy.data.objects:
        if o.type!='MESH' or '한지' not in o.data.materials or '창' in o.data.attributes:continue
        me=o.data;F=len(me.polygons);ix=np.empty(F,'i');me.polygons.foreach_get('material_index',ix);P=np.flatnonzero(ix==me.materials.find('한지'))
        if not len(P):continue
        M=np.array(o.matrix_world);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3];vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);ls=np.empty(F,'i');me.polygons.foreach_get('loop_start',ls);lt=np.empty(F,'i');me.polygons.foreach_get('loop_total',lt)
        out=np.zeros((len(me.loops),3),'f');G={}
        for f in P:
            li=np.arange(ls[f],ls[f]+lt[f]);c=co[vi[li]];no=np.cross(c[1]-c[0],c[2]-c[1]);no=no/max(np.linalg.norm(no),1e-9)
            if abs(no[2])>.5:continue
            t=np.array([-no[1],no[0]]);t/=np.linalg.norm(t);uu=c[:,:2]@t;a=round(math.atan2(no[1],no[0])/.06);G.setdefault((a%105,round(float(c[:,:2].mean(0)@no[:2])/.3)),[]).append((li,uu,c[:,2],uu.min(),uu.max(),c[:,2].min(),c[:,2].max()))
        for R in G.values():
            B=np.array([r[3:] for r in R]);left=set(range(len(R)))
            while left:   # 문살 틈(0.42m 안)으로 이어진 면끼리 한 칸
                S=[left.pop()];q=list(S)
                while q:
                    k=q.pop();L=[j for j in left if max(B[k,0],B[j,0])-min(B[k,1],B[j,1])<.42 and max(B[k,2],B[j,2])-min(B[k,3],B[j,3])<.42];left-=set(L);q+=L;S+=L
                u0,u1,z0,z1=B[S,0].min(),B[S,1].max(),B[S,2].min(),B[S,3].max();h=math.sin(u0*12.9898+z0*78.233+n*37.719)*43758.5453;h-=math.floor(h);n+=1
                for k in S:li,uu,zz=R[k][:3];out[li,0]=(uu-(u0+u1)/2)/max((u1-u0)/2,1e-3);out[li,1]=(zz-z0)/max(z1-z0,1e-3);out[li,2]=h
        me.attributes.new('창','FLOAT_VECTOR','CORNER').data.foreach_set('vector',out.ravel())
    print('창 칸',n)
def bark():
    """나무 줄기에 껍질 재질을 준다. 줄기는 'Leaf', 잎은 '나뭇잎'으로 나뉘어 있다"""
    m=bpy.data.materials.get('나무 껍질') or bpy.data.materials.new('나무 껍질');m.use_nodes=True;n=0
    for me in bpy.data.meshes:
        k=[x.name if x else '' for x in me.materials]
        if '나뭇잎' in k and 'Leaf' in k:me.materials[k.index('Leaf')]=m;n+=1
    print('껍질 입힌 나무',n)
def materials():
    bark();g=bpy.data.node_groups.get('면 좌표') or texmat.group()
    for k,s in MAT.items():
        if k not in bpy.data.materials:bpy.data.materials.new(k).use_nodes=True
        material(k,s,g)
    for n,(h,s,v) in {'나뭇잎':(.505,.84,1.0),'산 지면':(.5,.95,1.05),'grass_path_2':(.5,.72,.8),'단청 머리초':(.5,.95,.95),'보 머리초':(.5,.95,.95),'궁 밖 벽':(.5,.95,1.0),'Leaf':(.5,.95,1.05)}.items():
        m=bpy.data.materials.get(n)
        if not m:continue
        for t in [x for x in m.node_tree.nodes if x.bl_idname in('ShaderNodeBsdfPrincipled','ShaderNodeBsdfTranslucent')]:
            k=t.inputs[0]
            if k.is_linked:
                a=k.links[0].from_socket;q=m.node_tree.nodes.new('ShaderNodeHueSaturation');q.inputs['Hue'].default_value,q.inputs['Saturation'].default_value,q.inputs['Value'].default_value=h,s,v;m.node_tree.links.new(a,q.inputs['Color']);m.node_tree.links.new(q.outputs[0],k)
        if n in('단청 머리초','보 머리초'):
            p=next(x for x in m.node_tree.nodes if x.bl_idname=='ShaderNodeBsdfPrincipled');m.node_tree.links.new(p.inputs[0].links[0].from_socket,p.inputs['Emission Color']);m.node_tree.links.new(TV(m.node_tree)['amb'],p.inputs['Emission Strength']);m.cycles.emission_sampling='NONE'
def city():
    """먼 동네 벽에 창을 낸다. 저녁에는 일부에 불이 켜진다"""
    m=bpy.data.materials['궁 밖 벽'];N,L,nd,ma,vm,mx,rg=links(m);p=next(n for n in N if n.bl_idname=='ShaderNodeBsdfPrincipled');k=p.inputs['Base Color'];src=k.links[0].from_socket if k.is_linked else tuple(k.default_value);g=nd('ShaderNodeNewGeometry')
    nz=nd('ShaderNodeSeparateXYZ');L.new(g.outputs['True Normal'],nz.inputs[0]);t=nd('ShaderNodeVectorMath',operation='CROSS_PRODUCT');L.new(g.outputs['True Normal'],t.inputs[0]);t.inputs[1].default_value=(0,0,1);u=ma('DIVIDE',vm('DOT_PRODUCT',g.outputs['Position'],vm('NORMALIZE',t.outputs[0])),2.9);z=nd('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],z.inputs[0]);v=ma('DIVIDE',z.outputs[2],3.1)
    def box(x,a,b):f=ma('FRACT',x);return ma('MULTIPLY',ma('GREATER_THAN',f,a),ma('LESS_THAN',f,b))
    wall=ma('LESS_THAN',ma('ABSOLUTE',nz.outputs[2]),.3);w=ma('MULTIPLY',ma('MULTIPLY',box(u,.24,.76),box(v,.32,.74)),wall);cb=nd('ShaderNodeCombineXYZ');L.new(ma('FLOOR',u),cb.inputs[0]);L.new(ma('FLOOR',v),cb.inputs[1]);L.new(g.outputs['Random Per Island'],cb.inputs[2]);wn=nd('ShaderNodeTexWhiteNoise');L.new(cb.outputs[0],wn.inputs[0])
    rf=mx('MIX',rg(g.outputs['Random Per Island'],.55,.56,0,.55),src,C4('5f7a68'));c=mx('MIX',ma('MULTIPLY',ma('SUBTRACT',1.,wall),.8),src,rf);c=mx('MIX',w,c,C4('3c4a5c'));L.new(c,k)
    L.new(mx('MIX',wn.outputs[0],C4('ffb060'),C4('ffe6b8')),p.inputs['Emission Color']);L.new(ma('MULTIPLY',ma('MULTIPLY',w,ma('GREATER_THAN',wn.outputs[0],.62)),TV(m.node_tree)['city']),p.inputs['Emission Strength'])
def sky():
    w=bpy.context.scene.world;N,L,nd,ma,vm,mx,rg=links(w);bg=N['Background'];env=N['Environment Texture'];f=D.parent/'텍스처'/'하늘'/'구름_4k.hdr';env.image=bpy.data.images.load(str(f),check_existing=True);tc=nd('ShaderNodeTexCoord');s=nd('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],s.inputs[0]);z=s.outputs[2];T=TV(w.node_tree)
    c=mx('MIX',rg(z,.0,.13,0,1),T['hor'],T['low']);c=mx('MIX',rg(z,.07,.36,0,1),c,T['mid']);c=mx('MIX',rg(z,.28,.85,0,1),c,T['top'])
    # 하늘을 평면에 펼친 좌표로 결을 넣는다
    pl=nd('ShaderNodeCombineXYZ');dz=ma('ADD',ma('MAXIMUM',z,0.),.12);L.new(ma('DIVIDE',s.outputs[0],dz),pl.inputs[0]);L.new(ma('DIVIDE',s.outputs[1],dz),pl.inputs[1])
    def nz(sc,sq,det,ro=.6,dis=0):
        q=nd('ShaderNodeMapping');q.inputs['Scale'].default_value=sq;L.new(pl.outputs[0],q.inputs[0]);t=nd('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;t.inputs['Roughness'].default_value=ro;t.inputs['Distortion'].default_value=dis;L.new(q.outputs[0],t.inputs['Vector']);return t.outputs[0]
    st=nd('ShaderNodeTexVoronoi');st.inputs['Scale'].default_value=190;L.new(tc.outputs['Generated'],st.inputs['Vector']);sc=nd('ShaderNodeSeparateColor');L.new(st.outputs['Color'],sc.inputs[0]);sr=ma('MULTIPLY',ma('MULTIPLY',rg(st.outputs['Distance'],.03,.10,1,0),rg(sc.outputs[0],.55,1.,0,2.6)),ma('MULTIPLY',rg(z,.12,.5,0,1),T['star']));c=mx('ADD',sr,c,(.9,.93,1,1))
    ci=ma('MULTIPLY',rg(nz(1.3,(1,.28,1),9,.62,.9),.5,.74,0,.55),rg(z,.08,.3,0,1));c=mx('MIX',ci,c,mx('MIX',.55,T['shade'],T['lit']))   # 높은 새털구름
    h=nd('ShaderNodeSeparateColor',mode='HSV');L.new(env.outputs[0],h.inputs[0]);d=nz(7.,(1,1,1),8,.66,.3);sa=ma('ADD',h.outputs[1],ma('MULTIPLY',ma('SUBTRACT',d,.5),.42));cl=rg(sa,.58,.30,0,1);cl=ma('MULTIPLY',cl,rg(z,.0,.08,.25,1))
    lt=rg(ma('ADD',h.outputs[2],ma('MULTIPLY',ma('SUBTRACT',nz(4.5,(1,1,1),7,.62),.5),1.1)),.30,1.15,0,1);col=mx('MIX',lt,T['shade'],T['lit']);col=mx('MIX',rg(z,.0,.16,.6,0),col,T['low']);c=mx('MIX',cl,c,col)
    gl=ma('POWER',ma('MAXIMUM',vm('DOT_PRODUCT',vm('NORMALIZE',tc.outputs['Generated']),T['sd']),0.),7.);c=mx('ADD',ma('MULTIPLY',gl,T['sg']),c,T['sgc'])
    L.new(c,bg.inputs[0]);lp=nd('ShaderNodeLightPath');L.new(ma('ADD',ma('MULTIPLY',lp.outputs['Is Camera Ray'],ma('SUBTRACT',T['sky'],T['fill'])),T['fill']),bg.inputs[1])
def light():
    s=bpy.data.objects['해 · 직사광'];s.data.angle=math.radians(1.1);bpy.data.objects['푸른 하늘 · 반사광'].data.energy=0;settime(NOW)
def haze():
    for m in bpy.data.materials:
        if not m.node_tree or not m.users or m.node_tree.nodes.get('안개'):continue
        N,L,nd,ma,vm,mx,rg=links(m)
        for o in [x for x in N if x.bl_idname=='ShaderNodeOutputMaterial' and x.inputs[0].is_linked]:
            src=o.inputs[0].links[0].from_socket;cd=nd('ShaderNodeCameraData');lp=nd('ShaderNodeLightPath');em=nd('ShaderNodeEmission',name='안개');geo=nd('ShaderNodeNewGeometry');sz=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sz.inputs[0])
            T=TV(m.node_tree);vd=cd.outputs['View Distance'];t=nd('ShaderNodeMapRange');L.new(vd,t.inputs[0]);L.new(T['h0'],t.inputs[1]);L.new(T['h1'],t.inputs[2]);f=ma('POWER',t.outputs[0],.62);f=ma('MULTIPLY',f,T['haze'])
            mist=ma('MULTIPLY',rg(vd,350,1500,0,.42),rg(sz.outputs[2],5,115,1,0));f=ma('MULTIPLY',ma('ADD',f,ma('MULTIPLY',mist,ma('SUBTRACT',1.,f))),1.,cl=True);L.new(mx('MIX',rg(vd,250,2600,0,1),T['hc'],T['hf']),em.inputs[0]);em.inputs[1].default_value=1.;L.new(ma('MAXIMUM',ma('MINIMUM',T['sky'],1.),0.),em.inputs[1])
            x=nd('ShaderNodeMixShader');L.new(ma('MULTIPLY',f,lp.outputs['Is Camera Ray']),x.inputs[0]);L.new(src,x.inputs[1]);L.new(em.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0])
def post():
    """후반: 겹 번짐과 디퓨전(glow.py) 뒤에 채도를 올린다"""
    glow.build(LOOK['sat']);settime(NOW)
def emis(name,c,s):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=C4(c);p.inputs['Emission Color'].default_value=C4(c);p.inputs['Emission Strength'].default_value=s;return m
CN='15   등불  /  Lanterns'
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
    m0=emis('등불 빛','ffb867',1.9);vc=m0.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Pigment';m0.node_tree.links.new(vc.outputs[0],m0.node_tree.nodes['Principled BSDF'].inputs['Emission Color']);DR.silk();[bpy.data.materials[n].node_tree.links.new(TV(bpy.data.materials[n].node_tree)[k],bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']) for n,k in(('등불 빛','lamp'),('등 비단','silk'))];w=B('등 틀','단청 나무',CN);g=B('등 유리','등불 빛',CN);b=B('청사초롱','등 비단',CN,smooth=True);st=B('등 받침돌','화강암 v06',CN)
    import palace_real as Q;yf=Q.GJ['y']-10.5;n=0;m=0
    for x in(-12.2,-9.2,-6.4,-3.4,0,3.4,6.4,9.2,12.2):   # 근정전 처마: 사각유리등
        p=cast(x,yf-2.2,5.2,(0,0,1))
        if p and p.z<14:DR.glassbox(w,g,b,x,yf-2.2,p.z-1.,p.z,1.,0,n);n+=1
    for e in(-1,1):   # 어도 양옆: 청사초롱
        for y in np.arange(200,262,6.2):
            x=e*4.6;p=cast(x,y,6,(0,0,-1))
            if not p or p.z>.45:continue
            DR.stand(w,st,b,x,y,p.z,e,m);m+=1
    LD={}
    def lamp(x,y,z,en,k,size=.25):   # 같은 종류는 조명 값 하나를 나눠 쓴다
        d=LD.get(k)
        if not d:d=LD[k]=bpy.data.lights.new(k,'POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=size
        q=bpy.data.objects.new(k,d);q.visible_glossy=False;q.location=(x,y,z);bpy.data.collections[CN].objects.link(q)
    for x in(-52.9,52.9):   # 서행각과 동행각: 사각유리등
        for y in np.arange(206,268,8.):DR.glassbox(w,g,b,x,y,3.6,4.4,1.,0,n);n+=1
    # 강녕전 앞마당
    cx,cy,T,W,y0=DR.court(CN)
    for e in(-1,1):
        for y in(cy-1.2,cy-6.2):DR.stand(w,st,b,cx+e*3.1,y,.05,e,m);m+=1
    for x in(-22.,-13.2,.6):DR.stand(w,st,b,x,455.3,.06,1,m);m+=1   # 아미산 앞: 청사초롱(연출)
    s=B('어도 단차 메움','화강암 v06',CN)   # 가운데 길과 옆길 사이의 검은 줄을 메운다
    [s.box(e*1.475,y,.13,.13,2.36,.13,'b5ada0') for e in(-1,1) for y in np.arange(200,253,2.4)];s.done();print('사각유리등',n,'청사초롱',m);DR.lit(g.done());DR.soft(b.done());[q.done() for q in(w,st)]
    for x in(-52.9,52.9):
        for y in np.arange(206,268,8.):lamp(x,y,2.95,260,'행각 등 빛')
    for e in(-1,1):
        for y in np.arange(200,262,6.2):lamp(e*4.33,y,1.05,26,'청사초롱 빛',.15)
        for y in(cy-1.2,cy-6.2):lamp(cx+e*2.83,y,1.0,26,'청사초롱 빛',.15)
    for x in(-12.2,-6.4,0,6.4,12.2):lamp(x,yf-2.5,6.3,420,'근정전 처마 빛',.5)
    for x in(-8.6,-2.9,2.9,8.6):lamp(x,Q.GJ['y']-Q.GJ['ud']-2.7,14.7,150,'근정전 위층 빛',.5)   # 밤에 현판과 위층 공포가 보이게(연출)
    for x in(-14,-7,0,7,14):lamp(cx+x,391.4,3.9,170,'강녕전 처마 빛',.4)
    for x in(-22.,-13.2,.6):lamp(x-.27,455.3,1.0,40,'아미산 등 빛',.15)
    for x in(-21.6,-16.,-10.4,-4.8):lamp(x+.6,464.6,5.3,150,'아미산 굴뚝 빛',.4)
    for x,y in [(e*14.7,v) for e in(-1,1) for v in(-5.6,1.5,8.6)]+[(u,e*11.3) for e in(-1,1) for u in(-10.,-3.3,3.3,10.)]:lamp(x-95.,y+421.,9.7,430,'경회루 다락 빛',.5)   # 창살 문 바깥을 도는 마루
    for x in(-97.4,-92.6):lamp(x,403.7,9.9,85,'경회루 현판 빛',.4)
    for x in(-104.9,-95.,-85.1):lamp(x,409.8,2.1,620,'경회루 돌기둥 빛',.5)   # 기둥 사이 한가운데
    for x,y,z in((-6.,457.4,2.5),(-13.,460.2,3.3),(-19.,457.6,2.6),(-1.5,463.,4.2)):lamp(x,y,z,34,'아미산 꽃 빛',.5)
    NT.courtgrass(cast)
CAM={'224_자경전 앞뜰':((93.5,465.2,1.8),(82.5,479,2.2),24,11),'225_바느질 평상':((90.8,475.4,1.55),(88.0,478.5,0.5),30,4.2),'226_흠경각 혼천의':((-38.6,430.2,1.6),(-43.9,435.2,1.35),28,6.8),'227_함원전 앞뜰':((-50.2,430.4,2.0),(-39,442,2.4),24,11),'228_비단 널기':((26.6,485.6,1.7),(20.4,493.2,1.7),26,8.5),'229_내전 동쪽 내려보기':((40,470,30),(22,498,0),24,42),'219_각사 앞마당':((-111.5,230.4,1.9),(-148,238.6,2.6),26,22),'220_각사 섬돌':((-146.0,229.4,1.7),(-150.6,242,2.5),24,12),'221_책판 찍기':((-141.4,217.6,1.75),(-147.4,223.8,0.9),28,7),'222_각사 내려보기':((-120,203,30),(-146,232,0),26,42),'223_가마':((-129.6,233.6,1.6),(-125.5,239.7,1.0),30,6.8),'213_동쪽 숲길':((146.6,322,1.8),(149.2,350,2.6),26,16),'214_숲길 돌탑':((165.0,439.0,1.6),(170.4,446.6,1.0),26,9),'215_바둑 평상':((152.2,370.6,1.45),(154.6,373.2,0.52),30,3.4),'216_서쪽 그네':((-252.2,433.2,1.7),(-242.2,440.8,2.6),22,12.5),'217_동쪽 숲 내려보기':((150,268,42),(168,345,0),24,75),'218_서쪽 잔디밭':((-251.8,454,2.1),(-245,418,1.8),24,18),'207_춘방 터 앞길':((191.5,251.2,1.9),(163,258.6,2.7),24,18),'208_은행나무 글방':((189.6,256.6,1.8),(177.4,267.2,3.6),22,14),'209_책 말리기':((189.4,256.9,1.55),(184.2,261.4,0.85),30,5),'210_춘방 터':((141.2,255.4,2.3),(158,267.2,1.0),24,14),'211_말 매는 자리':((175.0,250.6,1.55),(181.6,243.9,.62),26,7),'212_춘방 내려보기':((167,228,27),(168,260,0),24,40),'203_동십자각':((234.5,4.0,1.9),(224.6,29,4.9),24,25),'204_동십자각 여장':((233.4,14.4,1.9),(226.2,25.8,6.7),34,13),'205_모서리 보도':((200.5,24.5,2.0),(224.0,30.0,4.2),23,23),'206_동십자각 내려보기':((243,0,17),(222,32,3.2),24,38),'192_건춘문 앞':((229.2,245.55,1.9),(209.91,253.85,5.7),21,19),'193_건춘문 안쪽':((186.44,255.46,2.0),(205.9,253.55,5.0),24,19),'194_청룡 천장':((213.45,253.46,0.95),(210.45,253.54,5.1),19,4.2),'195_영추문 앞':((-279.73,309.53,1.9),(-259.36,304.4,5.7),21,19),'196_영추문 안쪽':((-235.94,306.55,2.0),(-255.45,305.33,5.0),24,19),'197_백호 천장':((-262.92,304.23,0.95),(-259.95,304.63,5.1),19,4.2),'198_신무문 앞':((-148.68,860.38,1.9),(-151.14,839.52,5.7),21,19),'199_신무문 안쪽':((-146.0,816.57,2.0),(-149.71,835.76,5.0),24,19),'200_현무 천장':((-151.77,843.03,0.95),(-150.99,840.13,5.1),19,4.2),'201_건춘문 문루':((223.65,243.69,2.2),(212.87,252.47,8.4),36,15),'202_신무문 내려보기':((-158.5,806.47,15),(-150.33,837.67,3),26,30),'182_외소주방 마당':((109.8,395.5,2.1),(119,400.4,1.1),19,8),'183_가마솥 부뚜막':((112.0,396.9,1.75),(113.8,400,0.85),26,3.4),'184_소주방 우물':((119.4,395.8,1.8),(122.9,398.6,1.1),26,4.4),'185_수라상':((78.7,396.7,1.65),(78.2,398.7,0.7),30,2.2),'186_내소주방 마당':((71.0,395.5,2.0),(82,400.2,1.4),19,8),'187_고임상':((108.6,421.9,1.6),(109.5,424.4,0.95),30,2.7),'188_생물방 마당':((118.4,417.7,2.1),(106.5,425.2,1.4),20,12),'189_곶감 걸이':((99.6,386.0,1.7),(104.6,389.0,1.5),24,4.6),'190_소주방 앞마당':((97.4,384.6,2.1),(120,389.4,2.0),20,14),'191_소주방 내려보기':((92,376,24),(108,404,0),20,34),'170_건숙문 앞':((-238.6,651.2,2.0),(-248.7,681.1,3.2),22,18),'171_태원전 앞마당':((-260.3,643.9,2.1),(-251.6,675.9,2.4),22,20),'172_건숙문 안뜰':((-267.1,692.2,2.0),(-246.9,686.9,1.6),20,10),'173_태원전 서쪽 뜰':((-266.7,703.2,1.9),(-271.9,721.8,3.8),18,14),'174_태원전 동쪽 뜰':((-240.4,713.6,2.0),(-261.5,724.2,3.4),19,16),'175_문경전 터':((-230.5,646.5,2.0),(-224.0,656.7,0.4),24,9),'176_태원전 내려보기':((-249.0,662.0,30),(-261.5,708.4,0),20,50),'177_장고':((-84.3,619.6,2.3),(-95,624,1.0),20,11),'178_장고 채반':((-88.3,620.6,1.75),(-85.8,622.6,0.45),30,3.2),'179_장고 금줄':((-89.9,617.6,1.6),(-94.2,619.6,1.0),30,4.2),'180_장고 가운데':((-89.8,635.6,2.0),(-101,632.4,2.5),19,9),'181_장고 내려보기':((-76,610,15),(-97,632,0),22,32),'160_자선당 뜰':((82,325.4,2.0),(82,343,3.2),20,14),'161_비현각 앞뜰':((121.4,328.9,1.9),(125.4,343,2.5),20,12),'162_글방 평상':((128.6,330.2,1.75),(130.7,333.3,.62),30,3.6),'163_계조당 월대':((76.6,203.9,1.9),(84.2,215,2.9),18,10),'164_수정전 앞':((-93,304.2,2.0),(-93,330,3.6),22,22),'165_수정전 월대':((-112,312.5,2.1),(-92,330,2.6),22,20),'166_비현각 파초':((121.4,330.4,1.5),(115.2,332.6,1.25),26,6),'167_동궁 내려보기':((100,300,30),(100,338,0),22,46),'168_수정전 내려보기':((-122,296,22),(-97,324,0),22,38),'169_궐내각사 터':((-114.6,320.4,1.9),(-122,331,.3),24,9),'150_향원지 남쪽 물가':((-13,664,2.2),(-13,716,4.5),24,40),'151_향원지 동쪽 언덕':((38,690,2.2),(-10,716,4),24,40),'152_열상진원 샘':((-56.6,747.2,2.1),(-54.2,753.4,.45),28,5),'153_향원지 연꽃':((-46.5,668.2,1.5),(-38.5,676,.8),32,8),'154_취향교 앞':((-2,764,2.4),(-12,716,3.6),24,40),'155_건청궁 앞길':((-10,759,2.1),(3,768,2.6),24,14),'156_장안당 뜰':((-14,774,2.0),(-24,790,2.6),20,16),'157_연등 띄운 못':((-13.5,675.6,1.5),(-13.5,692,.5),32,10),'158_건청궁 내려보기':((-14,750,20),(-12,792,0),22,45),'159_향원지 내려보기':((-13,640,44),(-13,716,0),24,80),'141_흥복전 앞길':((-4,489.4,2.0),(-4,530,3.4),24,32),'142_흥복전 뜰':((9.6,511,2.1),(-6,527,3.2),24,18),'143_영훈당 터':((-3.6,564,2.2),(-24,583,1.2),24,20),'144_영훈당 터 주춧돌':((-9.6,588,2.0),(-30,578,1.2),26,14),'145_자미당 터':((55,488,2.1),(42,468,1.2),24,18),'146_집경당 뒷마당':((-8,652,2.1),(-30,634,3),24,24),'147_북쪽 잔디밭':((26,520,1.7),(48,556,2.6),24,24),'148_북쪽 내려보기':((0,470,42),(-6,560,0),20,80),'149_석련지':((-7.4,514.6,1.75),(-9.7,517.3,.75),32,3.4),'136_흥례문 앞길':((0.5,12,2.0),(0,105,8),26,60),'137_느티나무 그늘':((-12.5,46,1.7),(-30,62,2.4),24,16),'138_수문장청 앞':((-9,28,2.1),(-34,20,2.2),24,22),'139_세 갈래 어도':((1.9,60,1.25),(-.2,80,.6),26,10),'140_앞마당 내려보기':((-10,-6,34),(0,70,0),20,60),'129_양의문 너머 교태전':((1.1,409.0,1.8),(1.1,416.0,2.7),17,7),'130_양의문 굴뚝':((-9.4,409.7,2.3),(0.6,415.0,2.9),20,7),'131_교태전 뜰':((-10.5,421.6,2.0),(2,436,3.6),24,14),'132_교태전 뜰에서 본 양의문':((3.4,432.6,2.0),(-1.5,418.0,3.0),24,15),'133_사정전 뜰':((-9.0,333.6,2.0),(1.0,344,3.0),24,10),'134_강녕전 월대':((6.9,379.0,2.1),(-1.5,388.5,1.4),28,11),'135_내전 내려보기':((-34,372,20),(2,418,2),28,45),
 '122_경회루 놀잇배':((-128,407,2.2),(-119,421,1.9),30,15),'123_경회루 남쪽 물가':((-78,360.4,2.3),(-94,405,4.6),24,28),'124_경회루 돌다리':((-79.0,398.4,3.3),(-65,404.4,1.6),28,9),'125_경회루 돌기둥':((-112.2,396.6,2.9),(-96,416,3.2),24,12),'126_코끼리 난간':((-64.55,428.2,3.0),(-65.3,430.9,2.95),38,2.8),'127_놀잇배 가까이':((-124.6,418.4,1.6),(-118.2,422.4,1.5),32,7),'128_경회루 내려보기':((-128,372,20),(-88,414,2),26,46),
 '113_근정전 조정':((-16.5,212.5,1.65),(2,268,6.5),24,14),'114_월대 봉황 계단':((-6.6,250.6,3.0),(.6,256.4,1.2),26,8),'115_월대 난간 서수':((-9.4,257.6,3.4),(-3.6,263.4,4.5),42,7),'116_품계석':((-8.0,216.4,1.25),(-9.4,220.0,.68),40,3.6),'117_청동 향로':((21.2,268.6,4.4),(18.8,275.2,4.4),38,6.4),'118_월대 동쪽':((33.5,268.5,2.6),(25,277,2.6),26,11),'119_북쪽 현무':((-3.4,310.9,5.0),(-1.7,308.4,4.5),50,3),'120_어도와 근정전':((-1.4,212,1.7),(.6,256,3.2),26,18),'121_무쇠 드므':((-6.6,271.6,4.6),(-9.6,275.8,3.7),36,4.8),
 '105_해치':((-18.6,-65.0,2.3),(-22.5,-55.6,3.0),36,10),'106_동쪽 해치 옆':((23.6,-63.4,3.0),(18.2,-57.4,3.35),32,7.6),'107_월대와 광화문':((3.5,-69,2.6),(-1,-14,6.0),24,30),'108_월대 난간':((-10.2,-49.5,2.4),(-17.5,-22,2.0),26,14),'109_광화문 앞 전경':((-36,-98,30),(0,-32,2),30,70),'110_광화문 앞 잔디밭':((33,-66,2.1),(8,-22,4.6),26,20),'111_근정문 계단 해태':((-5.0,190.1,1.55),(-2.0,193.4,.95),40,4),'112_어도 서수':((-7.6,-56.4,1.7),(-3.9,-50.4,1.2),40,6.8),'99_집옥재':((-106.8,799.5,1.95),(-103.9,828,4.9),28,24),'100_집옥재 옆벽':((-88.0,806.5,2.4),(-100.5,824,5.2),28,20),'101_팔우정':((-116.2,812.8,2.0),(-121.6,829,4.6),28,17),'102_집옥재 뒤창':((-101.2,844.8,2.4),(-104.2,837,3.7),26,8),'103_용마루 용':((-92.6,820.2,12.9),(-96.6,829.8,12.5),55,10.4),'104_집옥재 일곽':((-103,790,42),(-104,824,0),30,52),
 '92_영제교':((-12.2,140.6,1.8),(.6,151.2,.6),28,14),'93_천록 가까이':((-10.4,151.2,.35),(-7.5,147.1,.42),35,4.6),'94_금천 물길':((-22,150.3,-.15),(0,150.05,.05),26,17),'95_영제교 위':((0,138.5,1.95),(0,200,6.5),24,14),'96_구슬 문 천록':((8.6,151.9,1.5),(7.4,147.2,.5),32,4.6),'97_천록 등 비늘':((9.9,154.9,2.0),(7.5,152.9,.55),40,3.4),'98_영제교 옆':((10.6,157.6,1.7),(3.5,150.2,.35),27,9.6),
 '89_고궁박물관 로비':((-101.5,60.5,2.2),(-122,67.5,4.4),30,20),'90_무지개문 대문':((159.6,560.5,1.8),(159.6,577,2.9),30,15),'91_큰 느티나무':((205.0,549.0,1.7),(214.8,560.5,4.6),24,13),
 '78_흥례문 앞마당':((-13.5,52,2.1),(1.5,106,5.6),24,26),'79_흥례문 의장기':((-13.2,82.5,1.7),(-4.0,103,3.0),26,8.5),'80_흥례문 큰북':((-9.6,95.2,1.6),(-14,99.2,1.7),30,5.6),'81_고궁박물관 앞마당':((-96.6,51.5,2.3),(-116.5,75.5,4.2),21,16),'82_앙부일구':((-95.6,81.2,2.15),(-98.5,83.1,.95),33,3.7),'83_십이지신상':((189.2,500.4,2.7),(188.3,516.5,.8),22,9.5),'84_십이지 쥐와 소':((188.0,515.4,1.30),(190.3,520.2,1.22),33,4.6),'85_장승 동산':((176.2,507.4,1.75),(168.3,518.9,2.1),26,11.5),'86_민속박물관 앞마당':((193.5,540.5,5.8),(160,581,7.5),24,24),'87_민속박물관 문인석':((160.9,552.4,1.7),(155.5,572,3.6),27,8),'88_오촌댁 장독':((189.6,543.2,2.8),(172.5,534.0,1.7),26,16),
 '72_자경전 꽃담':((57.2,481.5,1.7),(62.4,495,1.35),26,9),'73_꽃담 매화 그림판':((60.2,503.2,1.55),(62.4,502.6,1.5),35,2.2),'74_십장생 굴뚝':((95.6,496.0,1.55),(98.6,502.4,1.75),24,6.4),'75_장고':((-84.9,636.9,3.3),(-97,632.6,1.3),24,8),'76_담장길 가까이':((-61.0,372,1.65),(-62.4,392,1.75),24,8),'77_강녕전 꽃밭':((-19.5,379.5,1.7),(-9,391,1.5),28,11),
 '51_광화문 정면':((-9.5, -43, 2.4), (0.4, 0, 8.6), 30, 40),'68_강녕전 우물':((-35.8,405.4,2.3),(-41.6,411.6,1.0),28,7.5),'60_근정전 위층':((-17,250,9),(-1,285,15.5),34,34),'61_근정전 잡상':((-25.5,266,15.5),(-14.5,280.5,15.2),50,18),'62_아미산 굴뚝':((-2.5,452.9,2.3),(-13.5,467.5,4.4),26,17),'63_아미산 꽃계단':((6,447,12.5),(-13,468,3),30,28),'64_경회루 섬':((-190.6,414.2,3.3),(-120,416.6,8.0),29,55),'65_행각 단청':((-51.7,224.2,1.8),(-52.2,240,3.5),22,8),'66_월대 십이지':((-7.7,253.4,3.2),(-1.7,260.6,4.05),44,5.4),'67_교태전 합각':((-31,436.5,13.0),(-8.5,443,8.4),46,24),'69_행각 들보':((52.0,221.4,2.35),(52.75,232,3.75),21,7),'70_경회루 계단':((-127,383,2.6),(-99,412,7.6),40,36),'71_경회루 남쪽':((-93,372,3.0),(-95.6,407,8.2),30,36),'52_광화문 모서리':((-26,-25,2.0),(-10,0,9.5),34,30),'53_광화문 문루와 현판':((-8.5,-24,3.2),(-1.2,0,12.4),44,24),'54_광화문 홍예 안':((-1.2,-8.6,1.9),(.2,0,5.6),20,6),'55_근정문 정면':((-9,170,1.8),(0,200,7.0),32,30),'56_근정문 모서리':((-19,180,2.2),(-6,198,8),36,22),'57_근정문 답도':((-2.6,190.6,1.9),(.1,193.6,.75),36,4.2),'58_흥례문':((-13,86,1.8),(0,112,7),32,28),'59_광화문 밤':((-8,-46,1.9),(.6,0,9.0),29,44),
 '46_향원정 가까이':((-5.6,703.0,2.0),(-10.6,716.4,5.5),24,13),'47_향원정과 취향교':((13.5,743.5,1.9),(-7.0,724,4.0),30,27),'49_경회루 모서리':((-150,378,3.0),(-112,407,8.0),60,48),'50_근정전 처마':((-9,257,3.4),(-4,283,9.5),45,27),'48_향원정 난간과 처마':((-6.6,707.6,3.1),(-9.6,713.2,5.4),34,7.0),
 '43_강녕전과 북악산':((6,352,15.5),(-14,420,16.5),30,60),'44_향원정과 북악산':((8,663,2.6),(-13,716,8.0),28,57),'45_흥례문 앞 나무':((-46,34,1.9),(-12,112,8.5),28,70),'41_북악산과 근정전':((0,122,17),(0,420,24),33,170),'42_북악산':((-62,330,30),(-330,1500,170),40,1200),
 '39_청사초롱':((1.9,208.6,1.6),(4.6,212.7,1.72),38,4.35),'40_사각유리등':((-50.6,212.6,2.75),(-52.9,214.05,3.42),50,2.75),
 '30_근정전 도깨비':((0,211,1.75),(0,290,11.0),26,66),
 '31_근정전 가까이':((-13,252,4.6),(2,284,10),32,34),'32_행각':((-51.6,212,2.4),(-46,262,3.4),26,24),'33_경회루':((-186,352,4.2),(-97,424,8.5),30,110),'34_강녕전 뜰':((-9.5,370.9,1.9),(1.8,392,4.1),25,20),'35_담장길':((-62,376,1.8),(-80,425,7),28,7),'36_민속박물관':((146,528,3.2),(161,600,12.5),30,70),'37_고궁박물관':((-92,104,3.4),(-133,64,6.2),27,50),'38_궁 전경':((8,-300,135),(0,360,34),33,500)}
def cams():
    S=bpy.context.scene
    for n,(l,g,f,fo) in CAM.items():
        if n in bpy.data.objects:continue
        d=bpy.data.cameras.new(n);d.lens=f;d.clip_end=20000;d.clip_start=.05;d.dof.use_dof=True;d.dof.focus_distance=fo;d.dof.aperture_fstop=.34 if fo>40 else .6 if fo>8 else 1.;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(g)-Vector(l)).to_track_quat('-Z','Y').to_euler()
def render(out,cam,pct=50,smp=32,tm=NOW):
    far=cam.endswith('전경') or cam[:2] in('41','42','43');n=tgroup().nodes;T=TIME[tm];n['h0'].outputs[0].default_value=max(T['h0'],260) if far else T['h0'];n['h1'].outputs[0].default_value=T['h1']*(1.7 if far else 1)   # 공중 장면은 안개를 멀리서 시작한다
    import time;S=bpy.context.scene;S.camera=bpy.data.objects[cam];p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    S.render.engine='CYCLES';c=S.cycles;c.device='GPU';c.samples=smp;c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.transparent_max_bounces=8;c.sample_clamp_indirect=5
    S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1920,1080,pct;S.render.image_settings.file_format='PNG';S.render.filepath=out;t=time.time();bpy.ops.render.render(write_still=True);print('DONE',cam,round(time.time()-t),'s')
def shadow():
    """노을 해가 드는 쪽 건너편 큰 건물은 그림자만 끈다(연출). 켜 두면 광화문 앞면이 통째로 그늘에 묻힌다"""
    for n in('정부서울청사 · 196076051','커튼월 · 창호'):
        if n in bpy.data.objects:bpy.data.objects[n].visible_shadow=False
def apply():
    import time
    import hyang as HY,gates as GT,geunjeong as GJ,amisan as AM,gyeong as KH,haenggak as HG,kkotdam as KD,madang as MD,apmadang as AP,namu as NM,dasi as DA,geumcheon as GC,jibok as JB,gwangjang as GM,jojeong as JJ,mulga as MG,naejeon as NJ,apgil as AG,bukjeong as BJ,hyangji as HJ,donggung as DG,taewon as TW,sojubang as SJ,seongmun as SG,dongsip as DS,chunbang as CB,supgil as SU,gaksa as GK,jagyeong as JG,gyeol as GY
    for f in(HY.build,GT.build,NT.mountains,NT.mountain_mat,NT.trees,NM.rebuild,NT.shrubs,GJ.build,AM.build,KH.build,HG.build,KD.build,JB.build,bays,materials,city,props,MD.build,AP.build,DA.build,GT.lamps,MD.lamps,AP.lamps,GC.build,GC.lamps,JB.finish,GM.build,JJ.build,MG.build,NJ.build,AG.build,BJ.build,HJ.build,DG.build,TW.build,SJ.build,SG.build,DS.build,CB.build,SU.build,GK.build,JG.build,DS.eve,GY.fix,shadow,cams,sky,light,haze,post):t=time.time();f();print('단계',f.__name__,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]   # 접두어 크기% 샘플 시간대:카메라…
    if not bpy.data.materials['화강암 v06'].node_tree.nodes.get('안개'):apply()
    unkey()
    for c in a[3:]:
        t,c=c.split(':') if ':' in c else (NOW,c);settime(t);render(f'{a[0]}{c}_{t}.png',c,int(a[1]),int(a[2]),t)
