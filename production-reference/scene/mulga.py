"""v22 경회루 물가: 못가 석축, 섬 바닥과 네모·둥근 돌기둥, 난간의 짐승, 돌다리 셋, 배 타는 계단과 놀잇배, 수련.
자료로 확인한 것: 돌다리 셋이 뭍과 잇고 남쪽 다리가 더 넓으며 임금이 다니던 어도가 있다. 기단 서쪽에 배를 타는 계단이 있다. 바깥 돌기둥은 네모, 안쪽은 둥글다. 다리에 용·기린·코끼리 등을 새겼다.
다리의 정확한 자리와 치수, 배의 생김새와 색, 수련, 등불, 짐승의 표정은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import plan_real as R,palace_real as Q,nature as N,kkotdam as K,apmadang as AP,jogak as J,jojeong as JJ,deungrong as DR,jibok as JB
from lib import B,mul
from jogak import V,el,cp,bx,sy,mix,spir,lat
A=np.asarray;RG=np.random.default_rng(2222);CN='27   경회루 물가  /  Pavilion waterside'
KX,IY=Q.KH['x'],417.4;HW_,HD=39.1/2,46.5/2;ZT=1.36;ST,DK,LT=JJ.ST,JJ.DK,JJ.LT;PAL=JJ.PAL;BR=((-15.,2.55),(0.,1.70),(15.,1.70))
def put(nm,me,x,y,z,a=0.,s=1.):
    o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(s,)*3 if not hasattr(s,'__len__') else s;N.coll(CN).objects.link(o);return o
def pond():
    p=[q for r,q in {i:p for i,t,p in R.W}['r4005465'] if r=='outer'][0];X,Yc,w,d,_=R.obb(p);return X-w/2,X+w/2,Yc-d/2,Yc+d/2
# ---------- 돌기둥 ----------
def pillar(sq,h=.0225):
    """바깥은 네모, 안쪽은 둥근 돌기둥. 위로 갈수록 가늘다"""
    H=4.92;b=V((-.62,-.62,-.03),(.62,.62,H+.05),h,ST,400+sq)
    if sq:
        b.add(lat([(0,-.2),(.425,-.2),(.345,H+.3),(0,H+.3)],n=4))
        for v in('앞','뒤','오','왼'):b.line([(-.27,.55),(-.235,4.45),(.235,4.45),(.27,.55),(-.27,.55)],.046,.045,DK,v,.5)
    else:b.add(cp([(0,0,-.3),(0,0,1.6),(0,0,3.3),(0,0,H+.3)],[.460,.448,.415,.375]))
    b.cut(bx((0,0,H+.5),(1,1,.5)),.01);b.add(lat([(0,0),(.60,0),(.60,.12),(.54,.20),(0,.20)],n=0 if not sq else 4) if not sq else bx((0,0,.09),(.54,.54,.11),.03),None,.02);return b.wob(.03,.0022).wob(.22,.0075).floor(0)
# ---------- 다리의 짐승 ----------
def elephant(h=.0074):
    b=V((-.36,-.46,-.02),(.36,.34,1.24),h,ST,410);JJ.sit(b,1);D=mix(ST,DK,.40);L=mix(ST,'fff4dc',.35)
    b.add(el((0,-.03,.905),(.160,.150,.152)),None,.03).add(sy(el((.070,-.05,1.00),(.085,.085,.060))),None,.03).add(sy(el((.205,.02,.905),(.115,.026,.140),rz=.30)),None,.018);b.cut(sy(el((.215,-.022,.900),(.080,.018,.100),rz=.30)),.006,D)
    b.add(cp(JB.catm([(0,-.15,.895),(0,-.262,.800),(0,-.300,.660),(0,-.268,.545),(0,-.300,.470)],4),np.linspace(.080,.034,17)),None,.025);[b.line([(-.075,z),(0,z-.014),(.075,z)],.0095,.012,DK,a=.6) for z in(.86,.82,.78,.74,.70,.66,.62,.58)]
    b.add(sy(cp([(.070,-.145,.815),(.092,-.250,.752),(.088,-.335,.775)],[.028,.023,.008])),LT,.006);J.eyes(b,.088,.945,.024);t=np.linspace(-1.2,1.2,17);b.add(cp(np.c_[.155*np.sin(t),-.02-.155*np.cos(t),.690-.05*np.cos(t)],.017),L,.004);b.add(el((0,-.195,.615),(.034,.024,.038)),L,.004)
    return b.wob(.016,.0011).wob(.07,.0016).floor(0)
def kirin():
    b=JJ.seated(6);b.add(cp([(0,-.055,1.050),(0,-.105,1.165),(0,-.085,1.265)],[.036,.026,.008]),LT,.008)
    for v in('오','왼','뒤'):
        for r in range(6):[b.line(np.c_[u+.030*np.cos(np.linspace(pi,tau,9)),.32+.062*r+.034*np.sin(np.linspace(pi,tau,9))],.0085,.016,DK,v,.7) for u in np.arange(-.06 if v!='뒤' else -.12,.16,.060)+(.03 if r%2 else 0)]
    return b
# ---------- 못, 섬, 다리 ----------
def rail(rl,p,q,z,ends,step=2.35):
    """난간 한 줄. ends=(처음, 끝)에 놓는 짐승 이름(없으면 봉오리)"""
    nw=AP.proto('난간 기둥',JJ.newel,'화강암 v06');na=AP.proto('난간 짐승 기둥',lambda:JJ.newel(True),'화강암 v06');lf=AP.proto('하엽동자',JJ.leafpost,'화강암 v06');p,q=A(p,float),A(q,float);D=np.linalg.norm(q-p);m=max(1,round(D/step));a=math.atan2(*(q-p)[::-1]);T=[p+(q-p)*i/m for i in range(m+1)]
    for i,t in enumerate(T):
        e=ends[0] if i==0 else ends[1] if i==m else None;key=(round(t[0],1),round(t[1],1))
        if key in DONE:continue
        DONE.add(key);put('난간 기둥',na if e else nw,t[0],t[1],z+.005)
        if e:put('난간 '+e[0],beast(e[0]),t[0],t[1],z+1.085,e[1],.98)
    for u,v in zip(T,T[1:]):
        rl.beam((*u,z+.795),(*v,z+.795),.118,'cbc0ad' if RG.random()<.5 else 'c2b6a2',8);L=np.linalg.norm(v-u)
        for f in((.27,.73) if L>1.7 else (.5,)):c=u+(v-u)*f;put('하엽동자',lf,c[0],c[1],z+.005,a)
DONE=set();KD='쥐 소 호랑이 토끼 용 뱀 말 양 원숭이 닭 개 돼지'.split()
def beast(k):return AP.proto('난간 '+k,elephant if k=='코끼리' else kirin if k=='기린' else (lambda:JJ.seated(KD.index(k))),'화강암 v06')
def floor(s,xa,xb,ya,yb,z,d=.95,lo=.95,hi=1.7,h=.08):
    m=max(1,round((yb-ya)/d));d=(yb-ya)/m
    for j in range(m):x=xa+JJ.cut(xb-xa,lo,hi);k=len(x)-1;AP.stones(s,(x[1:]+x[:-1])/2,np.full(k,ya+(j+.5)*d),np.diff(x)-.014,d-.014,0,z-h,h+RG.normal(0,.003,k),AP.col(PAL,k),.02)
def ponds(s,bk):
    x0,x1,y0,y1=pond();c=.60;R_=[(-.35,.14,.05,1.4,2.4),(.14,.40,.0,1.2,2.2)];z=.56
    P=[((x0+c,y1-c),(x0+c,y0+c),(1,0)),((x0+c,y0+c),(x1-c,y0+c),(0,1)),((x1-c,y0+c),(x1-c,y1-c),(-1,0)),((x1-c,y1-c),(x0+c,y1-c),(0,-1))]
    for a,b,no in P:JJ.wall(s,b,a,no,R_);JJ.rim(s,b,a,no,z,.09,.50,.20)
    c=-c
    for a,b,no in [((x0+c,y0+c),(x1-c,y0+c),(0,-1)),((x1-c,y0+c),(x1-c,y1-c),(1,0)),((x1-c,y1-c),(x0+c,y1-c),(0,1)),((x0+c,y1-c),(x0+c,y0+c),(-1,0))]:JJ.wall(s,a,b,no,[(-.05,.30,.02,1.2,2.2)]);JJ.rim(s,a,b,no,z-.13,.05,.68,.16)
    for a,b,w,h in(((x0+x1)/2,y0,x1-x0+1,1.),((x0+x1)/2,y1,x1-x0+1,1.),(x0,(y0+y1)/2,1.,y1-y0+1),(x1,(y0+y1)/2,1.,y1-y0+1)):bk.box(a,b,.08,w,h,.62,'7d7466')
    return x0,x1,y0,y1
def island(s,bk,rl,x1):
    X=(KX-HW_,KX+HW_);Y=(IY-HD,IY+HD);bk.box(KX,IY,.60,2*HW_-.2,2*HD-.2,1.36,'7d7466');g=.16
    for a,b,no in(((X[0]-g,Y[0]),(X[1]+g,Y[0]),(0,-1)),((X[1]+g,Y[1]),(X[0]-g,Y[1]),(0,1)),((X[1],Y[0]+.6),(X[1],Y[1]-.6),(1,0)),((X[0],Y[1]-.6),(X[0],Y[0]+.6),(-1,0))):JJ.rim(s,a,b,no,ZT,g,.60,.20)
    floor(s,X[0]+.6,X[1]-.6,Y[0]+.6,Y[1]-.6,ZT+.0)
    ex,ey=Q.KH['ex'],Q.KH['ey'];po,pi_=AP.proto('네모 돌기둥',lambda:pillar(1),'화강암 v06'),AP.proto('둥근 돌기둥',lambda:pillar(0),'화강암 v06')
    for i,px in enumerate(ex):
        for j,py in enumerate(ey):o=i in(0,7) or j in(0,5);put('돌기둥',po if o else pi_,KX+px,Q.KH['y']+py,ZT-.01,RG.integers(4)*pi/2,(1,1,1.0+RG.uniform(-.001,.001)))
    hx,hy=HW_-.40,HD-.40;xa,xb=KX-hx,KX+hx;ya,yb=IY-hy,IY+hy;S=lambda k,a:(k,a)
    W=1.72;rail(rl,(xa,ya),(xb,ya),ZT,(S('양',-pi/4),S('뱀',pi/4)));rail(rl,(xb,yb),(xa,yb),ZT,(S('소',pi*.75),S('돼지',-pi*.75)))
    rail(rl,(xa,ya),(xa,IY-W),ZT,(None,S('원숭이',-pi/2)));rail(rl,(xa,IY+W),(xa,yb),ZT,(S('개',-pi/2),None))
    ks=('용','토끼','호랑이');far=('용','기린','코끼리');lo=ya
    for (c,h),k,f in zip(BR,ks,far):
        a,b=IY+c-h+.22,IY+c+h-.22;xe=x1+.42;rail(rl,(xb,lo),(xb,a),ZT,(None,S(k,pi/2)));lo=b
        for y,m in((a,0),(b,1)):rail(rl,(xb,y),(xe,y),ZT,(S(k,pi/2),S(f,pi/2)),1.9)
        floor(s,X[1]+.17,xe+.35,IY+c-h,IY+c+h,ZT,.86 if h<2 else .85,1.2,1.9,.10);xm,L=(X[1]+xe+.35)/2,xe+.35-X[1]
        for e in(-1,1):JJ.wall(s,*(((X[1],IY+c-h),(xe+.35,IY+c-h),(0,-1)) if e<0 else ((xe+.35,IY+c+h),(X[1],IY+c+h),(0,1))),[(ZT-.42,ZT-.07,.03,1.7,2.8)])
        bk.box(xm,IY+c,ZT-.24,L,2*h-.1,.34,'7d7466')
        for u in(.30,.68):
            for e in np.linspace(-h+.45,h-.45,3 if h>2 else 2):bk.box(X[1]+L*u,IY+c+e,.42,.52,.46,1.0,PAL[int(RG.integers(5))]);bk.box(X[1]+L*u,IY+c,ZT-.46,.62,2*h-.2,.16,'b5aa98')
        JJ.steps(s,xe+.35,IY+c,(1,0),((-h+.10,h-.10),),1.26,ZT,5,.27)
        if h>2:floor(s,X[1]+.1,xe+.35,IY+c-.62,IY+c+.62,ZT+.055,1.24,1.1,1.7,.07)
    rail(rl,(xb,lo),(xb,yb),ZT,(S('호랑이',pi/2),None));JJ.steps(s,X[0]-.12,IY,(-1,0),((-1.42,1.42),),1.50,ZT,7);sm=AP.proto('소맷돌',JJ.somae,'화강암 v06')
    for e in(-1,1):put('소맷돌',sm,X[0]-.10,IY+e*1.60,ZT-1.5,pi)
# ---------- 놀잇배 ----------
def hull(q,cx,cy,a,L=6.6,W=1.0,D=.62,z0=-.10):
    """바닥이 납작한 나무배"""
    s=np.linspace(-1,1,33);prof=A([(-1.,1.),(-.985,.80),(-.95,.52),(-.86,.22),(-.72,.04),(-.35,0),(0,0),(.35,0),(.72,.04),(.86,.22),(.95,.52),(.985,.80),(1.,1.)]);w=W*(1-.62*np.abs(s)**3.2);sh=.40*np.abs(s)**2.6;bt=.34*np.abs(s)**3.0;ca,sa=cos(a),sin(a)
    def T(X,Y,Z):return np.stack([cx+X*ca-Y*sa,cy+X*sa+Y*ca,z0+Z],-1)
    def shell(k,zi,c):
        X=(s*L/2*(1-.01*k))[:,None]*np.ones((1,13));Y=w[:,None]*prof[None,:,0]*(1-.06*k);Z=bt[:,None]+prof[None,:,1]*(D+sh-bt)[:,None]+zi*(prof[None,:,1]<.5);P=T(X,Y,Z);C=A([AP.rgb(c)*(1-.16*((j//2)%2)) for j in range(13)])[None,:]*np.ones((33,1,1));q.grid((P if k==0 else P[::-1])[None],C[None])
    shell(0,0,'7b4a2c');shell(1,.05,'9a6840')
    for e in(0,12):   # 뱃전
        P=T(s*L/2,w*prof[e,0],D+sh+.02);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.cross(d,[0,0,1.]);v=np.linspace(0,tau,9);q.grid((P[:,None]+.052*(np.cos(v)[None,:,None]*n[:,None]+np.sin(v)[None,:,None]*A([0,0,1.])))[None],AP.rgb('b03a26'))
    def bar(x,y0,y1,z,r=.05,c='8a5a36'):P0,P1=T(A([x,x]),A([y0,y1]),A([z,z]));d=(P1-P0)/np.linalg.norm(P1-P0);n=np.cross(d,[0,0,1.]);v=np.linspace(0,tau,9);q.grid((A([P0,P1])[:,None]+r*(np.cos(v)[None,:,None]*n+np.sin(v)[None,:,None]*A([0,0,1.])))[None],AP.rgb(c))
    for x in(-2.5,-1.1,1.1,2.5):bar(x,-float(np.interp(x/(L/2),s,w)),float(np.interp(x/(L/2),s,w)),D+.02+float(np.interp(x/(L/2),s,sh)))
    return T
def boat(q,ck,w,b,x,y,a):
    """지붕 천을 친 놀잇배와 청사초롱"""
    T=hull(q,x,y,a);t=lambda X,Y,Z:tuple(T(A(X,float),A(Y,float),A(Z,float)));H=2.55;hx,hy=1.55,.98
    fl=[];[AP.stones(q,*(T(A([u]),A([0.]),A([0.]))[0][:2]),.42,1.62,a,.16,.05,AP.rgb('a8744a') if i%2 else AP.rgb('996740'),.01) for i,u in enumerate(np.arange(-1.9,1.95,.44))]
    for e in(-1,1):
        for f in(-1,1):w.beam(t(e*1.35,f*.80,.2),t(e*1.35,f*.80,H),.045,'9b2f20',10);w.box(*t(e*1.35,f*.80,H-.12),.16,.16,.10,'2f8f74',a)
        w.beam(t(-1.44,e*.80,H-.05),t(1.44,e*.80,H-.05),.045,'2f8f74',8);w.beam(t(e*1.35,-.88,H-.03),t(e*1.35,.88,H-.03),.045,'2f8f74',8)
    n=25;u=np.linspace(-1,1,n);cr=A(['f2e6cb','f2e6cb','f2e6cb','c8402c','f2e6cb','2c5a9c']);P=[];C=[]
    ring=lambda k,z:np.concatenate([np.stack([u*hx*k,-np.ones(n)*hy*k,z+0*u],-1),np.stack([np.ones(n)*hx*k,u*hy*k,z+0*u],-1),np.stack([-u*hx*k,np.ones(n)*hy*k,z+0*u],-1),np.stack([-np.ones(n)*hx*k,-u*hy*k,z+0*u],-1)])
    for k,z,c in((.03,.74,'f0dfb8'),(.35,.50,'f2e6cb'),(.68,.26,'f2e6cb'),(.90,.10,'f2e6cb'),(.97,.055,'c8402c'),(1.0,.03,'c8402c'),(1.03,.0,'2c5a9c'),(1.035,-.10,'2c5a9c'),(1.03,-.17,'f2e6cb')):
        r=ring(k,z);m=np.arange(len(r))
        if z<=-.1:r[:,2]-=(.035 if z<-.15 else 0)*np.abs(np.sin(m*pi/6))
        r[:,2]-=.045*(1-np.abs(np.tile(u,4))**2)*(k>.2)*(k<.99);P.append(T(r[:,0],r[:,1],H+r[:,2]));C.append(np.tile(AP.rgb(c),(len(r),1)))
    ck.grid(A(P).transpose(1,0,2)[None],A(C).transpose(1,0,2)[None]);w.orb(*t(0,0,H+.80),.07,.07,.09,'d9a441',12,8)
    for e in(-1,1):   # 이물과 고물의 등대
        q_=[t(e*(2.95-.02*0),0,.75),t(e*3.02,0,1.7),t(e*3.02,0,2.55),t(e*3.12,0,2.86),t(e*3.36,0,2.92),t(e*3.52,0,2.74)];w.line([Vector(p) for p in JB.catm(q_,4)],.024,'3a231a',8);h=q_[-1];DR.cloth(b,h[0],h[1],h[2]-.05,seed=700+e);LAMP.append((h[0],h[1],h[2]-.62,34.,.16))
    w.line([Vector(p) for p in(t(-1.9,.6,.9),t(-3.0,1.35,.42),t(-3.6,1.8,.10))],.028,'8a5a36',8);LAMP.append((*t(0,0,2.1),46.,.25))
LAMP=[]
def lilies(q,fl,box):
    """수련잎과 꽃. 무리 자리는 연출"""
    x0,x1,y0,y1=box;C=[(-124,376,6.5,150),(-119,452,7,170),(-140,416,5,110),(-170,384,8,190),(-176,446,8,190),(-84,379,6,150),(-73,452,4,90),(-104,384,4.5,90),(-150,455,5,110),(-69.5,424.5,2.6,40),(-69.5,409.5,2.4,36)];P=[]
    for cx,cy,r,m in C:a=RG.uniform(0,tau,m*2);d=r*np.sqrt(RG.random(m*2))*(.6+.5*np.sin(3*a+cx));P.append(np.c_[cx+d*np.cos(a)*1.35,cy+d*np.sin(a),RG.uniform(.12,.30,m*2)])
    P=np.concatenate(P);x,y,w=P.T;k=(x>x0+1)&(x<x1-1)&(y>y0+1)&(y<y1-1)&~((np.abs(x-KX)<HW_+.6)&(np.abs(y-IY)<HD+.6))&~((x>KX+HW_)&A([np.abs(y-IY-c)<h+.4 for c,h in BR]).any(0));P=P[k];O=[]
    for p in P:
        if all((p[0]-o[0])**2+(p[1]-o[1])**2>((p[2]+o[2])*.88)**2 for o in O[-190:]):O.append(p)
    P=A(O);n=len(P);t=RG.uniform(0,tau,n)[:,None]+.22+(tau-.44)*np.linspace(0,1,15)[None];lay=[]
    for r,h in((.02,.0),(.55,.004),(.93,.006),(1.,.022)):lay.append(np.stack([P[:,:1]+P[:,2:]*r*np.cos(t),P[:,1:2]+P[:,2:]*r*np.sin(t),.136+h+.006*np.sin(3*t)*(r>.9)+RG.uniform(0,.006,n)[:,None]],-1))
    q.grid(np.stack(lay,1),AP.col(['4f7d3a','5f8c42','456f38','6f9448','7c8a45'],n)[:,None,None]*A([.8,1,1.04,.86])[None,:,None,None])
    f=P[RG.random(n)<.075];m=len(f)
    for j,(c,h,e) in enumerate(((8,.085,.5),(7,.07,.95),(5,.045,1.25))):
        for i in range(c):
            a=tau*(i+.5*j)/c;d=A([cos(a),sin(a),0]);s_=A([-sin(a),cos(a),0]);u=A([0,0,1.]);L=h*1.55;v=[(0,.10),(.35,.34),(.72,.30),(1.,.02)];o=np.c_[f[:,:2],np.full(m,.150)];q_=[np.stack([o+d*L*cos(e)*p+u*(L*sin(e)*p+.02*L*(p>.5))+s_*w_*h*g for g in(-1.,0,1.)],1)+(u*.0) for p,w_ in v];fl.grid(np.stack(q_,1)[:,:,::-1],AP.rgb(('f6e2e2','f3c4cf','f5dcc0')[j]))
    print('수련잎',n,'꽃',m)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2222);DONE.clear();LAMP.clear();n=0
    for o in list(bpy.data.objects):
        p=o.matrix_world.translation
        if o.name=='연못 석축' or o.name.startswith('돌짐승 ') and p.x<-60 and 385<p.y<445:bpy.data.objects.remove(o,do_unlink=True);n+=1
    s=K.Q();bk=B('물가 속돌','화강암 v06',CN);rl=B('경회루 돌란대','화강암 v06',CN);x=ponds(s,bk);island(s,bk,rl,x[1]);bk.done();rl.done();K.make('물가 돌',[(s,'화강암 v06')],CN)
    q,ck,lf,fl=K.Q(),K.Q(),K.Q(),K.Q();w=B('놀잇배 기둥','단청 나무',CN);b=B('놀잇배 등','등 비단',CN,smooth=True);boat(q,ck,w,b,KX-HW_-4.3,IY+4.6,1.18);hull(q,-163.5,377.5,.5,4.6,.78,.50);w.done();DR.nolight([DR.soft(b.done())]);K.make('놀잇배',[(q,'단청 나무'),(ck,'깃발 비단')],CN);lilies(lf,fl,x);K.make('경회루 수련',[(lf,'Leaf'),(fl,'Leaf')],CN)
    P=LAMP+[(KX+HW_+u,IY+c+e*(h-.7),1.95,34.,.12) for c,h in BR for u in(1.6,6.6) for e in(-1,1)]+[(KX-HW_-.6,IY+e*2.3,1.7,40.,.15) for e in(-1,1)];D={}
    for x_,y_,z_,en,r in P:
        d=D.get(en) or bpy.data.lights.new(f'물가 빛 {en}','POINT');D[en]=d;d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r;o=bpy.data.objects.new('물가 빛',d);o.visible_glossy=False;o.location=(x_,y_,z_);N.coll(CN).objects.link(o)
    random.setstate(st);print('물가: 뺀 옛것',n,'기둥',len(DONE))
