"""v38 실사 룩: PBR 재질, 모서리 닳음, 대기, 하늘, 네 시간대의 빛. EEVEE와 Cycles 양쪽에서 같은 노드를 쓴다.
고칠 때는 위쪽 표(MATS, TIME)만 바꾼다. apply() 전체, settime('노을') 시간 바꾸기."""
import bpy,math,pathlib,sys,time,re
import numpy as np
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from lib import rgb
P=D.parent/'텍스처'/'실사';C4=lambda h:(*rgb(h),1) if isinstance(h,str) else (*h,1)
# 텍스처, 한 장 m, 노멀 세기, 물감 색을 따르는 정도, 밝기, 거칠기 배율, 때, 물때, 모서리 둥글기 m, 닳음, 바닥이끼, 젖는 정도
MATS={'화강암 v06':('화강암',1.2,.75,.40,.94,1.,.55,.45,.013,.42,.30,1.),'화강암 조각':('화강암',.75,.8,.34,.88,1.,.60,.50,0,0,.22,.7),'사고석':('사고석',1.4,1.,.42,.95,1.,.60,.40,.030,.45,.30,.8),'박물관 화강암':('화강암',1.5,.6,.45,1.0,1.,.40,.40,.02,.4,.1,.8),
 '전돌 바닥':('전돌',1.0,.8,.45,1.15,1.,.55,.2,.010,.35,.25,1.),'마사토':('마사토',2.6,.9,.12,.92,1.,.42,0,0,0,.0,.9),'회벽':('회벽',2.2,.7,.80,.98,1.,.34,.42,.008,.18,0,.4),'기와 v06':('기와',.8,.9,.35,1.0,1.,.45,.25,.008,.25,0,1.),
 '단청 나무':('칠나무',1.6,.7,1.,.86,1.,.30,.16,.006,.32,0,.4),'나무 껍질':('껍질',1.7,1.5,.30,.62,1.1,.30,.35,0,0,.15,.6)}
COAT={'기와 v06':(.12,.30),'단청 나무':(.10,.28)}
# az·elev 해(라디안·도), sun 세기, col 색 / sky 하늘 배율 / haze 대기 농도(1/m), hh 대기 높이 m, hz 대기 색, hs 해 쪽으로 물드는 색 / expo 노출 / wet 젖음 / glow lamp silk 등불, pt 점조명, city 창, gl gt 빛번짐, sat con 색
TIME={'아침':dict(az=1.12,elev=19,ang=.7,sun=10.5,col=(1,.72,.44),sky=.74,haze=.00085,hh=62,hz=(.47,.55,.68),hs=(1.25,.80,.46),expo=.12,wet=.10,glow=.16,lamp=.5,silk=.12,pt=0.,city=0.,gl=.28,gt=1.5,sat=1.03,con=1.06),
 '점심':dict(az=-.62,elev=50,ang=.55,sun=7.4,col=(1,.91,.79),sky=1.,haze=.00042,hh=140,hz=(.42,.56,.76),hs=(.55,.52,.46),expo=-.16,wet=0.,glow=.05,lamp=.2,silk=.05,pt=0.,city=0.,gl=.14,gt=2.2,sat=1.05,con=1.07),
 '노을':dict(az=-1.0,elev=12,ang=.8,sun=12.,col=(1,.50,.20),sky=.92,haze=.00075,hh=70,hz=(.34,.22,.21),hs=(1.35,.52,.15),expo=.12,wet=.22,glow=1.0,lamp=2.2,silk=.40,pt=.22,city=.5,gl=.42,gt=1.35,sat=1.04,con=1.07),
 '저녁':dict(az=.75,elev=36,ang=.6,sun=.26,col=(.52,.68,1),sky=1.,haze=.0011,hh=60,hz=(.040,.034,.070),hs=(.03,.04,.07),expo=1.30,wet=.85,glow=.95,lamp=5.0,silk=.60,pt=1.1,city=1.6,gl=1.15,gt=1.0,sat=1.05,con=1.08)}
FL=('haze','hh','wet','glow','lamp','silk','city');CO=('hz','hs');G='빛 v38'
def tg():
    g=bpy.data.node_groups.get(G)
    if g:return g
    g=bpy.data.node_groups.new(G,'ShaderNodeTree');o=g.nodes.new('NodeGroupOutput')
    for k in FL+CO:g.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat' if k in FL else 'NodeSocketColor');n=g.nodes.new('ShaderNodeValue' if k in FL else 'ShaderNodeRGB');n.name=k;g.links.new(n.outputs[0],o.inputs[k])
    n=g.nodes.new('ShaderNodeCombineXYZ');n.name='해 방향';g.interface.new_socket('sd',in_out='OUTPUT',socket_type='NodeSocketVector');g.links.new(n.outputs[0],o.inputs['sd']);return g
def TV(t):
    n=t.nodes.get('빛')
    if not n:n=t.nodes.new('ShaderNodeGroup');n.node_tree=tg();n.name='빛'
    return n.outputs
def kit(t):
    N,L=t.nodes,t.links
    def nd(k,**a):
        n=N.new(k);[setattr(n,x,v) for x,v in a.items()];return n
    def put(s,x):
        if isinstance(x,bpy.types.NodeSocket):L.new(x,s)
        elif x is not None:s.default_value=x
    def ma(op,a,b=None,c=None,cl=False):
        n=nd('ShaderNodeMath',operation=op,use_clamp=cl);[put(n.inputs[i],x) for i,x in enumerate((a,b,c))];return n.outputs[0]
    def vm(op,a,b=None):
        n=nd('ShaderNodeVectorMath',operation=op);put(n.inputs[0],a);put(n.inputs['Scale' if op=='SCALE' else 1],b);return n.outputs['Value' if op in('DOT_PRODUCT','LENGTH') else 0]
    def mx(bl,f,a,b):
        n=nd('ShaderNodeMix',data_type='RGBA',blend_type=bl);put(n.inputs[0],f);put(n.inputs[6],a);put(n.inputs[7],b);return n.outputs[2]
    def rg(v,a,b,lo,hi,ip='SMOOTHSTEP'):
        n=nd('ShaderNodeMapRange',interpolation_type=ip);put(n.inputs[0],v);[put(n.inputs[k+1],x) for k,x in enumerate((a,b,lo,hi))];return n.outputs[0]
    return N,L,nd,ma,vm,mx,rg
def img(f,data):
    i=bpy.data.images.get(f) or bpy.data.images.load(str(P/f));i.colorspace_settings.name='Non-Color' if data else 'sRGB'
    if data:i.alpha_mode='CHANNEL_PACKED'
    return i
