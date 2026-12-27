"""v06 재질. 텍스처/의 CC0 사진(색·노말·거칠기)을 UV 없이 면 방향에 맞춰 입힌다.
SPEC 값만 바꾸면 크기(m)·노말 세기·색 섞는 정도가 바뀐다."""
import bpy,pathlib,math,numpy as np
from lib import rgb
D=pathlib.Path(__file__).resolve().parent.parent/'텍스처'
SPEC={ # 이름: 사진, 한 장 크기 m, 노말 세기, 색 대비, 거칠기(최소,최대)
 '화강암 v06':dict(tex='돌',size=1.1,nor=1.3,col=.75,rough=(.62,.95),island=1,tone=.66),
 '사고석':dict(tex='거친돌',size=1.3,nor=1.1,col=.7,rough=(.7,1),island=1,tone=.92),
 '전돌 바닥':dict(tex='전돌',size=1.5,nor=1.0,col=.8,rough=(.6,.95),island=0),
 '마사토':dict(tex='마사토',size=2.0,nor=1.0,col=2.0,rough=(.8,1),island=0,tone=.56),
 '단청 나무':dict(tex='나무벗김',size=1.0,nor=.8,col=.22,rough=(.42,.75),island=1,tone=.86),
 '회벽':dict(tex='회벽',size=1.4,nor=1.2,col=.6,rough=(.8,1),island=1),
 '한지':dict(tex='회벽',size=.7,nor=.5,col=.4,rough=(.85,1),island=1),
 '기와 v06':dict(tex='돌',size=.8,nor=1.1,col=.9,rough=(.42,.8),island=1,sat=.32,tone=.74),
 '박물관 화강암':dict(tex='돌',size=1.4,nor=.7,col=.5,rough=(.5,.85),island=1,tone=.74),
 '박물관 콘크리트':dict(tex='콘크리트',size=2.7,nor=1,col=.6,rough=(.6,.95),island=0)}
def img(k,kind):
    p=D/f'{k}_{kind}.jpg';im=bpy.data.images.load(str(p),check_existing=True)
    if kind!='색':im.colorspace_settings.name='Non-Color'
    return im
def group():
    """면 좌표: 진짜 법선에서 가로축 T, 위쪽축 B를 만들고 위치를 그 축으로 읽는다"""
    g=bpy.data.node_groups.new('면 좌표','ShaderNodeTree');I=g.interface
    I.new_socket('크기',in_out='INPUT',socket_type='NodeSocketFloat');I.new_socket('조각마다',in_out='INPUT',socket_type='NodeSocketFloat')
    for n in('UV','T','B'):I.new_socket(n,in_out='OUTPUT',socket_type='NodeSocketVector')
    N=g.nodes;L=g.links;i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput');geo=N.new('ShaderNodeNewGeometry')
    def vm(op,a,b=None):
        n=N.new('ShaderNodeVectorMath');n.operation=op
        for k,x in enumerate((a,b)):
            if x is None:continue
            if isinstance(x,tuple):n.inputs[k].default_value=x
            else:L.new(x,n.inputs[k])
        return n
    def ma(op,a,b):
        n=N.new('ShaderNodeMath');n.operation=op
        for k,x in enumerate((a,b)):
            if isinstance(x,(int,float)):n.inputs[k].default_value=x
            else:L.new(x,n.inputs[k])
        return n.outputs[0]
    def mixv(f,a,b):
        n=N.new('ShaderNodeMix');n.data_type='VECTOR';L.new(f,n.inputs[0])
        for k,x in((4,a),(5,b)):
            if isinstance(x,tuple):n.inputs[k].default_value=x
            else:L.new(x,n.inputs[k])
        return n.outputs[1]
    nn=geo.outputs['True Normal'];sx=N.new('ShaderNodeSeparateXYZ');L.new(nn,sx.inputs[0]);flat=ma('GREATER_THAN',ma('ABSOLUTE',sx.outputs[2],0),.92)
    t0=vm('NORMALIZE',vm('CROSS_PRODUCT',(0,0,1),nn).outputs[0]).outputs[0];T=mixv(flat,t0,(1,0,0));B=vm('NORMALIZE',vm('CROSS_PRODUCT',nn,T).outputs[0]).outputs[0]
    at=N.new('ShaderNodeAttribute');at.attribute_name='결';T2=mixv(at.outputs['Fac'],T,B);B2=mixv(at.outputs['Fac'],B,T)
    r=ma('MULTIPLY',geo.outputs['Random Per Island'],i.outputs[1]);P=geo.outputs['Position'];d=lambda ax:vm('DOT_PRODUCT',P,ax).outputs['Value']
    c=N.new('ShaderNodeCombineXYZ');L.new(ma('ADD',ma('DIVIDE',d(T2),i.outputs[0]),ma('MULTIPLY',r,37.7)),c.inputs[0]);L.new(ma('ADD',ma('DIVIDE',d(B2),i.outputs[0]),ma('MULTIPLY',r,91.3)),c.inputs[1])
    L.new(c.outputs[0],o.inputs[0]);L.new(T2,o.inputs[1]);L.new(B2,o.inputs[2]);return g
