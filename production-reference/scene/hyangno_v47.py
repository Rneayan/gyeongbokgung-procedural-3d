"""v47 근정전 앞 청동 향로: 크기와 구성(짐승 얼굴 세 다리, 팔괘, 치켜든 손잡이)은 그대로 두고 표면을 매끈한 주물로 다시 뜬다.
make_v47.py가 읽는다. 색과 윤기는 맨 아래 bronze()의 숫자만 바꾸면 된다.
메시의 '결47': R=패인 정도, G=닳는 모서리, B=넓은 그늘"""
import bpy,math
import numpy as np
from math import sin,cos,pi,tau
import jogak as J,sopum_mat_v46 as S,real_v38 as V38
from jogak import V,P,el,cp
A=np.asarray
def cat(Q,n=10):
    """점들을 지나는 매끈한 곡선"""
    Q=A(Q,float);q=np.r_[2*Q[:1]-Q[1:2],Q,2*Q[-1:]-Q[-2:-1]];t=np.linspace(0,1,n,endpoint=False)[:,None];o=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.r_[np.concatenate(o),Q[-1:]]
def rr(r,n):
    """굵기도 꺾이지 않게 잇는다"""
    r=A(r,float);return cat(np.c_[np.arange(len(r)),r],n)[:,1]
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
sst=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
OUT=cat([(0,.732),(.20,.742),(.42,.785),(.61,.885),(.735,1.04),(.788,1.22),(.765,1.385),(.70,1.505),(.660,1.585),(.672,1.650),(.725,1.702),(.800,1.728)],14)
RIM=cat([(.800,1.728),(.822,1.738),(.830,1.752),(.822,1.768),(.798,1.777),(.765,1.774),(.715,1.742),(.655,1.68),(.615,1.61),(.590,1.578),(.55,1.570)],6)
RZ=lambda z:np.interp(z,OUT[20:,1],OUT[20:,0])
def body():
    """몸통 옆모습을 거리 표로 만들어 두고 돌린다. 띠와 살짝 패인 팔괘 자리도 여기서 같이 만들어 이음매가 없다"""
    g=.0025;r=np.arange(0,1.10,g);z=np.arange(.60,1.92,g);R,Z=np.meshgrid(r,z,indexing='ij');D=J.poly2(np.r_[OUT,RIM[1:],[(0,1.570)]],R,Z)
    D=D+.008*sst((Z-1.030)/.022)*sst((1.362-Z)/.022)*(R>.5)*(Z<1.5)
    for zz,w in((.985,.016),(1.024,.0105),(1.405,.016),(1.366,.0105),(1.590,.012)):D=smin(D,np.hypot(R-RZ(zz),Z-zz)-w,.009)
    def T(q,h):
        u=np.clip(q/g,0,len(r)-1.001);v=np.clip((h-.60)/g,0,len(z)-1.001);i,j=u.astype('i4'),v.astype('i4');a,b=(u-i).astype('f'),(v-j).astype('f');E=D.astype('f');return (E[i,j]*(1-a)+E[i+1,j]*a)*(1-b)+(E[i,j+1]*(1-a)+E[i+1,j+1]*a)*b
    return T