def air():
    """대기: 거리와 높이로 짙어지고 해 쪽으로 물드는 안개. 모든 재질의 맨 끝에 붙는다"""
    g=bpy.data.node_groups.get('대기 v38')
    if g:return g
    g=bpy.data.node_groups.new('대기 v38','ShaderNodeTree');g.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader');g.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader');N,L,nd,ma,vm,mx,rg=kit(g);i=nd('NodeGroupInput');o=nd('NodeGroupOutput');T=TV(g)
    d=nd('ShaderNodeCameraData').outputs['View Distance'];ge=nd('ShaderNodeNewGeometry');z=nd('ShaderNodeSeparateXYZ');L.new(ge.outputs['Position'],z.inputs[0]);iv=nd('ShaderNodeSeparateXYZ');L.new(ge.outputs['Incoming'],iv.inputs[0])
    # 높이 안개를 시선을 따라 적분한 값: 평균 밀도 = (e^-z0/h - e^-z1/h)/((z1-z0)/h)
    z1=ma('MAXIMUM',z.outputs[2],0.);z0=ma('MAXIMUM',ma('ADD',z.outputs[2],ma('MULTIPLY',iv.outputs[2],d)),0.);a=ma('EXPONENT',ma('DIVIDE',ma('MULTIPLY',z0,-1.),T['hh']));b=ma('EXPONENT',ma('DIVIDE',ma('MULTIPLY',z1,-1.),T['hh']));dn=ma('MULTIPLY',ma('ADD',ma('ADD',a,b),ma('MULTIPLY',4.,ma('EXPONENT',ma('DIVIDE',ma('MULTIPLY',ma('ADD',z0,z1),-.5),T['hh'])))),1/6)
    f=ma('SUBTRACT',1.,ma('EXPONENT',ma('MULTIPLY',ma('MULTIPLY',dn,ma('MAXIMUM',ma('SUBTRACT',d,12.),0.)),ma('MULTIPLY',T['haze'],-1.))));f=ma('MINIMUM',f,.93)
    s=ma('MAXIMUM',ma('MULTIPLY',vm('DOT_PRODUCT',ge.outputs['Incoming'],T['sd']),-1.),0.);c=mx('ADD',ma('ADD',ma('MULTIPLY',ma('POWER',s,5.),.42),ma('MULTIPLY',ma('POWER',s,28.),.5)),T['hz'],T['hs']);e=nd('ShaderNodeEmission');L.new(c,e.inputs[0]);x=nd('ShaderNodeMixShader');L.new(ma('MULTIPLY',f,nd('ShaderNodeLightPath').outputs['Is Camera Ray']),x.inputs[0]);L.new(i.outputs[0],x.inputs[1]);L.new(e.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return g
def finish(m,shader):
    N,L=m.node_tree.nodes,m.node_tree.links;o=next((n for n in N if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output),None) or N.new('ShaderNodeOutputMaterial');a=N.new('ShaderNodeGroup');a.node_tree=air();a.name='대기';L.new(shader,a.inputs[0]);L.new(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
def weld(me,co,cnt,sm):
    """점이 겹쳐 있을 뿐 이어진 자리(부채꼴 윗면이 한 바퀴 돌아 만나는 금)는 모서리로 세지 않는다. 같은 덩어리 안에서 자리가 같은 끝 모서리끼리 합친다"""
    b=np.flatnonzero(cnt==1)
    if len(b)<2:return cnt,sm
    ed=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);_,pid=np.unique(np.round(co*2e3).astype(np.int64),axis=0,return_inverse=True);pid=pid.ravel();k=np.sort(pid[ed[b]],1);ok=k[:,0]!=k[:,1];b,k=b[ok],k[ok];_,iv,ct=np.unique(k,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel();d=ct[iv]>1;b,k=b[d],k[d]
    if not len(b):return cnt,sm
    lab=np.arange(len(co))
    while 1:
        m=np.minimum(lab[ed[:,0]],lab[ed[:,1]]);l=lab.copy();np.minimum.at(l,ed[:,0],m);np.minimum.at(l,ed[:,1],m);l=l[l]
        if (l==lab).all():break
        lab=l
    _,iv,ct=np.unique(np.concatenate([k,lab[ed[b,0]][:,None]],1),axis=0,return_inverse=True,return_counts=True);iv=iv.ravel();S=np.zeros((len(ct),3));np.add.at(S,iv,sm[b]);t=ct[iv]==2;cnt,sm=cnt.copy(),sm.copy();cnt[b[t]]=2;sm[b[t]]=S[iv[t]];SEAM[me.name]=int(t.sum());return cnt,sm
SEAM={}
def seams():
    """이음새 금이 있는 메시를 찾아 '모'를 다시 잰다(멀리 볼 때 쓰는 가벼운 메시까지)"""
    import numpy as np
    U={};t0=time.time()
    for o in bpy.data.objects:
        if o.type=='MESH':
            for me in[o.data]+[bpy.data.meshes[o.data[q]] for q in('먼1','먼2') if q in o.data and o.data[q] in bpy.data.meshes]:U.setdefault(me,o)
    bad=[]
    for me,o in U.items():
        if '모' not in me.attributes or not len(me.edges):continue
        sc=max(abs(x) for x in o.matrix_world.to_scale());co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);ei=np.empty(len(me.loops),'i');me.loops.foreach_get('edge_index',ei);cnt=np.bincount(ei,minlength=len(me.edges));weld(me,co.reshape(-1,3)*sc,cnt,np.zeros((len(me.edges),3)))
        if SEAM.get(me.name):bad.append(me);me.color_attributes.remove(me.color_attributes['모'])
    print('이음새 메시',len(bad),[(m.name,SEAM[m.name]) for m in bad][:30],round(time.time()-t0),'초',flush=True);tmp=[]
    for me in bad:
        if not any(o.data==me for o in bpy.data.objects):q=bpy.data.objects.new('_임시',me);q.matrix_world=U[me].matrix_world.copy();tmp.append(q)
    edges()
    for q in tmp:bpy.data.objects.remove(q)
def edges():
    """면마다 네 모서리까지의 거리(m)를 한 색에 적는다('모'). 꺾인 모서리만 0이 되고, 그림 없이도 둥근 모서리와 닳은 자국을 만들 수 있다. 1 = 1.2m 이상"""
    W={k for k,s in MATS.items() if s[8]};n=0;t0=time.time();seen=set()
    for o in bpy.data.objects:
        if o.type!='MESH' or o.data in seen or not any(m and m.name in W for m in o.data.materials) or '모' in o.data.attributes:continue
        me=o.data;seen.add(me);F=len(me.polygons)
        if F<1:continue
        sc=max(abs(x) for x in o.matrix_world.to_scale());ls=np.empty(F,'i');me.polygons.foreach_get('loop_start',ls);lt=np.empty(F,'i');me.polygons.foreach_get('loop_total',lt);E=len(me.edges);nl=len(me.loops);ei=np.empty(nl,'i');me.loops.foreach_get('edge_index',ei);vi=np.empty(nl,'i');me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)*sc;no=np.empty(F*3,'f');me.polygons.foreach_get('normal',no);no=no.reshape(-1,3)
        fp=np.repeat(np.arange(F),lt);cnt=np.bincount(ei,minlength=E);sm=np.zeros((E,3));np.add.at(sm,ei,no[fp]);cnt,sm=weld(me,co,cnt,sm);dot=(np.einsum('ij,ij->i',sm,sm)-2)/2;sharp=(cnt!=2)|(dot<.82)   # 35도 넘게 꺾였거나 끝나는 모서리
        out=np.ones((nl,4),'f');q=np.flatnonzero(lt==4)
        if len(q):
            L=ls[q][:,None]+np.arange(4);p=co[vi[L]];s=sharp[ei[L]]
            for k in range(4):   # k번째 모서리(k→k+1)에서 맞은편 두 점까지 거리
                a,b=p[:,k],p[:,(k+1)%4];u=b-a;s[:,k]&=np.linalg.norm(u,axis=1)>1e-4;u/=np.maximum(np.linalg.norm(u,axis=1),1e-6)[:,None]
                for j in(2,3):r=p[:,(k+j)%4]-a;h=np.linalg.norm(r-(r*u).sum(1)[:,None]*u,axis=1);out[L[:,(k+j)%4],k]=np.where(s[:,k],np.clip(h/1.2,0,1),1)
                for j in(0,1):out[L[:,(k+j)%4],k]=np.where(s[:,k],0,1)
        # 알파는 선형, RGB는 sRGB로 저장되므로 color(선형) 값으로 넣는다
        me.color_attributes.new('모','BYTE_COLOR','CORNER').data.foreach_set('color',out.ravel());n+=1
    print('모서리 거리',n,'개 메시',round(time.time()-t0),'초',flush=True)
