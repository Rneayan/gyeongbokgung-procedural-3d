"""v47 부뚜막과 외소주방 앞벽: 흙, 화강석, 회벽, 칠한 기둥을 저마다 다른 재료로 다시 만든다. make_v47.py가 읽는다.
흙 메시의 '결47': R=그을음, G=겉흙이 떨어진 자리, B=금이 가는 자리. 칠한 나무의 '결47': R=칠이 벗겨지는 정도, G=흙먼지"""
import bpy,math
import numpy as np
from math import sin,cos,pi,tau
import jogak as J,sopum_mat_v46 as S,real_v38 as V38
from jogak import V,bx,el
from sopum_mat_v46 import wn,lin,Bag
A=np.asarray;SM=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((A(x,float)-a)/(b-a),0,1))
# ── 메시 도구 ───────────────────────────────────────────
class Mesh:
    def __init__(s):s.v=[];s.f=[];s.c=[];s.k=[];s.u=[];s.n=0
    def add(s,v,f,c,k=(0,0,0),u=None):n=len(v);s.v.append(v);s.f.append(A(f)+s.n);s.c.append(np.broadcast_to(c,(n,3)));s.k.append(np.broadcast_to(k,(n,3)));s.u.append(v if u is None else u);s.n+=n
    def make(s,name,mat,smooth=True):
        v,f,c,k,u=(np.concatenate(x) for x in(s.v,s.f,s.c,s.k,s.u));me=bpy.data.meshes.new(name);n=len(f);me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f').ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',f.astype('i').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype='i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',[True]*n)
        a=np.ones((len(v),4),'f');a[:,:3]=np.clip(c,0,1);q=me.color_attributes.new('Pigment','FLOAT_COLOR','POINT');q.data.foreach_set('color',a.ravel());me.color_attributes.active_color=q;a=a.copy();a[:,:3]=np.clip(k,0,1);me.color_attributes.new('결47','FLOAT_COLOR','POINT').data.foreach_set('color',a.ravel());me.attributes.new('자리46','FLOAT_VECTOR','POINT').data.foreach_set('vector',u.astype('f').ravel());me.materials.append(mat);return me
def block(lo,hi,r=.008,st=.014,skip=()):
    """모서리를 둥글린 촘촘한 상자. (점, 면, 바깥 방향, 모서리에 가까운 정도)"""
    lo,hi=A(lo,float),A(hi,float);r=min(r,(hi-lo).min()*.45);V_=[];F=[];n=0
    def ax(i):L=hi[i]-lo[i];m=max(2,int(round((L-2*r)/st))+1);e=r*(1-np.cos(np.linspace(0,pi/2,5)))[:-1];return np.r_[lo[i]+e*0+np.linspace(0,r,5)[:-1],np.linspace(lo[i]+r,hi[i]-r,m),hi[i]-np.linspace(r,0,5)[1:]]
    G=[ax(i) for i in range(3)]
    for a in range(3):
        for s in(0,1):
            if (a,s) in skip:continue
            b,c=(a+1)%3,(a+2)%3;P,Q=np.meshgrid(G[b],G[c],indexing='ij');X=np.empty((*P.shape,3));X[...,b]=P;X[...,c]=Q;X[...,a]=hi[a] if s else lo[a];i=np.arange(P.size).reshape(P.shape)+n;q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);F.append(q if s else q[:,::-1]);V_.append(X.reshape(-1,3));n+=P.size
    v=np.concatenate(V_);f=np.concatenate(F);_,i,j=np.unique(np.round(v*2e5).astype(np.int64),axis=0,return_index=True,return_inverse=True);v=v[i];f=j.ravel()[f];q=np.clip(v,lo+r,hi-r);d=v-q;N=d/(np.linalg.norm(d,axis=1)[:,None]+1e-12);v=q+N*r;g=np.sort(np.minimum(v-lo,hi-v),1);return v,f,N,1-SM(g[:,1],0,.030)
