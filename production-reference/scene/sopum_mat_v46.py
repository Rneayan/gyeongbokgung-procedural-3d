"""v46 소품 재질과 도형 도구. 청동, 무쇠, 유기, 주칠, 황토, 옹기, 천, 나무, 음식.
make_v46.py가 읽는다. 색과 거칠기는 아래 재질 함수의 숫자만 바꾸면 된다.
메시마다 세 가지 값을 갖는다: Pigment(색), 결46(윤기, 요철, 비침, 튀밥), 자리46(조각 안에서의 자리, m)"""
import bpy,math
import numpy as np
from math import sin,cos,pi,tau
import real_v38 as V
from lib import rgb
A=np.asarray
def lin(c):return A(rgb(c),float) if isinstance(c,str) else A(c,float)
def wn(p,seed,f=1.,k=6):
    """부드러운 흔들림 -1~1 (p는 (...,3), f는 1m에 몇 번)"""
    r=np.random.default_rng(int(seed)+1000);p=A(p,float);o=0.
    for i in range(k):d=r.normal(size=3);d/=np.linalg.norm(d);o=o+np.sin(p@d*f*(1+.55*i)*tau+r.uniform(0,tau))/(1+.5*i)
    return o/2.6
# ── 메시 통 ─────────────────────────────────────────────
class Bag:
    def __init__(s):s.V=[];s.F=[];s.C=[];s.A=[];s.U=[];s.n=0
    def raw(s,V_,F,C,At,U):s.V.append(A(V_,'f'));s.F.append(A(F,'i')+s.n);s.C.append(A(C,'f'));s.A.append(A(At,'f'));s.U.append(A(U,'f'));s.n+=len(V_)
    def grid(s,X,c,at=(.2,.3,0,0),u=None,wrap=False,flip=False):
        """X (a,b,3). wrap이면 b가 한 바퀴 돌아 이어진다"""
        X=A(X,float);a,b,_=X.shape;i=np.arange(a*b).reshape(a,b);j=np.roll(i,-1,1) if wrap else i[:,1:];i0=i if wrap else i[:,:-1];F=np.stack([i0[:-1],j[:-1],j[1:],i0[1:]],-1).reshape(-1,4)
        if flip:F=F[:,::-1]
        C=lin(c) if isinstance(c,str) else A(c,float);C=C[:,None] if C.ndim==2 else C;at=A(at,float);s.raw(X.reshape(-1,3),F,np.broadcast_to(C,X.shape).reshape(-1,3),np.broadcast_to(at,(a,b,4)).reshape(-1,4),(X if u is None else np.broadcast_to(A(u,float),X.shape)).reshape(-1,3))
    def arr(s):return tuple(np.concatenate(x) for x in(s.V,s.F,s.C,s.A,s.U))
    def put(s,pc,T,R=None,S=1.,tint=None):
        """조각 하나를 여러 번 놓는다. T (k,3), R (k,3,3), S 수 또는 (k,), tint (k,3) 곱하는 색"""
        v,f,c,at,u=pc.arr() if isinstance(pc,Bag) else pc;T=np.atleast_2d(A(T,float));k,n=len(T),len(v);S=np.broadcast_to(A(S,float),k);R=np.broadcast_to(np.eye(3) if R is None else A(R,float),(k,3,3));X=np.einsum('kij,nj->kni',R,v)*S[:,None,None]+T[:,None];C=np.broadcast_to(c,(k,n,3)) if tint is None else c[None]*A(tint,float)[:,None]
        s.raw(X.reshape(-1,3),(f[None]+np.arange(k)[:,None,None]*n).reshape(-1,4),C.reshape(-1,3),np.broadcast_to(at,(k,n,4)).reshape(-1,4),(u[None]*S[:,None,None]+np.arange(k)[:,None,None]*(.37,.91,.53)).reshape(-1,3))
    def make(s,name,mat,cn,link=True):
        if not s.n:return None
        v,f,c,at,u=s.arr();me=bpy.data.meshes.new(name);n=len(f);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype='i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',[True]*n)
        q=me.color_attributes.new('Pigment','FLOAT_COLOR','POINT');q.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel());me.color_attributes.active_color=q
        me.color_attributes.new('결46','FLOAT_COLOR','POINT').data.foreach_set('color',at.astype('f').ravel());me.attributes.new('자리46','FLOAT_VECTOR','POINT').data.foreach_set('vector',u.astype('f').ravel());me.materials.append(mat)
        if not link:return me
        o=bpy.data.objects.new(name,me);bpy.data.collections[cn].objects.link(o);return o