def slabs():
    """바닥돌·판석: 윗면이 부채꼴로 나뉘어 있어 부드럽게 칠하면 피라미드처럼 보인다. 넓은 면은 평평하게 칠하고 '모'를 다시 잰다"""
    W={k for k,s in MATS.items() if s[8]};n=0
    for me in bpy.data.meshes:
        F=len(me.polygons)
        if not F or not any(m and m.name in W for m in me.materials) or not me.loops:continue
        lt=np.empty(F,'i');me.polygons.foreach_get('loop_total',lt);ls=np.empty(F,'i');me.polygons.foreach_get('loop_start',ls);vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);q=lt==4;L=vi[ls[q][:,None]+np.arange(4)];dg=np.zeros(F,bool);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);p=co.reshape(-1,3)[L];dg[np.flatnonzero(q)]=np.any([np.abs(p[:,k]-p[:,(k+1)%4]).sum(1)<1e-5 for k in range(4)],axis=0)
        if dg.sum()<4:continue
        ar=np.empty(F,'f');me.polygons.foreach_get('area',ar);sm=np.zeros(F,bool);me.polygons.foreach_get('use_smooth',sm);sm[(ar>.05)&dg]=False;me.polygons.foreach_set('use_smooth',sm);a=me.color_attributes.get('모')
        if a:me.color_attributes.remove(a)
        me.update();n+=1
    print('판석 메시',n,flush=True);edges()