def make(name,s,g):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF']
    def nd(t,**k):
        n=N.new(t);[setattr(n,a,v) for a,v in k.items()];return n
    def ma(op,a,b=0,c=None):
        n=nd('ShaderNodeMath',operation=op)
        for k,x in enumerate((a,b,c)):
            if x is None:continue
            if isinstance(x,(int,float)):n.inputs[k].default_value=x
            else:L.new(x,n.inputs[k])
        return n.outputs[0]
    def rg(v,a,b,lo,hi):
        n=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');L.new(v,n.inputs[0]);[setattr(n.inputs[k+1],'default_value',x) for k,x in enumerate((a,b,lo,hi))];return n.outputs[0]
    geo=nd('ShaderNodeNewGeometry')
    def noise(sc,vec=(1,1,1),det=4):
        q=nd('ShaderNodeMapping');q.inputs['Scale'].default_value=vec;L.new(geo.outputs['Position'],q.inputs[0]);t=nd('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;L.new(q.outputs[0],t.inputs['Vector']);return t.outputs[0]
    def mul(c,f):
        n=nd('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');n.inputs[0].default_value=1;L.new(c,n.inputs[6]);L.new(f,n.inputs[7]);return n.outputs[2]
    def tint(c,f,h):
        n=nd('ShaderNodeMix',data_type='RGBA');L.new(f,n.inputs[0]);L.new(c,n.inputs[6]);n.inputs[7].default_value=(*rgb(h),1);return n.outputs[2]
    fc=nd('ShaderNodeGroup');fc.node_tree=g;fc.inputs[0].default_value=s['size'];fc.inputs[1].default_value=s['island'];T={}
    for kind in('색','노말','거칠기'):
        t=nd('ShaderNodeTexImage');t.image=img(s['tex'],kind);L.new(fc.outputs[0],t.inputs[0]);T[kind]=t.outputs[0]
    # 노말맵: 면 축에 직접 풀어 더한다
    q=nd('ShaderNodeSeparateColor');L.new(T['노말'],q.inputs[0]);out=geo.outputs['Normal']
    def vm(op,a,b):
        n=nd('ShaderNodeVectorMath',operation=op);L.new(a,n.inputs[0]);k='Scale' if op=='SCALE' else 1
        if b is not None:L.new(b,n.inputs[k])
        return n.outputs[0]
    for ch,ax in((0,1),(1,2)):out=vm('ADD',out,vm('SCALE',fc.outputs[ax],ma('MULTIPLY',ma('SUBTRACT',q.outputs[ch],.5),2*s['nor'])))
    out=vm('NORMALIZE',out,None);L.new(out,p.inputs['Normal'])
    src=img(s['tex'],'색');px=np.empty(4*src.size[0]*src.size[1],'f');src.pixels.foreach_get(px);px=px.reshape(-1,4)[::97,:3];px=np.where(px<.04045,px/12.92,((px+.055)/1.055)**2.4);mean=float((px@[.2126,.7152,.0722]).mean())
    bw=nd('ShaderNodeRGBToBW');L.new(T['색'],bw.inputs[0]);lum=ma('ADD',ma('MULTIPLY',ma('SUBTRACT',ma('DIVIDE',bw.outputs[0],mean),1),s['col']),1)
    at=nd('ShaderNodeVertexColor',layer_name='Pigment');hs=nd('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=s.get('sat',1);hs.inputs['Value'].default_value=s.get('tone',1);L.new(at.outputs[0],hs.inputs['Color']);c=mul(hs.outputs[0],lum)
    rr=nd('ShaderNodeMapRange');L.new(T['거칠기'],rr.inputs[0]);rr.inputs[3].default_value,rr.inputs[4].default_value=s['rough'];L.new(rr.outputs[0],p.inputs['Roughness'])
    sz=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sz.inputs[0]);Z=sz.outputs[2];ri=geo.outputs['Random Per Island']
    if name in('화강암 v06','사고석','박물관 화강암'):
        c=mul(c,rg(ri,0,1,.86,1.1));c=mul(c,rg(noise(210,det=1),.36,.5,.62,1.03));c=mul(c,rg(noise(120,det=1),.6,.72,1,1.2))   # 흑운모·장석 알갱이
        c=mul(c,rg(noise(1.6,(1,1,.14),5),.32,.62,.76,1.02))   # 빗물 자국
        if name!='박물관 화강암':c=tint(c,ma('MULTIPLY',rg(noise(.9,det=6),.52,.72,0,.5),rg(Z,0,1.6,1,.25)),'6d6a50')
    if name=='마사토':
        c=mul(c,rg(noise(.06,det=5),.3,.7,.86,1.08));c=mul(c,rg(noise(.7,det=6),.35,.65,.88,1.06));c=mul(c,rg(noise(38,det=2),.6,.68,1,.66));c=mul(c,rg(noise(17,det=3),.62,.7,1,1.25));c=tint(c,rg(noise(.22,det=6),.55,.75,0,.3),'8d7c5e')
    if name=='단청 나무':
        rawm=ma('MULTIPLY',rg(noise(2.2,(1,1,.5),6),.56,.74,0,1),rg(bw.outputs[0],mean*1.6,mean*3.4,0,.4));c=tint(c,rawm,'8a6a4c')
        c=mul(c,rg(noise(.8,(1,1,.6),4),.3,.7,.78,1.08));c=tint(c,ma('MULTIPLY',rg(noise(5,det=5),.55,.8,0,.16),rg(Z,.8,2.4,1,.35)),'b39a80')
    if name=='회벽':c=mul(c,rg(noise(.7,(1,1,.35),5),.3,.7,.82,1.04));c=tint(c,rg(noise(1.4,(1,1,.2),6),.6,.8,0,.35),'8b7b62')
    if name=='한지':c=mul(c,rg(ri,0,1,.88,1.06))
    if name=='기와 v06':
        fz=ma('FRACT',ma('MULTIPLY',Z,6.2));c=mul(c,rg(fz,0,.14,.42,1));c=mul(c,rg(ri,0,1,.7,1.28));c=mul(c,rg(noise(1.2,det=5),.3,.7,.76,1.16));c=tint(c,rg(noise(.8,det=6),.58,.8,0,.38),'76785f');c=tint(c,rg(noise(9,det=4),.64,.78,0,.4),'a9aca4')
        b=nd('ShaderNodeBump');b.inputs['Strength'].default_value=.6;b.inputs['Distance'].default_value=.03;L.new(rg(fz,0,.2,0,1),b.inputs['Height']);L.new(out,b.inputs['Normal']);L.new(b.outputs[0],p.inputs['Normal'])
    ao=nd('ShaderNodeAmbientOcclusion',samples=4);ao.inputs['Distance'].default_value=.45;c=mul(c,rg(ao.outputs['AO'],.15,.85,.5,1))   # 틈새 때
    L.new(c,p.inputs['Base Color']);return m
def dancheong_sheet():
    """창방 머리초 그림: 왼쪽 절반이 끝머리 1.32m, 오른쪽 절반이 가운데 뇌록 바탕"""
    p=D/'단청 머리초.png'
    m=bpy.data.materials.new('단청 머리초');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True);q=N.new('ShaderNodeTexImage');q.image=img('나무벗김','거칠기');uv=N.new('ShaderNodeNewGeometry')
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(t.outputs[0],x.inputs[6]);r=N.new('ShaderNodeTexNoise');r.inputs['Scale'].default_value=2.5;r.inputs['Detail'].default_value=6;L.new(uv.outputs['Position'],r.inputs['Vector']);k=N.new('ShaderNodeMapRange');L.new(r.outputs[0],k.inputs[0]);k.inputs[1].default_value,k.inputs[2].default_value,k.inputs[3].default_value,k.inputs[4].default_value=.3,.7,.72,1.08;L.new(k.outputs[0],x.inputs[7]);L.new(x.outputs[2],N['Principled BSDF'].inputs['Base Color']);N['Principled BSDF'].inputs['Roughness'].default_value=.6;return m
def build():
    g=group();M={k:make(k,s,g) for k,s in SPEC.items()};M['단청 머리초']=dancheong_sheet()
    m=bpy.data.materials.new('박물관 유리');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.012,.02,.026,1);p.inputs['Roughness'].default_value=.06;M[m.name]=m
    m=bpy.data.materials['Dancheong'].copy();m.name='궁 밖 벽';M[m.name]=m;return M