def stone(m,lo,hi,c,seed,r=.012,st=.012,amp=.0035,chip=.013,soot=None,skip=()):
    """정으로 쪼아 다듬은 돌: 겉은 우툴두툴하고 모서리는 군데군데 떨어졌다"""
    v,f,N,e=block(lo,hi,r,st,skip);w=wn(v,seed,5.);x=wn(v,seed+1,17.,9);y=wn(v,seed+2,48.,9);cp=np.clip(wn(v,seed+3,6.5)-.30,0,1)*e;v=v+N*(amp*(.9*w+.55*x+.30*y)-chip*cp)[:,None];C=lin(c)*(1+.10*w+.05*x-.10*np.clip(cp*3,0,1))[:,None]
    k=np.zeros((len(v),3))
    if soot is not None:k[:,0]=np.clip(soot(v),0,1)
    m.add(v,f,C,k)
# ── 재질 ────────────────────────────────────────────────
def at47(k):q=k['nd']('ShaderNodeAttribute',attribute_name='결47');s=k['nd']('ShaderNodeSeparateColor');k['L'].new(q.outputs['Color'],s.inputs[0]);return s.outputs
def zed(k):q=k['nd']('ShaderNodeSeparateXYZ');k['L'].new(k['P'],q.inputs[0]);return q.outputs[2]
def clay(name='황토 v47'):
    """손으로 이겨 바른 황토: 모래알과 흙손 자국, 아궁이 위 그을음, 겉흙이 떨어진 자리"""
    k=S.start(name);nd,ma,mx,rg,ns,vm,P,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','P','L'));C4=S.C4;so,ch,ck=at47(k);a,b,c,g=ns(P,2.1,4,.4),ns(P,13.,7),ns(P,62.,6),ns(P,240.,3);tr=ns(P,(4.,4.,30.),5,.5)
    n=ma('ADD',ma('MULTIPLY',a,.55),ma('MULTIPLY',b,.45));col=mx('MIX',rg(n,.38,.62,0,1),C4((.275,.176,.098)),C4((.395,.272,.160)));col=mx('MULTIPLY',1.,col,mx('MIX',rg(c,.30,.70,0,1),C4((.80,.79,.77)),C4((1.13,1.12,1.10))));col=mx('MULTIPLY',.7,col,mx('MIX',rg(tr,.35,.65,0,1),C4((.88,.87,.86)),C4((1.08,1.07,1.05))))
    sand=rg(g,.62,.70,0,1);col=mx('MIX',ma('MULTIPLY',sand,.40),col,C4((.52,.43,.32)));gr=rg(ns(P,310.,2),.66,.72,0,1);col=mx('MIX',ma('MULTIPLY',gr,.55),col,C4((.095,.066,.045)))
    e=ma('MULTIPLY',rg(ma('ADD',ch,ma('MULTIPLY',ma('SUBTRACT',c,.5),.5)),.40,.56,0,1),1.);col=mx('MIX',ma('MULTIPLY',e,.75),col,mx('MIX',rg(c,.35,.65,0,1),C4((.150,.088,.047)),C4((.265,.165,.090))))
    z=ma('ADD',zed(k),ma('MULTIPLY',ma('SUBTRACT',b,.5),.22));col=mx('MULTIPLY',rg(z,.10,.30,.50,0),col,C4((.62,.58,.54)))
    v=nd('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=5.4;L.new(vm('ADD',P,vm('SCALE',(1.,1.,1.),ma('ADD',ma('MULTIPLY',ma('SUBTRACT',b,.5),.11),ma('MULTIPLY',ma('SUBTRACT',c,.5),.012)))),v.inputs['Vector']);cr=ma('MULTIPLY',rg(v.outputs['Distance'],.0010,.0075,1,0),rg(ma('MULTIPLY',ck,ma('ADD',.45,a)),.50,.78,0,1));col=mx('MIX',ma('MULTIPLY',cr,.66),col,C4((.085,.054,.032)))
    lk=ns(P,(19.,19.,2.6),6,.6);s=rg(ma('ADD',so,ma('MULTIPLY',ma('ADD',ma('MULTIPLY',ma('SUBTRACT',lk,.5),1.5),ma('ADD',ma('MULTIPLY',ma('SUBTRACT',b,.5),.5),ma('MULTIPLY',ma('SUBTRACT',c,.5),.5))),rg(so,.02,.30,0,1))),.03,.78,0,1);col=mx('MIX',ma('MULTIPLY',s,.90),col,C4((.017,.014,.012)))
    k['set']('Base Color',col);k['set']('Roughness',.95);k['set']('Specular IOR Level',.18);h=ma('ADD',ma('ADD',ma('MULTIPLY',tr,.55),ma('MULTIPLY',c,ma('ADD',.42,ma('MULTIPLY',e,.9)))),ma('ADD',ma('MULTIPLY',g,.20),ma('MULTIPLY',cr,-1.1)));k['set']('Normal',k['bump'](h,.80,.0085));V38.finish(k['m'],k['p'].outputs[0]);return k['m']
def sooty(src,name='그을은 화강석 v47'):
    """세트에서 쓰던 화강암에 그을음 한 겹만 덧입힌다"""
    m=bpy.data.materials.get(name)
    if m:return m
    m=src.copy();m.name=name;N,L,nd,ma,vm,mx,rg=V38.kit(m.node_tree);k=dict(nd=nd,L=L);so=at47(k)[0];P=nd('ShaderNodeNewGeometry').outputs['Position'];q=nd('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=8.;L.new(vm('MULTIPLY',P,(21.,21.,4.5)),q.inputs['Vector']);s=rg(ma('ADD',so,ma('MULTIPLY',ma('MULTIPLY',ma('SUBTRACT',q.outputs[0],.5),2.1),rg(so,.02,.30,0,1))),.03,.86,0,.90);n=0
    for p in[x for x in N if x.bl_idname=='ShaderNodeBsdfPrincipled']:
        b=p.inputs['Base Color'];L.new(mx('MIX',s,b.links[0].from_socket if b.links else S.C4(tuple(b.default_value)[:3]),S.C4((.016,.013,.011))),b);n+=1
    assert n,'화강암 재질에서 색 자리를 못 찾음';return m
def plaster(name='회벽 v47'):
    """흙손으로 민 회벽: 모래가 비치고, 아래쪽은 흙물이 튀고, 부뚜막 뒤는 김과 연기에 조금 그을었다"""
    k=S.start(name);nd,ma,mx,rg,ns,vm,P,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','P','L'));C4=S.C4;st,du,ck=at47(k);a,b,c,g=ns(P,1.7,4,.5),ns(P,9.,7),ns(P,55.,6),ns(P,230.,3);sw=ns(P,(7.,7.,11.),4,2.2)
    col=vm('SCALE',k['pg'](),ma('MULTIPLY',rg(a,.3,.7,.72,.92),ma('MULTIPLY',rg(b,.3,.7,.84,1.08),rg(c,.3,.7,.86,1.07))));run=ns(P,(24.,24.,1.0),4);col=mx('MULTIPLY',ma('MULTIPLY',st,rg(run,.36,.66,.25,1.)),col,C4((.50,.44,.38)));col=mx('MIX',ma('MULTIPLY',rg(ma('ADD',du,ma('MULTIPLY',ma('SUBTRACT',b,.5),.7)),.30,.95,0,1),.60),col,C4((.33,.235,.150)))
    v=nd('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=1.9;L.new(vm('ADD',P,vm('SCALE',(1.,1.,1.),ma('MULTIPLY',ma('SUBTRACT',b,.5),.30))),v.inputs['Vector']);cr=ma('MULTIPLY',rg(v.outputs['Distance'],.0006,.0030,1,0),rg(a,.50,.60,0,1));col=mx('MIX',ma('MULTIPLY',cr,.55),col,C4((.16,.115,.08)))
    k['set']('Base Color',col);k['set']('Roughness',.92);k['set']('Specular IOR Level',.22);k['set']('Normal',k['bump'](ma('ADD',ma('ADD',ma('MULTIPLY',sw,.55),ma('MULTIPLY',c,.30)),ma('ADD',ma('MULTIPLY',g,.16),ma('MULTIPLY',cr,-.5))),.60,.0055));V38.finish(k['m'],k['p'].outputs[0]);return k['m']
def paint(name='칠한 나무 v47'):
    """석간주와 뇌록을 칠한 나무: 길이로 튼 금, 붓 자국, 아래쪽으로 갈수록 벗겨진 칠. 자리46의 x가 나뭇결 방향"""
    k=S.start(name);nd,ma,mx,rg,ns,vm,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','L'));C4=S.C4;u=vm('ADD',k['uv'](),vm('SCALE',(9.1,5.3,7.7),k['ri']));wo,du,_=at47(k);g1,g2,ch,a,b=ns(u,(2.6,150.,150.),5,.15),ns(u,(1.1,26.,26.),4,.3),ns(u,(.75,30.,30.),3,.25),ns(u,2.3,5),ns(u,34.,7)
    q=nd('ShaderNodeSeparateColor');L.new(k['pg'](),q.inputs[0]);red=rg(ma('SUBTRACT',q.outputs[0],q.outputs[1]),.05,.20,0,1);base=mx('MULTIPLY',red,k['pg'](),C4((.80,1.42,2.1)));col=vm('SCALE',base,ma('MULTIPLY',ma('MULTIPLY',rg(g1,.3,.7,.76,1.12),rg(g2,.3,.7,.78,1.12)),rg(a,.3,.7,.80,1.10)));ck=rg(ch,.612,.642,0,1);wood=mx('MIX',rg(g1,.3,.7,0,1),C4((.115,.082,.056)),C4((.290,.225,.165)))
    f=rg(ma('ADD',wo,ma('ADD',ma('MULTIPLY',ma('SUBTRACT',b,.5),.75),ma('ADD',ma('MULTIPLY',ma('SUBTRACT',g2,.5),.80),ma('MULTIPLY',ck,.30)))),.62,.70,0,1);col=mx('MIX',f,col,wood);col=mx('MIX',ma('MULTIPLY',ck,.88),col,C4((.022,.012,.009)));d=ma('MULTIPLY',rg(ma('ADD',du,ma('MULTIPLY',ma('SUBTRACT',b,.5),.6)),.25,.95,0,1),.55);col=mx('MIX',d,col,C4((.31,.225,.145)))
    k['set']('Base Color',col);k['set']('Roughness',ma('ADD',rg(g2,.3,.7,.50,.64),ma('MULTIPLY',ma('MAXIMUM',f,d),.26)));k['set']('Specular IOR Level',.38);h=ma('ADD',ma('ADD',ma('MULTIPLY',g1,.42),ma('MULTIPLY',g2,.35)),ma('ADD',ma('MULTIPLY',ck,-1.3),ma('MULTIPLY',f,-.35)));k['set']('Normal',k['bump'](h,.62,.0048));V38.finish(k['m'],k['p'].outputs[0]);return k['m']
# ── 부뚜막 (가운데가 원점) ─────────────────────────────────
MX=(-1.24,0.,1.24)
def soot(v):
    """아궁이 안과 바로 위, 솥 둘레의 그을음 0~1"""
    x,y,z=v.T;o=np.zeros(len(v))
    for i in MX:
        dx=np.abs(x-i);up=np.exp(-(dx/(.205-.10*np.clip(z-.34,0,.5)))**2)*(1-SM(z,.36,.74))**1.3*SM(z,.24,.36)*(1-SM(y,-.50,-.30));inn=(1-SM(dx,.165,.215))*(1-SM(z,.350,.395))*SM(y,-.665,-.56);r=np.hypot(x-i,y-.04);o=np.maximum(o,np.maximum(np.maximum(.92*up,1.15*inn),.42*(1-SM(r,.50,.66))*(z>.5)))
    return o
def body(h=.0075):
    b=V((-2.06,-.74,-.03),(2.06,.74,.74),h,'b39c80');b.add(bx((0,.02,.335),(1.90,.570,.325),.055)).add(bx((0,.0,.06),(1.95,.61,.08),.03),None,.04)
    for i in MX:b.add(bx((i,-.572,.272),(.395,.064,.278),.045),None,.05)
    for i in MX:b.cut(bx((i,-.60,.180),(.188,.46,.190),.085),.012).cut(el((i,.04,.70),(.43,.43,.30)),.02)
    v,f,_=b.floor(0).mesh();v=v.astype(float);e=np.eye(3)*h;N=np.stack([b.at(b.D,v+d)-b.at(b.D,v-d) for d in e],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    ch=np.zeros(len(v));q=v+.045*np.stack([wn(v,71,4.),wn(v,72,4.),wn(v,73,4.)],1)
    for c,r in(((-.60,-.56,.22),.115),((.58,-.57,.13),.10),((1.90,-.52,.56),.12),((1.93,.12,.22),.15),((.40,-.55,.63),.055),((-1.88,-.5,.42),.13),((1.62,-.57,.40),.050)):ch=np.maximum(ch,1-SM(np.linalg.norm(q-A(c),axis=1),r*.80,r*1.02))
    d=.0070*wn(v,61,1.6)+.0042*wn(v*(1,1,2.2),62,4.5)+.0016*wn(v,63,15.,8);rr=np.min([np.hypot(v[:,0]-i,v[:,1]-.04) for i in MX],0);tp=SM(v[:,2],.46,.635);d=(1-tp)*d+tp*(d*SM(rr,.60,.86)+.0095*(1-SM(rr,.56,.72)));d=d-ch*(.0105+.0050*wn(v,64,22.,9)+.0028*wn(v,65,60.,9));v=v+N*d[:,None];v[:,2]=np.maximum(v[:,2],0);x,y,z=v.T;ck=np.zeros(len(v))
    for i in MX:r=np.hypot(x-i,y-.04);ck=np.maximum(ck,np.maximum((1-SM(r,.56,.78))*(z>.55),(1-SM(np.hypot(np.abs(x-i)-.36,z-.50),.05,.24))*(y<-.45)*.9))
    m=Mesh();s=soot(v);m.add(v,f,lin('b39c80'),np.stack([s,ch,np.clip(ck+.04,0,1)],1));return m,(v,f,s,ch)
def straw(bd,n=3600):
    """겉흙에 박힌 짚 여물"""
    v,f,s,ch=bd;g=np.random.default_rng(4747);p=v[f];N=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]);ar=np.linalg.norm(N,axis=1);N/=ar[:,None]+1e-12;out=np.sign((N*(p.mean(1)-A((0,0,.3)))).sum(1).mean());N*=out;w=ar*(1+1.1*ch[f[:,0]])*(s[f[:,0]]<.35)*(p[:,0,1]<.45);k=g.choice(len(f),n,p=w/w.sum());c,N=p[k].mean(1),N[k];d=g.normal(size=(n,3));d[:,2]*=.55;d-=N*(d*N).sum(1)[:,None];d/=np.linalg.norm(d,axis=1)[:,None];e=np.cross(N,d);L=g.uniform(.010,.040,n)*g.uniform(.6,1.1,n);W=g.uniform(.0009,.0019,n);t=np.linspace(-1,1,6);cv=g.normal(0,.10,n);b=Bag();X=c[:,None]+d[:,None]*(L/2)[:,None,None]*t[None,:,None]+e[:,None]*(cv*L)[:,None,None]*(t*t)[None,:,None]+N[:,None]*(.0013-.0022*g.random(n)[:,None]*t[None]**2)[...,None]
    Y=np.stack([X-e[:,None]*W[:,None,None],X+N[:,None]*.0007,X+e[:,None]*W[:,None,None]],2);i=np.arange(n*18).reshape(n,6,3);F=np.stack([i[:,:-1,:-1],i[:,1:,:-1],i[:,1:,1:],i[:,:-1,1:]],-1).reshape(-1,4);C=lin('a98c58')[None]*g.uniform(.55,1.15,n)[:,None];C=np.repeat(C,18,0);U=np.stack([np.broadcast_to((t*.02)[None,:,None],(n,6,3)),np.broadcast_to((A([-1,0,1])*.0015)[None,None],(n,6,3)),np.zeros((n,6,3))],-1)+g.random((n,1,1,3))*3;b.raw(Y.reshape(-1,3),F,C,np.tile(A((.10,.4,0,0),'f'),(n*18,1)),U.reshape(-1,3));return b
def embers():
    """아궁이 속 불씨: 재를 뒤집어쓴 숯덩이"""
    b=Bag();g=np.random.default_rng(4711)
    for i in MX:
        for j in range(26):s=g.uniform(.6,1.15);b.put(S.rbox(.062,.044,.038,'3a3430',e=.55,a=10,m=22,dis=lambda X,q=j+int(i*10)+20:.006*wn(X,q,24.)),(i+g.normal(0,.075),-.32+g.uniform(-.17,.17),.030+.075*g.random()**1.6),S.rz(g.uniform(0,6))@S.rx(g.uniform(-.6,.6)),s)
    return b
def chimney():
    """벽돌 굴뚝 몸통: 켜마다 어긋나게 쌓고 회로 줄눈을 채웠다. 가운데가 원점"""
    m=Mesh();g=np.random.default_rng(4712);W=.245;v,f,N,_=block((-W+.010,-W+.010,.0),(W-.010,W-.010,1.665),.006,.03);v=v+N*(.0022*wn(v,9,14.))[:,None];z=v[:,2];m.add(v,f,A((.50,.45,.38)),np.stack([.25+.6*SM(z,1.1,1.66),.6*(1-SM(z,.0,.30)),0*z],1));n=24;h=1.665/n;k=0
    for j in range(n):
        for a in range(4):
            x=-W;q=(.19,.095)[(j+a)%2]
            while x<W-.002:
                e=min(x+q,W-(0 if a%2 else .10));q=.19;k+=1
                if e-x>.03:
                    lo=A((x+.004,-W-g.uniform(0,.003),j*h+.0045));hi=A((e-.004,-W+.10,(j+1)*h-.0045));v,f,N,ed=block(lo,hi,.005,.022,skip=((1,1),));w=wn(v,900+k,9.);v=v+N*(.0016*w-.006*np.clip(wn(v,1900+k,14.)-.45,0,1)*ed)[:,None];c,s=((1,0),(0,1),(-1,0),(0,-1))[a];X=np.stack([v[:,0]*c-v[:,1]*s,v[:,0]*s+v[:,1]*c,v[:,2]],1);z=X[:,2];m.add(X,f,lin(('a8654a','b5754e','9c5a42','b07a5a','8e5644')[g.integers(5)])*g.uniform(.80,1.08),np.stack([.15+.85*SM(z,1.0,1.66),.75*(1-SM(z,.0,.30)),0*z],1))
                x=e
                if e>=W-(0 if a%2 else .10)-.001:break
    return m
def rocks():
    """아궁이 틀(붓돌 둘과 이맛돌)과 밑돌"""
    m=Mesh();g=np.random.default_rng(470);c=('a39c90','b0a698','958f86','aaa092')
    for j,i in enumerate(MX):
        for e in(-1,1):a,b_=sorted((i+e*.188,i+e*(.322+.02*g.random())));stone(m,(a,-.655+.012*g.random(),-.02),(b_,-.40,.372),c[(j*2+(e>0))%4],480+j*4+e,.016,.010,.0050,.020,soot=soot)
        stone(m,(i-.362-.02*g.random(),-.668,.368),(i+.362+.02*g.random(),-.42,.500+.012*g.random()),c[(j+1)%4],520+j,.020,.010,.0055,.024,soot=soot)
    def row(a,b_,f):
        x=a
        while x<b_-.05:w=min(g.uniform(.24,.46),b_-x);w=b_-x if b_-x-w<.14 else w;f(x+.005,x+w-.005);x+=w
    k=[0]
    def fr(a,b_):k[0]+=1;stone(m,(a,-.690+.022*g.random(),-.03),(b_,-.50,.118+.030*g.random()),c[g.integers(4)],560+k[0]*4,.020,.012,.0060,.022)
    def sd(e):
        def h(a,b_):k[0]+=1;x=sorted((e*1.80,e*(2.010+.022*g.random())));stone(m,(x[0],a,-.03),(x[1],b_,.120+.030*g.random()),c[g.integers(4)],560+k[0]*4,.020,.012,.0060,.022)
        return h
    for a,b_ in((-2.01,-1.585),(-.895,-.345),(.345,.895),(1.585,2.01)):row(a,b_,fr)
    for e in(-1,1):row(-.50,.64,sd(e))
    return m