def surface(name,s,uv):
    m=bpy.data.materials[name];tex,size,nor,pig,val,rgh,dirt,strk,bev,wear,moss,wetk=s;t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);T=TV(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');geo=nd('ShaderNodeNewGeometry');ri=geo.outputs['Random Per Island'];ground=name in('마사토','전돌 바닥');stone=tex in('화강암','사고석','전돌')
    f=nd('ShaderNodeGroup');f.node_tree=uv;f.inputs[0].default_value=1.;f.inputs[1].default_value=0;U=f.outputs[0]
    # 조각마다 자리를 옮겨 읽어 같은 무늬가 이어지지 않게 한다
    off=nd('ShaderNodeCombineXYZ');L.new(ma('MULTIPLY',ri,37.7),off.inputs[0]);L.new(ma('MULTIPLY',ri,91.3),off.inputs[1]);u=vm('SCALE',U,1/size);u=vm('ADD',u,off.outputs[0]) if name not in('마사토','나무 껍질','화강암 조각') else u
    box=name=='화강암 조각'
    def tx(f_,data,vec):
        q=nd('ShaderNodeTexImage');q.image=img(f_,data)
        if box and f_!='얼룩.png':q.projection='BOX';q.projection_blend=.35;L.new(vm('SCALE',OP,1/size),q.inputs[0])
        else:L.new(vec,q.inputs[0])
        return q
    if box:
        oi=nd('ShaderNodeObjectInfo');vt=nd('ShaderNodeVectorTransform',vector_type='VECTOR',convert_from='OBJECT',convert_to='WORLD');vt.inputs[0].default_value=(0,0,1);OP=vm('ADD',vm('SCALE',nd('ShaderNodeTexCoord').outputs['Object'],vm('LENGTH',vt.outputs[0])),vm('SCALE',(7.3,3.1,5.7),oi.outputs['Random']))
    A=tx(tex+'_색.png',False,u);B=tx(tex+'_결.png',True,u);b=nd('ShaderNodeSeparateColor');L.new(B.outputs[0],b.inputs[0]);H=B.outputs[1]
    M1=nd('ShaderNodeSeparateColor');L.new(tx('얼룩.png',True,vm('SCALE',U,1/17.3)).outputs[0],M1.inputs[0]);q=tx('얼룩.png',True,vm('ADD',vm('SCALE',U,1/3.1),(.37,.11,0)));M2=nd('ShaderNodeSeparateColor');L.new(q.outputs[0],M2.inputs[0]);big,mid,st=M1.outputs[0],M2.outputs[1],M2.outputs[2];fine=q.outputs[1]
    up=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['True Normal'],up.inputs[0]);nz=up.outputs[2];wall=rg(ma('ABSOLUTE',nz),.35,.75,1,0);flat=rg(nz,.80,.97,0,1);pz=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],pz.inputs[0]);Z=pz.outputs[2]
    # 색: 물감 색은 결을 살린 채 정한 만큼만 따른다
    pg=nd('ShaderNodeVertexColor',layer_name='Pigment').outputs[0];c=A.outputs[0]
    if name=='단청 나무':
        hs=nd('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.90;hs.inputs['Value'].default_value=val*2;L.new(pg,hs.inputs['Color']);c=mx('MULTIPLY',1.,c,hs.outputs[0])
    elif name=='회벽':c=mx('MULTIPLY',1.,vm('SCALE',c,1/.63),vm('SCALE',pg,val*.80))
    else:
        bw=nd('ShaderNodeRGBToBW');L.new(pg,bw.inputs[0]);tint=vm('SCALE',pg,ma('DIVIDE',1.,ma('MAXIMUM',bw.outputs[0],.02)));c=mx('MULTIPLY',pig,c,tint);k={'화강암':.42,'사고석':.42,'전돌':.24,'기와':.10}.get(tex,.3);c=vm('SCALE',c,ma('MULTIPLY',val,rg(ma('DIVIDE',bw.outputs[0],k),.35,1.9,.78,1.16)))
    c=vm('SCALE',c,ma('MULTIPLY',rg(ri,0,1,.86,1.10,'LINEAR') if name not in('마사토','나무 껍질') else 1.,rg(big,.22,.78,1-.16*(1+dirt),1.10)))
    if name in('화강암 v06','화강암 조각','사고석','박물관 화강암'):
        # 돌마다 누런 돌과 푸른 돌이 섞이고, 비바람 맞은 자리는 황갈색으로 물든다
        c=mx('MULTIPLY',.75,c,mx('MIX',ma('FRACT',ma('MULTIPLY',ri,17.13)),C4((1.05,1.0,.90)),C4((.94,.99,1.05))))
        c=mx('MULTIPLY',ma('MULTIPLY',rg(ma('ADD',ma('MULTIPLY',mid,.55),ma('MULTIPLY',fine,.45)),.50,.66,0,1),.42),c,C4((.93,.80,.63)))
    if name=='화강암 조각':   # 새긴 골에는 때가 앉고 튀어나온 곳은 닳아 밝다(Cycles에서만 굴곡을 읽는다)
        pt=geo.outputs['Pointiness'];c=mx('MULTIPLY',rg(pt,.40,.495,.85,0),c,C4((.40,.34,.27)));c=mx('MIX',rg(pt,.515,.60,0,.30),c,mx('ADD',1.,vm('SCALE',c,1.25),C4((.015,.013,.010))))
    # 때: 넓은 얼룩과 잔얼룩이 겹치는 자리, 벽에는 세로 물때, 땅 가까이는 튄 흙
    dm=ma('MULTIPLY',rg(ma('ADD',ma('MULTIPLY',mid,.6),ma('MULTIPLY',big,.4)),.50,.68,0,1),dirt);c=mx('MULTIPLY',dm,c,C4((.60,.555,.49)) if stone else C4((.72,.66,.58)))
    if strk:c=mx('MULTIPLY',ma('MULTIPLY',ma('MULTIPLY',rg(st,.52,.80,0,1),wall),strk),c,C4((.42,.40,.38)))
    if name in('화강암 v06','사고석','회벽','단청 나무','화강암 조각'):c=mx('MULTIPLY',ma('MULTIPLY',ma('MULTIPLY',rg(ma('ADD',Z,ma('MULTIPLY',ma('SUBTRACT',mid,.5),1.1)),.05,.95,1,0),wall),.55),c,C4((.55,.47,.37)))
    if moss:c=mx('MIX',ma('MULTIPLY',ma('MULTIPLY',rg(ma('ADD',ma('MULTIPLY',big,.55),ma('MULTIPLY',mid,.45)),.60,.74,0,1),rg(fine,.40,.62,0,1)),moss),c,C4((.115,.125,.062)))
    if name=='나무 껍질':c=mx('MULTIPLY',1.,c,(.98,.80,.63,1))
    if name=='마사토':
        c=mx('MIX',ma('MULTIPLY',rg(big,.56,.74,0,1),.45),c,C4((.27,.21,.15)));c=mx('MIX',ma('MULTIPLY',rg(mid,.60,.80,0,1),.30),c,C4((.50,.43,.33)))
    r=ma('MULTIPLY',b.outputs[2],rgh);r=ma('ADD',r,ma('MULTIPLY',ma('SUBTRACT',mid,.5),.30));n=geo.outputs['Normal']
    # 노멀: 면의 가로·세로축에 바로 풀어 더한다(탄젠트 없이 두 엔진에서 같다)
    if not box:
        for ch,ax in((0,1),(1,2)):n=vm('ADD',n,vm('SCALE',f.outputs[ax],ma('MULTIPLY',ma('SUBTRACT',b.outputs[ch],.5),2*nor)))
        n=vm('NORMALIZE',n)
    else:bp=nd('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.006;L.new(H,bp.inputs['Height']);n=bp.outputs[0]
    if bev:
        e=nd('ShaderNodeVertexColor',layer_name='모');es=nd('ShaderNodeSeparateColor');L.new(e.outputs[0],es.inputs[0]);d=ma('MULTIPLY',ma('MINIMUM',ma('MINIMUM',es.outputs[0],es.outputs[1]),ma('MINIMUM',es.outputs[2],e.outputs[1])),1.2);dn=ma('ADD',d,ma('MULTIPLY',ma('SUBTRACT',mid,.5),bev*1.1));dn=ma('ADD',dn,ma('MULTIPLY',ma('SUBTRACT',H,.5),bev*.7))
        has=ma('GREATER_THAN',ma('ADD',ma('ADD',es.outputs[0],es.outputs[1]),ma('ADD',es.outputs[2],e.outputs[1])),.001)   # '모'가 없는 메시는 그대로 둔다
        far=rg(nd('ShaderNodeCameraData').outputs['View Distance'],25,70,1,0);ed=ma('MULTIPLY',rg(dn,bev*.25,bev*1.25,1,0),has)
        c=mx('MIX',ma('MULTIPLY',ed,wear*.55),c,mx('ADD',1.,vm('SCALE',c,1.28),C4((.018,.016,.013))));
        if stone:c=mx('MULTIPLY',ma('MULTIPLY',rg(d,.0,.007,1,0),ma('MULTIPLY',has,.62)),c,C4((.36,.32,.27)))
        bp=nd('ShaderNodeBump');L.new(ma('MULTIPLY',far,.85),bp.inputs['Strength']);bp.inputs['Distance'].default_value=bev*.8;L.new(ma('MULTIPLY',rg(dn,0,bev*1.3,0,1),has),bp.inputs['Height']);L.new(n,bp.inputs['Normal']);n=bp.outputs[0]
    # 젖음: 전체가 짙어지고, 평평하고 낮은 자리에 물이 고여 거울이 된다
    w=ma('MULTIPLY',T['wet'],wetk)
    if stone or ground:
        lev=ma('ADD',ma('MULTIPLY',big,.5),ma('ADD',ma('MULTIPLY',mid,.42),ma('MULTIPLY',H,.12)));pu=ma('MULTIPLY',ma('MULTIPLY',rg(ma('SUBTRACT',ma('ADD',lev,ma('MULTIPLY',w,.20)),.70),-.03,.07,0,1),flat),rg(w,.05,.5,0,1));n=vm('NORMALIZE',mx('MIX',ma('MULTIPLY',pu,.94),n,(0,0,1,1)));r=ma('MULTIPLY',r,ma('SUBTRACT',1.,ma('MULTIPLY',w,.50)));r=mx('MIX',pu,r,(.035,)*3+(1,));c=vm('SCALE',c,ma('SUBTRACT',1.,ma('MULTIPLY',w,ma('ADD',.34,ma('MULTIPLY',pu,.30)))))
    else:r=ma('MULTIPLY',r,ma('SUBTRACT',1.,ma('MULTIPLY',w,.42)));c=vm('SCALE',c,ma('SUBTRACT',1.,ma('MULTIPLY',w,.22)))
    L.new(c,p.inputs['Base Color']);L.new(r,p.inputs['Roughness']);L.new(n,p.inputs['Normal']);p.inputs['Specular IOR Level'].default_value=.5 if name!='마사토' else .35
    if name in COAT:p.inputs['Coat Weight'].default_value,p.inputs['Coat Roughness'].default_value=COAT[name]
    finish(m,p.outputs[0])
def strip(m):
    """옛 안개를 떼고 새 대기를 붙인다. 나머지 노드는 그대로 두되 두 엔진에서 느리기만 한 AO·베벨은 뺀다"""
    t=m.node_tree;N,L=t.nodes,t.links;o=next((n for n in N if n.bl_idname=='ShaderNodeOutputMaterial' and n.inputs[0].is_linked),None)
    if not o:print('출력 없음',m.name);return
    s=o.inputs[0].links[0].from_socket
    if s.node.bl_idname=='ShaderNodeMixShader' and any(l.from_node.name.startswith('안개') for l in s.node.inputs[2].links):s=s.node.inputs[1].links[0].from_socket
    for q in [x for x in N if x.bl_idname in('ShaderNodeAmbientOcclusion','ShaderNodeBevel')]:
        for l in list(q.outputs['AO' if q.bl_idname.endswith('Occlusion') else 0].links):
            k=l.to_socket;L.remove(l)
            if q.bl_idname.endswith('Occlusion'):k.default_value=1. if isinstance(k.default_value,float) else k.default_value
    old=N.get('시간')
    if old:   # 옛 시간 값 → 새 값
        T=TV(t);MAP={'glow':'glow','lamp':'lamp','silk':'silk','city':'city'}
        for so in old.outputs:
            for l in list(so.links):
                k=l.to_socket
                if so.name in MAP:L.new(T[MAP[so.name]],k)
                else:
                    L.remove(l)
                    if so.name=='amb':k.default_value=0.
        N.remove(old)
    finish(m,s);prune(t)
def prune(t):
    """출력에 닿지 않는 노드를 지운다"""
    keep=set();q=[n for n in t.nodes if n.bl_idname=='ShaderNodeOutputMaterial']
    while q:
        n=q.pop()
        if n.name in keep:continue
        keep.add(n.name);q+=[l.from_node for i in n.inputs for l in i.links]
    [t.nodes.remove(n) for n in list(t.nodes) if n.name not in keep]
def special(only=None):
    M=bpy.data.materials
    def pr(n):return next(x for x in M[n].node_tree.nodes if x.bl_idname=='ShaderNodeBsdfPrincipled')
    def hsv(n,h,s,v):
        t=M[n].node_tree;p=pr(n);k=p.inputs['Base Color'];q=t.nodes.new('ShaderNodeHueSaturation');q.inputs['Hue'].default_value,q.inputs['Saturation'].default_value,q.inputs['Value'].default_value=h,s,v
        if k.is_linked:t.links.new(k.links[0].from_socket,q.inputs['Color'])
        else:q.inputs['Color'].default_value=k.default_value
        t.links.new(q.outputs[0],k);return q.outputs[0]
    for n,a in{'나뭇잎':(.495,.92,.95),'Leaf':(.497,.92,1.0),'grass_path_2':(.495,.72,.78),'산 지면':(.49,.70,.55),'단청 머리초':(.5,.88,.86),'보 머리초':(.5,.88,.86),'궁 밖 벽':(.5,.70,.9)}.items():
        if n in M and not only:hsv(n,*a)
    for n in() if only else('나뭇잎','Leaf'):   # 잎: 앞면은 매끈하게 빛나고 뒤에서 든 해가 노란 초록으로 비친다
        m=M[n];t=m.node_tree;N,L,nd,ma,vm,mx,rg=kit(t);p=pr(n);c=p.inputs['Base Color'].links[0].from_socket;p.inputs['Roughness'].default_value=.58;p.inputs['Subsurface Weight'].default_value=0;p.inputs['Specular IOR Level'].default_value=.28;tr=nd('ShaderNodeBsdfTranslucent');L.new(mx('MULTIPLY',1.,vm('SCALE',c,2.6),(1.0,.96,.42,1)),tr.inputs[0]);x=nd('ShaderNodeMixShader');x.inputs[0].default_value=.38;out=[l.to_socket for l in p.outputs[0].links];L.new(p.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2])
        for s in out:
            if s.node!=x:L.new(x.outputs[0],s)
    # 못물: 깊은 녹갈색, 두 겹 잔물결. 바람은 '물결' 값(4D 잡음의 W)
    for n,deep in() if only else(('연못 반사',(.010,.024,.017)),('Water',(.012,.024,.020))):
        m=M[n];t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');g=nd('ShaderNodeNewGeometry').outputs['Position'];p.inputs['Base Color'].default_value=(*deep,1);p.inputs['IOR'].default_value=1.333;p.inputs['Specular IOR Level'].default_value=.5;w=nd('ShaderNodeValue');w.name='물결'
        def wave(sc,sq,ro,sp,det):
            q=nd('ShaderNodeMapping');q.inputs['Scale'].default_value=sq;q.inputs['Rotation'].default_value=(0,0,ro);L.new(g,q.inputs[0]);z=nd('ShaderNodeTexNoise',noise_dimensions='4D');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=det;L.new(q.outputs[0],z.inputs['Vector']);L.new(ma('MULTIPLY',w.outputs[0],sp),z.inputs['W']);return z.outputs[0]
        calm=rg(wave(.045,(1,1.7,1),.4,.05,2),.38,.62,.25,1);h=ma('ADD',ma('MULTIPLY',wave(.55,(.6,1.5,1),.2,.5,2),1.),ma('MULTIPLY',wave(3.1,(.7,1.9,1),.55,.9,2),ma('MULTIPLY',calm,.20)));bp=nd('ShaderNodeBump');bp.inputs['Strength'].default_value=.30;bp.inputs['Distance'].default_value=.075;L.new(h,bp.inputs['Height']);L.new(bp.outputs[0],p.inputs['Normal']);L.new(rg(calm,.25,1,.02,.075),p.inputs['Roughness']);finish(m,p.outputs[0])
    # 혼천의·향로: 금빛을 낮춰 묵은 청동으로
    for n,base,pat in(('놋',(.205,.130,.055),.72),('Bronze',(.24,.165,.085),.6)):
        m=M[n];t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');g=nd('ShaderNodeNewGeometry');z=nd('ShaderNodeTexNoise');z.inputs['Scale'].default_value=5.5;z.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],z.inputs['Vector']);k=rg(ma('ADD',z.outputs[0],ma('MULTIPLY',ma('SUBTRACT',g.outputs['Pointiness'],.5),-1.5)),.44,.68,0,1);L.new(mx('MIX',ma('MULTIPLY',k,pat),C4(base),C4((.075,.090,.070))),p.inputs['Base Color']);L.new(rg(k,0,1,1,.35),p.inputs['Metallic']);L.new(rg(k,0,1,.42,.78),p.inputs['Roughness']);finish(m,p.outputs[0])
    if only:return
    # 창호지: 불빛이 칸마다 번지고, 낮에는 때 탄 종이
    m=M['한지'];t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);T=TV(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');q=nd('ShaderNodeSeparateXYZ');L.new(nd('ShaderNodeAttribute',attribute_name='창').outputs['Vector'],q.inputs[0]);u,v,r=q.outputs;dx=ma('MULTIPLY',ma('SUBTRACT',u,rg(r,0,1,-.25,.25)),.62);dy=ma('MULTIPLY',ma('SUBTRACT',v,.40),1.2);k=rg(ma('SQRT',ma('ADD',ma('MULTIPLY',dx,dx),ma('MULTIPLY',dy,dy))),0,.95,1,0);z=nd('ShaderNodeTexNoise');z.inputs['Scale'].default_value=9;z.inputs['Detail'].default_value=5;L.new(nd('ShaderNodeNewGeometry').outputs['Position'],z.inputs['Vector']);pp=rg(z.outputs[0],.3,.7,.86,1.08)
    L.new(vm('SCALE',(.60,.555,.455),pp),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.92;L.new(vm('SCALE',mx('MIX',k,(1,.27,.045,1),(1,.44,.12,1)),pp),p.inputs['Emission Color']);L.new(ma('MULTIPLY',ma('MULTIPLY',ma('ADD',.22,ma('MULTIPLY',k,.95)),rg(r,0,1,.55,1.25)),T['glow']),p.inputs['Emission Strength']);finish(m,p.outputs[0])
def thicken(name,ground,box,k,j=.16):
    """잔디점이 성근 자리만 촘촘히 심는다. box=(x0,x1,y0,y1), k=점마다 더 심을 수. ground 위에 떨어지는 점만 남긴다"""
    import numpy as np
    from mathutils import Vector
    o=bpy.data.objects[name];me=o.data;M=o.matrix_world;MI=M.inverted();n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);wo=co@np.array(M.to_3x3()).T+np.array(M.translation);S=np.flatnonzero((wo[:,0]>box[0])&(wo[:,0]<box[1])&(wo[:,1]>box[2])&(wo[:,1]<box[3]));r=np.random.default_rng(7);g=bpy.data.objects[ground];gi=g.matrix_world.inverted();I=[];P=[]
    D=[x for x in bpy.data.objects if x.type=='MESH' and x.name in('앞마당 돌',)]
    for i in np.repeat(S,k):
        w=Vector((wo[i,0]+r.normal(0,j),wo[i,1]+r.normal(0,j),wo[i,2]+2));h,q,_,_=g.ray_cast(gi@w,gi.to_3x3()@Vector((0,0,-1)))
        if not h:continue
        z=(g.matrix_world@q).z
        if any((lambda t:t[0] and (d.matrix_world@t[1]).z>z)(d.ray_cast(d.matrix_world.inverted()@w,Vector((0,0,-1)))) for d in D):continue
        I.append(i);P.append(MI@Vector((w.x,w.y,z)))
    I=np.array(I,int);m=len(I);A=[a for a in me.attributes if a.domain=='POINT' and a.name!='position' and not a.name.startswith('.')];K={'FLOAT':('value',1,'f'),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT_COLOR':('color',4,'f'),'BYTE_COLOR':('color',4,'f'),'FLOAT2':('vector',2,'f'),'BOOLEAN':('value',1,'?')};V={}
    for a in A:
        f,c,t=K[a.data_type];b=np.empty(n*c,t);a.data.foreach_get(f,b);V[a.name]=(f,b.reshape(n,c))
    me.vertices.add(m);me.vertices.foreach_set('co',np.concatenate([co,np.array(P,'f').reshape(-1,3)]).ravel())
    for a,(f,b) in V.items():
        e=b[I].copy()
        if b.dtype=='f' and b.shape[1]==1:e*=r.uniform(.50,.95,(m,1)).astype('f')
        me.attributes[a].data.foreach_set(f,np.concatenate([b,e]).ravel())
    me.update();print('촘촘히',name,len(S),'→',len(S)+m,list(V),flush=True)
def soil(names):
    """화단 바닥: 매끈한 초록 판을 흙, 이끼, 마른 잎 부스러기로 바꾼다"""
    M=bpy.data.materials;m=M.get('화단 흙') or M.new('화단 흙');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');P=nd('ShaderNodeNewGeometry').outputs['Position']
    def nz(s,d,r=.55):q=nd('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d;q.inputs['Roughness'].default_value=r;L.new(P,q.inputs['Vector']);return q.outputs[0]
    a,b,g=nz(1.7,5),nz(11,6,.65),nz(90,4,.7);c=mx('MIX',rg(b,.35,.68,0,1),C4((.060,.040,.024)),C4((.150,.105,.066)));c=mx('MIX',ma('MULTIPLY',rg(ma('ADD',ma('MULTIPLY',a,.6),ma('MULTIPLY',b,.4)),.44,.58,0,1),.80),c,C4((.060,.088,.026)));c=mx('MIX',ma('MULTIPLY',rg(g,.62,.70,0,1),.55),c,C4((.23,.165,.090)));c=vm('SCALE',c,rg(g,.3,.7,.72,1.2));L.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.93;p.inputs['Specular IOR Level'].default_value=.2
    u=nd('ShaderNodeBump');u.inputs['Strength'].default_value=.9;u.inputs['Distance'].default_value=.03;L.new(ma('ADD',ma('MULTIPLY',b,.7),ma('MULTIPLY',g,.3)),u.inputs['Height']);L.new(u.outputs[0],p.inputs['Normal']);finish(m,p.outputs[0])
    for n in names:
        for i in range(len(bpy.data.objects[n].data.materials)):bpy.data.objects[n].data.materials[i]=m
def veins(me):
    """떨어진 잎 조각마다 가운데와 반지름을 재서 '잎맥' 색으로 적는다"""
    import numpy as np
    n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);lab=np.arange(n)
    for _ in range(300):
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]);l2=lab.copy();np.minimum.at(l2,e[:,0],m);np.minimum.at(l2,e[:,1],m)
        if (l2==lab).all():break
        lab=l2
    u,iv,ct=np.unique(lab,return_inverse=True,return_counts=True);cen=np.stack([np.bincount(iv,co[:,k])/ct for k in range(3)],1);d=co-cen[iv];r=np.hypot(d[:,0],d[:,1]);R=np.zeros(len(u),'f');np.maximum.at(R,iv,r);hz=np.zeros(len(u),'f');np.maximum.at(hz,iv,np.abs(d[:,2]));ok=(R>.10)&(hz<R*.7)&(ct>40);o=np.zeros((n,4),'f');o[:,0]=d[:,0]/np.maximum(R[iv],1e-5)*.5+.5;o[:,1]=d[:,1]/np.maximum(R[iv],1e-5)*.5+.5;o[:,2]=ok[iv];o[:,3]=1
    a=me.color_attributes.get('잎맥') or me.color_attributes.new('잎맥','FLOAT_COLOR','POINT');a.data.foreach_set('color',o.ravel());print('잎맥',me.name,int(ok.sum()),flush=True)
