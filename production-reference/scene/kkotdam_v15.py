"""v15 담장 전체, 자경전 꽃담과 십장생 굴뚝, 장고(장독대).
근거: 한국민족문화대백과 '경복궁 자경전 십장생굴뚝'(벽면 너비 381cm·높이 236cm·두께 65cm, 그림판 303×88cm, 꼭대기 연가)과 '화초담' 사진(주황 벽돌, 흰 줄눈의 삿자리·번개무늬, 꽃나무 그림판, 글자판, 낮은 완자 울타리).
그림판 순서: 매화·복숭아·모란·석류·국화·국화·진달래·대나무(자경전 꽃담 화훼식물 연구, JAKO201236435624657).
자리: OSM의 담장 선, 자경전 외곽선, '십장생굴뚝' 구역, '장고지'와 예성문.
어림·과장: 줄눈과 무늬를 굵게, 굴뚝을 1.23배로, 글자판의 글자, 장독의 수와 배치, 담 밑의 꽃."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import nature as N,kkot,plan_real as R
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
            a,b=(i*s,j*s);d=.80*s;p,q=((a-d,b),(a+d,b)) if (i+j)%2==0 else ((a,b-d),(a,b+d));G.append((cx+(p[0]-p[1])*r,cz+(p[0]+p[1])*r,cx+(q[0]-q[1])*r,cz+(q[0]+q[1])*r))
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
# ---------- 꽃나무 그림판 ----------
def bloom(q,f,x,y,r,o,c0,c1,n=5,cen='f3cf62',d=.022,el=.62):
    a=tau*np.arange(n)/n+RG.uniform(0,1);q.relief(f,x+r*.52*np.cos(a),y+r*.52*np.sin(a),r*.56,r*el*.62*min(1,5/n*1.35),a,o,d,c0,c1,'petal',10);q.relief(f,x,y,r*.24,r*.24,0,o+d*.55,.016,cen,'d99a3a',m=8)
def leaves(q,f,x,y,n,r,o,lo,hi,sp=.05,asp=.40,rot=None):
    a=RG.uniform(0,tau,n) if rot is None else rot+RG.normal(0,.5,n);k=RG.random(n)[:,None];c=A(rgb(lo))*(1-k)+A(rgb(hi))*k;s=r*RG.uniform(.7,1.2,n);q.relief(f,x+RG.normal(0,sp,n)+np.cos(a)*s*.6,y+RG.normal(0,sp,n)+np.sin(a)*s*.6,s,s*asp,a,o+RG.uniform(0,.012,n)[:,None,None]*0,RG.uniform(.012,.024,n),c*1.12,c*.80,'leaf',10)
def grow(q,f,cx,z0,p,an,L,r,lev,c,tips,rs,W=.36,H=.96,o=.0,sp=.62):
    ps=[p];n=5
    for i in range(n):
        an+=rs.uniform(-.20,.20);x,y=ps[-1];x2,y2=x+cos(an)*L/n,y+sin(an)*L/n
        if abs(x2)>W:an=pi-an;x2=x+cos(an)*L/n
        if y2>H:an=an*.3;y2=y+sin(an)*L/n
        ps.append((max(-W,min(W,x2)),min(H,y2)))
    q.path(f,[(cx+x,z0+y) for x,y in ps],r*2,o,r*1.25,c,r*1.5)
    if lev==0:tips.append((*ps[-1],an));return
    m=2 if lev>1 else 3
    for k in range(m):
        s=ps[-1] if k==0 else ps[rs.randrange(2,n)];grow(q,f,cx,z0,s,an+rs.uniform(.35,.95)*sp/.62*(1 if k%2==0 else -1)*(1 if rs.random()<.85 else -1),L*rs.uniform(.60,.82),r*.66,lev-1,c,tips,rs,W,H,o,sp)
    tips.append((*ps[-1],an))
def butterfly(q,f,x,y,s,o,c0='f0a03c',c1='7a3b2a',an=.4):
    for e in(-1,1):q.relief(f,x+e*s*.55*cos(an)-0*s,y+e*s*.55*sin(an)+s*.28,s*.62,s*.40,an+(e<0)*pi+e*.55,o,.02,c0,c1,'petal');q.relief(f,x+e*s*.40*cos(an),y+e*s*.40*sin(an)-s*.25,s*.42,s*.28,an+(e<0)*pi-e*.6,o,.018,c0,c1,'petal')
    q.relief(f,x,y,s*.42,s*.09,an+pi/2,o+.012,.018,'3c2a24')
def bird(q,f,x,y,s,o,c0='4f86b8',c1='2d4f78',e=1):
    q.relief(f,x,y,s*.62,s*.34,.35*e,o,.040,c0,c1);q.relief(f,x+e*s*.52,y+s*.34,s*.26,s*.24,0,o+.01,.036,c0,c1);q.relief(f,x-e*s*.75,y-s*.36,s*.50,s*.13,.55*e,o,.02,c1,'22344c','leaf');q.relief(f,x-e*s*.10,y+s*.02,s*.42,s*.18,.5*e,o+.03,.018,c1,'22344c','leaf');q.relief(f,x+e*s*.10,y-s*.16,s*.34,s*.17,.3*e,o+.024,.016,'f2e6cf','e6c9a0');q.relief(f,x+e*s*.84,y+s*.34,s*.16,s*.06,0,o+.02,.018,'e8a23a',kind='leaf');q.relief(f,x+e*s*.60,y+s*.40,s*.05,s*.05,0,o+.042,.012,'1c1a1c',m=8)
def picture(q,f,cx,z0,w,h,kind,seed):
    """흰 회벽 판에 꽃나무를 도드라지게"""
    rs=random.Random(seed);o=.052;q.pillow(f,[cx],[z0+h/2],w,h,.018,.036,A([rgb('f4ebda')]),.012,6,0.);q.stroke(f,rect(cx-w/2,z0,w,h),.040,.018,.052,'b4552f');W,H=w/2-.07,h-.08;z=z0+.02;T=[];G=lambda *a,**k:grow(q,f,cx,z,*a,T,rs,W,H,o-.012,**k)
    if kind=='매화':
        G((-.14*w/.9,0),1.22,.38,.034,3,'5f4334',sp=.74);G((-.15,.0),1.95,.30,.022,2,'5f4334');G((-.10,.02),.55,.24,.016,1,'5f4334')
        for x,y,a in T:
            for _ in range(rs.randrange(1,3)):bloom(q,f,cx+x+rs.uniform(-.05,.05),z+y+rs.uniform(-.05,.04),rs.uniform(.040,.056),o,*rs.choice([('ffd3dd','e8708f'),('fff0f0','f2a3b4'),('f58ba6','d64d72')]))
        k=[(x+rs.uniform(-.07,.07),y+rs.uniform(-.07,.05)) for x,y,_ in T];q.relief(f,cx+A([a for a,_ in k]),z+A([b for _,b in k]),.017,.015,0,o,.022,'e8708f','b8304f',m=8);bird(q,f,cx+W*.42,z+H*.30,.10,o+.02)
    elif kind=='복숭아':
        G((.05,0),1.75,.36,.034,2,'6a4a33')
        for i,(x,y,a) in enumerate(T):leaves(q,f,cx+x,z+y,7,.095,o,'3f7a4a','8dbb5c',.05,.30)
        for x,y,a in T[::3][:6]:r=.068;q.relief(f,cx+x+A([-.018,.018]),z+y-.07,r,r*1.04,A([.15,-.15]),o+.018,.052,'ffb27a','e2566a');q.relief(f,cx+x,z+y-.07+r*1.0,.02,.028,0,o+.03,.03,'e2566a',kind='leaf')
    elif kind=='모란':
        q.relief(f,cx+A([-.24,-.10,-.30]),z+A([.07,.05,.16]),A([.15,.13,.09]),A([.12,.08,.11]),A([.3,-.2,1.1]),o-.02,.05,'8f9aa6','5c6673');S=[(-.13,.70,.170,('ff9fb4','d23a63')),(.17,.52,.155,('ffe3e6','ee7f9b')),(-.17,.38,.115,('f36c86','b8284e')),(.14,.86,.10,('ff9fb4','d23a63'))]
        for x,y,r,c in S:
            q.path(f,[(cx+.02,z),(cx+x*.4,z+y*.45),(cx+x,z+y)],.026,o-.012,.020,'5f7a42');leaves(q,f,cx+x*.75,z+y-.12,7,.115,o-.006,'35704a','86b45a',.07,.46)
        for x,y,r,c in S:
            for k,(rr,n,d) in enumerate(((1.,9,.020),(.74,7,.034),(.46,5,.048))):a=tau*np.arange(n)/n+k*.5;q.relief(f,cx+x+r*rr*.52*np.cos(a),z+y+r*rr*.46*np.sin(a),r*rr*.56,r*rr*.40,a,o+d*.6,.030,c[0],c[1],'petal',10)
            q.relief(f,cx+x,z+y,r*.17,r*.15,0,o+.055,.022,'f6cf57','d9922e',m=8)
        butterfly(q,f,cx+.24,z+.95 if h>1.05 else z+.80,.085,o)
    elif kind=='석류':
        G((-.05,0),1.45,.38,.030,2,'6a4a33')
        for x,y,a in T:leaves(q,f,cx+x,z+y,9,.062,o,'3d7446','9cbb55',.055,.34)
        for i,(x,y,a) in enumerate(T[1::3][:6]):
            r=.066;yy=z+y-.075;q.relief(f,cx+x,yy,r,r*.95,0,o+.018,.055,'f2743f','b8301f');[q.relief(f,cx+x+e*.018,yy-r*1.08,.030,.013,-pi/2+e*.55,o+.03,.03,'d94a2c','8c2418','leaf') for e in(-1,0,1)]
            if i%2==0:q.relief(f,cx+x+.012,yy+.004,r*.50,r*.34,.8,o+.060,.018,'7c1420','a3242c','leaf');q.relief(f,cx+x+A([-.012,.008,.026,.012]),yy+A([-.01,.012,.018,-.004]),.010,.009,0,o+.070,.012,'ff9fa4','e2445a',m=8)
        bird(q,f,cx-W*.45,z+H*.86,.085,o+.02,'e0a63c','8a5a2a')
    elif kind.startswith('국화'):
        P=[('ffd75e','e59a1f'),('fff2b8','f0b840')] if kind=='국화1' else [('e6b7ee','a04fb0'),('fff4fa','d99ae0')]
        for i,(x,y,r) in enumerate(((-.17,.60,.105),(.10,.82,.120),(.22,.50,.098),(-.05,.36,.085),(-.24,.86,.080))):
            q.path(f,[(cx+x*.15,z),(cx+x*.5+.03,z+y*.5),(cx+x,z+y)],.020,o-.012,.017,'5f7a42')
            for k in(.32,.55,.78):
                lx,ly=cx+x*(.15+.85*k),z+y*k
                for e in(-1,1):b=.5*pi-e*1.15;q.relief(f,lx+cos(b)*.055+A([0,.02,-.01]),ly+sin(b)*.055+A([.03,0,-.03]),.056,.024,b+A([.6,0,-.6]),o-.004,.018,'7faa58','3f7046','leaf',10)
        for i,(x,y,r) in enumerate(((-.17,.60,.105),(.10,.82,.120),(.22,.50,.098),(-.05,.36,.085),(-.24,.86,.080))):
            c=P[i%2]
            for rr,n,d in((1.,16,.016),(.70,12,.030),(.42,8,.042)):a=tau*np.arange(n)/n+rr*3;q.relief(f,cx+x+r*rr*.60*np.cos(a),z+y+r*rr*.60*np.sin(a),r*rr*.42,r*rr*.15,a,o+d*.5,.020,c[0],c[1],'petal',8)
            q.relief(f,cx+x,z+y,r*.15,r*.15,0,o+.035,.016,'f7b733','c9761c',m=8)
        butterfly(q,f,cx+.25,z+.22,.075,o,*(('8fc4e8','2f5f93') if kind=='국화1' else ('ffd75e','b0602a')),an=-.3)
    elif kind=='진달래':
        for x,a in((-.10,1.9),(.0,1.5),(.10,1.15)):G((x,0),a,.36,.018,2,'7a5540',sp=.5)
        for x,y,a in T:
            leaves(q,f,cx+x,z+y,3,.050,o-.006,'4a7d44','a4c264',.04,.38)
            if rs.random()<.8:bloom(q,f,cx+x+rs.uniform(-.03,.03),z+y+rs.uniform(-.03,.03),rs.uniform(.050,.068),o,*rs.choice([('ff9fd0','d63a92'),('ffc6e2','ea62ad')]),cen='fff0c8',el=.8)
    else:   # 대나무
        for x,t,r in((-.20,.98,.021),(-.02,1.0,.025),(.17,.93,.020),(.29,.66,.014)):
            m=6;ys=np.linspace(0,t*H,m+1)
            for a,c in zip(ys,ys[1:]):q.stroke(f,[(cx+x+.02*sin(a*2),z+a+.010,cx+x+.02*sin(c*2),z+c-.008)],r*2,o-.012,r*1.3,'6f9f5a');q.relief(f,cx+x+.02*sin(c*2),z+c,r*1.15,.010,0,o+.006,.020,'3f6b3c',m=8)
            for a in ys[2:]:
                e=rs.choice((-1,1));bx,by=cx+x+e*.05,z+a+.03;q.path(f,[(cx+x,z+a),(bx,by)],.010,o-.008,.010,'5b8a4a');n=5;an=(-.55 if e>0 else pi+.55)+np.linspace(-.75,.65,n);s=RG.uniform(.075,.115,n);k=RG.random(n)[:,None];c=A(rgb('2f6b48'))*(1-k)+A(rgb('86b862'))*k;q.relief(f,bx+np.cos(an)*s*.9,by+np.sin(an)*s*.9,s,s*.17,an,o+.004,.018,c*1.1,c*.75,'leaf',10)
        q.relief(f,cx+A([.24,.12,.33]),z+A([.05,.03,.04]),A([.12,.09,.07]),A([.08,.05,.06]),0,o-.02,.045,'9aa3ab','626d78')
ORDER=['매화','복숭아','모란','석류','국화1','국화2','진달래','대나무']
def bands(q,f,u0,u1,w=.036,h=.024,o=.019):
    """위아래 번개무늬 띠와 테두리 줄"""
    G=[(u0,.690,u1,.690),(u0,1.005,u1,1.005),(u0,2.030,u1,2.030),(u0,2.345,u1,2.345)];q.stroke(f,G,.034,o,h,CREAM);q.stroke(f,key(u0+.03,.690,u1-u0-.06,.315),w,o,h,CREAM);q.stroke(f,key(u0+.03,2.030,u1-u0-.06,.315),w,o,h,CREAM)
def pattern(q,f,u,w,kind,seed=0,z=1.045,h=.945,o=.019,c=CREAM):
    if kind in ORDER:picture(q,f,u+w/2,z-.01,w-.03,h+.02,kind,seed);return
    sw,sh=.042,.026
    G=dict(삿=lambda:satjari(u,z,w,h),아=lambda:aja(u,z,w,h),귀=lambda:gwigap(u,z,w,h),수=lambda:glyph(u,z,w,h,SU),희=lambda:glyph(u,z,w,h,HI))[kind]();q.stroke(f,G,sw if kind in('삿','수','희') else .032,o,sh,c)
    if kind not in('수','희'):q.stroke(f,rect(u,z,w,h),.034,o,sh,c)
def flowerface(name,x,y,a,L,seq,seed=0):
    """벽면 하나에 무늬를 차례로 앉힌다. seq=[(무늬, 너비)] 0은 빈 벽돌"""
    q,m=Q(),Q();f=Face(x,y,a);bands(q,f,.12,L-.12);W=sum(w for _,w in seq);u=(L-W)/2
    for i,(k,w) in enumerate(seq):
        if k:pattern(q,f,u+.035,w-.07,k,seed+i)
        u+=w
    o=make(name,[(q,'회벽')],CN);o.location.z=.05;return o
# ---------- 십장생 굴뚝 ----------
def crane(q,f,x,y,s,o,fly=True,e=1):
    w='fbf6ea';g='c9c2b4';k='3b3a3f'
    if fly:
        q.relief(f,x,y,s*.42,s*.15,.12*e,o,.040,w,g)
        for i,a in enumerate((2.0,2.25,2.5,2.75)):q.relief(f,x-e*s*.05+cos(a)*s*.40*e,y+sin(a)*s*.34,s*.44,s*.10,a if e>0 else pi-a,o+.004*i,.020,w,k if i>1 else g,'leaf')
        for a in(.55,.80,1.05):q.relief(f,x+e*s*.08+cos(a)*s*.30*e,y+sin(a)*s*.30,s*.36,s*.085,a if e>0 else pi-a,o+.018,.018,w,g,'leaf')
        q.path(f,[(x+e*s*.36,y+s*.04),(x+e*s*.60,y+s*.16),(x+e*s*.80,y+s*.14)],s*.075,o,.026,k);q.path(f,[(x-e*s*.38,y-s*.04),(x-e*s*.85,y-s*.12)],s*.035,o,.014,k);hx,hy=x+e*s*.84,y+s*.15
    else:
        q.relief(f,x,y+s*.62,s*.36,s*.19,.35*e,o,.044,w,g);q.relief(f,x-e*s*.34,y+s*.52,s*.22,s*.10,.5*e,o+.012,.030,k,'1f2028','leaf');q.path(f,[(x+e*s*.26,y+s*.74),(x+e*s*.40,y+s*.98),(x+e*s*.28,y+s*1.16),(x+e*s*.36,y+s*1.32)],s*.075,o,.028,k);q.path(f,[(x,y+s*.46),(x+e*s*.03,y+s*.22),(x,y)],s*.034,o,.014,k);q.path(f,[(x+e*s*.10,y+s*.48),(x+e*s*.20,y+s*.24),(x+e*s*.10,y)],s*.034,o,.014,k);hx,hy=x+e*s*.38,y+s*1.35
    q.relief(f,hx,hy,s*.095,s*.075,0,o+.01,.034,w,g,m=8);q.relief(f,hx,hy+s*.05,s*.060,s*.035,0,o+.028,.022,'e0402c',m=8);q.relief(f,hx+e*s*.20,hy-s*.01,s*.15,s*.028,-.08*e,o+.012,.016,'6b5a3a',kind='leaf')
def deer(q,f,x,y,s,o,e=1,c0='e39a5a',c1='a8562c'):
    for lx,b in((-.34,-.05),(-.24,.07),(.26,-.06),(.36,.06)):q.path(f,[(x+e*s*lx,y+s*.46),(x+e*s*(lx+b),y+s*.24),(x+e*s*(lx+b*.6),y+s*.02)],s*.085,o-.008,.024,c1,s*.05)
    q.relief(f,x,y+s*.60,s*.48,s*.21,.05*e,o,.055,c0,c1);q.relief(f,x+e*s*.44,y+s*.86,s*.28,s*.105,1.15 if e>0 else pi-1.15,o+.008,.046,c0,c1);q.relief(f,x+e*s*.64,y+s*1.10,s*.19,s*.095,-.25*e,o+.018,.044,c0,c1);q.relief(f,x+e*s*.47,y+s*1.17,s*.12,s*.045,2.4 if e>0 else .75,o+.024,.022,c0,c1,'leaf');q.relief(f,x-e*s*.52,y+s*.64,s*.10,s*.06,.6*e,o,.03,'f6ead2',c1)
    for b in(0,.13):q.path(f,[(x+e*s*(.54+b),y+s*1.20),(x+e*s*(.46+b),y+s*1.42),(x+e*s*(.52+b*1.4),y+s*1.62)],s*.040,o+.012,.018,'7a5436');q.path(f,[(x+e*s*(.47+b),y+s*1.40),(x+e*s*(.34+b),y+s*1.54)],s*.032,o+.012,.016,'7a5436')
    P=RG.uniform(-1,1,(11,2));q.relief(f,x+P[:,0]*s*.34,y+s*.62+P[:,1]*s*.10,s*.035,s*.030,0,o+.044,.014,'fff3dc',m=8);q.relief(f,x+e*s*.66,y+s*1.13,s*.022,s*.022,0,o+.056,.010,'1c1a1c',m=8)
def turtle(q,f,x,y,s,o,e=1):
    for lx in(-.34,.32):q.relief(f,x+e*s*lx,y+s*.08,s*.15,s*.09,.5*e*(1 if lx>0 else -1),o-.01,.03,'7fa06a','4a6a48')
    q.relief(f,x+e*s*.58,y+s*.34,s*.17,s*.12,.5*e,o,.040,'8fb078','4a6a48');q.relief(f,x+e*s*.44,y+s*.22,s*.16,s*.08,.8*e,o-.004,.034,'7fa06a','4a6a48');q.relief(f,x-e*s*.52,y+s*.12,s*.14,s*.04,.2*e,o,.02,'6b8d5c',kind='leaf');q.relief(f,x,y+s*.24,s*.46,s*.29,.04*e,o,.066,'5f8f86','2f5a5c')
    q.stroke(f,[(x+dx*s*.14+s*.125*cos(k*pi/3+.52),y+s*.27+dy*s*.12+s*.085*sin(k*pi/3+.52),x+dx*s*.14+s*.125*cos((k+1)*pi/3+.52),y+s*.27+dy*s*.12+s*.085*sin((k+1)*pi/3+.52)) for dx,dy in((0,0),(-1.6,-.2),(1.6,-.2)) for k in range(6)],s*.026,o+.050,.020,'e6d9a8');q.relief(f,x+e*s*.64,y+s*.38,s*.022,s*.022,0,o+.032,.012,'1c1a1c',m=8)
    q.path(f,[(x+e*s*(.76+.05*i+.10*sin(i*.9)),y+s*(.40+.07*i)) for i in range(7)],s*.05,o,.016,'cfe3ea',s*.02)
def pine(q,f,x,y,s,o,e=1):
    ps=[(x+e*s*a,y+s*b) for a,b in((0,0),(.10,.22),(-.02,.45),(.14,.68),(.05,.92),(.16,1.10))];q.path(f,ps,s*.15,o-.012,.044,'8a4d30',s*.07)
    for a,b,c,d in((.02,.45,-.34,.60),(.12,.66,.48,.76),(.07,.90,-.20,1.02)):q.path(f,[(x+e*s*a,y+s*b),(x+e*s*(a+c)/2,y+s*(b+.02+d)/2),(x+e*s*c,y+s*d)],s*.06,o-.01,.028,'8a4d30',s*.03)
    for a,b,r in((-.38,.66,.24),(.50,.82,.26),(-.22,1.08,.22),(.18,1.22,.28),(.40,1.05,.18),(-.10,.80,.15)):
        X,Y=x+e*s*a,y+s*b;q.relief(f,X,Y,s*r,s*r*.52,0,o+.004,.036,'5d9a5e','2c5f48');n=11;an=np.linspace(.12,pi-.12,n);q.relief(f,X+np.cos(an)*s*r*.55,Y-s*r*.14+np.sin(an)*s*r*.34,s*r*.30,s*r*.052,an,o+.030,.014,'a5cb74','5d9a5e','leaf',8)
def cloud(q,f,x,y,s,o,c0='fbf1ea',c1='e7a7a0'):
    for a,b,r in((-.55,0,.30),(-.18,.14,.36),(.24,.10,.32),(.58,-.02,.24)):q.relief(f,x+s*a,y+s*b,s*r,s*r*.62,0,o,.030,c0,c1);t=np.linspace(0,1.5*tau,15);q.path(f,np.c_[x+s*a+s*r*.62*(1-t/11)*np.cos(t),y+s*b+s*r*.40*(1-t/11)*np.sin(t)],s*.036,o+.022,.012,c1)
    q.path(f,[(x+s*.7,y-s*.05),(x+s*1.05,y-s*.12),(x+s*1.4,y-s*.08)],s*.09,o,.018,c1,s*.03)
def yeongji(q,f,x,y,s,o):
    for a,h in((-.3,.55),(0,.95),(.32,.62)):q.path(f,[(x,y),(x+s*a*.5,y+s*h*.5),(x+s*a,y+s*h)],s*.09,o-.006,.018,'9a5a34');q.relief(f,x+s*a,y+s*h,s*.26,s*.14,0,o+.006,.032,'f0785a','b33a30');q.relief(f,x+s*a,y+s*h+s*.02,s*.13,s*.06,0,o+.030,.012,'ffd9a0',m=8)
def sipjangsaeng(q,f,W,z0,H):
    """그림판. 왼쪽부터 해·구름·소나무·사슴·학·거북·불로초·대나무·포도·연꽃"""
    o=.075;x0=-W/2;q.pillow(f,[0],[z0+H/2],W,H,.03,.045,A([rgb('f3e7d2')]),.004,6,0);q.stroke(f,rect(x0,z0,W,H),.050,.03,.070,'b4552f');q.stroke(f,rect(x0-.055,z0-.055,W+.11,H+.11),.036,.03,.040,CREAM);X=lambda t:x0+W*t;Y=lambda t:z0+H*t
    n=9
    for j in range(3):   # 물결
        for i in range(26):
            x=X(.02+.96*(i+.5*(j%2)+.25)/26);r=W*.019
            for k,c in((1.,'5aa7b8'),(.58,'d8eef0')):t=np.linspace(.1,pi-.1,7);q.path(f,np.c_[x+r*k*np.cos(t),Y(.035)+j*r*.62+r*k*.85*np.sin(t)-j*.0],.014,o-.018+.006*(2-j),.016,c)
    for x,y,a,b in((.075,.17,.075,.12),(.030,.22,.05,.17),(.12,.13,.05,.08),(.435,.15,.075,.10),(.48,.20,.045,.13),(.40,.12,.05,.07),(.80,.16,.07,.12),(.845,.13,.05,.08),(.97,.20,.05,.16)):q.relief(f,X(x),Y(y),W*a*.55,H*b,0,o-.012,.052,'a3a9b8','616b80');q.stroke(f,[(X(x)-W*a*.25,Y(y+b*.45),X(x)-W*a*.05,Y(y-b*.2)),(X(x)+W*a*.08,Y(y+b*.5),X(x)+W*a*.2,Y(y-b*.1))],.014,o+.026,.012,'cdd3de')
    q.relief(f,X(.175),Y(.82),H*.125,H*.125,0,o,.046,'ff7a45','d8341f',m=20);q.stroke(f,rect(0,0,0.001,0.001)*0+9e3,.001,0,0,'000000') if 0 else None
    cloud(q,f,X(.255),Y(.77),H*.17,o);cloud(q,f,X(.60),Y(.86),H*.16,o,'eef4f8','8fb6cf');cloud(q,f,X(.865),Y(.86),H*.15,o);pine(q,f,X(.085),Y(.24),H*.52,o);pine(q,f,X(.505),Y(.24),H*.50,o,-1)
    deer(q,f,X(.225),Y(.13),H*.30,o,1);deer(q,f,X(.330),Y(.12),H*.25,o,-1,'d98a52','96482a');crane(q,f,X(.40),Y(.70),H*.27,o,True,1);crane(q,f,X(.715),Y(.66),H*.25,o,True,-1);crane(q,f,X(.605),Y(.14),H*.33,o,False,1);crane(q,f,X(.660),Y(.13),H*.28,o,False,-1);turtle(q,f,X(.735),Y(.13),H*.30,o,1);turtle(q,f,X(.395),Y(.22),H*.20,o,-1);yeongji(q,f,X(.155),Y(.12),H*.20,o);yeongji(q,f,X(.555),Y(.13),H*.19,o);yeongji(q,f,X(.80),Y(.27),H*.17,o)
    for x,t in((.862,.72),(.880,.80),(.900,.66)):   # 대나무
        ys=np.linspace(.18,t,5)
        for a,c in zip(ys,ys[1:]):q.stroke(f,[(X(x),Y(a)+.006,X(x),Y(c)-.006)],.030,o-.01,.026,'6fa05a')
        for a in ys[1:]:
            for e in(-1,1):an=(-.5 if e>0 else pi+.5)+np.linspace(-.5,.5,3);s=H*.085;q.relief(f,X(x)+np.cos(an)*s,Y(a)+np.sin(an)*s,s,s*.18,an,o+.004,.018,'8fc068','2f6b48','leaf',8)
    for x,y in((.955,.62),(.935,.50)):   # 포도
        q.path(f,[(X(.985),Y(.90)),(X(x+.01),Y(y+.18)),(X(x),Y(y+.06))],.018,o-.01,.016,'7a5436')
        for r in range(4):n=4-r;q.relief(f,X(x)+(np.arange(n)-(n-1)/2)*H*.052,Y(y)-r*H*.042,H*.029,H*.028,0,o+.004*r,.034,'a86ab0','5a2c66',m=8)
    leaves(q,f,X(.965),Y(.80),9,H*.075,o,'3f7a4a','8dbb5c',.05,.5)
def chimney(x,y,a):
    """담에서 튀어나온 굴뚝. 앞면 가운데가 (x,y), a=바라보는 방향"""
    s,m,b,t,p=Q(),Q(),Q(),Q(),Q();W,D,H=4.70,.95,3.05;f=Face(x,y,a);uu,nn=f.t,f.n;F=[(Face(x-uu[0]*W/2,y-uu[1]*W/2,a),W),(Face(x+uu[0]*W/2,y+uu[1]*W/2,a+pi/2),D),(Face(x-uu[0]*W/2-nn[0]*D,y-uu[1]*W/2-nn[1]*D,a-pi/2),D)]
    for g,L in F:
        m.grid(g(*np.meshgrid(A([0,L]),A([0.]),A([0,H]),indexing='ij')).reshape(1,2,2,3),A(rgb(CREAM)))
        for j,(z,h) in enumerate(((.0,.30),(.31,.22))):n=max(1,round(L/1.15));u=(np.arange(n)+.5)*L/n;s.pillow(g,u,np.full(n,z+h/2),L/n-.014,h-.012,.02 if j else .07,.05,col(STN,n),.02)
        tight(b,g,0,L,.55,H-.34)
        for j,(z,h,pr) in enumerate(((H-.34,.09,.05),(H-.25,.09,.10),(H-.16,.09,.16),(H-.07,.09,.22))):n=max(2,round(L/(.17 if j==1 else .30)));u=(np.arange(n)+.5)*L/n;b.pillow(g,u,np.full(n,z+h/2),L/n*(.62 if j==1 else 1)-.008,h-.008,0,pr+.02,col(ORG if j!=2 else ['e9dac4'],n),.03,4)
    zp=1.02;hp=1.13;sipjangsaeng(p,f,3.73,zp,hp)
    for e in(-1,1):   # 아래: 불가사리 판, 위: 학 판, 양옆: 번개무늬
        q=lambda u:e*u;u=1.18;p.pillow(f,[q(u)],[.765],.80,.31,.02,.035,A([rgb('e9d8bf')]),.03,6,0);p.stroke(f,rect(q(u)-.40,.61,.80,.31),.034,.02,.046,'b4552f');o=.05
        X=q(u);p.relief(f,X,.755,.20,.085,0,o,.045,'d98a52','96482a');p.relief(f,X+e*.20,.80,.095,.085,0,o+.01,.045,'d98a52','96482a');p.path(f,[(X+e*.27,.80),(X+e*.33,.76),(X+e*.31,.70)],.030,o+.01,.02,'96482a');[p.path(f,[(X+k,.72),(X+k,.645)],.040,o-.005,.022,'96482a') for k in(-.13,-.05,.06,.14)];p.path(f,[(X-e*.18,.79),(X-e*.27,.85),(X-e*.25,.90)],.026,o,.016,'e9b070')
        p.pillow(f,[q(1.35)],[2.43],.70,.30,.02,.035,A([rgb('e9d8bf')]),.03,6,0);p.stroke(f,rect(q(1.35)-.35,2.28,.70,.30),.032,.02,.044,'b4552f');crane(p,f,q(1.35)-e*.02,2.40,.30,.05,True,-e)
        G=key(-.5*hp,-.115,hp,.23);R_=np.c_[q(2.12)+G[:,1],zp+hp/2+G[:,0],q(2.12)+G[:,3],zp+hp/2+G[:,2]];p.stroke(f,R_,.030,.019,.024,CREAM);p.stroke(f,rect(q(2.12)-.13,zp,.26,hp),.030,.019,.024,CREAM)
    p.pillow(f,[0],[2.44],.86,.36,.02,.04,A([rgb('e9d8bf')]),.03,6,0);p.stroke(f,rect(-.43,2.26,.86,.36),.036,.02,.05,'b4552f');o=.055   # 나티: 큰 눈과 이빨
    p.relief(f,0,2.44,.22,.145,0,o,.050,'e58a4a','a8482a');[p.relief(f,e*.085,2.475,.052,.050,0,o+.034,.030,'fff6e2','f0d9a8') for e in(-1,1)];[p.relief(f,e*.080,2.472,.022,.024,0,o+.062,.014,'1c1a1c',m=8) for e in(-1,1)];p.relief(f,0,2.42,.045,.034,0,o+.044,.026,'c85a34');p.stroke(f,[(-.13,2.365,.13,2.365)],.040,o+.028,.022,'7c1f1a');p.pillow(f,A([-.09,-.03,.03,.09]),np.full(4,2.365),.036,.040,o+.040,.018,A([rgb('fff6e2')]*4),.05,4)
    for e in(-1,1):p.path(f,[(e*.16,2.53),(e*.26,2.57),(e*.33,2.52),(e*.29,2.46)],.040,o,.024,'f0b060',.02);p.path(f,[(e*.20,2.42),(e*.30,2.40),(e*.36,2.33)],.036,o,.022,'5f9a86',.016)
    ob=make('십장생 굴뚝',[(s,'화강암 v06'),(m,'회벽'),(b,'회벽'),(p,'회벽')],CN);ob.location.z=.05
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
    for y in(396.6,415.9,435.2):gate(-63.65,y,0)   # 경회루 동쪽 담의 문 세 곳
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
        if min(abs(y-v) for v in(396.6,415.9,435.2))>2.6 and rs.random()<.72:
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
