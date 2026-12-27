"""v16 담장 전체, 자경전 꽃담과 십장생 굴뚝, 장고(장독대).
근거: 한국민족문화대백과 '경복궁 자경전 십장생굴뚝'(벽면 너비 381cm·높이 236cm·두께 65cm, 그림판 303×88cm, 꼭대기 연가)과 '화초담' 사진(주황 벽돌, 흰 줄눈의 삿자리·번개무늬, 꽃나무 그림판, 글자판, 낮은 완자 울타리).
그림판 순서: 매화·복숭아·모란·석류·국화·국화·진달래·대나무(자경전 꽃담 화훼식물 연구, JAKO201236435624657).
자리: OSM의 담장 선, 자경전 외곽선, '십장생굴뚝' 구역, '장고지'와 예성문.
v16: 무늬와 그림판, 굴뚝의 십장생·나티·학·불가사리를 dotsae.py의 얕은 돋을새김 판으로 바꿨다. 새김의 자리와 모양은 궁능유적본부 사진(위키미디어, 공공누리 1유형)을 보고 다시 그렸다.
어림·과장: 줄눈과 무늬를 굵게, 굴뚝을 1.23배로, 글자판의 글자, 장독의 수와 배치, 담 밑의 꽃."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import nature as N,kkot,plan_real as R,dotsae as DS
from lib import rgb
CN='18   꽃담과 장고  /  Flower walls';PR='원형 담장'
RG=np.random.default_rng(1515);A=np.asarray
L0,TH,HT=3.0,.80,2.55          # 담장 한 토막 길이, 두께, 벽 높이
CREAM='e0d3bd';ORG=['b9694c','c47b5c','ab5d45','cc8d70','b56a50'];GRY=['a59a90','b3a698','978d86','b99f8c','a8958a'];STN=['d9cdba','cbbfae','e0d5c2','c8b8a6','d2c2ae'];SAG=['c9b9a6','bcae9f','d4c5b0','b7a797','cdb9a2'];TL=['4b5b70','42516a','556579','3c4a60'];LM='e6e0d4'
BR='6b4a34'
col=lambda pal,n,a=.88,b=1.10:A([rgb(p) for p in pal])[RG.integers(0,len(pal),n)]*RG.uniform(a,b,n)[:,None]
class Face:
    """벽의 한 면. u=바라볼 때 오른쪽, o=바깥쪽, z=위"""
    def __init__(s,x,y,a):s.x,s.y,s.a=x,y,a;s.n=(cos(a),sin(a));s.t=(-sin(a),cos(a))
    def __call__(s,u,o,z):u,o,z=np.broadcast_arrays(u,o,z);return np.stack([s.x+s.t[0]*u+s.n[0]*o,s.y+s.t[1]*u+s.n[1]*o,z],-1)
class Q:
    """같은 재질의 조각을 모으는 통"""
    def __init__(s):s.V=[];s.F=[];s.C=[];s.n=0
    def grid(s,P,C):
        """P (묶음,a,b,3) 격자. a×b가 바깥쪽"""
        P=A(P,'f');k,a,b,_=P.shape;i=np.arange(k*a*b).reshape(k,a,b);F=np.stack([i[:,:-1,:-1],i[:,1:,:-1],i[:,1:,1:],i[:,:-1,1:]],-1).reshape(-1,4);C=A(C,'f')
        C=np.broadcast_to(C if C.ndim==4 else C.reshape((-1,1,1,3)),P.shape);s.V.append(P.reshape(-1,3));s.F.append(F+s.n);s.C.append(C.reshape(-1,3));s.n+=k*a*b
    def pillow(s,f,u,z,w,h,o0,prot,c,r=.10,ns=6,jit=.12):
        """둥글게 부푼 돌·벽돌"""
        q=A([-1,-.86,-.42,.42,.86,1] if ns==6 else [-1,-.80,.80,1.]);S,T=np.meshgrid(q,q,indexing='ij');X=S*(1-r*T**4*S**2);Y=T*(1-r*S**4*T**2);d=(1-np.abs(S)**8)*(1-np.abs(T)**8);u,z,w,h=(np.atleast_1d(A(v,'f')) for v in(u,z,w,h));n=len(u);w,h,z=(np.broadcast_to(v,n) for v in(w,h,z));g=lambda v:v[:,None,None]
        pr=g(np.broadcast_to(A(prot,'f'),n)*RG.uniform(1-jit,1+jit,n));o=o0+pr*d*(1+RG.normal(0,.05 if ns==6 else 0,(n,len(q),len(q))));s.grid(f(g(u)+X*g(w)/2,o,g(z)+Y*g(h)/2),A(c).reshape(-1,1,1,3)*(.72+.28*d)[None,:,:,None])
    def stroke(s,f,G,w,o0,h,c):
        """도드라진 굵은 줄. G=(n,4) 양 끝"""
        G=A(G,'f').reshape(-1,4)
        if not len(G):return
        p,e=G[:,:2],G[:,2:];d=e-p;L=np.linalg.norm(d,axis=1)+1e-9;d/=L[:,None];v=np.c_[-d[:,1],d[:,0]];n=len(G);w=np.broadcast_to(A(w,'f'),n);a=np.stack([-w*.48,-w*.12,L+w*.12,L+w*.48],1);hw=A([.26,.5,.5,.26]);up=A([0,1,1,0.]);b=A([-1,-.80,.80,1.]);bz=A([0,1,1,0.])
        P=p[:,None,None]+d[:,None,None]*a[:,:,None,None]+v[:,None,None]*(w[:,None,None]*hw[None,:,None]*b[None,None])[...,None];s.grid(f(P[...,0],o0+h*up[None,:,None]*bz[None,None],P[...,1]),A(rgb(c) if isinstance(c,str) else c).reshape(-1,1,1,3)*np.ones((1,4,4,1)))
    def path(s,f,ps,w,o0,h,c,w1=None):
        ps=A(ps,'f');n=len(ps)-1;s.stroke(f,np.c_[ps[:-1],ps[1:]],np.linspace(w,w if w1 is None else w1,n),o0,h,c)
    def relief(s,f,u,z,a,q,rot,o0,d,c,c1=None,kind='el',m=12):
        """물감 덩어리처럼 부푼 타원·잎·꽃잎. c=가운데, c1=가장자리"""
        u,z,a,q,rot=(np.atleast_1d(A(v,'f')) for v in(u,z,a,q,rot));n=max(map(len,(u,z,a,q,rot)));u,z,a,q,rot=(np.broadcast_to(v,n)[:,None,None] for v in(u,z,a,q,rot));t=np.linspace(0,tau,m+1);rr=A([.03,.45,.8,1.]);hh=A([1,.86,.5,0]);x=np.cos(t);y=np.sin(t)
        if kind=='leaf':y=y*(1-.62*np.abs(x)**3)
        if kind=='petal':y=y*(1+.42*x)
        X=a*rr[None,:,None]*x;Y=q*rr[None,:,None]*y;ca,sa=np.cos(rot),np.sin(rot);C=A(rgb(c) if isinstance(c,str) else c).reshape(-1,1,1,3);E=C if c1 is None else A(rgb(c1) if isinstance(c1,str) else c1).reshape(-1,1,1,3);k=(rr**1.6)[None,:,None,None]
        s.grid(f(u+X*ca-Y*sa,o0+A(d,'f').reshape(-1,1,1)*hh[None,:,None],z+X*sa+Y*ca),np.broadcast_to(C*(1-k)+E*k,(n,4,m+1,3)))
    def box(s,f,u0,u1,o0,o1,z0,z1,c):
        c=A(rgb(c) if isinstance(c,str) else c);g=lambda P:s.grid(A(P)[None],c.reshape(1,1,1,3));p=lambda u,o,z:f(u,o,z)
        g([[p(u0,o1,z0),p(u0,o1,z1)],[p(u1,o1,z0),p(u1,o1,z1)]]);g([[p(u0,o1,z1),p(u0,o0,z1)],[p(u1,o1,z1),p(u1,o0,z1)]]);g([[p(u0,o0,z0),p(u0,o1,z0)],[p(u1,o0,z0),p(u1,o1,z0)]]);g([[p(u0,o0,z0),p(u0,o0,z1)],[p(u0,o1,z0),p(u0,o1,z1)]]);g([[p(u1,o1,z0),p(u1,o1,z1)],[p(u1,o0,z0),p(u1,o0,z1)]])
    def rings(s,f,u,z,R_,m=14):
        """동심원 판. R_=[(반지름, 바깥 거리, 색)] 안쪽부터"""
        u,z=np.atleast_1d(A(u,'f')),np.atleast_1d(A(z,'f'));t=np.linspace(0,tau,m+1);r=A([q[0] for q in R_]);o=A([q[1] for q in R_]);C=A([rgb(q[2]) for q in R_]);s.grid(f(u[:,None,None]+r[None,:,None]*np.cos(t),o[None,:,None],z[:,None,None]+r[None,:,None]*np.sin(t)),np.broadcast_to(C[None,:,None],(len(u),len(R_),m+1,3)))
def make(name,parts,coll,hide=False):
    """재질별 통을 메시 하나로. hide=원형으로만 쓴다"""
    parts=[(q,m) for q,m in parts if q.n];V=np.concatenate([v for q,_ in parts for v in q.V]);C=np.concatenate([v for q,_ in parts for v in q.C]);F=[];I=[];k=0
    for i,(q,_) in enumerate(parts):f=np.concatenate(q.F)+k;F.append(f);I.append(np.full(len(f),i));k+=q.n
    o=N.fast(name,V,np.concatenate(F),C,None,coll,True);me=o.data;[me.materials.append(bpy.data.materials[m]) for _,m in parts];me.polygons.foreach_set('material_index',np.concatenate(I).astype('i'));me.set_sharp_from_angle(angle=.75);me.update()
    if hide:
        g=bpy.data.collections[coll];g.use_fake_user=True
        for p in [bpy.context.scene.collection]+list(bpy.data.collections):
            if g.name in p.children:p.children.unlink(g)
    return o
# ---------- 기와지붕 ----------
def giwa(t,l,L,hw,rise,z0,sp=.30,k=1.,laps=4):
    """담장 지붕. x축을 따라 0~L, 양쪽 비탈. t=기와 통, l=회벽 통"""
    n=max(1,round(L/sp));sp=L/n;cu=(np.arange(n)+.5)*sp;Z=lambda x:z0+rise*(1-x)**1.35+.05*k*x**6;O=lambda x:.05+(hw-.05)*x
    for a in(-pi/2,pi/2):
        f=Face(0 if a<0 else L,0,a);xs=np.linspace(0,1,laps+1);ph=np.linspace(pi*1.05,-pi*.05,9);sh=A([rgb(p) for p in TL])[RG.integers(0,4,n)]*RG.uniform(.80,1.22,n)[:,None]
        for x0,x1 in zip(xs,xs[1:]):   # 수키와: 겹치는 자리마다 턱이 진다
            r=A([.066,.082,.058])*k;x=A([x0,x1,x1]);s=sh*RG.uniform(.9,1.1,n)[:,None];t.grid(f(cu[:,None,None]+r[None,:,None]*np.cos(ph),O(x)[None,:,None],Z(x)[None,:,None]+r[None,:,None]*np.sin(ph)*1.05+.018*k),s.reshape(-1,1,1,3))
            v=np.linspace(-.5,.5,6);dip=-.042*k*np.cos(v*pi)-.004;x=A([x0,x1,x1]);up=A([0,.022,-.004])*k;t.grid(f((cu+sp/2)[:,None,None]+v*sp,O(x)[None,:,None],Z(x)[None,:,None]+up[None,:,None]+dip),(s*.66).reshape(-1,1,1,3))
        e=O(1);ze=Z(1)+.022*k
        t.rings(f,cu,np.full(n,ze+.006),[(.002,e+.050*k,'5b6b80'),(.024*k,e+.046*k,'4a5a70'),(.030*k,e+.030*k,LM),(.060*k,e+.030*k,LM),(.066*k,e+.044*k,'536378'),(.088*k,e+.036*k,'46566c'),(.088*k,e-.03,'3a485c')])   # 막새: 흰 바탕에 도드라진 테
        v=np.linspace(-1,1,8);q=(sp/2-.062*k);zt=-.030*k*np.cos(v*pi/2)-.012;zb=zt-(.052+.040*np.cos(v*pi/2))*k;U_=(cu+sp/2)[:,None,None]+(v*q)[None,:,None];OO=A([e-.03,e+.016*k,e+.024*k,e+.010*k,e-.03]);ZZ=np.stack([zb,zb,(zb+zt)/2,zt,zt],1);t.grid(f(np.broadcast_to(U_,(n,8,5)),np.broadcast_to(OO,(n,8,5)),ze+np.broadcast_to(ZZ,(n,8,5))),(sh*1.05).reshape(-1,1,1,3))   # 암막새
        l.box(f,0,L,0,hw-.045,z0-.075,z0-.018,'d8cdb9');l.box(f,0,L,0,hw*.80,z0-.14,z0-.075,'a96a4c')
    f=Face(0,0,-pi/2);z=z0+rise   # 용마루: 회벽 띠와 착고, 적새 두 켜, 둥근 수마루
    for a in(-pi/2,pi/2):
        f=Face(0 if a<0 else L,0,a);l.box(f,0,L,0,.115*k,z-.05,z+.075*k,LM);t.box(f,0,L,0,.150*k,z+.075*k,z+.115*k,'46566c');l.box(f,0,L,0,.120*k,z+.115*k,z+.135*k,LM);t.box(f,0,L,0,.140*k,z+.135*k,z+.172*k,'3f4e63')
        t.rings(f,cu,np.full(n,z+.012*k),[(.002,.140*k,TL[0]),(.050*k,.135*k,TL[0]),(.060*k,.112*k,TL[1])],10)
    f=Face(0,0,-pi/2);ph=np.linspace(pi*1.08,-pi*.08,11);r=A([.088,.104,.076])*k;u=cu[:,None,None]+A([-sp/2,sp/2,sp/2])[None,:,None];P=np.stack([np.broadcast_to(u,(n,3,11)),np.broadcast_to(r[:,None]*np.cos(ph)*-1,(n,3,11)),np.broadcast_to(z+.172*k+r[:,None]*np.sin(ph),(n,3,11))],-1);t.grid(P[:,:,::-1],col(TL,n,.85,1.2))
def cap(name,hw,rise,z0,k=1.,L=.0):
    """담장 끝의 박공. x=0에서 -x쪽을 본다"""
    t,l=Q(),Q();f=Face(0,0,pi);x=np.linspace(0,1,7);Z=z0+rise*(1-x)**1.35+.05*k*x**6;O=.05+(hw-.05)*x
    for e in(-1,1):
        U=e*O;b=np.stack([f(U,.0,np.full(7,z0-.07)),f(U,.0,Z+.0)],1)[None];l.grid(b if e>0 else b[:,::-1],A(rgb('e2d3bd')).reshape(1,1,1,3))
        p=np.stack([U,Z+.03*k],1)
        for a,c in zip(p,p[1:]):   # 내림마루
            ph=np.linspace(0,pi,8);d=(c-a);d/=np.linalg.norm(d);nn=A([-d[1],d[0]])*(1 if d[0]>0 else -1);r=.095*k;G=np.stack([f(q[0]+nn[0]*r*np.sin(ph),-.02*k+r*np.cos(ph),q[1]+nn[1]*r*np.sin(ph)) for q in(a,c)],0)[None];t.grid(G if e<0 else G[:,::-1],col(TL,1))
        t.rings(f,[e*O[-1]],[Z[-1]+.02],[(.002,.07,TL[2]),(.03*k,.06,LM),(.07*k,.06,LM),(.105*k,.055,TL[0]),(.105*k,-.05,TL[1])])
    t.rings(f,[0],[z0+rise+.17*k],[(.002,.10,TL[2]),(.045*k,.085,TL[0]),(.055*k,.07,LM),(.105*k,.07,LM),(.115*k,.085,TL[0]),(.150*k,.07,TL[1]),(.150*k,-.06,TL[1])],18);return make(name,[(t,'기와 v06'),(l,'회벽')],PR)
# ---------- 담장 한 토막 ----------
ROW=[(.02,.32,1.05,.050,'돌')]+[(.36+.275*i,.265,.335,.050,'사') for i in range(4)]+[(1.475+.094*i,.090,.275,.020,'벽') for i in range(10)]
BARE=[(.02,.32,1.05,.050,'돌'),(.36,.265,.335,.050,'사')]
def body(f,L,rows,s,m,b,pal,straddle=True):
    """벽면 하나: 흰 줄눈 바탕에 돌과 벽돌을 박는다"""
    zl=1.455 if len(rows)>3 else .645;zs=np.r_[np.linspace(0,zl,8),np.linspace(zl+.012,HT-.02,9)];nu,nz=max(2,round(L/.16)),len(zs)-1;U_,Zz=np.meshgrid(np.linspace(0,L,nu+1),zs,indexing='ij');w=RG.normal(0,.0035,U_.shape);w[0]=w[-1]=0   # 벽돌 자리의 줄눈은 더 깊게 들인다
    m.grid(f(U_,np.where(Zz<=zl,.017+w,-.004),Zz)[None],np.broadcast_to(A(rgb(CREAM)),(1,nu+1,nz+1,3))*RG.uniform(.94,1.03,(1,nu+1,nz+1,1)))
    for j,(z,h,wd,pr,kd) in enumerate(rows):
        n=max(1,round(L/wd));hb=wd*.5 if straddle and j%2 else 0;c=np.linspace(0,L,n+1)
        if kd!='벽' and n>1:c[1:-1]+=RG.uniform(-.15,.15,n-1)*L/n
        c=c+hb
        if not straddle and j%2:c=np.r_[0,np.clip(c[:-1]+wd*.5,0,L),L];c=np.unique(np.round(c,3))
        jt=dict(돌=.022,사=.042,벽=.026)[kd];w=np.diff(c)-jt;ok=w>.04;u=((c[:-1]+c[1:])/2)[ok];w=w[ok];q=dict(돌=s,사=s,벽=b)[kd];q.pillow(f,u,z+h/2,w,h-(jt*.55 if kd!='벽' else .024),.0,pr,col(dict(돌=STN,사=SAG,벽=pal)[kd],len(u)),.12 if kd=='사' else .03,6 if kd!='벽' else 4)
def tight(b,f,u0,u1,z0,z1,o=0.,pal=ORG):
    """무늬 밑에 까는 벽돌: 줄눈이 거의 없다"""
    m=max(1,round((z1-z0)/.092));h=(z1-z0)/m
    for j in range(m):
        n=max(1,round((u1-u0)/.27));c=np.linspace(u0,u1,n+1)
        if j%2:c=np.r_[u0,(c[:-1]+c[1:])/2,u1]
        w=np.diff(c)-.007;b.pillow(f,(c[:-1]+c[1:])/2,z0+h*(j+.5),w,h-.007,o,.024,col(pal,len(w),.86,1.08),.02,4,.05)
def dentil(b,f,L,z=HT-.115):
    n=round(L/.17);u=(np.arange(n)+.5)*L/n;b.pillow(f,u,np.full(n,z),L/n*.58,.10,.0,.085,col(ORG,n),.05,4);b.pillow(f,u,np.full(n,z+.085),L/n-.006,.05,.0,.115,col(['e6d6bf','dccab2'],n),.02,4)
def section(kind,i):
    n=f'담 토막 {kind} {i}';o=bpy.data.objects.get(n)
    if o:return o.data
    s,m,b,t=Q(),Q(),Q(),Q()
    for a in(-pi/2,pi/2):
        f=Face(0 if a<0 else L0,-TH/2 if a<0 else TH/2,a);body(f,L0,BARE if kind=='꽃담' else ROW,s,m,b,ORG if kind=='주황' else GRY)
        if kind=='꽃담':tight(b,f,0,L0,.655,HT-.18)
        dentil(b,f,L0)
    giwa(t,m,L0,TH/2+.40,.46,HT+.13);return make(n,[(s,'화강암 v06'),(m,'회벽'),(b,'회벽'),(t,'기와 v06')],PR).data
def post():
    """모서리 돌기둥"""
    o=bpy.data.objects.get('담 모서리')
    if o:return o.data
    s,m,b=Q(),Q(),Q();h=TH/2+.045
    for k in range(4):
        a=k*pi/2;f=Face(cos(a)*h-(-sin(a))*h,sin(a)*h-cos(a)*h,a);w=2*h;m.grid(f(*np.meshgrid(A([0,w]),A([0]),A([0,HT-.02]),indexing='ij')).reshape(1,2,2,3),A(rgb(CREAM)));s.pillow(f,[w/2]*2,[.36,1.09],w-.015,[.70,.72],-.01,.045,col(STN,2),.03)
        for j in range(10):u=A([w*.25,w*.75]) if j%2 else A([w/2]);b.pillow(f,u,np.full(len(u),1.52+.094*j),w/len(u)-.024,.068,.0,.018,col(ORG,len(u)),.03,4)
        dentil(b,f,w)
    return make('담 모서리',[(s,'화강암 v06'),(m,'회벽'),(b,'회벽')],PR).data
def inst(name,me,x,y,z,a,sx=1.):
    o=bpy.data.objects.new(name,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale[0]=sx;N.coll(CN).objects.link(o);return o
def wall(pts,kind,rs,z=.05,ends=True,posts=True):
    """꺾인 선을 따라 토막을 이어 세운다"""
    P=[Vector(p) for p in pts];cp=bpy.data.objects.get('담 끝')
    cp=(cp or cap('담 끝',TH/2+.40,.46,HT+.13)).data;K=0
    for i,(a,c) in enumerate(zip(P,P[1:])):
        d=c-a;L=d.length
        if L<.35:continue
        d.normalize();an=math.atan2(d.y,d.x);turn=lambda q,e:q is None or abs(math.atan2(d.x*(q[1]-q[0]).y-d.y*(q[1]-q[0]).x,d.dot(q[1]-q[0])))>.17;prv=(P[i-1],a) if i else None;nxt=(c,P[i+2]) if i+2<len(P) else None;e0,e1=turn(prv,0),turn(nxt,1);a2=a-d*(TH/2-.02 if e0 and i else 0);c2=c+d*(TH/2-.02 if e1 and nxt else 0);L=(c2-a2).length;n=max(1,round(L/L0));sx=L/n/L0
        for k in range(n):
            q=a2+d*(L*k/n);me=section(kind,rs.randrange(4));fl=rs.random()<.5
            if fl:q=q+d*(L/n)
            inst('담장',me,q.x,q.y,z,an+(pi if fl else 0),sx);K+=1
        if e0:inst('담장 끝',cp,a2.x-d.x*.0,a2.y-d.y*.0,z,an)
        if e1:inst('담장 끝',cp,c2.x,c2.y,z,an+pi)
        if posts:
            if e0:inst('담장 모서리',post(),a.x,a.y,z,an)
            if e1 and not nxt:inst('담장 모서리',post(),c.x,c.y,z,an)
    return K
# ---------- 꽃담 무늬 ----------
def clipseg(G,u0,z0,u1,z1):
    o=[]
    for x0,y0,x1,y1 in A(G).reshape(-1,4):
        dx,dy=x1-x0,y1-y0;t0,t1=0.,1.;ok=True
        for p,q in((-dx,x0-u0),(dx,u1-x0),(-dy,y0-z0),(dy,z1-y0)):
            if abs(p)<1e-9:ok&=q>=0
            elif p<0:t0=max(t0,q/p)
            else:t1=min(t1,q/p)
        if ok and t1-t0>.12*(.02/max(.02,math.hypot(dx,dy)))+.05:o.append((x0+dx*t0,y0+dy*t0,x0+dx*t1,y0+dy*t1))
    return A(o,'f').reshape(-1,4)
def satjari(u0,z0,w,h,s=.150):
    """삿자리: 비스듬히 엇갈려 짠 무늬"""
    G=[];n=int((w+h)/s)+3;r=.5**.5;cx,cz=u0+w/2,z0+h/2
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            a,b=(i*s,j*s);d=.60*s;p,q=((a-d,b),(a+d,b)) if (i+j)%2==0 else ((a,b-d),(a,b+d));G.append((cx+(p[0]-p[1])*r,cz+(p[0]+p[1])*r,cx+(q[0]-q[1])*r,cz+(q[0]+q[1])*r))
    m=.03;return clipseg(G,u0+m,z0+m,u0+w-m,z0+h-m)
def key(u0,z0,w,h):
    """번개무늬 띠: 위아래로 맞물린 네모 소용돌이"""
    g=h/4.;T=[(0,0),(0,3.05),(4.,3.05),(4.,1.05),(1.6,1.05),(1.6,2.05),(2.7,2.05)];n=max(1,round(w/(5.2*g)));p=w/n;G=[]
    for i in range(n):
        q=[(x*p/5.2+.35*g,z*g) for x,z in T] if i%2==0 else [(p-(x*p/5.2+.35*g),h-z*g) for x,z in T];q=[(u0+i*p+x,z0+z) for x,z in q];G+=[(*a,*b) for a,b in zip(q,q[1:])]
    return A(G)
def rect(u0,z0,w,h,c=0.):
    q=[(u0+c,z0),(u0+w-c,z0),(u0+w,z0+c),(u0+w,z0+h-c),(u0+w-c,z0+h),(u0+c,z0+h),(u0,z0+h-c),(u0,z0+c)] if c else [(u0,z0),(u0+w,z0),(u0+w,z0+h),(u0,z0+h)];return A([(*a,*b) for a,b in zip(q,q[1:]+q[:1])])
def aja(u0,z0,w,h,c=.34):
    """아자살: 네모를 안에 품은 격자"""
    n,m=max(1,round(w/c)),max(1,round(h/c));a,b=w/n,h/m;G=[]
    for i in range(n):
        for j in range(m):
            x,y=u0+a*i,z0+b*j;G+=rect(x+a*.27,y+b*.27,a*.46,b*.46).tolist()+[(x+a*.5,y,x+a*.5,y+b*.27),(x+a*.5,y+b*.73,x+a*.5,y+b),(x,y+b*.5,x+a*.27,y+b*.5),(x+a*.73,y+b*.5,x+a,y+b*.5)]
            if i:G.append((x,y,x,y+b))
            if j:G.append((x,y,x+a,y))
    return A(G)
def gwigap(u0,z0,w,h,s=.125):
    """귀갑: 육각을 두 겹으로"""
    G=[];dx=s*3**.5;dz=s*1.5
    for j in range(-1,int(h/dz)+2):
        for i in range(-1,int(w/dx)+2):
            x,y=u0+i*dx+(dx/2 if j%2 else 0),z0+j*dz
            for r in(1,.46):
                q=[(x+s*r*cos(pi/6+k*pi/3),y+s*r*sin(pi/6+k*pi/3)) for k in range(7)];G+=[(*q[k],*q[k+1]) for k in(range(3) if r==1 else range(6))]
    return clipseg(G,u0+.025,z0+.025,u0+w-.025,z0+h-.025)
SU=[(4,8.4,4,7.0),(.6,7.6,7.4,7.6),(1.5,6.6,6.5,6.6),(0,5.6,8,5.6),(0,5.6,0,4.5),(8,5.6,8,4.5),(1.6,4.6,6.4,4.6),(4,6.6,4,3.6),(0,3.6,8,3.6),(.7,2.5,3.3,2.5),(.7,.5,3.3,.5),(.7,2.5,.7,.5),(3.3,2.5,3.3,.5),(4.6,2.5,8,2.5),(6.7,3.6,6.7,.2),(6.7,.2,5.4,.2),(4.9,1.6,5.5,.9)]
HI=[(1,7.6,7,7.6),(4,8.4,4,6.6),(1.8,6.6,6.2,6.6),(1.8,5.7,6.2,5.7),(1.8,4.5,6.2,4.5),(1.8,5.7,1.8,4.5),(6.2,5.7,6.2,4.5),(0,3.5,8,3.5),(2.7,4.5,2.7,3.5),(5.3,4.5,5.3,3.5),(1.4,2.5,6.6,2.5),(1.4,.3,6.6,.3),(1.4,2.5,1.4,.3),(6.6,2.5,6.6,.3),(3.,1.4,5.,1.4)]
def glyph(u0,z0,w,h,g):
    m=.17;G=A(g)/8.4;return np.concatenate([rect(u0+.045,z0+.045,w-.09,h-.09,.09),np.c_[u0+m+G[:,0]*(w-2*m)*8.4/8,z0+m+G[:,1]*(h-2*m),u0+m+G[:,2]*(w-2*m)*8.4/8,z0+m+G[:,3]*(h-2*m)]])
# ---------- 돋을새김 판을 벽에 붙이기 ----------
ORDER=('매화','복숭아','모란','석류','국화1','국화2','진달래','대나무')
def slab(name,b,w=None,h=None,flip=False):
    """새김판을 메시로. 로컬 x=오른쪽, -y=바깥, z=위. 이름이 같으면 한 번만 만든다"""
    if name in bpy.data.objects:return bpy.data.objects[name].data
    b=b();X,Y,H,C=b.X+b.m,b.Y+b.m,b.H,b.C;X=X*((w or b.w+2*b.m)/(b.w+2*b.m));Y=Y*((h or b.h+2*b.m)/(b.h+2*b.m));p=lambda a,e=0:np.pad(a,[(1,1),(1,1)]+[(0,0)]*(a.ndim-2),'edge');X,Y,C=p(X),p(Y),p(C);H=np.pad(H,1,constant_values=-.05);n,m=X.shape;i=np.arange(n*m).reshape(n,m);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);V=np.stack([X,-H,Y],-1).reshape(-1,3)
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype='i'));me.update(calc_edges=True);a=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT');a.data.foreach_set('color',np.c_[np.clip(C.reshape(-1,3),0,1),np.ones(len(V))].astype('f').ravel());me.color_attributes.active_color=a;me.polygons.foreach_set('use_smooth',[True]*len(F));me.materials.append(bpy.data.materials['회벽'])
    o=bpy.data.objects.new(name,me);N.coll(PR).objects.link(o);g=bpy.data.collections[PR];g.use_fake_user=True
    for q in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g.name in q.children:q.children.unlink(g)
    return me
def hang(name,me,f,u,o,z,sx=1.,base=.05):
    """면 f의 (u,z) 왼쪽 아래에 판을 건다"""
    P=f(u,o,z);q=inst(name,me,*map(float,P),f.a+pi/2,sx);q.location.z+=base;return q
LW=.0155        # 흰 줄의 반폭
def field(kind,w,v=0):
    """가운데 무늬판. 높이 .97"""
    h=.97;m=.030
    G=dict(빈=lambda:np.zeros((0,4)),삿=lambda:np.r_[satjari(m,m,w-2*m,h-2*m),rect(m,m,w-2*m,h-2*m)],아=lambda:np.r_[aja(m,m,w-2*m,h-2*m),rect(m,m,w-2*m,h-2*m)],귀=lambda:np.r_[gwigap(m,m,w-2*m,h-2*m),rect(m,m,w-2*m,h-2*m)],수=lambda:glyph(.0,.0,w,h,SU),희=lambda:glyph(.0,.0,w,h,HI))[kind]()
    return slab(f'새김 {kind} {w:.2f} {v}',lambda:DS.tiles(w,h,G,LW*(1.2 if kind in('삿','수','희') else 1.),seed=int(w*100)+v*7+ord(kind[0])%97,bh=.097))
def band(v=0,w=1.64,h=.375):return slab(f'새김 번개 {v}',lambda:DS.tiles(w,h,np.r_[key(0,.030,w,.315),A([(-.1,.030,w+.1,.030),(-.1,.345,w+.1,.345)])],LW*1.08,seed=300+v,bh=.09375))
def flowerface(name,x,y,a,L,seq,seed=0):
    """벽면 하나를 판으로 덮는다. 아래위 번개무늬 띠, 가운데는 seq=[(무늬, 너비)] 순서"""
    f=Face(x,y,a);o=.016;n=max(1,round(L/1.64));rs=random.Random(seed)
    for i in range(n):
        for z in(.655,1.995):hang('꽃담 띠',band(rs.randrange(3)),f,L*i/n,o,z,L/n/1.64)
    W=sum(w for _,w in seq);u=(L-W)/2;E=[(0,u)] if u>.02 else [];E+=list(seq);E+=[(0,u)] if u>.02 else [];u=0
    def blank(u,w):
        k=max(1,round(w/1.6));q=w/k;r=max(.05,round(q*20)/20);[hang('꽃담 벽돌',field('빈',r,rs.randrange(2)),f,u+q*j,o,1.028,q/r) for j in range(k)]
    for k,w in E:
        if not k or k=='0':blank(u,w)
        elif k in ORDER:
            pw=.97*(DS.PW+2*DS.PM)/(DS.PH+2*DS.PM);g=(w-pw)/2;blank(u,g);blank(u+w-g,g);hang('꽃담 그림판',slab(f'그림판 {k}',DS.PIC[k],pw,.97),f,u+g,.027,1.028)
        else:
            g=.045;blank(u,g);blank(u+w-g,g);q=w-2*g;r=round(q*20)/20;hang('꽃담 무늬판',field(k,r,rs.randrange(2) if k=='삿' else 0),f,u+g,o,1.028,q/r)
        u+=w
# ---------- 십장생 굴뚝 ----------
def chimney(x,y,a):
    """담에서 튀어나온 굴뚝. 앞면 가운데가 (x,y), a=바라보는 방향"""
    s,m,b,t,p=Q(),Q(),Q(),Q(),Q();W,D,H=4.70,.95,3.05;f=Face(x,y,a);uu,nn=f.t,f.n;F=[(Face(x-uu[0]*W/2,y-uu[1]*W/2,a),W),(Face(x+uu[0]*W/2,y+uu[1]*W/2,a+pi/2),D),(Face(x-uu[0]*W/2-nn[0]*D,y-uu[1]*W/2-nn[1]*D,a-pi/2),D)]
    for g,L in F:
        m.grid(g(*np.meshgrid(A([0,L]),A([0.]),A([0,H]),indexing='ij')).reshape(1,2,2,3),A(rgb(CREAM)))
        for j,(z,h) in enumerate(((.0,.30),(.31,.22))):n=max(1,round(L/1.15));u=(np.arange(n)+.5)*L/n;s.pillow(g,u,np.full(n,z+h/2),L/n-.014,h-.012,.02 if j else .07,.05,col(STN,n),.02)
        tight(b,g,0,L,.55,H-.34)
        for j,(z,h,pr) in enumerate(((H-.34,.09,.05),(H-.25,.09,.10),(H-.16,.09,.16),(H-.07,.09,.22))):n=max(2,round(L/(.17 if j==1 else .30)));u=(np.arange(n)+.5)*L/n;b.pillow(g,u,np.full(n,z+h/2),L/n*(.62 if j==1 else 1)-.008,h-.008,0,pr+.02,col(ORG if j!=2 else ['e9dac4'],n),.03,4)
    zp=1.02;hp=1.13;hang('굴뚝 십장생 판',slab('새김 십장생',DS.sipjang),f,-1.92,.030,zp-.055)
    hang('굴뚝 나티 판',slab('새김 나티',DS.nati),f,-.33,.026,2.235)
    for e in(-1,1):   # 아래: 불가사리 판, 위: 학 판, 양옆: 번개무늬
        hang('굴뚝 불가사리 판',slab(f'새김 불가사리 {e}',lambda e=e:DS.bulgasari(-e)),f,e*1.18-.35,.026,.557);hang('굴뚝 학 판',slab(f'새김 학 {e}',lambda e=e:DS.hakpan(-e)),f,e*1.35-.27,.026,2.27)
        def side():G=key(0,.035,1.24,.26);return DS.tiles(.33,1.24,np.r_[np.c_[G[:,1],G[:,0],G[:,3],G[:,2]],A([(.035,-.1,.035,1.4),(.295,-.1,.295,1.4)])],LW*1.1,seed=77,bh=.0954)
        hang('굴뚝 옆 띠',slab('새김 굴뚝 띠',side),f,e*2.135-.165,.018,zp-.055)
    ob=make('십장생 굴뚝',[(s,'화강암 v06'),(m,'회벽'),(b,'회벽')],CN);ob.location.z=.05
    n='굴뚝 지붕';t,l=Q(),Q();giwa(t,l,W+.50,D/2+.52,.52,0.,.30,1.12);r=make(n,[(t,'기와 v06'),(l,'회벽')],CN);cx,cy=x-nn[0]*D/2,y-nn[1]*D/2;an=math.atan2(uu[1],uu[0]);zr=H+.19;r.location=(cx-uu[0]*(W+.5)/2,cy-uu[1]*(W+.5)/2,zr);r.rotation_euler[2]=an;c=cap('굴뚝 끝',D/2+.52,.52,0.,1.12).data
    for e in(-1,1):inst('굴뚝 박공',c,cx+e*uu[0]*(W+.5)/2,cy+e*uu[1]*(W+.5)/2,zr,an if e<0 else an+pi)
    g,h=Q(),Q()   # 연가 열 개
    for i in range(10):
        u=(i-4.5)*.36;z=0.;q0=Face(u*1.-.0,-.0,-pi/2)
        for k in range(4):
            a2=k*pi/2;ff=Face(u+.115*cos(a2),.115*sin(a2),a2);g.pillow(ff,[0],[.20],.22,.40,-.02,.028,A([rgb(['4a4446','544c4c','433e42'][i%3])]),.03,6,0);h.relief(ff,0,.25,.052,.085,pi/2,.004,.006,'0d0c0e');g.pillow(ff,[0],[.43],.34,.07,.03,.035,A([rgb(TL[i%4])]),.06,6,0)
            P=A([[(ff(-.19,.075,.46)),(ff(-.03,-.095,.60))],[(ff(.19,.075,.46)),(ff(.03,-.095,.60))]]);g.grid(P[None],A(rgb(TL[(i+k)%4]))*1.1)
        t0=Face(u,0,-pi/2);g.relief(Face(u,-.03,-pi/2),0,.63,.050,.055,0,-.0,.055,TL[2],TL[0]);g.relief(Face(u,.03,pi/2),0,.63,.050,.055,0,-.0,.055,TL[2],TL[0])
    yg=make('굴뚝 연가',[(g,'기와 v06'),(h,'단청 나무')],CN);yg.location=(cx,cy,zr+.52+.24);yg.rotation_euler[2]=an
# ---------- 문 ----------
def gate(x,y,a,W=2.1,open_=False):
    """담장 사이의 작은 판문. a=바라보는 방향"""
    n='담장 판문';o=bpy.data.objects.get(n)
    if not o:
        w,s,l,t=Q(),Q(),Q(),Q();D=.62;H=2.62
        for a2 in(-pi/2,pi/2):
            f=Face(0,-D if a2<0 else D,a2);w.box(f,-W/2-.17,-W/2+.13,-.5,.0,.12,H,'8c2c1e');w.box(f,W/2-.13,W/2+.17,-.5,.0,.12,H,'8c2c1e');w.box(f,-W/2-.42,W/2+.42,-.5,.05,H-.16,H+.10,'9c3322');w.box(f,-W/2-.1,W/2+.1,-.5,.02,.12,.36,'7c2718');w.box(f,-W/2,W/2,-.5,-.02,H-.52,H-.44,'7c2718')
            k=6;u=-W/2+.13+(np.arange(k*2)+.5)*(W-.26)/(2*k);w.pillow(f,u,np.full(2*k,1.23),(W-.26)/(2*k)-.008,1.74,-.13,.035,col(['9a3a26','8c3020','a54630'],2*k),.01,6);w.pillow(f,u,np.full(2*k,2.275),(W-.26)/(2*k)-.008,.30,-.13,.030,col(['2f8a6c','2a7d62'],2*k),.01,6)
            for z in(.62,1.20,1.78):w.box(f,-W/2+.13,W/2-.13,-.12,-.075,z-.05,z+.05,'6e2214');uu=A([v for v in u]);w.relief(f,uu,np.full(len(uu),z),.030,.030,0,-.078,.026,'e8b45a','a8742c',m=8)
            for e in(-1,1):w.rings(f,[e*.13],[1.36],[(.002,-.045,'d8a044'),(.05,-.05,'c08a34'),(.058,-.09,'8a5c20')]);q=np.linspace(0,tau,13);w.path(f,np.c_[e*.13+.062*np.cos(q),1.29+.062*np.sin(q)],.018,-.055,.016,'d8a044')
            s.pillow(f,A([-.62,.62]),A([.06,.06]),1.22,.17,.02,.50,col(STN,2),.02,6,.02);s.pillow(f,[0],[-.02],2.0,.13,.5,.42,col(STN,1),.02,6,0)
            l.box(f,-W/2-.36,W/2+.36,-.5,-.02,H+.10,H+.16,'e6d9c4')
        g,l2=Q(),Q();giwa(g,l,3.4,1.12,.62,0.,.30,1.08)
        for q in g.V:q[:,0]-=1.7;q[:,2]+=H+.36
        # 지붕의 회벽 조각도 같이 옮긴다
        me=make(n,[(w,'단청 나무'),(s,'화강암 v06')],PR);r=Q();r2=Q();giwa(r,r2,3.4,1.12,.62,H+.34,.30,1.08)
        for q in r.V+r2.V:q[:,0]-=1.7
        make('담장 판문 지붕',[(r,'기와 v06'),(r2,'회벽')],PR);cap('담장 판문 박공',1.12,.62,H+.34,1.08);o=me
    an=a+pi/2;q=lambda k:bpy.data.objects[k].data;inst('판문',q(n),x,y,.05,an);inst('판문 지붕',q('담장 판문 지붕'),x,y,.05,an)
    for e in(-1,1):inst('판문 박공',q('담장 판문 박공'),x+e*1.7*cos(an),y+e*1.7*sin(an),.05,an if e<0 else an+pi)
# ---------- 낮은 울타리 ----------
def fence(name,pts,h=.50):
    """꽃밭 앞 낮은 완자 울타리"""
    w=Q()
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0);a=math.atan2(y1-y0,x1-x0);n=max(1,round(L/1.5));p=L/n
        for s in(-1,1):
            f=Face(x0,y0,a-pi/2) if s<0 else Face(x1,y1,a+pi/2);G=[(0,.10,L,.10),(0,h-.04,L,h-.04)]
            for i in range(n):
                u=i*p;c=p/5;z0,z1=.10,h-.04;dz=z1-z0;G+=[(u+c*k,z0,u+c*k,z0+dz*.62) if k%2 else (u+c*k,z0+dz*.38,u+c*k,z1) for k in range(1,5)]+[(u+c,z0+dz*.62,u+2*c,z0+dz*.62) ,(u+2*c,z0+dz*.38,u+3*c,z0+dz*.38),(u+3*c,z0+dz*.62,u+4*c,z0+dz*.62)]
            w.stroke(f,G,.040,-.004,.020,'8c3a24')
            for i in range(n+1):w.box(f,i*p-.035,i*p+.035,-.035,.035,0,h+.06,'7c2d1c')
    o=make(name,[(w,'단청 나무')],CN);o.location.z=.05;return o
# ---------- 장고 ----------
def jars():
    """독 원형 여섯. 어깨가 통통하고 뚜껑을 덮었다"""
    if '원형 독 0' in bpy.data.objects:return [bpy.data.objects[f'원형 독 {i}'].data for i in range(6)]
    if '옹기' not in bpy.data.materials:bpy.data.materials.new('옹기').use_nodes=True
    out=[];B0=A([(.0,.0),(.25,.0),(.275,.015),(.33,.10),(.41,.26),(.47,.44),(.492,.58),(.478,.71),(.425,.82),(.355,.885),(.322,.915),(.322,.935),(.365,.950),(.378,.968),(.365,.985),(.33,.99)]);LD=A([(.425,.975),(.435,.995),(.41,1.02),(.33,1.05),(.20,1.085),(.105,1.10),(.095,1.13),(.12,1.145),(.11,1.165),(.0,1.175)]);LB=A([(.40,.985),(.42,1.0),(.385,1.05),(.30,1.10),(.22,1.12),(.20,1.135),(.19,1.12),(.0,1.115)])
    def dense(P,m):
        t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];q=np.linspace(0,t[-1],m);X=np.c_[np.interp(q,t,P[:,0]),np.interp(q,t,P[:,1])];X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4;return X
    for i,(H,fat,c0,c1,ld) in enumerate(((1.12,1.0,'5c3627','2c1a16',LD),(1.0,1.10,'4b2c24','241513',LB),(.84,1.12,'6e4430','38211a',LD),(.66,1.16,'573226','291814',LB),(.52,1.20,'7b5238','422a20',LD),(1.22,.94,'443029','1f1514',LD))):
        q=Q();m=40;t=np.linspace(0,tau,m+1);P=dense(B0,44);P=P*[fat,1];z=P[:,1:2];th=t[None]
        k=np.clip((z-.05)/.8,0,1)*.75+.1*np.sin(th*3+i)+.12*RG.random(z.shape);C=A(rgb(c1))*(1-k[...,None])+A(rgb(c0))*k[...,None]
        w=.545+.045*np.sin(th*(5+i%3)+i)+.0*z;g=np.exp(-((z-w)/.016)**2)+np.exp(-((z-.40-.0*th)/.010)**2)*.8+np.exp(-((z-.72)/.010)**2)*.8;C=C*(1-.5*g[...,None])+A(rgb('a87a58'))*.5*g[...,None]
        bump=.010*np.exp(-((P[:,1]-.72)/.012)**2)+.008*np.exp(-((P[:,1]-.40)/.012)**2);r=(P[:,0]+bump)[:,None];G=np.stack([r*np.cos(t),r*np.sin(t),np.broadcast_to(z,(len(P),m+1))],-1);q.grid(G[None].transpose(0,2,1,3),C[None].transpose(0,2,1,3))
        P=dense(ld,22)*[fat,1];r=P[:,0:1];G=np.stack([r*np.cos(t),r*np.sin(t),np.broadcast_to(P[:,1:2],(len(P),m+1))],-1);q.grid(G[None].transpose(0,2,1,3),A(rgb(c0))*1.05)
        for v in q.V:v*=H
        o=make(f'원형 독 {i}',[(q,'옹기')],PR);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));out.append(o.data)
    return out
def rope():
    """금줄: 왼새끼에 흰 종이와 고추를 끼운다"""
    if '원형 금줄' in bpy.data.objects:return bpy.data.objects['원형 금줄'].data
    q=Q();n=72;t=np.linspace(0,tau,n+1);R_=.482;z0=.735
    for k in range(2):
        th=t*20+k*pi;cx=(R_+.016*np.cos(th))*np.cos(t);cy=(R_+.016*np.cos(th))*np.sin(t);cz=z0+.016*np.sin(th)-.012*np.sin(t*4);ph=np.linspace(0,tau,7);G=np.stack([cx[:,None]+.017*np.cos(ph)*np.cos(t)[:,None],cy[:,None]+.017*np.cos(ph)*np.sin(t)[:,None],cz[:,None]+.017*np.sin(ph)],-1);q.grid(G[None],A(rgb('c9a968')))
    for i in range(9):
        a=i*tau/9+.2;f=Face(.515*cos(a),.515*sin(a),a)
        if i%3:q.stroke(f,[(0,.72,.012,.56),(.012,.56,-.02,.47)],.055,.0,.008,'f6f1e4')
        else:q.relief(f,[0],[.63],[.085],[.020],[-pi/2+.1],.0,.030,'d8331f','96180f','leaf')
    return make('원형 금줄',[(q,'단청 나무')],PR).data
def janggo(rs):
    """장고: 가운데 칸은 서쪽으로 오르는 돌단, 남·북 칸은 낮은 단. 독은 뒷줄이 크다"""
    J=jars();n=0;ax=Vector((-21.65,-5.45)).normalized();ay=Vector((-ax.y,ax.x));O=Vector((-87.6,635.1));an=math.atan2(ax.y,ax.x);s,g=Q(),Q()
    def terrace(P0,x0,x1,hw,z0,z1):
        """x0에서 시작해 x1까지 이어지는 단. P0 기준 축 방향"""
        a=P0+ax*x0;f=Face(a.x-ax.x*0,a.y-ax.y*0,an+pi);L=2*hw;f=Face(a.x+ay.x*hw*1.,a.y+ay.y*hw*1.,an+pi) if Vector((-sin(an+pi),cos(an+pi))).dot(ay)<0 else Face(a.x-ay.x*hw,a.y-ay.y*hw,an+pi);k=max(1,round(L/1.3))
        m=max(1,round((z1-z0)/.24));h=(z1-z0)/m
        for j in range(m):
            c=np.linspace(0,L,k+1);c[1:-1]+=RG.uniform(-.2,.2,k-1)
            if j%2:c=np.r_[0,(c[:-1]+c[1:])/2,L]
            w=np.diff(c)-.014;s.pillow(f,(c[:-1]+c[1:])/2,z0+h*(j+.5),w,h-.012,-.02,.07 if j==m-1 else .05,col(STN,len(w)),.03);s.box(f,0,L,-.40,-.0,z0,z1-.012,STN[1])
        U_,V_=np.meshgrid(np.linspace(x0+.02,x1+.35,round((x1-x0)/.5)+2),np.linspace(-hw,hw,round(L/.5)+1),indexing='ij');X=P0.x+ax.x*U_+ay.x*V_;Y=P0.y+ax.y*U_+ay.y*V_;Z=np.full_like(X,z1-.01)+RG.normal(0,.006,X.shape);g.grid(np.stack([X,Y,Z],-1)[None],A(rgb('cdb891')))
    def row(P0,x,hw,z,ks,k0,gap=1.0):
        nonlocal n
        v=-hw+.65*k0
        while v<hw-.45:
            i=rs.choice(ks);r=J[i].vertices and max(bpy.data.objects[f'원형 독 {i}'].dimensions[:2])/2;p=P0+ax*(x+rs.uniform(-.06,.06))+ay*v
            if rs.random()<.94:o=inst('독',J[i],p.x,p.y,z,rs.uniform(0,tau));q=k0*rs.uniform(.94,1.08);o.scale=(q,q,q*rs.uniform(.95,1.05));n+=1
            else:o=None
            if o and i in(0,1,2) and rs.random()<.24:g_=inst('독',rope(),p.x,p.y,z,rs.uniform(0,tau));h_=(1.12,1.,.84)[i];f_=(1.,1.10,1.12)[i];g_.scale=(o.scale.x*h_*f_,o.scale.x*h_*f_,o.scale.z*h_)
            v+=(2*r+.10)*k0*gap*rs.uniform(.98,1.1)
    z=.05;x=3.0
    for i in range(5):   # 가운데 칸
        z1=z+.42;terrace(O,x,x+3.9 if i<4 else 21.6,3.35,z,z1);row(O,x+.72,3.1,z1,(3,4),1.,1.04);row(O,x+1.75,3.1,z1,(2,3,2),1.05);row(O,x+2.95,3.1,z1,(0,1,5),1.08);z=z1;x+=3.9
    row(O,x+.2,3.0,z,(0,5,1),1.12)
    for P0,L in((Vector((-86.2,623.2)),15.5),(Vector((-90.2,648.3)),16.5)):   # 남쪽 칸, 북쪽 칸
        for k,(x,ks) in enumerate(((5.2,(3,4)),(6.4,(2,3)),(7.7,(1,0)),(10.6,(2,3)),(11.8,(0,1)),(13.1,(5,0)))):
            if k in(0,3):terrace(P0,x-.7,L if k else 10.0,3.6 if P0.y<630 else 4.6,.05+.34*(k//3),.39+.34*(k//3))
            row(P0,x,3.3 if P0.y<630 else 4.3,.39+.34*(k//3),ks,1.04)
    make('장고 돌단',[(s,'화강암 v06'),(g,'마사토')],CN);print('독',n)
    return O,ax,ay
# ---------- 짓기 ----------
def clear(P,r=2.2):
    """새 담과 겹치는 나무와 떨기를 비켜 둔다"""
    S=[(A(a),A(b)) for q in P for a,b in zip(q,q[1:])]
    def near(x,y):
        d=np.full(np.shape(x),1e9)
        for a,b in S:v=b-a;t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/max(1e-6,v@v),0,1);d=np.minimum(d,np.hypot(x-a[0]-t*v[0],y-a[1]-t*v[1]))
        return d
    k=0
    for o in bpy.data.objects:
        if o.type=='MESH' and o.users_collection and o.users_collection[0].name.startswith('16') and o.location.z>-10 and near(o.location.x,o.location.y)<r:o.location.z=-60;k+=1
    for nm in('궁 안 활엽수','궁 안 소나무','궁 안 떨기나무','궁 안 꽃'):
        o=bpy.data.objects.get(nm)
        if not o:continue
        m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);h=near(v[:,0],v[:,1])<r*.8;k+=int(h.any());v[h,2]=-60;m.vertices.foreach_set('co',v.ravel());m.update()
    print('비켜 둔 나무 묶음',k)
JK=dict(x0=62.75,y0=479.9,y1=508.5,x1=119.7,yn=503.0,cx=98.3)   # 자경전 담 네 귀와 굴뚝 자리
def build():
    if CN in bpy.data.collections:return
    st=random.getstate();rs=random.Random(1515);N.coll(CN);K=0;new=[]
    for i,t,p in R.W:   # 궁 안 담장 전체를 새 토막으로 바꾼다
        o=bpy.data.objects.get(f'담장 {i}')
        if i[0]=='r' or not o:continue
        for q in(o,bpy.data.objects.get(f'담장 {i} 기와')):
            if q:bpy.data.objects.remove(q,do_unlink=True)
        if i=='447022216':continue
        c=A(p).mean(0);K+=wall(p,'주황' if 380<c[1]<520 and abs(c[0])<130 or i=='279970705' else '보통',rs)
    for y in(402.4,417.4,432.4):gate(-63.65,y,0)   # 경회루 동쪽 담의 문 세 곳
    j=JK;W1=[(j['x0'],j['y0']),(j['x0']+.15,j['y1'])];N1=[(84.2,508.6),(84.2,j['yn']),(j['cx']-2.35,j['yn'])];N2=[(j['cx']+2.35,j['yn']),(j['x1'],j['yn']),(j['x1'],480.0)];new=[W1,N1,N2]
    for q in new:K+=wall(q,'꽃담',rs)
    L=j['y1']-j['y0'];G=[(0,1.55),('삿',1.30),('매화',.98),('수',1.05),('복숭아',.98),('아',1.10),('모란',.98),('희',1.05),('석류',.98),('삿',1.30),('국화1',.98),('수',1.05),('국화2',.98),('귀',1.20),('진달래',.98),('희',1.05),('대나무',.98),('삿',1.30),(0,1.55)];k=(L-.5)/sum(w for _,w in G);tilt=math.atan2(.15,L);E=[(c,w*k if c not in ORDER else w) for c,w in G];E=[(c,w) for c,w in E];flowerface('자경전 꽃담 바깥 무늬',W1[1][0]-TH/2*1.,W1[1][1],pi+0-tilt,L,E,150)
    alt=lambda L:[('삿',min(3.2,L/max(1,round(L/3.4))-.55)) if q%2==0 else ('수' if q%4==1 else '희',1.05) for q in range(max(1,2*round(L/4.6)-1))]
    flowerface('자경전 꽃담 안쪽 무늬',W1[0][0]+TH/2,W1[0][1],-tilt,L,alt(L),180)
    a,b=84.6,j['cx']-2.35;flowerface('굴뚝 서쪽 담 무늬',a,j['yn']-TH/2,-pi/2,b-a,[('삿',2.6),('수',1.05),('아',2.2),('희',1.05),('삿',2.6)],200);a,b=j['cx']+2.35,j['x1']-TH/2;flowerface('굴뚝 동쪽 담 무늬',a,j['yn']-TH/2,-pi/2,b-a,[('삿',2.6),('희',1.05),('귀',2.2),('수',1.05),('삿',2.6),('희',1.05),('아',2.2),('수',1.05),('삿',2.6)],210)
    flowerface('자경전 동쪽 담 무늬',j['x1']-TH/2,j['yn']-TH/2,pi,j['yn']-TH/2-480.0,alt(22.6),220);flowerface('자경전 동쪽 담 바깥 무늬',j['x1']+TH/2,480.0,0,j['yn']-480.0,alt(23.0),230)
    chimney(j['cx'],j['yn']-TH/2-.42,-pi/2);O,ax,ay=janggo(random.Random(512));clear(new+[[tuple(O+ax*2),tuple(O+ax*21)],[(-86,623),(-103,619)],[(-90,648),(-108,643)]],3.2);planting(random.Random(1023));random.setstate(st);print('담 토막',K,'원형 면',{o.name:len(o.data.polygons) for o in bpy.data.collections[PR].objects if o.name.endswith(' 0')})
def planting(rs):
    """담 밑의 꽃 띠와 풀, 떨어진 잎(연출)"""
    j=JK;B=lambda k,x,y,s:kkot.bush(k,x,y,.0,s,CN,rs);KS=('모란','영산홍','모란','철쭉');g=[]
    k='모란';y=j['y0']+1.2
    while y<j['y1']-.8:   # 꽃담 앞 꽃밭과 울타리. 그림판을 가리지 않게 낮게 심는다
        if rs.random()<.35:k=rs.choice(('모란','영산홍','영산홍','진달래','철쭉'))
        if rs.random()<.82:B(k,j['x0']-TH/2-rs.uniform(.50,1.05),y,rs.uniform(.34,.56))
        y+=rs.uniform(.45,.95)
    x=j['x0']-TH/2-1.65;fence('꽃담 울타리',[(j['x0']-TH/2-.1,j['y0']+.5),(x,j['y0']+.5),(x,j['y1']-.5),(j['x0']-TH/2-.1,j['y1']-.5)])
    y=357.
    while y<476:   # 경회루 동쪽 담장길
        if min(abs(y-v) for v in(402.4,417.4,432.4))>2.6 and rs.random()<.72:
            k=rs.choice(KS) if rs.random()<.3 else k;B(k if k!='들꽃' else '철쭉',-63.65+TH/2+rs.uniform(.28,.52),y,rs.uniform(.42,.78))
        y+=rs.uniform(.55,1.5)
    for x,s in((85.4,.7),(86.6,.55),(88.9,.6),(91.0,.5),(93.6,.62),(103.2,.6),(105.0,.5),(107.6,.7),(110.9,.55),(113.2,.66),(116.4,.6),(118.2,.75)):B(rs.choice(('모란','철쭉','영산홍')),x,j['yn']-TH/2-rs.uniform(.55,.8),s)
    def line(p,q,n,sp,lo=.5,hi=1.3):
        t=RG.random(n);d=A(q)-A(p);d=d/np.linalg.norm(d);m=A([-d[1],d[0]]);w=np.abs(RG.normal(0,sp,n));return np.c_[A(p)+(A(q)-A(p))*t[:,None]+m*w[:,None],np.full(n,.05)],RG.uniform(lo,hi,n)
    S=[]
    for o in list(bpy.data.collections[CN].objects):   # 모든 담 밑
        if o.name.split('.')[0]!='담장':continue
        x,y,a=o.location.x,o.location.y,o.rotation_euler[2];d=A([cos(a),sin(a)])*L0*o.scale[0];n_=A([-sin(a),cos(a)])*(TH/2+.05)
        for e in(-1,1):p=A([x,y])+n_*e;q=p+d;S.append(line(p,q,16,.16) if e>0 else line(q,p,16,.16))
    S.append((np.c_[RG.uniform(j['x0']-TH/2-1.6,j['x0']-TH/2,700),RG.uniform(j['y0']+.6,j['y1']-.6,700),np.full(700,.05)],RG.uniform(.6,1.5,700)));S+=[line((85,499.4),(119,499.4),260,1.2)]
    P=np.concatenate([p for p,_ in S]);N.scatter('담 밑 풀',P,np.concatenate([s for _,s in S]),'풀',CN);print('담 밑 풀',len(P))