def pads():
    """연잎: 나무껍질로 묶여 있던 연잎과 줄기를 물기 도는 초록 잎으로 바꾼다"""
    M=bpy.data.materials;m=M.get('연잎') or M.new('연잎');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');g=nd('ShaderNodeNewGeometry');z=nd('ShaderNodeTexNoise');z.inputs['Scale'].default_value=2.3;z.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],z.inputs['Vector'])
    f=nd('ShaderNodeTexNoise');f.inputs['Scale'].default_value=38;f.inputs['Detail'].default_value=3;L.new(g.outputs['Position'],f.inputs['Vector']);c=mx('MIX',rg(z.outputs[0],.36,.66,0,1),C4((.030,.085,.026)),C4((.085,.165,.042)));c=mx('MIX',g.outputs['Backfacing'],c,C4((.105,.150,.060)));c=vm('SCALE',c,rg(f.outputs[0],.3,.7,.82,1.12))
    # 잎맥: 잎 가운데에서 스물한 갈래로 뻗고 끝에서 가늘어진다. '잎맥' 색 = 잎 안에서의 자리(가운데 .5)
    v=nd('ShaderNodeVertexColor',layer_name='잎맥');vs=nd('ShaderNodeSeparateColor');L.new(v.outputs[0],vs.inputs[0]);X=ma('SUBTRACT',ma('MULTIPLY',vs.outputs[0],2.),1.);Y=ma('SUBTRACT',ma('MULTIPLY',vs.outputs[1],2.),1.);R=ma('SQRT',ma('ADD',ma('MULTIPLY',X,X),ma('MULTIPLY',Y,Y)));an=ma('ADD',ma('MULTIPLY',ma('ARCTAN2',Y,X),21/6.28318),ma('MULTIPLY',ma('SUBTRACT',z.outputs[0],.5),.8));w=ma('MULTIPLY',ma('ABSOLUTE',ma('SUBTRACT',ma('FRACT',an),.5)),ma('MULTIPLY',R,.30))
    ve=ma('MULTIPLY',ma('MULTIPLY',rg(w,.003,.011,1,0),rg(R,.75,1.0,1,.25)),vs.outputs[2]);ey=ma('MULTIPLY',rg(R,.05,.10,1,0),vs.outputs[2]);ve=ma('MAXIMUM',ve,ey);c=mx('MIX',ma('MULTIPLY',ve,.60),c,C4((.20,.29,.10)));c=vm('SCALE',c,rg(ma('MULTIPLY',R,vs.outputs[2]),.55,1.0,1.0,.80))
    vb=nd('ShaderNodeBump');vb.inputs['Strength'].default_value=.45;vb.inputs['Distance'].default_value=.004;L.new(ve,vb.inputs['Height']);L.new(vb.outputs[0],p.inputs['Normal']);L.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.42;p.inputs['Specular IOR Level'].default_value=.38
    tr=nd('ShaderNodeBsdfTranslucent');L.new(mx('MULTIPLY',1.,vm('SCALE',c,3.2),C4((1.,.95,.40))),tr.inputs[0]);x=nd('ShaderNodeMixShader');x.inputs[0].default_value=.36;L.new(p.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);finish(m,x.outputs[0]);n=0
    U=[o.data for o in bpy.data.objects if o.type=='MESH' and re.search('연꽃|연잎|수련',o.name)];U+=[bpy.data.meshes[k[q]] for k in U for q in('먼1','먼2') if q in k and k[q] in bpy.data.meshes]
    for me in set(U):
        veins(me)
        for i,k in enumerate(me.materials):
            if k and k.name=='나무 껍질':me.materials[i]=m;n+=1
    print('연잎',n,sorted({o.name for o in bpy.data.objects if o.data in U})[:8],flush=True)