def shape(h):
    b=V((-1.06,-1.06,-.03),(1.06,1.06,2.14),h,'655536');T=body();b.add(P(lambda X,Y,Z:T(np.sqrt(X*X+Y*Y),Z),[-.85,-.85,.70,.85,.85,1.80]),None,.004)
    for i in range(8):   # 팔괘: 몸통 곡면을 따라 돋운 막대
        a0=tau*i/8+pi/8
        for j in range(3):
            zc=1.110+.0855*j;gap=(i>>j)&1
            for s0,s1 in(((-.150,-.022),(.022,.150)) if gap else ((-.150,.150),)):
                def f(X,Y,Z,sc=(s0+s1)/2,hw=(s1-s0)/2,zc=zc,a0=a0):
                    r=np.sqrt(X*X+Y*Y);t=(np.arctan2(Y,X)-a0+pi)%tau-pi;e=.010;u=np.abs(t*float(RZ(zc))-sc)-hw+e;v=np.abs(Z-zc)-.0185+e;w=T(r,Z)-.013+e;return np.sqrt(np.maximum(u,0)**2+np.maximum(v,0)**2+np.maximum(w,0)**2)+np.minimum(np.maximum(np.maximum(u,v),w),0)-e
                c=A([cos(a0),sin(a0)])*float(RZ(zc));b.add(P(f,[c[0]-.19,c[1]-.19,zc-.03,c[0]+.19,c[1]+.19,zc+.03]),None,.005)
    for i in range(3):
        a=tau*i/3+pi/2;q=lambda r,z,o=0:(cos(a)*r-sin(a)*o,sin(a)*r+cos(a)*o,z);tb=lambda Q,r,n=8:cp([q(*p) for p in cat([(p+(0,))[:3] for p in Q],n)],rr(np.interp(np.linspace(0,1,len(Q)),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)),n))
        b.add(tb([(.50,1.00),(.675,.87),(.735,.70),(.705,.50),(.640,.31),(.628,.175),(.672,.075)],[.110,.146,.134,.104,.082,.086,.108],26),None,.045)
        b.add(el(q(.720,.050),(.098,.098,.056)),None,.035)   # 발
        for o,r in((-.066,.740),(0,.775),(.066,.740)):b.add(tb([(r-.05,.066,o*.8),(r+.012,.052,o),(r+.036,.022,o*1.04)],[.034,.036,.022],4),None,.007)
        b.add(el(q(.798,.868),(.108,.108,.100)),None,.040)   # 짐승 얼굴(귀면): 퉁방울눈, 넓적한 코, 옆으로 길게 벌린 입
        b.add(tb([(.905,.905),(.880,.948),(.838,.985)],[.017,.017,.010],7),None,.014)
        b.add(tb([(.852,.790,-.088),(.900,.806,-.056),(.922,.816,-.020),(.922,.816,.020),(.900,.806,.056),(.852,.790,.088)],[.016,.021,.022,.022,.021,.016],7),None,.016)   # 윗입술
        b.cut(tb([(.856,.768,-.082),(.905,.780,-.048),(.924,.786,0),(.905,.780,.048),(.856,.768,.082)],[.007,.013,.014,.013,.007],7),.004)   # 입
        b.add(tb([(.845,.752,-.066),(.888,.752,-.036),(.900,.752,0),(.888,.752,.036),(.845,.752,.066)],[.014,.017,.018,.017,.014],7),None,.012)   # 아래턱
        b.add(el(q(.930,.846),(.026,.026,.021)),None,.012)
        for e in(-1,1):
            b.add(el(q(.918,.838,e*.026),(.020,.020,.017)),None,.007);b.cut(el(q(.938,.830,e*.020),(.008,.008,.006)),.003)
            b.add(tb([(.920,.800,e*.040),(.923,.772,e*.044)],[.0085,.0035],5),None,.002)   # 송곳니
            b.add(el(q(.888,.886,e*.048),.0245),None,.004);b.cut(el(q(.914,.886,e*.052),.0065),.002)
            b.add(tb([(.912,.898,e*.014),(.908,.922,e*.042),(.880,.932,e*.078),(.842,.950,e*.104),(.812,.984,e*.112)],[.013,.018,.018,.013,.005],8),None,.007)   # 불꽃 눈썹
            b.add(tb([(.822,.962,e*.044),(.836,1.000,e*.060),(.832,1.040,e*.074),(.810,1.062,e*.070)],[.022,.020,.015,.008],8),None,.010)   # 뿔
            for z0,w in((.880,1.),(.815,.86),(.758,.70)):b.add(tb([(.835-.012/w,z0,e*.088*w),(.810,z0-.016,e*.120*w),(.780,z0-.044,e*.128*w),(.768,z0-.062,e*.112*w)],[.010,.017,.015,.006],7),None,.008)   # 갈기 세 가닥
    for e in(-1,1):
        Q=cat([(e*.700,0,1.650),(e*.835,0,1.680),(e*.925,0,1.765),(e*.948,0,1.880),(e*.908,0,1.985),(e*.832,0,2.030),(e*.760,0,2.004),(e*.738,0,1.950)],22);b.add(cp(Q,rr([.046,.054,.056,.053,.048,.041,.034,.027],22)),None,.022).add(el((e*.742,0,1.944),.036),None,.010)
    return b.floor(0)
