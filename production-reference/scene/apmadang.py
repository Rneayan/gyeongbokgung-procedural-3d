"""v16 앞마당: 흥례문 앞, 국립고궁박물관 앞, 국립민속박물관 앞.
길·잔디·원형 구역·건물 자리는 OSM 좌표를 따랐다. 석상과 전시물의 정확한 자리, 깃발·북·의자·등·꽃은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
import nature as N,kkot,seosu,kkotdam as K,madang as M,jogak as J,dotsae as DS,plan_real as R
from lib import rgb as rgb_
rgb=lambda h:np.asarray(rgb_(h),float)[:3]
CN='20   앞마당  /  Front yards';PR='원형 조각';A=np.asarray;RG=np.random.default_rng(1620);G=.05
PV=['cbbfac','c2b5a0','d5c9b6','bcae98','c9bca6','b8ad9c'];CB=['d2c8b6','c5baa7','dcd3c3','bdb2a0']
col=lambda cs,n,a=.90,b=1.07:A([rgb(c) for c in cs])[RG.integers(0,len(cs),n)]*RG.uniform(a,b,n)[:,None]
# ---------- 돌 ----------
def stones(q,x,y,L,W,a,z,h,c,ed=.035):
    """모서리를 굴린 네모 돌을 한꺼번에 놓는다"""
    x,y,L,W,a,z,h=(np.ravel(v).astype(float) for v in np.broadcast_arrays(x,y,L,W,a,z,h));n=len(x)
    if not n:return
    r=np.minimum(ed*1.7,np.minimum(L,W)*.32);ph=np.concatenate([k*pi/2+A([0,pi/4,pi/2]) for k in range(4)]);ph=np.r_[ph,ph[:1]];sx=np.repeat([1,-1,-1,1],3);sy=np.repeat([1,1,-1,-1],3);sx,sy=np.r_[sx,1],np.r_[sy,1]
    P=[];tl=RG.normal(0,.006,(n,2))
    for d,hh in((None,1.02),(1.3,1.),(.42,.90),(.0,.62),(.0,-.35)):
        if d is None:u=np.zeros((n,13));v=u
        else:e=r*d;k=np.maximum(r-e,0);o=np.maximum(e-r,0);u=sx*(L/2-r-o)[:,None]+np.cos(ph)*k[:,None];v=sy*(W/2-r-o)[:,None]+np.sin(ph)*k[:,None]
        zz=z[:,None]+h[:,None]*hh+u*tl[:,:1]+v*tl[:,1:];ca,sa=np.cos(a)[:,None],np.sin(a)[:,None];P.append(np.stack([x[:,None]+u*ca-v*sa,y[:,None]+u*sa+v*ca,zz],-1))
    C=A(c,float);C=np.broadcast_to(C if C.ndim==2 else C[None],(n,3));q.grid(np.stack(P,1),C[:,None,None]*A([1,1,.97,.86,.66])[None,:,None,None])
def arcs(q,cx,cy,r,dr,n,a0,z,h,c,ed=.02):
    """원을 따라 휜 부채꼴 돌 한 바퀴"""
    t=K.Q();v=np.arange(n)*tau/n+a0;w=np.diff(np.r_[v,v[0]+tau]);j=RG.uniform(-.12,.12,n)*w;v=v+j;w=np.diff(np.r_[v,v[0]+tau])*r;stones(t,np.zeros(n),np.zeros(n),dr,w-.02,0,z,h,c,ed);P=t.V[0].reshape(n,5,13,3);u,s_=P[...,0]+r,(v+w/r/2)[:,None,None]+P[...,1]/r;q.grid(np.stack([cx+u*np.cos(s_),cy+u*np.sin(s_),P[...,2]],-1),t.C[0].reshape(n,5,13,3))
def res(P,step):
    """꺾은선을 step 간격으로 다시 나눈다. (자리, 방향)"""
    P=A(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(1,round(L[-1]/step));t=np.linspace(0,L[-1],n+1);return np.c_[np.interp(t,L,P[:,0]),np.interp(t,L,P[:,1])]
def smooth(P,n=2):
    P=A(P,float)
    for _ in range(n):P=np.concatenate([P[:1],np.stack([P[:-1]*.75+P[1:]*.25,P[:-1]*.25+P[1:]*.75],1).reshape(-1,2),P[-1:]])
    return P
def curb(q,P,w=.17,h=.14,l=.95,cs=CB,ok=None,off=0.):
    """경계석 한 줄"""
    P=A(P,float);E=[]
    for a,b in zip(P[:-1],P[1:]):
        if np.linalg.norm(b-a)>.05:E.append(res([a,b],l))
    a=np.concatenate([e[:-1] for e in E]);b=np.concatenate([e[1:] for e in E]);d=b-a;L=np.hypot(*d.T);t=np.arctan2(d[:,1],d[:,0]);m=(a+b)/2+np.c_[-np.sin(t),np.cos(t)]*off+RG.normal(0,.006,(len(a),2));k=np.ones(len(m),bool) if ok is None else ok(m[:,0],m[:,1]);stones(q,m[k,0],m[k,1],L[k]-.014,w,t[k],G-.02,h+.02+RG.normal(0,.006,k.sum()),col(cs,k.sum()))
def pave(q,P,w,d=.52,s=.78,h=.055,cs=PV,ok=None,edge=True,und=None,up=0.):
    """길: 가로줄마다 크기가 다른 돌을 깐다. 틈 자리를 돌려준다"""
    P=res(P,d);D=np.gradient(P,axis=0);t=np.arctan2(D[:,1],D[:,0]);X=[];Y=[];Lx=[];T=[]
    for (x,y),a in zip(P,t):
        n=max(2,round(w/s));c=np.r_[0,np.sort(np.linspace(0,1,n+1)[1:-1]+RG.uniform(-.28,.28,n-1)/n),1]*w-w/2;m=(c[1:]+c[:-1])/2;X.append(x-np.sin(a)*m);Y.append(y+np.cos(a)*m);Lx.append(np.diff(c)-.022);T.append(np.full(n,a))
    X,Y,Lx,T=(np.concatenate(v) for v in(X,Y,Lx,T));k=np.ones(len(X),bool) if ok is None else ok(X,Y);X,Y,Lx,T=X[k],Y[k],Lx[k],T[k];stones(q,X,Y,d-.022,Lx,T,G-.01+up,h+.01+RG.normal(0,.004,len(X)),col(cs,len(X)),.022)
    if und is not None:ribbon(und,P,w,G+.006+up,'8a7a5e')
    if edge:
        for e in(-1,1):Q_=P+np.c_[-np.sin(t),np.cos(t)]*e*(w/2+.10);curb(q,Q_,.17,.10,.9,ok=ok)
    return np.c_[X+np.cos(T)*d/2,Y+np.sin(T)*d/2]
def ribbon(q,P,w,z,c):
    P=A(P);D=np.gradient(P,axis=0);t=np.arctan2(D[:,1],D[:,0]);e=np.c_[-np.sin(t),np.cos(t)];q.grid(np.stack([np.c_[P-e*w/2,np.full(len(P),z)],np.c_[P+e*w/2,np.full(len(P),z)]],1)[None],rgb(c))
def blob(C,r):
    """나무 여러 그루를 함께 두르는 둥근 땅의 외곽"""
    C=A(C,float);c=C.mean(0);t=np.linspace(0,tau,73);rho=np.arange(.4,16,.08);X=c[0]+np.cos(t)[:,None]*rho;Y=c[1]+np.sin(t)[:,None]*rho;f=-np.log(sum(np.exp(-2.2*(np.hypot(X-x,Y-y)-r)) for x,y in C))/2.2;k=f<0;i=np.where(k.any(1),k.shape[1]-1-k[:,::-1].argmax(1),0);R_=np.maximum(rho[i],r*.8)+.10*np.sin(t*3+c[0])+.07*np.sin(t*5+c[1]);R_[-1]=R_[0];return np.c_[c[0]+np.cos(t)*R_,c[1]+np.sin(t)*R_]
def mound(q,B,z0=.07,z1=.18,c='6f8a45'):
    c0=B[:-1].mean(0);q.grid(np.stack([np.c_[c0+(B-c0)*u,np.full(len(B),G+z)] for u,z in((.02,z1),(.5,z1*.85),(.85,z0+.03),(1.,z0-.03))])[None],rgb(c))
def inpoly(P,x,y):
    P=A(P,float);o=np.zeros(np.shape(x),bool)
    for a,b in zip(P,np.roll(P,-1,0)):o^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/((b[1]-a[1]) or 1e-9)+a[0])
    return o
def fillpoly(P,n):
    P=A(P,float);lo,hi=P.min(0),P.max(0);ar=abs(np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]))/2;m=int(n*(hi-lo).prod());p=RG.uniform(lo,hi,(m,2));return p[inpoly(P,p[:,0],p[:,1])] if ar>.1 else p[:0]
def dseg(P,x,y):
    P=A(P,float);D=np.full(np.shape(x),1e9)
    for a,b in zip(P[:-1],P[1:]):d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d+1e-9),0,1);D=np.minimum(D,np.hypot(x-a[0]-t*d[0],y-a[1]-t*d[1]))
    return D
# ---------- 조각과 소품 ----------
def proto(key,f,mat):
    """한 번만 깎아 숨겨 두고 여러 곳에 놓는다"""
    me=bpy.data.meshes.get('원형 '+key)
    if me:return me
    v,q,c=f().mesh();o=N.fast('원형 '+key,v,q,c,mat,PR,True);o.data.name='원형 '+key;hide();return o.data
def hide():
    g=bpy.data.collections[PR];g.use_fake_user=True
    for p in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g.name in p.children:p.children.unlink(g)
def put(name,me,x,y,z,yaw,s=1.):
    o=bpy.data.objects.new(name,me);o.location=(x,y,z);o.rotation_euler[2]=yaw;o.scale=(s,s,s);N.coll(CN).objects.link(o);return o
def cloth(key,f,mat='깃발 비단',wave=.085,flame=True):
    """돋을새김 도안의 색을 천에 옮긴다. 왼쪽 변이 깃대"""
    me=bpy.data.meshes.get('원형 '+key)
    if me:return me
    b=f();X,Z=b.X.copy(),b.Y.copy();w,h=b.w,b.h;u=X/w
    if flame:
        t=np.clip((X-w*.90)/(w*.10),0,1);X=X+t*.10*np.abs(np.sin(Z/h*pi*5.5));t=np.clip((h*.10-Z)/(h*.10),0,1);Z=Z-t*.10*np.abs(np.sin(u*pi*5.5))
    sd=len(key)*1.3+b.g.random()*6;Y=wave*u**.8*np.sin(u*5.2+Z*1.7+sd)+wave*.5*u*np.sin(u*11+Z*3.1+sd*2);Z=Z-.10*u**2*w-.02*np.sin(u*6+sd)*u;V=np.stack([X,Y,Z],-1).reshape(-1,3);a,c=X.shape;i=np.arange(a*c).reshape(a,c);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);C=np.clip(b.C,0,1).reshape(-1,3);o=N.fast('원형 '+key,V,F,C,mat,PR,True);o.data.name='원형 '+key;hide();return o.data
def flagart(i):
    S=DS;bg,bd=(('2c5f9e','e3b53c'),('e6d9bb','b2382a'),('b8382c','2b4a8a'),('26356a','e6d9bb'),('2d7d66','dba43a'),('d8a437','26356a'))[i];b=S.R(1.28,1.28,.0125,bg,40+i,.03)
    cl=lambda x,y,k,e=1:S.cloud(b,x,y,k,('e9e2cf','f0e8d2','f0c9a0','8f9ac8','bfe0cf','c2603a')[i],('9fb4cf','c9a27a','d98a4a','5a669c','5f9c86','8f3420')[i],e)
    if i==0:cl(.30,.26,.30);cl(.98,1.02,.28,-1);S.crane_fly(b,.62,.60,.92,1,.004,.12)
    elif i==1:S.waves(b,.05,1.23,.12,.075,3);S.turtle(b,.62,.36,.98,1,.006);cl(.34,1.02,.30);cl(1.0,.98,.24,-1)
    elif i in(2,3):
        b.put(S.ell(.64,.70,.27,.27),'f2c04a' if i==2 else 'f3efe0',.02,.05,c1='e08a2c' if i==2 else 'c9d0de');b.line(np.c_[.64+.31*np.cos(np.linspace(0,tau,40)),.70+.31*np.sin(np.linspace(0,tau,40))],.011,.004,'f6e3b0' if i==2 else '9fb0d8',a=.95)
        cl(.32,.30,.34);cl(.92,.24,.30,-1);cl(1.02,1.04,.22,-1);cl(.24,1.02,.22)
    else:
        Q=(A([(.26,1.02),(.44,.86),(.60,.94),(.80,.82),(.92,.58),(.74,.44),(.58,.56)]) if i==4 else A([(.30,.36),(.40,.58),(.62,.62),(.70,.88),(.92,.98),(1.0,.74),(.86,.56)]));b.line(Q,.0085,.0,'f6ead0' if i==4 else 'b2382a',a=1.)
        for x,y in Q:b.dot(x,y,.052,'f3c04a' if i==4 else 'b2382a',.008);b.dot(x,y,.026,'fff3d0',.006)
        cl(.34,.20,.30);cl(.96,.24,.26,-1)
    b.put(S.minus(b.bx(-.01),b.bx(.085)),bd,.006,.01,var=0);b.line([(.10,.10),(.10,1.18),(1.18,1.18),(1.18,.10),(.10,.10)],.0075,.0,'f4e8cc',a=.9);return b
def irwol():
    """일월오봉도를 세로로 줄인 걸개"""
    S=DS;b=S.R(.86,2.70,.0125,'34679a',9,.02);b.put(S.ell(.24,2.30,.095,.095),'f4f0e2',.01,.03,c1='d6dbe4');b.put(S.ell(.63,2.30,.095,.095),'d2402c',.01,.03,c1='a92a1e')
    for x,w,h,c,c1 in((.10,.20,1.55,'2f8f80','1c5f6c'),(.76,.20,1.60,'2f8f80','1c5f6c'),(.43,.19,1.95,'3aa088','1f6a78'),(.25,.15,1.25,'4aa66a','246a5a'),(.62,.15,1.28,'4aa66a','246a5a')):
        P=[(x-w*1.2,.5,1),(x-w*.9,h*.62),(x-w*.55,h*.80),(x-w*.30,h*.97),(x,h),(x+w*.30,h*.97),(x+w*.55,h*.80),(x+w*.9,h*.62),(x+w*1.2,.5,1)];q=S.poly(S.sp(P,True,6));b.put(q,c,.012,.05,c1=c1);[b.line(S.sp([(x+w*k*.9,h*.45),(x+w*k*.55,h*.72),(x+w*k*.18,h*.93)],False,6),.006,.0,'d8c07a',q,.7,taper=True) for k in(-1,-.5,0,.5,1)]
    for x in(.34,.52):b.put(S.limb(S.sp([(x,1.28),(x+.01,1.0),(x-.005,.70)],False,6),A([.016,.022,.034])),'eef4f2',.006,.01)
    S.waves(b,.02,.84,.34,.085,4)
    for x,e in((.08,1),(.78,-1)):S.pine(b,x,.62,.60,e,.004)
    b.put(S.poly(A([(0,.0),(.86,.0),(.86,.24),(0,.24)])),'2a2f4e',.004,.01,var=0);b.line([(.12,.12),(.74,.12)],.010,0,'e3c06a',a=.9);b.put(S.minus(b.bx(-.01),b.bx(.028)),'caa24a',.004,.01,var=0);return b
def panel(i=0):
    """안내판: 담과 지붕을 그린 작은 지도"""
    S=DS;b=S.R(1.10,.66,.008,'3b3733',60+i,.02);ln=lambda P,w=.004,c='d9cba8':b.line(P,w,0,c,a=.95);ln([(.06,.06),(.62,.06),(.62,.60),(.06,.60),(.06,.06)])
    for x,y,w in((.34,.14,.12),(.34,.27,.10),(.34,.42,.17),(.17,.24,.08),(.52,.24,.08),(.16,.45,.09),(.53,.47,.08)):ln([(x-w/2,y),(x-w*.62,y+.028),(x,y+.050),(x+w*.62,y+.028),(x+w/2,y)],.0045,'e6b95a');ln([(x-w*.4,y),(x-w*.4,y-.022),(x+w*.4,y-.022),(x+w*.4,y)],.003)
    for k in range(8):ln([(.69,.56-.058*k),(.69+(.34 if k%3 else .22),.56-.058*k)],.0052 if k else .010,'e8dfca' if k else 'e6b95a')
    b.dot(.34,.09,.016,'d8432c');return b
def munin():
    """문인석: 복두를 쓰고 홀을 든 선비 석상"""
    b=J.V((-.36,-.46,-.02),(.36,.34,1.42),.0078,J.ST,77);J.robe(b,0);b.add(J.el((0,-.02,.900),(.118,.122,.152)),None,.03).add(J.cp([(0,-.125,.935),(0,-.150,.880),(0,-.146,.868)],[.016,.022,.030]),None,.014).add(J.sy(J.el((.122,-.01,.895),(.020,.034,.052))),None,.010);J.eyes(b,.046,.932,.022);b.line([(-.040,.826),(0,.820),(.040,.826)],.0065,.009,J.DK);b.line([(.020,.972),(.052,.982),(.084,.968)],.008,.008,J.LT,mir=True,up=True)
    [b.line([(x,.795),(x*1.1,.72),(x*.8,.655)],.006,.007,J.DK) for x in np.linspace(-.05,.05,5)];b.add(J.cp([(0,-.115,.80),(0,-.165,.70),(0,-.170,.655)],[.050,.034,.010]),None,.02);b.add(J.lat([(0,1.0),(.140,1.0),(.146,1.03),(.132,1.13),(0,1.15)]),None,.008).add(J.bx((0,.035,1.18),(.105,.070,.072),.03),None,.012).add(J.sy(J.el((.215,.05,1.09),(.105,.014,.026),ry=-.12)),None,.006);b.wob(.016,.0011).wob(.07,.0018).floor(0.);return b
def taegeuk():
    """원형 구역 가운데의 태극 돌판"""
    b=J.V((-1.5,-1.5,-.04),(1.5,1.5,.26),.0145,'c9bfae',88);b.add(J.lat([(0,0),(1.42,0),(1.42,.10),(1.38,.14),(1.18,.14),(1.14,.20),(0,.20)]));X,Y=b.ax[0][:,None],b.ax[1][None];r=np.hypot(X,Y);t=np.arctan2(Y,X);k=((t+2.6*np.sqrt(np.clip(r/.95,0,1)))%tau)<pi;top=np.broadcast_to((r<.95)[...,None],b.D.shape)&(b.ax[2][None,None]>.15);c=np.where(k[...,None],J.rgb('b98c7c'),J.rgb('8a95a0'));b.C[top]=np.broadcast_to(c[:,:,None],(*b.D.shape,3))[top]
    c=np.linspace(0,tau,120);b.line(np.c_[1.0*np.cos(c),1.0*np.sin(c)],.022,.016,J.DK,'위');[b.line([(1.21*cos(a),1.21*sin(a)),(1.35*cos(a),1.35*sin(a))],.022,.014,J.DK,'위') for a in np.arange(12)*tau/12];b.wob(.03,.0014).floor(0.);return b
def bench(w,s,x,y,a,L=1.8):
    """나무 걸상: 돌 다리 둘에 널 셋"""
    for e in(-.36,.36):stones(s,x+cos(a)*L*e,y+sin(a)*L*e,.24,.42,a,G,.36,col(CB,1),.03)
    for o in(-.155,0,.155):stones(w,x-sin(a)*o,y+cos(a)*o,L,.135,a,G+.365,.062,rgb('9a6a45')*RG.uniform(.9,1.1),.014)
def pole(w,x,y,z0,z1,r=.022,c='7a2a20',n=10,r1=None):
    t=np.linspace(0,tau,n+1);P=[[(x+q*cos(a),y+q*sin(a),z) for a in t] for q,z in((r,z0),(r,(z0+z1)/2),(r1 or r*.8,z1))];w.grid(A(P)[None].transpose(0,2,1,3),rgb(c))
def ball(w,x,y,z,r,c,sz=1.2,n=12):
    t=np.linspace(0,tau,n+1);p=np.linspace(-pi/2,pi/2,8);w.grid(np.stack([x+r*np.cos(p)[:,None]*np.cos(t),y+r*np.cos(p)[:,None]*np.sin(t),np.broadcast_to(z+r*sz*np.sin(p)[:,None],(8,n+1))],-1)[None].transpose(0,2,1,3),rgb(c))
def tassel(w,x,y,z,l,c='c23a2a'):
    t=np.linspace(0,tau,11);w.grid(np.stack([np.stack([x+q*np.cos(t),y+q*np.sin(t),np.full(11,z-l*k)],-1) for q,k in((.010,0),(.030,.12),(.030,.22),(.042,.6),(.050,1.),(.0,1.))])[None].transpose(0,2,1,3),rgb(c))
def shrubs(rs,L):
    for k,x,y,s in L:
        if k=='풀':kkot.green(x,y,G-.03,s,CN,rs)
        else:kkot.bush(k,x,y,G-.05,s,CN,rs)
def lowwall(q,m,P,h=.88):
    for x,y in P:   # 모서리와 끝은 네모난 돌을 쌓는다
        for i in range(4):stones(q,x,y,.46-.05*(i%2),.42+.05*(i%2),RG.normal(0,.05),G+i*h/4-.01,h/4+.01,col(['a59b8c','8f887d','b7ac9a'],1),.05)
        stones(q,x,y,.62,.62,RG.normal(0,.04),G+h-.005,.10,col(['8f897f','a39b8e'],1),.03)
    _wall(q,m,P,h)
def _wall(q,m,P,h):
    """낮은 돌담: 흙에 막돌을 박고 위에 널돌을 얹는다"""
    for a,b in zip(P[:-1],P[1:]):
        a,b=A(a,float),A(b,float);L=np.linalg.norm(b-a);t=math.atan2(*(b-a)[::-1]);f=K.Face(a[0],a[1],t-pi/2);m.box(f,0,L,-.18,.18,G-.02,G+h,'a3886a');z=G+.02
        while z<G+h-.08:
            hh=RG.uniform(.13,.19);n=round(L/.27);c=np.linspace(0,L,n+1);c[1:-1]+=RG.uniform(-.07,.07,n-1);w=np.diff(c)-.03
            for g in(f,K.Face(b[0],b[1],t+pi/2)):u=(c[:-1]+c[1:])/2;q.pillow(g,u,np.full(n,z+hh/2)+RG.normal(0,.012,n),w,hh*RG.uniform(.75,.98,n),.13,.115,col(['a59b8c','8f887d','b7ac9a','9c8f7c'],n),.22)
            z+=hh
        n=round(L/.5);c=np.linspace(0,L,n+1);u=(c[:-1]+c[1:])/2;d=(b-a)/L;stones(q,a[0]+d[0]*u,a[1]+d[1]*u,np.diff(c)-.02,.56,t+RG.normal(0,.03,n),G+h-.01,.09,col(['8f897f','a39b8e','7f7a72'],n),.03)
TR=[(-18,31),(-30,31),(-22,59),(-17,64),(-30,98),(42,47),(34,46),(31,92),(30,99),(45,97),(-21,54),(-31,40),(-22,97),(-37,38),(23,43),(36,53),(30,48),(36,87),(50,93),(30,40)]   # 흥례문 앞 나무 자리(OSM)
TM=[(-80,72),(-74,71),(-78,66),(-70,77),(-97,32),(-78,80),(-92,71),(-90,51),(-68,92),(-87,81),(-81,56),(-85,69),(-72,56),(-91,77)]
def trees(pre):
    return A([o.location[:2] for o in bpy.data.objects if o.name.split(' ')[0] in('느티','회화','버들','은행','노송') and o.users_collection and pre[0]<o.location.x<pre[1] and pre[2]<o.location.y<pre[3]] or TR,float)
OC=A([188.5,514.0])   # 십이지 원형 구역
def turfproto():
    """잔디 결: 짧은 잎이 빽빽한 둥근 조각. 색과 길이가 조금씩 다른 네 가지"""
    if '원형 잔디결' in bpy.data.collections:return
    g=bpy.data.collections.new('원형 잔디결');g.use_fake_user=True
    for i in range(4):
        n=2300;a=RG.uniform(0,tau,n);q=RG.random(n)**.5*.62;x,y=q*np.cos(a),q*np.sin(a);h=RG.uniform(.035,.085,n)*(1.15-.55*(q/.62)**3)*(1+.35*np.sin(x*7+i)*np.cos(y*6));t=RG.uniform(0,tau,n);w=RG.uniform(.0028,.0048,n);lx,ly=RG.normal(0,.020,(2,n))+.012*A([math.cos(i*1.7),math.sin(i*1.7)])[:,None];c,d=w*np.cos(t),w*np.sin(t)
        V=np.stack([np.c_[x-c,y-d,0*x-.02],np.c_[x+c,y+d,0*x-.02],np.c_[x+c*.8+lx*.4,y+d*.8+ly*.4,h*.6],np.c_[x+lx,y+ly,h]],1).reshape(-1,3);k=np.clip(RG.random(n)*.75+.25*np.sin(x*5+i*2),0,1)[:,None];C=rgb('55742c')*(1-k)+rgb('8fa849')*k;y_=RG.random(n)<.05;C[y_]=rgb('b7b06a');C=(C[:,None]*A([.72,.72,.95,1.12])[None,:,None]).reshape(-1,3)
        o=N.fast(f'잔디결 {i}',V,np.arange(4*n).reshape(-1,4),C,'나뭇잎',CN)
        for u in list(o.users_collection):u.objects.unlink(o)
        g.objects.link(o)
def build():
    if CN in bpy.data.collections:return
    for n in('깃발 비단','북 칠'):
        if n not in bpy.data.materials:bpy.data.materials.new(n).use_nodes=True
    st=random.getstate();rs=random.Random(1620);N.coll(CN);s,w,soil,m,gs,sk=(K.Q() for _ in range(6));gr=[];sz=[];lt=[];BD=[]   # 돌, 나무, 흙, 담 흙, 잔디 땅, 비단
    tuft=lambda P,a=.4,b=1.1:(gr.append(P),sz.append(RG.uniform(a,b,len(P))))
    near=lambda C,d:(lambda x,y:np.min([np.hypot(x-a,y-b) for a,b in C],0)>d)
    # ===== 1 흥례문 앞 =====
    T=trees((-57,55,10,106));ex=3.62;Y0=67.4
    for a,b in((-54.3,-ex),(ex,53.3)):
        P=[(a,Y0-.4 if a<0 else Y0),(b,Y0 if a<0 else Y0-1.4)];tuft(pave(s,P,5.0,.56,.92,ok=near(T,1.1),und=soil)[::2],.35,.8)
        for e in(-1,1):q=res(P,.16);lt.append(q[RG.random(len(q))<.6]);tuft(q+np.c_[np.zeros(len(q)),e*(2.75+np.abs(RG.normal(0,.13,len(q))))],.45,1.25)
    for e in(-1,1):   # 가운데 길 옆: 잔디 띠와 낮은 경계석
        for y0,y1 in((9.5,Y0-3.1),(Y0+2.6,103.5)):
            B=[(e*3.62,y0),(e*3.62,y1),(e*5.05,y1),(e*5.05,y0),(e*3.62,y0)];curb(s,[(e*5.05,y0),(e*5.05,y1)]);curb(s,[(e*3.62,y0),(e*5.05,y0)]);curb(s,[(e*3.62,y1),(e*5.05,y1)]);x=sorted((e*3.55,e*5.0));gs.grid(A([[[x[0],y0,G+.045],[x[0],y1,G+.045]],[[x[1],y0,G+.045],[x[1],y1,G+.045]]])[None],rgb('6f8a45'));tuft(np.c_[RG.uniform(x[0]+.05,x[1]-.05,int((y1-y0)*26)),RG.uniform(y0,y1,int((y1-y0)*26))],.35,.85)
            for y in np.arange(y0+1.2,y1-1,2.4):shrubs(rs,[(rs.choice(('영산홍','철쭉','풀','들꽃','들꽃')),e*4.35+rs.gauss(0,.1),y+rs.gauss(0,.3),rs.uniform(.34,.5))])
    def kp(x,y):
        a=np.abs(x);n_=.9*np.sin(x*.31+y*.17)+.8*np.sin(y*.43-x*.21)+.6*np.sin(x*.77+1);g=np.clip((y-91.5-.20*a+n_)/2.2,0,1)*np.clip((27-a+n_*1.5)/3,0,1);c=np.clip((9.8-np.hypot(np.maximum(a-3,0),np.abs(y-Y0)-2.6)+n_)/2.0,0,1);k=np.maximum(g,c)*.95;k[a<5.35]=0;k[np.abs(y-Y0+.6)<3.35]=0;k[y>104.4]=0
        for e in(-1,1):k[np.hypot(x-e*14,y-99.2)<1.35]=0
        for u,v in T:k[np.hypot(x-u,y-v)<3.1]=0
        return k
    for bx in((-29,-5,88,105),(5,29,88,105),(-15,15,55,80)):g=M.flags('흥례문 앞 박석',bx,kp,.74,q=s,und=soil);tuft(g[RG.random(len(g))<.8],.35,.95)
    G_=[]   # 가까운 나무끼리 묶어 한 땅으로
    left=[tuple(t) for t in T]
    while left:
        g=[left.pop()];k=0
        while k<len(g):
            for t in left[:]:
                if math.dist(t,g[k])<8.6 and (t[1]-Y0)*(g[0][1]-Y0)>0:g.append(t);left.remove(t)
            k+=1
        G_.append(g)
    for g in G_:
        B=blob(g,2.5);cy=np.mean([p[1] for p in g]);B[:,1]=np.minimum(B[:,1],Y0-2.95) if cy<Y0 else np.maximum(B[:,1],Y0+2.75);B[:,0]=np.where(A(g)[:,0].mean()<0,np.minimum(B[:,0],-5.6),np.maximum(B[:,0],5.6));BD.append(B);mound(gs,B);curb(s,B,.20,.17,.55,['b9ad9b','a89c8a','c9bfae','9c9284']);p=fillpoly(B,20);tuft(p,.4,1.05);c=B.mean(0)
        for i in range(0,72,3):
            if rs.random()<.74:x,y=B[i]+(c-B[i])/np.linalg.norm(c-B[i])*rs.uniform(.65,1.3);shrubs(rs,[(rs.choice(('영산홍','철쭉','풀','풀','들꽃','모란')),x,y,rs.uniform(.38,.72))])
        x,y=g[0];a=rs.uniform(0,tau);seosu.stone(rs.randrange(4),x+1.5*cos(a),y+1.5*sin(a),G+.08,rs.uniform(0,tau),rs.uniform(.35,.55),CN)
        d=c-A([0,cy]);a=math.atan2(*d[::-1])+pi;i=int(round((a%tau)/tau*72))%72;p=B[i]+A([cos(a),sin(a)])*.62;bench(w,s,p[0],p[1],a+pi/2)   # 길을 바라보는 걸상
        lt.append(np.c_[RG.normal(c[0],4.2,700),RG.normal(cy,4.2,700)])
    for x0,x1,y0,y1 in((-57.3,-55.5,11,55.5),(-57.3,-55.5,75,104),(53.6,55.4,72.5,104),(53.9,55.5,24,34),(-9.2,-6.2,.0,.0)):   # 담 밑 꽃밭
        if y1-y0<1:continue
        soil.grid(A([[[x0,y0,G+.07],[x0,y1,G+.07]],[[x1,y0,G+.07],[x1,y1,G+.07]]])[None],rgb('86684c'));xe=x1 if x0<0 else x0;curb(s,[(xe,y0),(xe,y1)],.22,.22,.7);curb(s,[(x0,y0),(x1,y0)],.22,.22,.6);curb(s,[(x0,y1),(x1,y1)],.22,.22,.6)
        for y in np.arange(y0+.7,y1-.4,.92):
            k=('영산홍','철쭉','모란','풀','진달래')[int(y/5.5)%5] if rs.random()<.78 else '풀';shrubs(rs,[(k,(x0+x1)/2+rs.uniform(-.4,.4),y+rs.uniform(-.2,.2),rs.uniform(.55,.95))])
        q=np.c_[xe-math.copysign(1,x0)*(.17+np.abs(RG.normal(0,.16,int((y1-y0)*9)))),RG.uniform(y0,y1,int((y1-y0)*9))];tuft(q,.4,1.2);lt.append(q[::2])
    FL=[proto_flag(i) for i in range(6)]
    for j,y in enumerate(np.arange(77.2,103,4.3)):   # 의장기 두 줄(연출)
        for e in(-1,1):
            x=e*8.3;i=(j*2+(e>0))%6;stones(s,x,y,.50,.50,0,G,.24,col(CB,1),.04);stones(s,x,y,.30,.30,0,G+.23,.09,col(CB,1),.03);pole(w,x,y,G+.3,4.55,.026,'7a2a20');ball(w,x,y,4.62,.045,'e3b04a');ball(w,x,y,4.545,.032,'2f7a68',.6);tassel(sk,x+.05,y,4.50,.34,('c23a2a','2f5f9a','e0a83a')[(j+(e>0))%3]);o=put('의장기',FL[i],x+.026,y,3.10,-.18+RG.normal(0,.10));o.rotation_euler[0]=RG.normal(0,.02)
    bk=proto('큰북',J.keunbuk,'북 칠');ds=proto('큰북 받침',lambda:J.dais(1.25,.34,.017,8),'화강암 조각')
    for e in(-1,1):put('큰북 받침',ds,e*14.0,99.2,G-.02,0);put('큰북',bk,e*14.0,99.2,G+.31,pi/2+e*.35)
    PN=cloth('안내판',panel,'깃발 비단',0.,False)
    for x,y,a in((-6.9,72.6,.25),(6.9,62.2,-.2),(41.5,57.8,-.5),(-98.0,66.2,pi/2),(181.0,505.2,.2),(163.8,548.0,.0)):   # 안내판
        stones(s,x,y,1.15,.34,a,G,.16,col(CB,1),.03);[stones(s,x+cos(a)*e*.40,y+sin(a)*e*.40,.13,.13,a,G+.14,.66,col(CB,1),.02) for e in(-1,1)];o=put('안내판',PN,x-cos(a)*.55+sin(a)*.24,y-sin(a)*.55-cos(a)*.24,G+.76,a);o.rotation_euler[0]=-.95;stones(w,x,y,1.16,.54,a,G+.74,.05,rgb('4a3a30'),.01)
    for i,y in enumerate(np.linspace(37.5,53.5,7)):   # 매표소 앞 줄
        x=44.6;pole(w,x,y,G,G+.92,.030,'5d3a28');ball(w,x,y,G+.95,.045,'d8a848',1.);stones(s,x,y,.30,.30,0,G,.06,col(CB,1),.02)
        if i:t=np.linspace(0,1,11);yy=y-16/6*(1-t);zz=G+.86-.42*(t*(1-t))*2*.8;P=np.c_[np.full(11,x),yy,zz];q=np.linspace(0,tau,7);sk.grid(np.stack([P+np.c_[np.cos(q)[k]*np.full(11,.017),np.zeros(11),np.sin(q)[k]*np.full(11,.017)] for k in range(7)])[None],rgb('a8322a'))
    # ===== 2 국립고궁박물관 앞 =====
    T=trees((-101,-60,20,100));ok=near(T,1.25);gap=.02;ed=lambda y:np.interp(y,[22,66,118,131],[-95.2,-94.6,-96.8,-97.1])
    for j,y in enumerate(np.arange(22.5,131,.80)):   # 넓은 포장 마당: 줄눈을 어긋나게, 가장자리는 잘라 맞춘다
        for x0,x1 in(((-127.,ed(y)),) if 51.6<y<88.4 else ((-101.6,ed(y)),)):
            c=np.arange(x0+(j%2)*.62+.62,x1-.3,1.24);c=np.r_[x0,c,x1];xx=(c[1:]+c[:-1])/2;L=np.diff(c)-gap;k=ok(xx,np.full(len(xx),y))&(L>.1);bd=j%6==0;stones(s,xx[k],np.full(k.sum(),y),L[k],.80-gap,0,G-.02,.065+RG.normal(0,.003,k.sum()),col(['9a9488','8f897f','a59f93'] if bd else ['d0c7b8','c6bcab','d8d0c2','bfb6a6'],k.sum()),.016)
    e1=[(np.interp(y,[22,66,118,131],[-95.2,-94.6,-96.8,-97.1])+.12,y) for y in np.arange(22,131.5,1.)];curb(s,e1,.22,.15,1.0,ok=lambda x,y:np.abs(y-71.2)>2.6);[soil.grid(A([[[x0,y0,G+.012],[x0,y1,G+.012]],[[ed(y0),y0,G+.012],[ed(y1),y1,G+.012]]])[None],rgb('857862')) for x0,y0,y1 in((-101.6,22.2,51.3),(-127.,51.3,66.),(-127.,66.,88.),(-101.6,88.,118.),(-101.6,118.,130.8))]
    PB=smooth([(-94.6,71.3),(-88,71.0),(-83.5,71.0),(-79.6,70.2),(-71.5,67.2),(-63.9,65.0)]);tuft(pave(s,PB,4.4,.54,.88,ok=near(T,1.15),und=soil)[::2],.35,.8)
    for x,y in T:
        if x>-101 and (dseg(PB,x,y)<2.6 or x<-94.4):t=np.linspace(0,tau,15);curb(s,np.c_[x+1.05*np.cos(t),y+1.05*np.sin(t)],.16,.15,.45);p=fillpoly(np.c_[x+1.0*np.cos(t),y+1.0*np.sin(t)],26);tuft(p,.4,.9)
    left=[tuple(t) for t in T if dseg(PB,*t)>=2.6 and t[0]>-94]
    for t in left:
        B=blob([t],1.9);BD.append(B);mound(gs,B,.06,.13);curb(s,B,.17,.15,.5,['b9ad9b','a89c8a','c9bfae']);tuft(fillpoly(B,20),.4,1.)
        for a in np.linspace(0,tau,7)[:-1]:shrubs(rs,[(rs.choice(('영산홍','풀','들꽃','철쭉')),t[0]+1.35*cos(a+t[0]),t[1]+1.35*sin(a+t[0]),rs.uniform(.38,.62))])
    IR=cloth('일월오봉 걸개',irwol,'깃발 비단',.045,False)
    for y in(47.5,54.5,61.5,81.5,88.5,95.5):   # 걸개
        x=-94.2;stones(s,x,y,.44,.44,0,G,.30,col(CB,1),.04);pole(w,x,y,G+.28,4.40,.034,'3a3634');ball(w,x,y,4.44,.05,'d8a848',1.)
        for z in(1.32,4.10):pole_h(w,x,y,x+1.02,y,z,.014)
        o=put('걸개',IR,x+.10,y,1.36,0)
    ab=proto('앙부일구',J.angbu,'옹기');d8=proto('여덟모 받침',lambda:J.dais(.95,.62,.0135),'화강암 조각')
    put('여덟모 받침',d8,-98.4,83.0,G-.01,.2);put('앙부일구',ab,-98.4,83.0,G+.60,.3)
    put('여덟모 받침',d8,-98.4,58.6,G-.01,.1);t=np.linspace(0,tau,33)   # 측우기
    j_=K.Q();j_.grid(np.stack([np.stack([-98.4+q*np.cos(t),58.6+q*np.sin(t),np.full(33,G+z)],-1) for q,z in((.0,.70),(.110,.70),(.110,.98),(.118,1.0),(.118,1.30),(.126,1.31),(.126,1.34),(.104,1.34),(.104,.72),(0,.72))])[None].transpose(0,2,1,3),rgb('4f4a40'));stones(s,-98.4,58.6,.60,.60,.1,G+.60,.14,col(CB,1),.03)
    for x,y in((-114.6,60.4),(-114.6,81.4),(-111.0,59.6),(-111.0,82.2)):   # 계단 양옆 화분
        stones(s,x,y,.80,.80,0,G,.34,col(CB,1),.04);M.pot(j_,x,y,1.35,'39424a');q_=bpy.data.objects.new('분 소나무',bpy.data.objects['소나무 %d'%rs.randrange(4)].data) if '소나무 0' in bpy.data.objects else None
        if q_:q_.location=(x,y,G+.82);h=max(1e-3,q_.data.vertices[0].co.z*0+max(v.co.z for v in q_.data.vertices));k=1.75/h;q_.scale=(k*1.1,k*1.1,k);q_.rotation_euler[2]=rs.uniform(0,tau);bpy.data.collections[CN].objects.link(q_)
    for y,a in((50.8,pi/2),(65.3,pi/2),(78.0,pi/2),(91.5,pi/2)):bench(w,s,-95.9,y,a)
    PG=next(p for i,t,p in R.W if i=='1223367973') if any(i=='1223367973' for i,_,_ in R.W) else None
    pn=A([(-104.8,33),(-107.5,37.5),(-104.5,40.5),(-110.5,40.2),(-113.4,36.5),(-116.8,31.5),(-120.5,29.0),(-124.6,30.0),(-129.0,31.5),(-132.0,28.5),(-107.0,46.3),(-111.2,44.0),(-103.9,29.6),(-104.6,47.8)]);N.scatter('박물관 솔숲',np.c_[pn+RG.normal(0,.35,pn.shape),np.full(len(pn),G)],RG.uniform(.85,1.35,len(pn)),'소나무',CN)
    for i,(x,y) in enumerate(((-103.4,35.5),(-103.2,44.6),(-109.0,35.0),(-103.5,92.0),(-104.4,95.0),(-105.2,99.5))):seosu.stone(i%4,x,y,G,rs.uniform(0,6),rs.uniform(.5,.85),CN)
    for x,y,k in((-102.9,31.8,'진달래'),(-103.0,38.0,'영산홍'),(-103.1,42.0,'철쭉'),(-103.0,46.5,'진달래'),(-102.6,90.4,'영산홍'),(-103.0,93.6,'모란'),(-103.6,96.9,'철쭉'),(-103.2,102.,'영산홍'),(-104.0,107.,'모란'),(-103.6,113.,'철쭉')):
        for _ in range(4):shrubs(rs,[(k if rs.random()<.8 else '풀',x-abs(rs.gauss(0,.7)),y+rs.gauss(0,1.0),rs.uniform(.5,.85))])
    # ===== 3 국립민속박물관 앞 =====
    cx,cy=OC;D=lambda x,y:np.hypot(x-cx,y-cy);t=np.linspace(0,tau,97)
    soil.grid(np.stack([np.c_[cx+q*np.cos(t),cy+q*np.sin(t),np.full(97,G+.078)] for q in(.1,4,7.7)])[None],rgb('85775f'))
    for i,r in enumerate(np.arange(1.78,7.5,.54)):   # 동심원 바닥
        n=round(tau*r/(.60+.03*i));dk=i%4==3;arcs(s,cx,cy,r,.522,n,RG.uniform(0,1),G+.03,.065+RG.normal(0,.003,n),col(['978f82','8b8478','a49c8e'] if dk else PV,n))
    curb(s,np.c_[cx+7.66*np.cos(t),cy+7.66*np.sin(t)],.24,.20,.62,off=0.)
    put('태극 돌판',proto('태극 돌판',taegeuk,'화강암 조각'),cx,cy,G+.02,0);pl=proto('십이지 받침',J.plinth,'화강암 조각')
    for i in range(12):
        a=pi/2-i*tau/12;x,y=cx+6.25*cos(a),cy+6.25*sin(a);put('십이지 받침',pl,x,y,G+.08,a-pi/2,1.05);put('십이지신상 '+'쥐 소 범 토끼 용 뱀 말 양 원숭이 닭 개 돼지'.split()[i],proto(f'십이지 {i}',lambda:J.zodiac(i),'화강암 조각'),x,y,G+.08+.41,a-pi/2,1.16)
        c=('3a5f8a','b0903a','3f7a5a','3f7a5a','b0903a','a8402f','a8402f','b0903a','d8d2c4','d8d2c4','b0903a','3a5f8a')[i];stones(s,cx+5.05*cos(a),cy+5.05*sin(a),.40,.40,a+pi/4,G+.05,.075,rgb(c)*.45+rgb('b3a893')*.5,.02)   # 방위의 다섯 빛깔
    P1=smooth([(199.6,476.0),(200.0,484.4),(199.6,488.4),(196.9,499.9),(194.7,506.0),(194.0,508.4)]);P2=smooth([(190.4,521.6),(193.5,524.6),(196.5,529.0),(198.0,534.2),(197.8,541.3),(196.8,546.8)]);P3=smooth([(178.3,510.6),(181.0,512.0)]);P4=smooth([(156.3,507.8),(159.9,508.4),(178.3,510.6)],1)
    c=np.linspace(0,tau,40);P5=np.c_[195.0+11.2*np.cos(c),583.2+11.0*np.sin(c)];P6=[(184.0,551.8),(184.1,580.8)];AV=[(119.5,550.6),(157,549.4),(184,548.3),(196.6,548.6),(212.5,551.2)];AX=[(158.2,552.2),(158.2,576.6)]
    out=lambda x,y:D(x,y)>7.9
    for P,wd,dd,sl,up in((P1,2.3,.50,.72,.06),(P2,2.1,.50,.70,.06),(P5,1.7,.48,.6,.06),(P6,2.6,.5,.8,.06),(AV,5.2,.58,.95,0.),(AX,7.6,.60,1.0,0.)):e=pave(s,P,wd,dd,sl,ok=out,und=soil,up=up)[::3];tuft(np.c_[e,np.full(len(e),G+.01+up)],.3,.7)
    q=res(P4,.72);D_=np.diff(q,axis=0);stones(s,q[:-1,0],q[:-1,1]+RG.normal(0,.05,len(q)-1),.52,RG.uniform(.8,1.05,len(q)-1),np.arctan2(D_[:,1],D_[:,0])+RG.normal(0,.08,len(q)-1),G+.06,.07,col(PV,len(q)-1),.05);q=res(P3,.6);stones(s,q[:,0],q[:,1],.5,1.4,.5,G+.06,.07,col(PV,len(q)),.05)
    gs.grid(np.stack([np.c_[195.0+q*np.cos(c),583.2+q*np.sin(c),np.full(40,G+z)] for q,z in((.05,.16),(5,.13),(10.3,.075))])[None],rgb('6f8a45'));q=np.c_[195+RG.uniform(-10.2,10.2,5200),583.2+RG.uniform(-10.2,10.2,5200)];q=q[np.hypot(q[:,0]-195,q[:,1]-583.2)<10.2];tuft(np.c_[q,np.full(len(q),G+.09)],.35,.85)
    ROAD=[(P1,1.5),(P2,1.4),(P5,1.2),(P6,1.6),(AV,2.9),(AX,4.1),(P4,.7),(P3,.9)]
    mn=proto('문인석',munin,'화강암 조각')
    for y in(556.8,562.6):
        for e in(-1,1):stones(s,158.2+e*5.0,y,1.0,1.0,0,G,.16,col(CB,1),.04);put('문인석',mn,158.2+e*5.0,y,G+.14,e*-pi/2+0,1.55)
    JM,JF=proto('천하대장군',lambda:J.jangseung(True),'단청 나무'),proto('지하여장군',lambda:J.jangseung(False),'단청 나무');TX=jangtext()
    for i,(x,y,a,k,mf) in enumerate(((163.2,519.6,.55,.92,1),(164.8,520.3,.42,.86,0),(168.6,518.7,.30,1.06,1),(170.2,519.3,.24,1.0,0),(173.9,519.5,.02,.90,1),(175.4,519.0,-.08,.95,0))):
        o=put('장승',JM if mf else JF,x,y,G-.04,a,k);o.rotation_euler[1]=rs.gauss(0,.025);q_=bpy.data.objects.new('장승 글자',TX[0 if mf else 1]);q_.parent=o;bpy.data.collections[CN].objects.link(q_)
        for _ in range(9):a_=rs.uniform(0,tau);seosu.stone(rs.randrange(4),x+cos(a_)*rs.uniform(.30,.48),y+sin(a_)*rs.uniform(.30,.48),G-.02,rs.uniform(0,6),rs.uniform(.09,.17),CN)
    dk=proto('솟대 오리',J.sotdae,'단청 나무')
    for x,y,h,n in((161.2,517.8,4.6,1),(166.6,520.5,5.3,3),(167.3,519.9,4.7,1),(171.9,520.6,5.6,1),(172.7,520.2,4.9,2),(177.2,519.4,4.4,1)):
        pole(w,x,y,G-.05,h,.045,'6f4a33',8,.022);ya=rs.uniform(-.7,.7)
        for i in range(n):o=.34*(i-(n-1)/2);put('솟대 오리',dk,x+cos(ya)*o,y+sin(ya)*o,h+.07,ya,1.15)
        if n>1:w.box(K.Face(x,y,ya-pi/2),-.17*n,.17*n,-.02,.02,h-.03,h+.02,'6f4a33')
    dt=proto('돌탑',J.doltap,'화강암 조각');put('돌탑',dt,165.0,514.9,G-.03,.4,.92);put('돌탑',dt,174.6,515.2,G-.03,1.9,.72);put('돌탑',dt,203.6,526.0,G-.03,2.7,.62)
    hb=[proto(f'돌하르방 {i}',lambda:J.harubang(e),'화강암 조각') for i,e in((0,1),(1,-1))]
    for x,y,a,i in((192.4,503.6,.18,0),(197.5,504.8,.18,1),(181.6,545.4,0,0),(186.6,545.4,0,1),(180.9,553.6,pi,1),(187.2,553.6,pi,0)):stones(s,x,y,.86,.80,a,G,.17,col(['8a857d','7a766f'],1),.05);put('돌하르방',hb[i],x,y,G+.15,a,1.08)
    yj,yw=proto('연자방아',J.yeonja,'화강암 조각'),proto('연자방아 틀',J.yeonja_wood,'단청 나무');x,y=206.8,523.9;put('연자방아',yj,x,y,G,.7);put('연자방아 틀',yw,x,y,G,.7);t=np.linspace(0,tau,37);curb(s,np.c_[x+2.35*np.cos(t),y+2.35*np.sin(t)],.16,.12,.5);soil.grid(np.stack([np.c_[x+q*np.cos(t),y+q*np.sin(t),np.full(37,G+.085)] for q in(.1,1.2,2.3)])[None],rgb('a88f6c'));YJ=(x,y)
    W_=[(171.4,521.9),(164.6,521.9),(164.6,543.6),(182.2,543.6),(182.2,535.0)];lowwall(s,m,W_);lowwall(s,m,[(174.8,521.9),(182.2,521.9),(182.2,531.4)])   # 오촌댁 낮은 돌담
    soil.grid(A([[[164.6,521.9,G+.085],[164.6,543.6,G+.085]],[[182.2,521.9,G+.085],[182.2,543.6,G+.085]]])[None],rgb('b89c76'));s.box(K.Face(168.6,541.9,-pi/2),0,8.0,-.95,.95,G,G+.26,K.STN[1]);curb(s,[(168.6,540.9),(176.6,540.9)],.22,.27,.6);curb(s,[(168.6,542.9),(176.6,542.9)],.22,.27,.6)
    for i in range(19):
        o=bpy.data.objects.new('오촌댁 독',bpy.data.objects[f'원형 독 {rs.choice((0,1,2,3,4,5) if i%2 else (2,3,4))}'].data);o.location=(169.1+(i%10)*.80+rs.gauss(0,.05),542.3-(i//10)*.85+rs.gauss(0,.04),G+.26);k=rs.uniform(.72,.92);o.scale=(k,k,k);o.rotation_euler[2]=rs.uniform(0,6);bpy.data.collections[CN].objects.link(o)
    x,y=179.9,535.6   # 평상
    for i in range(9):stones(w,x-1.0+.25*i,y,.235,1.9,0,G+.36,.05,rgb('a87a52')*RG.uniform(.9,1.1),.01)
    for a in(-.9,.9):
        for b_ in(-.75,.75):pole(w,x+a,y+b_,G,G+.37,.05,'7a5238')
    for P,n in(([(162.4,511.7),(176.7,512.9)],26),([(162.0,505.4),(177.8,507.6)],27),([(162.0,493.2),(161.4,504.6)],20)):   # 산울타리
        for i in range(n*2):u=(i+.5)/(2*n);x,y=A(P[0])*(1-u)+A(P[1])*u;kkot.green(x+rs.gauss(0,.07),y+rs.gauss(0,.12),G-.05,rs.uniform(.55,.72),CN,rs)
    for nm,x,y,k in(('큰 느티 0',214.8,560.5,.95),('큰 은행 8',139.0,563.5,.95),('큰 회화 5',139.5,584.0,.9),('큰 느티 1',179.8,571.0,.78),('큰 은행 8',209.5,598.0,1.0),('큰 회화 5',176.5,499.6,.86),('큰 느티 1',214.0,489.0,1.0),('큰 은행 8',207.5,484.5,.92)):
        if nm in bpy.data.objects:q_=bpy.data.objects.new('앞마당 나무',bpy.data.objects[nm].data);q_.location=(x,y,.03);q_.scale=(k,k,k);q_.rotation_euler[2]=rs.uniform(0,tau);bpy.data.collections[CN].objects.link(q_);lt.append(np.c_[RG.normal(x,3.4,500),RG.normal(y,3.4,500)])
    for x,y,n,k in((181.3,522.9,4,'영산홍'),(196.3,522.8,3,'철쭉'),(197.6,511.5,3,'모란'),(179.6,517.5,4,'철쭉'),(183.0,503.9,3,'영산홍'),(168.5,574.2,5,'철쭉'),(178.5,574.0,5,'영산홍'),(145.8,574.0,5,'철쭉'),(189.0,570.0,4,'모란'),(205.0,568.0,4,'영산홍'),(195.0,583.2,12,'모란'),(195.6,582.5,8,'들꽃'),(195.0,584.5,8,'영산홍'),(212.5,524.8,4,'철쭉'),(201.5,494.0,4,'영산홍'),(203.2,503.5,4,'모란'),(166.0,524.3,3,'들꽃'),(180.8,523.3,2,'모란'),(170.4,512.9,4,'들꽃'),(177.4,516.6,3,'들꽃')):
        for _ in range(n):shrubs(rs,[(k if rs.random()<.75 else rs.choice(('풀','들꽃')),x+rs.gauss(0,1.0 if n<8 else 1.9),y+rs.gauss(0,.6 if n<8 else 1.9),rs.uniform(.5,.85))])
    for x,y,a in((190.0,498.5,.1),(201.6,481.0,pi/2+.1),(150.2,553.3,0),(166.4,553.3,0),(176.0,552.2,0),(204.3,553.8,.12),(180.2,506.9,.15),(195.0,599.0,0),(182.4,575.0,pi/2)):bench(w,s,x,y,a)
    # ===== 잔디 =====
    WIN=((-140,-60,20,131),(118,232,478,612));wf=[];lawns=[];tf=[];ts=[];turfproto()
    for i,t,p in R.W:
        if i[0]=='r' or not(t.get('landuse')=='grass' or t.get('leisure')=='garden' or t.get('natural')=='wood'):continue
        P=A(p,float);P=P[:-1] if np.allclose(P[0],P[-1]) else P;lo,hi=P.min(0),P.max(0);hit=[b for b in WIN if hi[0]>b[0] and lo[0]<b[1] and hi[1]>b[2] and lo[1]<b[3]]
        if not hit:continue
        a,b,c,d=hit[0];inw=lambda x,y,a=a,b=b,c=c,d=d:(x>a)&(x<b)&(y>c)&(y<d);free=lambda x,y:inw(x,y)&(D(x,y)>7.95)&np.all([dseg(q,x,y)>v for q,v in ROAD],0)&~((x>164.4)&(x<182.4)&(y>521.7)&(y<543.8))&(np.hypot(x-YJ[0],y-YJ[1])>2.5)
        curb(s,np.r_[P,P[:1]],.18,.15,1.0,ok=free);q=fillpoly(P,26.0);q=q[RG.random(len(q))<np.where((D(q[:,0],q[:,1])<34)|((q[:,0]>-128)&(q[:,0]<-95)&(q[:,1]<118)),1.,.38)];q=q[free(q[:,0],q[:,1])];gr.append(np.c_[q,np.full(len(q),.098)]);sz.append(RG.uniform(.38,.92,len(q))*(.8+.5*(N.noise(q[:,0]*.2,q[:,1]*.2,1.,3,3)>.5)));E_=np.r_[P,P[:1]];gx,gy=np.meshgrid(np.arange(max(lo[0],a),min(hi[0],b),.74),np.arange(max(lo[1],c),min(hi[1],d),.74));gx=(gx+RG.uniform(-.2,.2,gx.shape)).ravel();gy=(gy+RG.uniform(-.2,.2,gy.shape)).ravel();k=inpoly(P,gx,gy);gx,gy=gx[k],gy[k]
        if len(gx):
            ds=dseg(E_,gx,gy);k=ds>.62;gx,gy=gx[k],gy[k];k=free(gx,gy);tf.append(np.c_[gx,gy,np.full(k.size,.10)][k]);ts.append(RG.uniform(.92,1.2,k.sum()));ux,uy=np.meshgrid(np.arange(max(lo[0],a),min(hi[0],b),.34),np.arange(max(lo[1],c),min(hi[1],d),.34));ux=(ux+RG.uniform(-.1,.1,ux.shape)).ravel();uy=(uy+RG.uniform(-.1,.1,uy.shape)).ravel();ok2=lambda x,y,m:inpoly(P,x,y)&(dseg(E_,x,y)>m)&free(x,y)   # 길과 경계석 옆은 작은 조각으로 메운다
            k=ok2(ux,uy,.17);ux,uy=ux[k],uy[k];k=np.zeros(len(ux),bool)
            for t_ in np.arange(8)*tau/8:k|=~ok2(ux+.68*math.cos(t_),uy+.68*math.sin(t_),.62*.9)
            ux,uy=ux[k],uy[k];tf.append(np.c_[ux,uy,np.full(len(ux),.095)]);ts.append(RG.uniform(.42,.62,len(ux)))
        e=res(np.r_[P,P[:1]],.13);e=e+RG.normal(0,.12,e.shape);e=e[free(e[:,0],e[:,1])];gr.append(np.c_[e,np.full(len(e),.075)]);sz.append(RG.uniform(.5,1.25,len(e)))
        k=N.noise(q[:,0]*.13+9,q[:,1]*.13,1.,3,5);wf.append(q[(k>np.quantile(k,.72))&(RG.random(len(q))<.17)] if len(q) else q);lawns.append(len(q))
    gp=[np.c_[p,np.full(len(p),G+.01)] if p.shape[1]==2 else p for p in gr]
    tf=np.concatenate(tf);N.scatter('앞마당 잔디결',tf,np.concatenate(ts),'잔디결',CN);print('잔디결',len(tf));gp=np.concatenate(gp);N.scatter('앞마당 풀',gp,np.concatenate(sz),'풀',CN);wf=np.concatenate(wf);wild(wf)
    M.litter('앞마당 낙엽',np.concatenate(lt),['b98a4a','8f9a4e','c9a35a','a5643c','7d8a46','e9a24a'],.040);n=9000;q=np.concatenate([np.c_[RG.uniform(-56,54,n),RG.uniform(8,106,n)],np.c_[RG.uniform(120,214,n//2),RG.uniform(545,578,n//2)]]);N.scatter('앞마당 잔돌',np.c_[q,np.full(len(q),G)],np.minimum(RG.gamma(1.5,.26,len(q))+.16,1.7),'잔돌',CN)
    K.make('앞마당 돌',[(s,'화강암 v06')],CN);K.make('앞마당 나무 소품',[(w,'단청 나무')],CN);K.make('앞마당 흙',[(soil,'마사토'),(m,'마사토')],CN);K.make('앞마당 잔디 땅',[(gs,'grass_path_2')],CN);K.make('앞마당 술과 줄',[(sk,'깃발 비단')],CN);K.make('앞마당 분과 측우기',[(j_,'옹기')],CN);clearring();random.setstate(st);print('앞마당 풀',len(gp),'들꽃',len(wf),'잔디밭',lawns)
def pole_h(w,x0,y0,x1,y1,z,r):
    f=K.Face(x0,y0,math.atan2(y1-y0,x1-x0)-pi/2);w.box(f,0,math.dist((x0,y0),(x1,y1)),-r,r,z-r,z+r,'3a3634')
def proto_flag(i):return cloth(f'의장기 {i}',lambda:flagart(i))
def jangtext():
    """장승 몸에 쓴 글자"""
    o=[]
    for t in('天下大將軍','地下女將軍'):
        me=bpy.data.meshes.get('글자 '+t)
        if not me:
            cu=bpy.data.curves.new('tmp','FONT');cu.body='\n'.join(t);cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.225;cu.space_line=.98;cu.extrude=.004;cu.offset=.004;ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));bpy.data.objects.remove(ob);me.name='글자 '+t
            v=A([q.co[:] for q in me.vertices]);v=np.c_[v[:,0],-.186-v[:,2],v[:,1]+.86];me.vertices.foreach_set('co',v.astype('f').ravel());a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.tile(np.r_[rgb('1f1a18'),1].astype('f'),len(v)));me.color_attributes.active_color=a;me.materials.clear();me.materials.append(bpy.data.materials['단청 나무']);me.update()
        o.append(me)
    return o
def wild(P):
    """잔디에 핀 작은 들꽃: 다섯 잎이 하늘을 본다"""
    n=len(P)
    if not n:return
    z=.075+RG.uniform(.06,.15,n);s=RG.uniform(.014,.026,n);C=A([rgb(c) for c in('fbf6e6','f6d34a','f6d34a','e58fb0','c9a4e0','fbf6e6')])[RG.integers(0,6,n)];V=[];K_=[];tl=RG.normal(0,.3,(n,2))
    for i in range(5):
        a=i*tau/5+P[:,0]*9;d=np.c_[np.cos(a),np.sin(a)];e=np.c_[-np.sin(a),np.cos(a)]
        for f,g,h in((.1,0,0),(.75,.48,.12),(1.25,0,.10),(.75,-.48,.12)):q=(d*f+e*g)*s[:,None];V.append(np.c_[P[:,:2]+q,z+h*s+(q*tl).sum(1)]);K_.append(C*(.8 if f<.2 else 1.))
    V=np.stack(V,1).reshape(-1,3);C=np.stack(K_,1).reshape(-1,3);N.fast('앞마당 들꽃',V,np.arange(len(V)).reshape(-1,4),C,'나뭇잎',CN)
def clearring():
    """원형 구역과 새 길 위에 심긴 옛 나무·떨기를 눕히지 않고 숨긴다(크기 0)"""
    for n in('궁 안 활엽수','궁 안 소나무','궁 안 떨기나무','궁 안 잔디 풀'):
        o=bpy.data.objects.get(n)
        if not o:continue
        m=len(o.data.vertices);v=np.empty(m*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);a=o.data.attributes['크기'];c=np.empty(m,'f');a.data.foreach_get('value',c);x,y=v[:,0],v[:,1];k=(np.hypot(x-OC[0],y-OC[1])<8.6)|((x>163)&(x<183)&(y>512.4)&(y<544))|((x>152)&(x<165)&(y>547)&(y<578));c[k]=0;a.data.foreach_set('value',c);o.data.update();print('비움',n,int(k.sum()))
def lamps():
    """저녁 등불(연출): 길을 따라 청사초롱, 석상 앞 낮은 빛"""
    if '앞마당 등대' in bpy.data.objects:return
    import deungrong as DR
    from lib import B
    w,s,b=B('앞마당 등대','단청 나무',CN),B('앞마당 등 받침','화강암 v06',CN),B('앞마당 등 비단','등 비단',CN,smooth=True);LD={}
    def light(x,y,z,en,r=.2):
        d=LD.get((en,r))
        if not d:d=LD[en,r]=bpy.data.lights.new(f'앞마당 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('앞마당 등 빛',d);o.visible_glossy=False;o.location=(x,y,z);bpy.data.collections[CN].objects.link(o)
    P=[(e*5.6,y,e,75) for y in(14,23,32,41,50,59,75.5,84,92.5,100.5) for e in(-1,1)]+[(x,67.4+e*3.0,1 if x>0 else -1,65) for x in(-49,-40,-31,-13,13,22,31,40,48) for e in(-1,1)]+[(-94.9,y,-1,75) for y in(44,58,67.8,74.8,85,98)]+[(-86.6,73.9,1,60),(-75,71.4,1,60),(-66.2,68.6,1,60)]
    P+=[(-111.6,y,e,85) for y,e in((56.5,1),(64.0,1),(78.4,1),(85.6,1))]+[(OC[0]+8.3*cos(a),OC[1]+8.3*sin(a),1 if cos(a)>0 else -1,62) for a in np.radians([-15,15,105,165,195])]+[(162.0,516.0,-1,80),(167.0,516.4,-1,90),(172.0,516.2,1,90),(177.6,516.9,1,70),(172.0,520.9,-1,45),(198.6,501.0,1,60),(200.9,490.5,1,60),(199.5,535.5,1,55),(195.7,542.,1,55)]+[(x,552.6,1,75) for x in(142.,151.,166.,175.,190.,202.)]+[(158.2+e*4.4,y,e,80) for y in(553.9,559.7,565.4) for e in(-1,1)]
    for n,(x,y,e,en) in enumerate(P):DR.stand(w,s,b,x,y,G-.02,e,900+n);light(x-e*.27,y,1.18,en)
    light(OC[0],OC[1],2.6,140,.8);light(-98.4,83.,2.6,60,.5);light(-98.4,58.6,2.6,60,.5)
    for e in(-1,1):light(e*14.0-e*1.6,96.6,1.7,110,.5)
    for y in(60.,67.5,75.,82.):light(-116.6,y,4.6,230,.9)   # 고궁박물관 앞면을 비추는 빛
    DR.nolight([w.done(),DR.soft(b.done())]);s.done();print('앞마당 등',len(P))