def ink():
    """새긴 글씨(품계석)에 먹빛을 다시 넣는다"""
    M=bpy.data.materials;m=M.get('새김 먹') or M.new('새김 먹');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.020,.018,.016,1);p.inputs['Roughness'].default_value=.85;p.inputs['Specular IOR Level'].default_value=.2;n=0
    for o in bpy.data.objects:
        if o.type=='MESH' and re.match(r'품계 \S{3}',o.data.name):
            if not n:print('품계 재질',o.name,o.data.name,[x and x.name for x in o.data.materials])
            for i in range(len(o.data.materials)):o.data.materials[i]=m
            n+=1
    print('품계 글씨',n,flush=True)
def amber():
    """창호 불빛을 호박색으로(이미 입힌 세트용)"""
    n=0
    for x in bpy.data.materials['한지'].node_tree.nodes:
        if x.bl_idname=='ShaderNodeMix' and x.data_type=='RGBA' and abs(x.inputs[6].default_value[1]-.36)<.01:x.inputs[6].default_value=(1,.27,.045,1);x.inputs[7].default_value=(1,.44,.12,1);n+=1
    print('호박색',n,flush=True)
def retune():
    """이미 입힌 세트에 위 표와 색을 다시 넣는다"""
    uv=bpy.data.node_groups['면 좌표'];M=bpy.data.materials
    for k,s in MATS.items():
        if k in M:surface(k,s,uv);prune(M[k].node_tree)
    for n,(h,sa,v) in{'나뭇잎':(.495,.92,.95),'Leaf':(.497,.92,1.0)}.items():
        t=M[n].node_tree.nodes;p=next(x for x in t if x.bl_idname=='ShaderNodeBsdfPrincipled');q=p.inputs['Base Color'].links[0].from_node;q.inputs['Hue'].default_value,q.inputs['Saturation'].default_value,q.inputs['Value'].default_value=h,sa,v;p.inputs['Roughness'].default_value=.58;p.inputs['Specular IOR Level'].default_value=.28
    special(('놋','Bronze'))