def rz(a):
    a=np.atleast_1d(A(a,float));o=np.zeros((len(a),3,3));o[:,0,0]=o[:,1,1]=np.cos(a);o[:,1,0]=np.sin(a);o[:,0,1]=-o[:,1,0];o[:,2,2]=1;return o
def rx(a):
    a=np.atleast_1d(A(a,float));o=np.zeros((len(a),3,3));o[:,1,1]=o[:,2,2]=np.cos(a);o[:,2,1]=np.sin(a);o[:,1,2]=-o[:,2,1];o[:,0,0]=1;return o
def ry(a):
    a=np.atleast_1d(A(a,float));o=np.zeros((len(a),3,3));o[:,0,0]=o[:,2,2]=np.cos(a);o[:,0,2]=np.sin(a);o[:,2,0]=-o[:,0,2];o[:,1,1]=1;return o
def fil(P,r=.01,k=5):
    """꺾인 자리를 둥글린다"""
    P=A(P,float);out=[P[:1]];t=np.linspace(0,1,k)[:,None]
    for a,b,c in zip(P,P[1:],P[2:]):
        u,v=a-b,c-b;lu,lv=np.linalg.norm(u)+1e-9,np.linalg.norm(v)+1e-9;d=min(r,lu*.48,lv*.48);p,q=b+u/lu*d,b+v/lv*d;out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    out.append(P[-1:]);return np.concatenate(out)
def dens(P,st):
    P=A(P,float);o=[P[:1]]
    for a,b in zip(P,P[1:]):n=max(1,int(np.linalg.norm(b-a)/st));o.append(a+(b-a)*(np.arange(1,n+1)/n)[:,None])
    return np.concatenate(o)
def lathe(b,P,c,at=(.2,.3,0,0),n=96,o=(0,0,0),r=.006,st=.03,lob=None,dis=None):
    """돌려 깎은 꼴. P [(반지름, 높이)] 아래 바깥에서 위로. c는 색이나 함수(반지름, 높이, 각). lob(각,반지름,높이)=반지름 배수, dis(점)=바깥으로 미는 양"""
    P=dens(fil(P,r),st);t=np.linspace(0,tau,n+1)[:-1];R=np.broadcast_to(P[:,:1],(len(P),n)).copy();Z=np.broadcast_to(P[:,1:],R.shape).copy()
    if lob:R=R*lob(t[None],R,Z)
    X=np.stack([R*np.cos(t),R*np.sin(t),Z],-1)
    if dis is not None:X=X+dis(X)[...,None]*np.stack([np.cos(t),np.sin(t),0*t],-1)[None]*(R>1e-4)[...,None]
    C=c(R,Z,np.broadcast_to(t,R.shape)) if callable(c) else c;b.grid(X+A(o,float),C,at,u=X,wrap=True)