def surf(b):
    """(점, 사각면, 결). 표 위에서 뜬 자국을 풀어 결이 매끈하게 이어지게 한다"""
    v,f,_=b.mesh();h=b.h;v=v.astype(float);O=(b.D<0).astype('f')
    def blur(F,r):
        for a in range(3):c=np.cumsum(np.pad(F,[(r+1,r) if i==a else (0,0) for i in range(3)],'edge'),a,dtype='f8');F=((np.take(c,range(2*r+1,c.shape[a]),a)-np.take(c,range(0,c.shape[a]-2*r-1),a))/(2*r+1)).astype('f')
        return F
    s1=blur(blur(O,max(1,round(.012/h))),max(1,round(.008/h)));s2=blur(blur(O,round(.055/h)),max(1,round(.030/h)))
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]);dg=np.bincount(e[:,0],minlength=len(v))+np.bincount(e[:,1],minlength=len(v))
    def avg(x):return np.stack([np.bincount(e[:,0],x[e[:,1],i],len(v))+np.bincount(e[:,1],x[e[:,0],i],len(v)) for i in range(x.shape[1])],1)/dg[:,None]
    for _ in range(10):
        for l in(.50,-.525):v=v+l*(avg(v)-v)
    v[:,2]=np.maximum(v[:,2],0);k1,k2=b.at(s1,v),b.at(s2,v);C=np.stack([np.clip((k1-.525)/.20,0,1),np.clip((.462-k1)/.17,0,1),np.clip((k2-.50)/.28,0,1)],1)
    for _ in range(3):C=.4*C+.6*avg(C)
    G=b.D.copy()   # 빛을 받는 방향은 메시가 아니라 거리 함수의 기울기에서 바로 얻는다. 격자 자국이 반사에 비치지 않는다
    for a in range(3):G=np.moveaxis(np.moveaxis(G,a,0),0,a);q=np.roll(G,1,a);w=np.roll(G,-1,a);G=.25*q+.5*G+.25*w;del q,w
    N=np.stack([b.at(G,v+d)-b.at(G,v-d) for d in np.eye(3)*h],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;return v,f,C,N
def mesh(name,mat,h=.0052):
    v,f,C,N=surf(shape(h));me=bpy.data.meshes.new(name);n=len(f);me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f').ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',f.astype('i').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype='i'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',[True]*n)
    me.color_attributes.new('결47','BYTE_COLOR','POINT').data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f').ravel());me.materials.append(mat);me.normals_split_custom_set_from_vertices(N.astype('f'));return me
def bronze(name='청동 v47',attr=True):
    """묵은 주물 청동. 색은 거의 한 가지고, 어두워지고 밝아지는 자리는 얼룩이 아니라 모양(패인 곳, 닿는 모서리)이 정한다"""
    k=S.start(name);ma,mx,rg,ns,P_=(k[i] for i in('ma','mx','rg','ns','P'));C4=S.C4;a,b,c,d=ns(P_,1.6,2),ns(P_,30.,5),ns(P_,170.,3),ns(P_,(34.,34.,1.3),3)
    if attr:q=k['nd']('ShaderNodeAttribute',attribute_name='결47');s=k['nd']('ShaderNodeSeparateColor');k['L'].new(q.outputs['Color'],s.inputs[0]);cav,ed,big=s.outputs
    else:cav,ed,big=rg(k['pt'],.44,.495,1,0),rg(k['pt'],.51,.57,0,1),rg(k['pt'],.40,.48,.5,0)
    col=mx('MIX',rg(a,.35,.65,0,1),C4((.066,.051,.036)),C4((.080,.061,.041)));col=mx('MULTIPLY',1.,col,mx('MIX',rg(d,.30,.70,0,1),C4((.80,.82,.84)),C4((1.10,1.06,1.02))))
    col=mx('MIX',ma('MULTIPLY',big,.55),col,C4((.030,.029,.025)));col=mx('MIX',ma('MULTIPLY',cav,.86),col,C4((.018,.018,.016)));v=ma('MULTIPLY',ma('ADD',ma('MULTIPLY',cav,.85),ma('MULTIPLY',big,.18)),rg(b,.40,.64,.10,.62));col=mx('MIX',v,col,C4((.056,.092,.077)))
    w=ma('MULTIPLY',ed,rg(b,.25,.70,.42,.72));col=mx('MIX',w,col,C4((.270,.195,.112)));u=ma('MULTIPLY',rg(S.nz(k),.80,1.,0,1),rg(b,.35,.65,.12,.26));col=mx('MIX',u,col,C4((.150,.132,.104)))
    k['set']('Base Color',col);k['set']('Metallic',ma('SUBTRACT',1.,ma('ADD',ma('MULTIPLY',v,.80),ma('MULTIPLY',u,1.)),cl=True));k['set']('Roughness',ma('ADD',rg(b,.30,.70,.36,.47),ma('SUBTRACT',ma('ADD',ma('MULTIPLY',cav,.26),ma('MULTIPLY',u,.5)),ma('MULTIPLY',w,.10))));k['set']('Normal',k['bump'](c,.34,.0017,k['bump'](b,.16,.0030)));V38.finish(k['m'],k['p'].outputs[0]);return k['m']