def light():
    """해·점조명. 점조명은 가까운 것만 그림자를 만들고 닿는 거리를 끊는다"""
    s=bpy.data.objects['해 · 직사광'];s.data.use_shadow=True;s.data.shadow_maximum_resolution=.002
    if hasattr(s.data,'use_shadow_jitter'):s.data.use_shadow_jitter=False
    for l in bpy.data.lights:
        if l.get('밤 세기'):e=float(l['밤 세기']);l.use_custom_distance=True;l.cutoff_distance=min(26.,5+.055*e+math.sqrt(e)*.55);l.use_shadow=e>=100;l.color=(1,.56,.24)
    for n in('정부서울청사 · 196076051','커튼월 · 창호'):
        if n in bpy.data.objects:bpy.data.objects[n].visible_shadow=False
def world():
    w=bpy.context.scene.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=kit(t);o=nd('ShaderNodeOutputWorld');b=nd('ShaderNodeBackground');b.name='하늘 빛';e=nd('ShaderNodeTexEnvironment');e.name='하늘';L.new(e.outputs[0],b.inputs[0]);L.new(b.outputs[0],o.inputs[0])
    if hasattr(w,'sun_threshold'):w.sun_threshold=0
    if hasattr(w,'probe_resolution'):w.probe_resolution='1024'
    w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=1024