def tube(b,P,r,c,at=(.2,.3,0,0),m=12,flat=1.,up=(0,0,1),sq=2.,cap=True,dis=None,st=None,closed=False):
    """길을 따라 두른 관. flat=두께 비율(up 쪽), sq가 크면 네모에 가까운 단면"""
    P=A(P,float);r=np.broadcast_to(A(r,float),len(P)).copy();fl=np.broadcast_to(A(flat,float),len(P)).copy()
    if closed:T=np.roll(P,-1,0)-np.roll(P,1,0)
    else:T=np.gradient(P,axis=0)
    T/=np.linalg.norm(T,axis=1)[:,None]+1e-12;up=A(up,float);U=np.zeros_like(P);u=np.cross(up,T[0]);u=u if np.linalg.norm(u)>1e-3 else np.cross((1.,0,0),T[0])
    for i in range(len(P)):
        u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u)+1e-12;U[i]=u
    W=np.cross(T,U);t=np.linspace(0,tau,m+1)[:-1];g=lambda x:np.sign(x)*np.abs(x)**(2/sq);cx,cy=g(np.cos(t)),g(np.sin(t));s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    if cap and not closed:P=np.r_[P[:1],P[:1]-T[:1]*r[0]*.0,P,P[-1:],P[-1:]];U=np.r_[U[:1],U[:1],U,U[-1:],U[-1:]];W=np.r_[W[:1],W[:1],W,W[-1:],W[-1:]];r=np.r_[0,r[0]*.90,r,r[-1]*.90,0];fl=np.r_[fl[:1],fl[:1],fl,fl[-1:],fl[-1:]];s=np.r_[s[0],s[0],s,s[-1],s[-1]]
    a=r[:,None]*cx;d=r[:,None]*cy*fl[:,None];X=P[:,None]+U[:,None]*a[...,None]+W[:,None]*d[...,None];L=np.stack([np.broadcast_to(s[:,None],a.shape),a,d],-1)
    if dis is not None:n=U[:,None]*cx[None,:,None]+W[:,None]*cy[None,:,None];X=X+n*(dis(L)*(r[:,None]>0))[...,None]
    if closed:X=np.r_[X,X[:1]];L=np.r_[L,L[:1]]
    if isinstance(c,(list,tuple)) and isinstance(c[0],str):q=A([lin(k) for k in c]);k=np.linspace(0,len(q)-1,len(X));i=np.minimum(k.astype(int),len(q)-2);c=q[i]+(q[i+1]-q[i])*(k-i)[:,None]
    b.grid(X,c,at,u=L,wrap=True)
def rbox(w,d,h,c,at=(.2,.3,0,0),e=.32,a=11,m=28,dis=None,b=None,top=None):
    """모서리가 둥근 토막 하나"""
    b=b or Bag();g=lambda x:np.sign(x)*np.abs(x)**e;p=np.linspace(-pi/2,pi/2,a)[:,None];t=(np.linspace(0,tau,m+1)[:-1]+tau/m/2)[None];X=np.stack([w/2*g(np.cos(p))*g(np.cos(t)),d/2*g(np.cos(p))*g(np.sin(t)),h/2*g(np.sin(p))*np.ones_like(t)],-1)
    if dis is not None:n=X/(np.linalg.norm(X,axis=-1,keepdims=True)+1e-9);X=X+n*dis(X)[...,None]
    if top is not None:X[...,2]+=top(X[...,0],X[...,1])*(X[...,2]>0)
    b.grid(X,c,at,wrap=True);return b