def assign(M):
    """옛 재질 세 가지로 묶인 면을 색으로 갈라 새 재질을 준다. 나무 면에는 결 방향도 적는다."""
    near=lambda C,h,t=.035:(np.abs(C-np.array(rgb(h))).max(1)<t);n=0
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.data.materials or not o.data.materials[0]:continue
        me=o.data;old=me.materials[0].name
        if old not in('Dancheong','Granite','Blue tile') or 'Pigment' not in me.color_attributes:continue
        F=len(me.polygons)
        if not F:continue
        if o.name.startswith('궁 밖 동네'):me.materials[0]=M['궁 밖 벽'];continue
        if old=='Blue tile':   # 지붕 메시에 함께 든 서까래·부연은 단청으로 남긴다
            me.materials[0]=M['기와 v06']
            if not o.name.startswith('박물관 지붕'):
                ls=np.empty(F,'i');me.polygons.foreach_get('loop_start',ls);C=np.empty(len(me.loops)*4,'f');me.color_attributes['Pigment'].data.foreach_get('color',C);C=C.reshape(-1,4)[ls,:3];hi=C.max(1);me.materials.append(M['단청 나무']);me.materials.append(M['회벽']);wd=((C.argmax(1)!=2)&((hi-C.min(1))>.5*hi)&(hi>.02)).astype('i');wd[(C.min(1)>.40)&((hi-C.min(1))<.5*hi)]=2;me.polygons.foreach_set('material_index',wd)   # 밝은 면은 흰 회(마루·막새)
            continue
        if old=='Granite':
            nm='마사토' if o.name=='궁 안 마사토' else '사고석' if o.name.startswith(('담장','궁장')) else '화강암 v06';me.materials[0]=M[nm]
            if o.name=='행각 기단':
                me.materials.append(M['전돌 바닥']);no=np.empty(F*3,'f');me.polygons.foreach_get('normal',no);me.polygons.foreach_set('material_index',(no.reshape(-1,3)[:,2]>.9).astype('i'))
            continue
        ls=np.empty(F,'i');me.polygons.foreach_get('loop_start',ls);lt=np.empty(F,'i');me.polygons.foreach_get('loop_total',lt);C=np.empty(len(me.loops)*4,'f');me.color_attributes['Pigment'].data.foreach_get('color',C);C=C.reshape(-1,4)[ls,:3]
        idx=np.zeros(F,'i');idx[near(C,'f3d9a0')|near(C,'efd6a2')]=1;idx[near(C,'e6d3ae')|near(C,'d8b98a')|near(C,'e4d8bd')|near(C,'efc0a2')|near(C,'ecb79c')|near(C,'efe9dc')]=2
        me.materials[0]=M['단청 나무'];me.materials.append(M['한지']);me.materials.append(M['회벽']);me.polygons.foreach_set('material_index',idx)
        vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
        a,b,c=(co[vi[ls+k]] for k in(0,1,2));e1,e2=b-a,c-b;l=np.where((np.linalg.norm(e1,axis=1)>=np.linalg.norm(e2,axis=1))[:,None],e1,e2);no=np.empty(F*3,'f');me.polygons.foreach_get('normal',no);no=no.reshape(-1,3)
        T=np.cross([0,0,1.],no);ln=np.linalg.norm(T,axis=1);fl=np.abs(no[:,2])>.92;T=np.where(fl[:,None],[1.,0,0],T/np.maximum(ln,1e-6)[:,None]);B=np.cross(no,T);gr=np.abs((l*T).sum(1))<np.abs((l*B).sum(1));at=me.attributes.new('결','FLOAT','FACE');at.data.foreach_set('value',gr.astype('f'));n+=1
    print('재질 배정',n)