def post():
    """후반: 밝은 곳 번짐 하나와 색. 화면 재생에서도 돈다"""
    S=bpy.context.scene;g=bpy.data.node_groups.new('후반 v38','CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N,L=g.nodes,g.links;r=N.new('CompositorNodeRLayers');b=N.new('CompositorNodeGlare');b.name='번짐';b.inputs['Type'].default_value='Bloom';b.inputs['Quality'].default_value='Medium';b.inputs['Smoothness'].default_value=.6;b.inputs['Size'].default_value=.62;b.inputs['Clamp'].default_value=True;b.inputs['Maximum'].default_value=12;L.new(r.outputs[0],b.inputs[0]);h=N.new('CompositorNodeHueSat');h.name='채도';L.new(b.outputs[0],h.inputs['Image']);o=N.new('NodeGroupOutput');L.new(h.outputs[0],o.inputs[0]);S.compositing_node_group=g;S.render.use_compositing=True
def settime(k):
    T=TIME[k];S=bpy.context.scene;g=tg().nodes;e=math.radians(T['elev']);a=T['az'];s=bpy.data.objects['해 · 직사광']
    for x in FL:g[x].outputs[0].default_value=T[x]
    for x in CO:g[x].outputs[0].default_value=(*T[x],1)
    for i,v in enumerate((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))):g['해 방향'].inputs[i].default_value=v
    s.rotation_mode='XYZ';s.rotation_euler=(math.pi/2-e,0,a);s.data.energy=T['sun'];s.data.color=T['col'];s.data.angle=math.radians(T['ang']);S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=T['expo'];S.view_settings.gamma=1.
    for l in bpy.data.lights:
        if l.get('밤 세기'):l.energy=l['밤 세기']*T['pt']
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.get('밤 세기'):
            h=T['pt']<=0
            if o.hide_viewport!=h:o.hide_viewport=h;o.hide_render=h
    n=S.world.node_tree.nodes;f=f'하늘42_{k}.exr';n['하늘'].image=bpy.data.images.get(f) or bpy.data.images.load(str(P/f));n['하늘 빛'].inputs[1].default_value=T['sky'];c=bpy.data.node_groups['후반 v38'].nodes;c['번짐'].inputs['Strength'].default_value=T['gl'];c['번짐'].inputs['Threshold'].default_value=T['gt'];c['채도'].inputs['Saturation'].default_value=T['sat'];S['시간대']=k
def eevee(q='실시간'):
    S=bpy.context.scene;S.render.engine='BLENDER_EEVEE';e=S.eevee;hi=q!='실시간';e.use_shadows=True;e.shadow_ray_count=2 if hi else 1;e.shadow_step_count=6 if hi else 4;e.shadow_resolution_scale=1.;e.shadow_pool_size='1024';e.use_raytracing=True;e.ray_tracing_method='SCREEN';o=e.ray_tracing_options;o.resolution_scale='1' if hi else '2';o.trace_max_roughness=.35;o.screen_trace_quality=.5 if hi else .25;o.screen_trace_thickness=.5;o.use_denoise=True;e.use_fast_gi=True;e.fast_gi_method='GLOBAL_ILLUMINATION';e.fast_gi_resolution='1' if hi else '2';e.fast_gi_ray_count=3 if hi else 2;e.fast_gi_step_count=12 if hi else 8;e.fast_gi_distance=0;e.fast_gi_thickness_near=.25;e.taa_render_samples=48 if hi else 16;e.taa_samples=16;e.use_taa_reprojection=True
def apply(steps=('geo','mat','light')):
    import texmat
    if 'geo' in steps:edges()
    uv=bpy.data.node_groups['면 좌표'];M=bpy.data.materials
    if 'mat' in steps:
        for m in list(M):
            if m.node_tree and m.users and m.name not in MATS and m.name not in('연못 반사','Water','놋','Bronze','한지'):strip(m)
        for k,s in MATS.items():
            if k in M:surface(k,s,uv)
        special()
        for k in M:
            if k.node_tree and k.users:prune(k.node_tree)
    if 'light' in steps:light();world();post()
    bpy.context.scene['v38']=1;eevee()