# ── 재질 ────────────────────────────────────────────────
C4=V.C4
def start(name):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N,L,nd,ma,vm,mx,rg=V.kit(t);nd('ShaderNodeOutputMaterial');p=nd('ShaderNodeBsdfPrincipled');g=nd('ShaderNodeNewGeometry')
    def ns(v,sc,det=4,dist=0.):
        q=nd('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1. if isinstance(sc,tuple) else sc;q.inputs['Detail'].default_value=det;q.inputs['Distortion'].default_value=dist;L.new(vm('MULTIPLY',v,sc) if isinstance(sc,tuple) else v,q.inputs['Vector']);return q.outputs[0]
    def bump(h,st,d,n=None):
        q=nd('ShaderNodeBump');q.inputs['Distance'].default_value=d
        if isinstance(st,(int,float)):q.inputs['Strength'].default_value=st
        else:L.new(st,q.inputs['Strength'])
        L.new(h,q.inputs['Height'])
        if n:L.new(n,q.inputs['Normal'])
        return q.outputs[0]
    def at():
        q=nd('ShaderNodeAttribute',attribute_name='결46');s=nd('ShaderNodeSeparateColor');L.new(q.outputs['Color'],s.inputs[0]);return s.outputs[0],s.outputs[1],s.outputs[2],q.outputs['Alpha']
    def sv(k,v):
        s=p.inputs[k]
        if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
        else:s.default_value=v
    return dict(m=m,N=N,L=L,nd=nd,ma=ma,vm=vm,mx=mx,rg=rg,p=p,g=g,ns=ns,bump=bump,at=at,set=sv,P=g.outputs['Position'],pt=g.outputs['Pointiness'],ri=g.outputs['Random Per Island'],pg=lambda:nd('ShaderNodeVertexColor',layer_name='Pigment').outputs[0],uv=lambda:nd('ShaderNodeAttribute',attribute_name='자리46').outputs['Vector'],lin='LINEAR')
def nz(k):q=k['nd']('ShaderNodeSeparateXYZ');k['L'].new(k['g'].outputs['Normal'],q.inputs[0]);return q.outputs[2]
def bronze(name='청동 v46',green=.55,c0=(.050,.049,.044),c1=(.098,.083,.060),edge=.34):
    """묵은 청동: 거의 검은 바탕에 갈색이 비치고, 오목한 곳에 푸른 녹, 닿는 모서리만 살짝 닳았다"""
    k=start(name);ma,mx,rg,ns,P,pt=(k[i] for i in('ma','mx','rg','ns','P','pt'));a,b,c=ns(P,2.6,6,.4),ns(P,13.,7),ns(P,85.,4);st=ns(P,(11.,11.,.9),4);cav,ed=rg(pt,.425,.495,1,0),rg(pt,.508,.57,0,1)
    q=k['nd']('ShaderNodeRGBToBW');k['L'].new(k['pg'](),q.inputs[0]);gold=rg(q.outputs[0],.15,.27,0,1)   # 띠와 팔괘처럼 도드라진 곳
    col=mx('MIX',rg(ma('ADD',ma('MULTIPLY',a,.6),ma('MULTIPLY',b,.4)),.38,.62,0,1),C4(c0),C4(c1));col=mx('MULTIPLY',.6,col,mx('MIX',rg(st,.35,.65,0,1),C4((.62,.62,.64)),C4((1.25,1.2,1.12))));col=mx('MIX',ma('MULTIPLY',gold,.26),col,C4((.145,.112,.068)));col=mx('MIX',ma('MULTIPLY',ed,edge),col,C4((max(.200,c1[0]*1.9),max(.150,c1[1]*1.9),max(.088,c1[2]*1.8))))
    v=ma('MULTIPLY',rg(ma('ADD',ma('ADD',ma('MULTIPLY',a,.62),ma('MULTIPLY',b,.38)),ma('MULTIPLY',cav,.34)),.46,.86,0,1),green);col=mx('MIX',v,col,C4((.062,.112,.100)));d=ma('MULTIPLY',rg(nz(k),.55,.98,0,1),rg(b,.40,.62,.08,.30));col=mx('MIX',d,col,C4((.155,.140,.112)))
    k['set']('Base Color',col);k['set']('Metallic',ma('SUBTRACT',.90,ma('ADD',ma('MULTIPLY',v,.70),ma('MULTIPLY',d,.6)),cl=True));k['set']('Roughness',ma('ADD',rg(b,.3,.7,.33,.47),ma('ADD',ma('MULTIPLY',v,.38),ma('MULTIPLY',d,.4))));k['set']('Normal',k['bump'](c,.22,.0016,k['bump'](b,.30,.0045)));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def iron(name='무쇠 v46',rust=.10,oil=1.):
    """무쇠: 거푸집 자국이 남은 검은 쇠. rust=붉은 녹, oil=기름 먹여 길들인 윤기"""
    k=start(name);ma,mx,rg,ns,P,pt=(k[i] for i in('ma','mx','rg','ns','P','pt'));a,b,c=ns(P,3.4,6,.3),ns(P,26.,8),ns(P,185.,5);ed=rg(pt,.51,.58,0,1)
    col=mx('MIX',rg(a,.35,.65,0,1),C4((.026,.025,.0245)),C4((.043,.040,.037)));col=mx('MIX',ma('MULTIPLY',ed,.30),col,C4((.105,.100,.094)));r=ma('MULTIPLY',rg(ma('ADD',ma('MULTIPLY',a,.5),ma('MULTIPLY',b,.5)),.60-.22*min(1,rust*1.6),.74-.16*min(1,rust*1.6),0,1),min(1.,rust*2.2));col=mx('MIX',r,col,mx('MIX',rg(b,.4,.6,0,1),C4((.090,.036,.017)),C4((.180,.080,.036))))
    d=ma('MULTIPLY',rg(nz(k),.70,1.,0,1),rg(b,.30,.70,.05,.14));col=mx('MIX',d,col,C4((.150,.138,.118)));k['set']('Base Color',col);k['set']('Metallic',ma('SUBTRACT',.75,ma('ADD',ma('MULTIPLY',r,.70),d),cl=True));k['set']('Roughness',ma('ADD',rg(b,.28,.72,.52-.15*oil,.74-.15*oil),ma('ADD',ma('MULTIPLY',r,.28),ma('MULTIPLY',d,.35))));k['set']('Normal',k['bump'](c,.85,.0034,k['bump'](b,.55,.0060)))
    # 드므에 담긴 물: 푸른 물감 색이 칠해진 자리만 물로 바꾼다
    q=k['nd']('ShaderNodeSeparateColor');k['L'].new(k['pg'](),q.inputs[0]);w=rg(ma('SUBTRACT',q.outputs[2],q.outputs[0]),.018,.035,0,1);t=k['nd']('ShaderNodeBsdfPrincipled');t.inputs['Base Color'].default_value=(.012,.020,.020,1);t.inputs['Roughness'].default_value=.04;t.inputs['IOR'].default_value=1.333;x=k['nd']('ShaderNodeMixShader');k['L'].new(w,x.inputs[0]);k['L'].new(k['p'].outputs[0],x.inputs[1]);k['L'].new(t.outputs[0],x.inputs[2]);V.finish(k['m'],x.outputs[0]);return k['m']
    V.finish(k['m'],k['p'].outputs[0]);return k['m']
def yugi(name='유기 v46'):
    """방짜 유기: 얕게 두드린 자국, 물레로 깎은 가는 테, 손이 닿아 흐려진 자리, 골에 낀 묵은 때"""
    k=start(name);nd,ma,mx,rg,ns,vm,P,pt,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','P','pt','L'));a,b,f=ns(P,8.,6,.5),ns(P,34.,6),ns(P,520.,3)
    def ham(sc):w=nd('ShaderNodeTexVoronoi',feature='SMOOTH_F1');w.inputs['Scale'].default_value=sc;w.inputs['Smoothness'].default_value=.60;L.new(vm('ADD',P,vm('SCALE',(1.,1.,1.),ma('MULTIPLY',b,.004))),w.inputs['Vector']);return w.outputs['Distance']
    h1=ham(98.);u=nd('ShaderNodeSeparateXYZ');L.new(k['uv'](),u.inputs[0]);rad=ma('SQRT',ma('ADD',ma('MULTIPLY',u.outputs[0],u.outputs[0]),ma('MULTIPLY',u.outputs[1],u.outputs[1])));cb=nd('ShaderNodeCombineXYZ');L.new(rad,cb.inputs[0]);L.new(u.outputs[2],cb.inputs[1]);tn=ns(cb.outputs[0],1150.,2)
    cav=rg(pt,.42,.495,1,0);old=rg(ma('ADD',ma('MULTIPLY',a,.62),ma('MULTIPLY',b,.38)),.42,.64,0,1)
    col=mx('MIX',old,C4((.66,.455,.190)),C4((.47,.305,.120)));col=mx('MIX',ma('MULTIPLY',rg(b,.56,.72,0,1),.34),col,C4((.25,.150,.062)));col=mx('MIX',ma('MULTIPLY',cav,.75),col,C4((.10,.056,.024)))
    k['set']('Base Color',col);k['set']('Metallic',ma('SUBTRACT',1.,ma('MULTIPLY',cav,.35)));k['set']('Roughness',ma('ADD',mx('MIX',old,C4((.36,)*3),C4((.52,)*3)),ma('ADD',ma('MULTIPLY',ma('SUBTRACT',f,.5),.18),ma('MULTIPLY',ma('SUBTRACT',tn,.5),.22))));k['set']('Normal',k['bump'](tn,.16,.0005,k['bump'](h1,.34,.0019)));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def lacq(name='주칠 v46'):
    """주칠: 나뭇결이 아주 옅게 비치는 붉은 옻칠"""
    k=start(name);ma,mx,rg,ns,P,pt=(k[i] for i in('ma','mx','rg','ns','P','pt'));gr,a,f=ns(P,(3.,85.,85.),5,.3),ns(P,5.,5),ns(P,260.,2);ed=rg(pt,.515,.60,0,1);c=k['vm']('SCALE',k['pg'](),ma('MULTIPLY',rg(gr,.3,.7,.80,1.12),rg(a,.3,.7,.86,1.10)));c=mx('MIX',ma('MULTIPLY',ma('MULTIPLY',ed,rg(a,.42,.6,0,1)),.55),c,C4((.030,.012,.009)))
    k['set']('Base Color',c);k['set']('Roughness',ma('ADD',rg(a,.3,.7,.30,.42),ma('MULTIPLY',ma('SUBTRACT',f,.5),.10)));k['set']('Coat Weight',.35);k['set']('Coat Roughness',.14);k['set']('Normal',k['bump'](gr,.20,.0007));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def clay(name='황토 v46'):
    """황토 부뚜막: 손으로 문지른 흙에 짚 여물이 섞이고 잔금이 갔다"""
    k=start(name);nd,ma,mx,rg,ns,vm,P,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','P','L'));a,b,c=ns(P,2.4,5,.5),ns(P,16.,7),ns(P,130.,4);pg=k['pg']();q=nd('ShaderNodeRGBToBW');L.new(pg,q.inputs[0]);lit=rg(q.outputs[0],.03,.16,0,1)
    col=vm('SCALE',pg,ma('MULTIPLY',rg(a,.3,.7,.80,1.12),rg(b,.3,.7,.84,1.12)));col=mx('MULTIPLY',.8,col,C4((1.0,.90,.76)));hs=[]
    for i,(ax,ay) in enumerate(((34.,240.),(240.,30.),(150.,190.))):
        s=ns(vm('ADD',P,(i*3.1,i*1.7,i*.9)),(ax,ay,170.),1);hs.append(rg(s,.735,.775,0,1))
    straw=ma('MULTIPLY',ma('MAXIMUM',hs[0],ma('MAXIMUM',hs[1],hs[2])),lit);col=mx('MIX',ma('MULTIPLY',straw,.55),col,C4((.46,.35,.19)))
    v=nd('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=4.6;L.new(vm('ADD',P,vm('SCALE',(1.,1.,1.),ma('MULTIPLY',ma('SUBTRACT',b,.5),.10))),v.inputs['Vector']);cr=ma('MULTIPLY',rg(v.outputs['Distance'],.004,.016,1,0),rg(a,.50,.62,0,1));col=mx('MULTIPLY',ma('MULTIPLY',cr,.55),col,C4((.40,.31,.22)))
    k['set']('Base Color',col);k['set']('Roughness',.93);k['set']('Specular IOR Level',.22);h=ma('ADD',ma('MULTIPLY',b,.9),ma('ADD',ma('MULTIPLY',c,.28),ma('ADD',ma('MULTIPLY',straw,.22),ma('MULTIPLY',cr,-.7))));k['set']('Normal',k['bump'](h,.65,.007));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def onggi(name='옹기 v46'):
    """옹기: 잿물이 흘러내린 자국, 물레 자국, 어깨 위에 앉은 먼지. 항아리마다 빛깔이 조금 다르다"""
    k=start(name);nd,ma,mx,rg,ns,vm,P,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','P','L'));o=nd('ShaderNodeObjectInfo').outputs['Random'];pg=k['pg']();q=nd('ShaderNodeRGBToBW');L.new(pg,q.inputs[0]);dark=rg(q.outputs[0],.10,.30,1,0);a,b,st,f=ns(P,3.2,5,.5),ns(P,22.,6),ns(P,(16.,16.,1.3),5,.4),ns(P,210.,2)
    col=vm('SCALE',pg,ma('MULTIPLY',rg(o,0,1,.80,1.16,'LINEAR'),ma('MULTIPLY',rg(a,.3,.7,.84,1.14),mx('MIX',dark,C4((1,1,1)),vm('SCALE',(1.,1.,1.),rg(st,.32,.68,.66,1.42))))));col=mx('MIX',ma('MULTIPLY',ma('MULTIPLY',rg(st,.58,.72,0,1),dark),.45),col,C4((.105,.058,.026)));col=mx('MIX',ma('MULTIPLY',ma('MULTIPLY',rg(f,.66,.74,0,1),dark),.35),col,C4((.17,.105,.055)))
    d=ma('MULTIPLY',rg(nz(k),.60,.97,0,1),rg(ma('ADD',ma('MULTIPLY',b,.6),ma('MULTIPLY',a,.4)),.36,.68,.05,.25));col=mx('MIX',d,col,C4((.27,.235,.185)));z=nd('ShaderNodeSeparateXYZ');L.new(P,z.inputs[0]);ring=ma('SINE',ma('ADD',ma('MULTIPLY',z.outputs[2],tau/.021),ma('MULTIPLY',a,3.)))
    k['set']('Base Color',col);k['set']('Roughness',ma('ADD',rg(ma('ADD',ma('MULTIPLY',st,.6),ma('MULTIPLY',b,.4)),.34,.66,.31,.52),ma('MULTIPLY',d,.45)));k['set']('Coat Weight',ma('MULTIPLY',ma('SUBTRACT',1.,ma('MULTIPLY',d,1.6),cl=True),.15));k['set']('Coat Roughness',.23);k['set']('Normal',k['bump'](f,.22,.0008,k['bump'](ring,ma('MULTIPLY',dark,.42),.0010,k['bump'](b,.40,.0034))));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def cloth(name='명주 v46'):
    """명주: 굵기가 고르지 않은 씨실과 날실, 물이 얼룩지게 든 색, 볕이 비치는 두께(결46의 셋째 값)"""
    k=start(name);nd,ma,mx,rg,ns,vm,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','L'));u=k['uv']();R,G,B,Al=k['at']();w1,w2=ns(u,(26.,620.,620.),2),ns(u,(620.,24.,24.),2);dy,d2=ns(u,1.7,4,.5),ns(u,7.,4)
    col=vm('SCALE',k['pg'](),ma('MULTIPLY',ma('MULTIPLY',rg(dy,.3,.7,.82,1.14),rg(d2,.3,.7,.92,1.07)),ma('MULTIPLY',rg(w1,.32,.68,.86,1.10),rg(w2,.32,.68,.90,1.08))));p=k['p'];k['set']('Base Color',col);k['set']('Roughness',ma('SUBTRACT',ma('ADD',.66,ma('MULTIPLY',ma('SUBTRACT',w1,.5),.25)),ma('MULTIPLY',R,.34)));k['set']('Specular IOR Level',.38);k['set']('Sheen Weight',.22);k['set']('Sheen Roughness',.35)
    n=k['bump'](ma('ADD',w1,w2),ma('MULTIPLY',G,.55),.0009);k['set']('Normal',n);t=nd('ShaderNodeBsdfTranslucent');L.new(vm('SCALE',col,1.25),t.inputs['Color']);L.new(n,t.inputs['Normal']);x=nd('ShaderNodeMixShader');L.new(B,x.inputs[0]);L.new(p.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);V.finish(k['m'],x.outputs[0]);return k['m']
def wood(name='마른 나무 v46'):
    """마른 나무와 대오리: 길이로 선 결. 결46의 둘째 값이 크면 껍질처럼 깊게 튼다"""
    k=start(name);ma,mx,rg,ns,vm,ri=(k[i] for i in('ma','mx','rg','ns','vm','ri'));u=vm('ADD',k['uv'](),vm('SCALE',(9.,5.,7.),ri));R,G,B,Al=k['at']();g1,g2,bk=ns(u,(5.,120.,120.),5,.25),ns(u,(1.6,16.,16.),4,.4),ns(u,(13.,58.,58.),4,.9);bark=rg(G,.55,.9,0,1);col=vm('SCALE',k['pg'](),ma('MULTIPLY',ma('MULTIPLY',rg(g1,.3,.7,.74,1.14),rg(g2,.3,.7,.82,1.12)),rg(ri,0,1,.86,1.10,'LINEAR')))
    col=mx('MULTIPLY',ma('MULTIPLY',bark,rg(bk,.38,.52,.85,0)),col,C4((.30,.26,.23)));k['set']('Base Color',col);k['set']('Roughness',ma('SUBTRACT',rg(g1,.3,.7,.86,.70),ma('MULTIPLY',R,.45)));k['set']('Specular IOR Level',.35);k['set']('Normal',k['bump'](bk,bark,.006,k['bump'](g1,ma('MULTIPLY',G,.8,cl=True),.0014)));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def food(name='음식 v46'):
    """음식과 과일: 윤기, 잔 요철, 속비침을 물건마다 결46에서 읽는다. 넷째 값은 튀밥 알갱이"""
    k=start(name);nd,ma,mx,rg,ns,vm,P,ri,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','P','ri','L'));R,G,B,Al=k['at']();a,b,f=ns(P,48.,4,.3),ns(P,310.,3),ns(P,900.,1);w=nd('ShaderNodeTexVoronoi');w.inputs['Scale'].default_value=235;L.new(P,w.inputs['Vector']);cell=w.outputs['Distance'];col=vm('SCALE',k['pg'](),ma('MULTIPLY',ma('MULTIPLY',rg(a,.3,.7,.80,1.15),rg(b,.3,.7,.92,1.06)),rg(ri,0,1,.90,1.08,'LINEAR')))
    col=mx('MULTIPLY',ma('MULTIPLY',Al,rg(cell,.35,.75,0,.6)),col,C4((.55,.48,.42)));k['set']('Base Color',col);k['set']('Roughness',ma('SUBTRACT',rg(a,.3,.7,.76,.88),ma('MULTIPLY',R,.68)));k['set']('Subsurface Weight',B);k['set']('Subsurface Radius',(1.,.42,.20));k['set']('Subsurface Scale',.007);h=mx('MIX',Al,b,vm('SCALE',(1.,1.,1.),ma('SUBTRACT',1.,ma('MULTIPLY',cell,1.25))));k['set']('Normal',k['bump'](h,ma('MULTIPLY',G,1.,cl=True),.0022));V.finish(k['m'],k['p'].outputs[0]);return k['m']
def ember(name='숯불 v46'):
    """화로의 숯불: 재 밑에서 벌겋게 비친다"""
    k=start(name);ma,mx,rg,ns,P=(k[i] for i in('ma','mx','rg','ns','P'));a=ns(P,38.,5);h=rg(ma('SUBTRACT',a,ma('MULTIPLY',rg(nz(k),.2,.9,0,1),.13)),.42,.56,0,1);k['set']('Base Color',mx('MIX',rg(nz(k),.1,.8,0,1),C4((.018,.016,.015)),C4((.33,.31,.29))));k['set']('Roughness',.92);k['set']('Emission Color',(1.,.17,.02,1));k['set']('Emission Strength',ma('MULTIPLY',h,4.2));k['set']('Normal',k['bump'](a,.7,.006));V.finish(k['m'],k['p'].outputs[0]);return k['m']
