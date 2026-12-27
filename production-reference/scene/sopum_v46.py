"""v46 소품 모양: 수라상과 고임상, 가마솥, 장작, 곶감, 고추 채반, 바느질 평상, 널어 둔 비단, 물감 독.
자리와 크기는 v45와 같게 두고 모양만 새로 만든다. 상차림의 가짓수, 음식의 꼴과 색, 색 배합은 연출이다."""
import math,random
import numpy as np
from math import sin,cos,pi,tau
from sopum_mat_v46 import *
G=.05
R3=lambda s:np.random.default_rng(int(s)+1000)
# ── 상차림 ──────────────────────────────────────────────
def soban(b,x,y,zt,R,h,c='7a1d12',rot=0.,legs=True):
    """소반: 매끈한 둥근 판, 운두, 구름 꼴 운각, 휜 다리, 족대. zt=판 윗면"""
    o=(x,y,zt);n=192 if R>.3 else 128
    lathe(b,[(0,-.032),(R-.028,-.032),(R-.004,-.018),(R+.006,.004),(R+.004,.021),(R-.005,.026),(R-.013,.020),(R-.019,.004),(R-.045,0),(0,0)],c,n=n,o=o,r=.006,st=.05)
    r0=R*.86;t=np.linspace(0,tau,n+1)[:-1];lo=-.032-R*(.040+.050*np.abs(np.sin(4*t))**.7);X=np.stack([np.stack([rr*np.cos(t),rr*np.sin(t),zz],-1) for rr,zz in((r0,-.030+0*t),(r0+.002,(lo-.03)*.5),(r0,lo+.003),(r0-.004,lo),(r0-.010,lo+.003),(r0-.012,-.030+0*t))]);b.grid(X+A(o),c,u=X,wrap=True)
    if not legs:return
    H=h-.03
    for i in range(4):
        a=rot+pi/4+i*pi/2;s=np.linspace(0,1,22);r=R*(.80+.075*np.sin(pi*np.minimum(1,s*1.25))-.13*s**1.6+.10*s**7);z=-.030-H*s;P=np.c_[r*cos(a),r*sin(a),z];w=R*(.075-.040*np.sin(pi*np.minimum(1,s*.85))**1.2+.012*s**8);tube(b,P+A(o),w,c,m=20,flat=.62,up=(cos(a),sin(a),0),sq=3.4)
    rr=R*(.80-.13+.02);q=[np.array([rr*cos(rot+pi/4+i*pi/2),rr*sin(rot+pi/4+i*pi/2),-.03-H*.90]) for i in range(5)]
    for p,k in zip(q,q[1:]):tube(b,A(o)+p+(k-p)*np.linspace(0,1,8)[:,None],R*.026,c,m=12,sq=4)
def tablet(b,x,y,zt,W,D,h,c='7a1d12'):
    """네모난 곁상"""
    n=200;t=np.linspace(0,tau,n+1)[:-1];g=lambda v:np.sign(v)*np.abs(v)**.24;C=np.c_[W/2*g(np.cos(t)),D/2*g(np.sin(t))]
    X=np.stack([np.c_[C*(1+d/max(W,D)*2),np.full(n,z)] for d,z in((-1,-.026),(-.03,-.026),(-.004,-.014),(.004,.004),(.002,.018),(-.006,.022),(-.013,.016),(-.018,.003),(-.05,0),(-.2,0),(-1,0))]);X[0,:,:2]=X[-1,:,:2]=0;b.grid(X+A((x,y,zt)),c,u=X,wrap=True)
    for u in(-1,1):
        for v in(-1,1):s=np.linspace(0,1,10);tube(b,np.c_[x+u*(W/2-.045)+u*.010*np.sin(pi*s),y+v*(D/2-.045)+v*.010*np.sin(pi*s),zt-.024-(h-.024)*s],.021-.007*np.sin(pi*s),c,m=14,sq=4)
def bowl(y_,x,y,z,r,lid=False,seed=0):
    """방짜 놋그릇. 살짝 기운 둘레와 도톰한 전"""
    w=lambda t,R,Z:1+.006*np.sin(2*t+seed)+.004*np.sin(3*t+seed*2.3);o=(x,y,z)
    P=[(0,.055),(.40,.05),(.43,0),(.50,0),(.525,.07),(.74,.17),(.93,.37),(1.0,.62),(1.012,.72),(1.045,.742),(1.045,.768),(1.0,.778),(.965,.755),(.945,.60),(.86,.36),(.64,.20),(.3,.15),(0,.145)];lathe(y_,A(P)*r,'c79a3c',n=112,o=o,r=.055*r,st=.10*r,lob=w)
    if lid:lathe(y_,A([(.98,.77),(1.075,.775),(1.085,.80),(1.05,.845),(.93,.925),(.915,.918),(.90,.94),(.70,1.045),(.44,1.12),(.425,1.112),(.41,1.128),(.22,1.155),(.155,1.175),(.140,1.21),(.175,1.262),(.215,1.285),(.215,1.315),(.17,1.335),(0,1.345)])*r,'c79a3c',n=112,o=o,r=.028*r,st=.08*r,lob=w)
def orbs(k=8,m=5,e=1.):
    b=Bag();p=np.linspace(-pi/2,pi/2,m+1)[:,None];t=np.linspace(0,tau,k+1)[:-1][None];b.grid(np.stack([np.cos(p)*np.cos(t),np.cos(p)*np.sin(t),np.sin(p)*np.ones_like(t)],-1),(1,1,1),wrap=True);return b
def rfr(r,n):   # 아무 방향
    q=r.normal(size=(n,4));q/=np.linalg.norm(q,axis=1)[:,None];w,x,y,z=q.T;return np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1).reshape(n,3,3)
def soup(f,x,y,z,r,c,at=(1.05,.12,.25,0)):
    t=np.linspace(0,tau,65)[:-1];s=np.linspace(1,0,14)[:,None];X=np.stack([r*s*np.cos(t),r*s*np.sin(t),np.broadcast_to(.012*r*np.sin(s*17)*(1-s)+.022*r*np.exp(-((1-s)/.03)**2),(14,64))],-1);f.grid(X+A((x,y,z)),lin(c)*(.88+.12*s),at,wrap=True)
def rice(f,x,y,z,r,seed=1):
    """밥: 고슬고슬하게 솟은 알갱이"""
    g=R3(seed);hz=lambda q:.34*r*np.sqrt(np.clip(1-q*q,0,1))*(1+.0*q);t=np.linspace(0,tau,49)[:-1];s=np.linspace(1,0,14)[:,None];X=np.stack([r*s*np.cos(t),r*s*np.sin(t),np.broadcast_to(hz(s),(14,48))],-1);f.grid(X+A((x,y,z-.002)),'e9e2d0',(.2,.6,.5,0),wrap=True)
    n=1500;q=np.sqrt(g.random(n))*.985;a=g.uniform(0,tau,n);T=np.c_[x+r*q*np.cos(a),y+r*q*np.sin(a),z+hz(q)+g.uniform(-.0008,.0016,n)];R_=rfr(g,n);R_[:,:,0]*=.0036;R_[:,:,1]*=.0017;R_[:,:,2]*=.0017;f.put(_c(orbs(7,4),'f4efe2',(.62,.15,.55,0)),T,R_,1.,g.uniform(.92,1.05,(n,1))*np.ones(3))
def _c(b,c,at):b.C=[np.broadcast_to(lin(c),q.shape).copy() for q in b.C];b.A=[np.broadcast_to(A(at,'f'),q.shape).copy() for q in b.A];return b
def namul(f,x,y,z,r,cols,n=130,L=.055,w=.0021,seed=3,flat=.6):
    """나물: 가는 줄기가 엉켜 솟은 무더기"""
    g=R3(seed)
    for i in range(n):
        q=r*.80*g.random()**.55;a=g.uniform(0,tau);b=g.uniform(0,tau);k=g.uniform(-2.2,2.2);s=np.linspace(-.5,.5,9)*L*g.uniform(.6,1.15);th=b+k*s/L;P=np.c_[np.cumsum(np.cos(th)),np.cumsum(np.sin(th))]*(s[1]-s[0]);P-=P.mean(0);P+=(q*cos(a),q*sin(a));d=np.hypot(P[:,0],P[:,1]);P*=np.minimum(1,r*.90/np.maximum(d,1e-6))[:,None];d=np.minimum(d,r*.9);h=.42*r*(1-(d/r)**2)*(.35+.65*i/n)+.002*np.sin(s/L*9+i)
        tube(f,np.c_[P+(x,y),z+h],w*g.uniform(.7,1.3)*(1-.35*np.abs(np.linspace(-1,1,9))**3),lin(cols[i%len(cols)])*g.uniform(.75,1.2),(.80,.25,.25,0),m=6,flat=flat)
def jeon(f,x,y,z,r,n=8,seed=5):
    """전: 달걀옷이 노릇하게 부쳐진 둥근 조각을 돌려 담았다"""
    g=R3(seed)
    for i in range(n):
        a=i*tau/n;e=.30*r;b=Bag();ph=g.uniform(0,6);col=lambda R,Z,t:lin('e4b94e')*(1-_s(R/e,.45,1.05)[...,None]*(1-A((.62,.42,.22))))*(1+.22*np.sin(R*900+ph+3*np.sin(t*3+ph)))[...,None]
        lathe(b,[(0,-.0035),(e*.93,-.0035),(e,0),(e*.92,.0035),(e*.5,.0045),(0,.004)],col,(.55,.8,.25,0),n=36,r=.002,st=.004,lob=lambda t,R,Z:1+.05*np.sin(3*t+ph)+.04*np.sin(7*t+ph*2));_c(q:=orbs(6,4),('3f7a2c','c23a22')[i%2],(.6,.3,.3,0));b.put(q,(g.uniform(-.2,.2)*e,g.uniform(-.2,.2)*e,.0045),np.diag((e*.26,e*.10,.0012))[None]);T=(x+.55*r*cos(a),y+.55*r*sin(a),z+.006+.0035*(i%2));f.put(b,T,rz(a)@ry(.24)@rz(g.uniform(0,6)))
def _s(v,a,b):v=np.clip((v-a)/(b-a),0,1);return v*v*(3-2*v)
def kimchi(f,x,y,z,r,seed=7):
    """배추김치: 양념이 밴 잎과 흰 줄기를 썰어 포갰다"""
    g=R3(seed)
    for k in range(3):
        for i in range(5):
            u=np.linspace(-1,1,13);v=np.linspace(-1,1,9);U,W=np.meshgrid(u,v,indexing='ij');w,d=.40*r,.27*r;Z=.0035*np.sin(U*4+i)+.004*np.sin(W*3+U*5+k)+.005*W*W;q=_s(U+.35*np.sin(W*4+i),-.8,.9)[...,None];C=lin('e8c9a4')*(1-q)+lin(('a81c0c','c0300f','8e1a0a')[(i+k)%3])*q;C=C*(1-.55*(wn(np.stack([U,W,0*U],-1),i+9*k,1.6)>.25)[...,None]*(1-A((.75,.16,.05))))
            X=np.stack([U*w,W*d,Z],-1);b=Bag();b.grid(X,C,(.95,.7,.30,0));b.grid(X-(0,0,.0028),C*.8,(.95,.7,.30,0),flip=True);f.put(b,(x+(i-2)*.29*r*cos(.5),y+(k-1)*.44*r+(i-2)*.05*r,z+.010+.0045*i),ry(-.34)@rz(.5+g.uniform(-.15,.15)))
def strips(f,x,y,z,r,cols,seed=9,rows=3,m=6):
    """산적과 편육: 길게 썬 조각을 가지런히"""
    g=R3(seed)
    for j in range(rows):
        for i in range(m):b=rbox(1.34*r*(1-.13*j),.225*r,.15*r,cols[(i+j)%len(cols)],(.80,.75,.18,0),e=.5,dis=lambda X:.0012*wn(X,seed+i,45.));f.put(b,(x+g.uniform(-.02,.02)*r,y+(i-(m-1)/2)*.245*r*(1-.10*j),z+.07*r+.145*r*j),rz(g.uniform(-.04,.04)))
def cutlery(yg,x,y,z,a):
    """놋수저 한 벌"""
    s=np.linspace(0,1,30);R_=rz(a)[0];q=lambda P:P@R_.T+A((x,y,z))
    w=np.where(s<.24,.0155*np.sqrt(np.clip(1-((s-.12)/.125)**2,0,1))+.0022,.0036+.0022*_s(s,.5,1));tube(yg,q(np.c_[0*s,.13-.26*s,.0032+.006*np.exp(-((s-.30)/.13)**2)]),w,'c79a3c',m=14,flat=np.where(s<.24,.16,.42),sq=2.6)
    for e in(0,1):tube(yg,q(np.c_[.034+.010*e+.004*e*s,.115-.235*s,np.full(30,.0034)]),.0019+.0014*s,'c79a3c',m=10,sq=2.6)
def sura(f,yg,lq,cl):
    x,y,z=78.4,398.7,.415;zt=z+.361;X,Y=x-.45,y+.05;soban(lq,X,Y,zt,.62,.345,rot=0.)
    f0=lambda r:zt+.60*r   # 담긴 높이
    for i in range(9):
        a=i*tau/9;u,v=X+.46*cos(a),Y+.46*sin(a);r=.082;lid=i in(1,2,4,7);bowl(yg,u,v,zt,r,lid,i)
        if lid:continue
        if i==0:namul(f,u,v,zt+.42*r,r*.92,('31561e','42702a','284a1a','5c8436'),150,seed=11)
        elif i==3:jeon(f,u,v,zt+.55*r,r*.90)
        elif i==5:namul(f,u,v,zt+.42*r,r*.92,('6a4426','7c5230','573620'),130,seed=15,w=.0026,flat=.85)
        elif i==6:kimchi(f,u,v,zt+.42*r,r*.86)
        else:strips(f,u,v,zt+.46*r,r*.92,('6b3318','5a2812','7b7a34','6b3318','a8521c'))
        soup(f,u,v,zt+.30*r,r*.82,'5a3a1c',(.7,.3,.2,0))
    bowl(yg,x-.52,y-.12,zt,.105,False,21);rice(f,x-.52,y-.12,zt+.58*.105,.097)
    r=.10;u,v=x-.30,y-.10;bowl(yg,u,v,zt,r,False,22);soup(f,u,v,zt+.60*r,r*.945,'7d5526');g=R3(31)
    for k in range(9):q=.62*r*g.random()**.5;a=g.uniform(0,tau);f.put(rbox(.034,.024,.005,('8a4a2a','6a3218')[k%2],(.75,.9,.2,0),e=.6,dis=lambda X:.0010*wn(X,k,60.)),(u+q*cos(a),v+q*sin(a),zt+.605*r),rz(g.uniform(0,6))@rx(g.uniform(-.12,.12)))
    for k in range(8):q=.70*r*g.random()**.5;a=g.uniform(0,tau);f.put(rbox(.026,.026,.0045,'e6dcc0',(.8,.25,.6,0),e=.4),(u+q*cos(a),v+q*sin(a),zt+.603*r),rz(g.uniform(0,6))@rx(g.uniform(-.1,.1)))
    scallion(f,u,v,zt+.615*r,.72*r,34,g)
    for i,(c,k) in enumerate((('2a120a','장'),('8e1c0c','고추장'),('efe6cf','도라지'),('7a4a1c','젓갈'))):
        a=i*tau/4+.4;u,v=x-.45+.21*cos(a),y+.17+.13*sin(a);r=.058;bowl(yg,u,v,zt,r,False,30+i)
        if k=='도라지':namul(f,u,v,zt+.40*r,r*.90,('efe6cf','e3d6b4','f4eedd'),80,L=.045,seed=18)
        elif k=='고추장':lathe(f,A([(.95,.50),(.80,.58),(.45,.70),(0,.76)])*r,c,(.95,.5,.2,0),n=40,o=(u,v,zt),st=.1*r,r=.1*r,dis=lambda X:.0015*wn(X,4,30.))
        else:soup(f,u,v,zt+.58*r,r*.94,c)
    cutlery(yg,x-.158,y-.005,zt,.04)
    zt=z+.336;u0,v0=x+.72,y+.30;soban(lq,u0,v0,zt,.36,.32)
    for i in range(4):
        r=.074;a=i*tau/4;u,v=u0+.19*cos(a),v0+.19*sin(a);bowl(yg,u,v,zt,r,i%2==0,40+i)
        if i==1:rice(f,u,v,zt+.58*r,r*.92,5)
        if i==3:namul(f,u,v,zt+.42*r,r*.92,('8a5a30','a06a34','6a4424'),90,seed=24)
    zt=z+.325;tablet(lq,x+.66,y-.52,zt,.72,.46,.31)
    for i,(u,v) in enumerate(((-.24,-.10),(0,-.10),(.24,-.10),(-.12,.11),(.14,.11))):
        r=.070;u,v=x+.66+u,y-.52+v;bowl(yg,u,v,zt,r,i%2==1,50+i)
        if i==0:jeon(f,u,v,zt+.55*r,r*.9,7,8)
        if i==2:kimchi(f,u,v,zt+.42*r,r*.86,12)
        if i==4:strips(f,u,v,zt+.46*r,r*.92,('d8c0a0','c8a888','e0ccb0'),14)
    cushion(cl,x-.45,y-.86,z+.016,.66,.50,.075,'a8222c','c99a35')
def scallion(f,x,y,z,r,n,g,c=('6f9a34','9ab84e','4f7f28')):
    t=np.linspace(0,tau,13)[:-1]
    for k in range(n):
        q=r*g.random()**.5;a=g.uniform(0,tau);e=g.uniform(.0030,.0055);b=Bag();tube(b,np.c_[e*np.cos(t),e*np.sin(t),0*t],.0011,c[k%3],(.8,.1,.3,0),m=6,flat=1.6,closed=True);f.put(b,(x+q*cos(a),y+q*sin(a),z),rx(g.uniform(-.25,.25)))
def cushion(cl,x,y,z,W,D,H,c,c2,a=0.):
    """방석: 솜을 두어 도톰하고 가장자리에 선을 둘렀다"""
    b=rbox(W,D,H,c,(.55,.8,0,0),e=.42,a=22,m=96,dis=lambda X:.004*wn(X,3,5.)-.010*np.exp(-(np.hypot(X[...,0],X[...,1])/.05)**2));cl.put(b,(x,y,z+H/2),rz(a));t=np.linspace(0,tau,97)[:-1];g=lambda v:np.sign(v)*np.abs(v)**.42;tube(cl,np.c_[x+W/2*g(np.cos(t))*1.004,y+D/2*g(np.sin(t))*1.004,np.full(96,z+H/2)],.0055,c2,(.7,.5,0,0),m=8,closed=True)
# ── 고임상 ──────────────────────────────────────────────
def fruit(kind,seed=0):
    """과일 하나. 크기는 반지름 1. 원점은 가운데"""
    g=R3(seed+hash_(kind));m,n=18,28;p=np.linspace(-pi/2,pi/2,m)[:,None];t=np.linspace(0,tau,n+1)[:-1][None];S=np.cos(p);Z=np.sin(p);h={'감':.80,'사과':.90,'배':.94,'밤':.86,'대추':.72,'귤':.82}[kind];u=np.stack([S*np.cos(t),S*np.sin(t),Z*np.ones_like(t)],-1);w=wn(u,seed+3,.55);r=1+.030*w;at=[.85,.25,.25,0];ph=g.uniform(0,6)
    if kind=='감':r=r*(1+.035*np.cos(4*t+ph)*S**2);k=_s(Z,.45,.95);C=lin('d0560e')*(1-k)[...,None]+lin('de8a22')*k[...,None];at=[.70,.28,.35,0]
    elif kind=='사과':r=r*(1+.020*np.cos(5*t+ph)*_s(-Z,.3,1));k=_s(Z+.35*wn(u*(3,3,.5),seed,1.2),.45,1.0);C=lin('8a1216')*(1-k)[...,None]+lin('b88c3a')*k[...,None];C=C*(1+.28*np.sin(9*t+4*np.sin(3*t+ph))[...,None]*(1-k)[...,None]);at=[.52,.34,.16,0]
    elif kind=='배':C=lin('a8743a')*np.ones((m,n,3))*(1+.12*w)[...,None];at=[.35,.75,.12,0]
    elif kind=='밤':r=r*(1+.16*_s(Z,.75,1.));k=_s(-Z,.62,.74);C=lin('4a2110')*(1-k)[...,None]+lin('b08a5e')*k[...,None];C=C*(1+.20*np.sin(t*14+ph)[...,None]*(1-k)[...,None]);at=[.80,.30,.05,0]
    elif kind=='대추':r=r*(1-.050*np.abs(np.sin(4.5*t+2.*Z+ph+1.5*w))**.6*S-.03*np.abs(np.sin(9*Z+3*w+t*2)));C=lin('5c120d')*np.ones((m,n,3))*(1+.30*wn(u,seed+5,.9))[...,None];at=[.62,.60,.12,0]
    else:C=lin('d9791a')*np.ones((m,n,3));at=[.72,.95,.25,0]
    d={'감':.16,'사과':.36,'배':.20,'귤':.12}.get(kind,0);X=u*r[...,None]*(1,1,h);X[...,2]-=d*np.exp(-(S/.26)**2)*(Z>0)-d*.6*np.exp(-(S/.22)**2)*(Z<0)
    b=Bag();b.grid(X,C,at,u=X*.05,wrap=True);top=h-d
    if kind=='감':
        for i in range(4):
            s=np.linspace(0,1,7)[:,None];q=np.linspace(-1,1,7)[None];a=i*pi/2+ph/4;L=.62*s;W=.30*np.sin(pi*np.clip(s*.92+.08,0,1))**.7*q;Y=np.stack([L*cos(a)-W*sin(a),L*sin(a)+W*cos(a),top+.055+.12*s*s+.05*q*q+.02*np.sin(9*s+i)-.30*s**3*.25],-1);b.grid(Y,lin('6a6230')*(1-.35*s[...,None]),(.15,.6,0,0));b.grid(Y-(0,0,.02),'4a4420',(.1,.6,0,0),flip=True)
        tube(b,[(0,0,top),(.01,0,top+.10),(.03,.01,top+.17)],[.075,.06,.07],'4a3a20',(.1,.6,0,0),m=8)
    if kind in('사과','배'):tube(b,[(0,0,top-.03),(.02,0,top+.16),(.07,.02,top+.36)],[.040,.030,.045],'4a3018',(.1,.6,0,0),m=8)
    if kind=='귤':_c(q:=orbs(8,4),'5f6a26',(.2,.6,0,0));b.put(q,(0,0,top+.01),np.diag((.13,.13,.05))[None])
    return b
def hash_(s):return sum(ord(c)*(i+1) for i,c in enumerate(s))%997
def flower(f,x,y,z,k,seed):
    """상화: 종이로 접은 꽃"""
    g=R3(seed);tube(f,[(x,y,z-.02),(x+.002,y,z+.05),(x,y+.002,z+.105)],.0032,'4c6a30',(.1,.3,0,0),m=7);c=('c8324e','f0c8d2','e2a92c')[k%3]
    for j,(n,L,tl) in enumerate(((7,.036,.25),(6,.028,.70),(5,.019,1.10))):
        for i in range(n):
            s=np.linspace(0,1,8)[:,None];q=np.linspace(-1,1,7)[None];W=.60*L*np.sin(pi*np.clip(.12+.80*s,0,1))**.8*q;rr=L*s*cos(tl);zz=L*s*sin(tl)+.18*L*s*s+.10*L*q*q*s+.03*L*np.sin(q*6+i)*s;X=np.stack([rr*np.ones_like(q),W,zz*np.ones_like(q)],-1);b=Bag();C=lin(c)*(.72+.42*s[...,None]);b.grid(X,C,(.1,.3,.35,0));b.grid(X-(0,0,.0006),C,(.1,.3,.35,0),flip=True);f.put(b,(x,y,z+.105+.002*j),rz(i*tau/n+.5*j+g.uniform(-.1,.1)))
    f.put(_c(orbs(6,4),'e0a828',(.2,.8,0,0)),np.c_[x+g.normal(0,.0035,14),y+g.normal(0,.0035,14),z+.118+g.uniform(0,.005,14)],None,.0022)
def goim(f,yg,x,y,z,k,h,r,seed):
    """고임: 과일과 떡, 한과를 층층이 괴어 올린 굽 높은 놋접시"""
    g=R3(seed);lathe(yg,A([(0,.02),(.58,0),(.66,0),(.67,.04),(.60,.08),(.42,.15),(.31,.27),(.30,.36),(.36,.44),(.62,.51),(1.06,.565),(1.17,.60),(1.20,.635),(1.18,.665),(1.12,.655),(1.0,.63),(0,.62)])*r,'c79a3c',n=112,o=(x,y,z),r=.05*r,st=.10*r,lob=lambda t,R,Z:1+.004*np.sin(2*t+seed));z+=.635*r;zz=z;j=0
    T=lambda a,R:np.c_[x+R*np.cos(a),y+R*np.sin(a)]
    if k in('감','사과','배','밤','대추','귤'):
        e={'감':.043,'사과':.050,'배':.054,'밤':.025,'대추':.0235,'귤':.040}[k];hh={'감':.80,'사과':.88,'배':.92,'밤':.84,'대추':.74,'귤':.82}[k];pc=[fruit(k,s) for s in range(4)];cr={'감':'8a3a0c','사과':'5c1210','배':'6a4a24','밤':'2a140a','대추':'34100a','귤':'8a4a10'}[k]
        while zz<z+h:
            Rm=r-.0045*j*(e/.043);m=max(1,int(tau*(Rm-.004)/(2.02*e)));a=tau*(np.arange(m)+.5*(j%2))/m+g.normal(0,.02,m);Rr=Rm-e*.30+g.normal(0,.0012,m);v=np.arange(m)%4;v=g.permutation(v)
            lathe(f,[(max(.008,Rm-e*1.0),zz-z),(max(.008,Rm-e*1.0),zz-z+e*1.5)],cr,(.1,.5,0,0),n=24,o=(x,y,z),st=.05)
            for q in range(4):
                i=np.flatnonzero(v==q)
                if len(i):
                    if k=='대추':Q=rz(a[i]+pi/2+g.normal(0,.18,len(i)))@rx(g.uniform(0,6,len(i)))@np.diag((1.,.74,1.0))
                    elif k=='밤':Q=rz(a[i])@ry(pi/2*.62+g.normal(0,.15,len(i)))@rz(g.uniform(0,6,len(i)))
                    else:Q=rz(a[i])@ry(.30+g.normal(0,.13,len(i)))@rz(g.uniform(0,6,len(i)))
                    f.put(pc[q],np.c_[T(a[i],Rr[i]),zz+e*hh+g.normal(0,.0008,len(i))],Q,e*g.uniform(.96,1.03,len(i)),g.uniform(.82,1.12,(len(i),1))*np.ones(3))
            zz+=e*hh*1.70;j+=1
        for i in range(3):a=i*tau/3+.3;f.put(pc[i],(x+e*.96*cos(a),y+e*.96*sin(a),zz+e*hh*.80),rz(a)@ry(.2)@rz(g.uniform(0,6)),e)
        flower(f,x,y,zz+e*hh*1.5,seed,seed);return
    PAL={'오색':('efe6d2','cf6f80','d8ac34','6f8f3c','8d6aa0'),'다식':('dcb45a','4f6b38','24201e','c97a80','e6dcc2'),'떡':('efe9da','8fa85e','dda0a8'),'약과':('6e3512','7c3f16','5e2b0e')}[k]
    if k=='오색':w,d,H,m=.0505,.046,.0265,int(tau*(r-.012)/.0535);pc=[rbox(w,d,H,(1,1,1),(.12,1.,.10,1.),e=.42,a=9,m=24,dis=lambda X,s=s:.0016*wn(X,s,75.)) for s in range(5)];R=r-.020
    elif k=='떡':w,d,H,m=.049,.046,.0235,int(tau*(r-.012)/.0525);pc=[rbox(w,d,H,(1,1,1),(.50,.30,.60,0),e=.50,a=9,m=24,dis=lambda X,s=s:.0010*wn(X,s,28.)) for s in range(5)];R=r-.020
    elif k=='다식':
        H,m=.0145,int(tau*(r-.004)/.0385);R=r-.013;pc=[]
        for s in range(5):b=Bag();e=.0182;lathe(b,[(0,-.0070),(e*.93,-.0070),(e,-.0052),(e,.0048),(e*.92,.0066),(e*.80,.0066),(e*.76,.0052),(e*.42,.0052),(e*.36,.0068),(0,.0070)],(1,1,1),(.10,.55,.10,0),n=40,r=.0011,st=.004,lob=lambda t,R_,Z:1+.012*np.cos(16*t)+.008*np.sin(3*t+s));pc.append(b)
    else:
        H,m=.0185,int(tau*(r-.010)/.0550);R=r-.020;pc=[]
        for s in range(5):b=Bag();e=.0262;lathe(b,[(0,-.0088),(e*.90,-.0088),(e,-.0045),(e,.0040),(e*.90,.0082),(e*.72,.0074),(e*.60,.0056),(e*.30,.0060),(e*.16,.0040),(0,.0036)],(1,1,1),(.98,.45,.25,0),n=64,r=.0025,st=.004,lob=lambda t,R_,Z:1-.085*np.abs(np.sin(4*t))**.0*0-.10*np.abs(np.cos(4*t))**6);pc.append(b)
    n=max(3,int(h/H));lathe(f,[(R-.018,0),(R-.018,n*H-.003),(0,n*H-.003)],lin(PAL[0])*.5,(.1,.5,.1,0),n=48,o=(x,y,z),st=.05)
    for j in range(n):
        a=tau*(np.arange(m)+(.5*(j%2) if k!='다식' else 0))/m+g.normal(0,.012,m);i=np.arange(m);ci={'오색':(i+j)%5,'다식':(i//2+j//3)%5,'떡':np.full(m,(j//2)%3),'약과':g.integers(0,3,m)}[k];Q=rz(a+pi/2+g.normal(0,.045,m))@rx(g.normal(0,.025,m));T_=np.c_[T(a,R+g.normal(0,.0010,m)),np.full(m,z+(j+.5)*H)];v=g.integers(0,5,m)
        for q in range(5):
            s=v==q
            if s.any():f.put(pc[q],T_[s],Q[s],1.,A([lin(PAL[c]) for c in ci[s]])*g.uniform(.90,1.08,(s.sum(),1)))
        if k=='약과':f.put(_c(orbs(6,4),'e8d4a0',(.5,.3,.3,0)),np.c_[T(a,R+.012),np.full(m,z+(j+.95)*H)],np.diag((.0040,.0022,.0016))[None]) if j==n-1 else None
    zz=z+n*H
    for q,(ra,mm) in enumerate(((R*.52,7),(0,1))):
        a=tau*np.arange(mm)/mm+.3;f.put(pc[q],np.c_[T(a,ra),np.full(mm,zz+H*(.45+.75*q))],rz(a+pi/2)@rx(g.normal(0,.10,mm)),1.,A([lin(PAL[(i+q)%len(PAL)]) for i in range(mm)]))
    flower(f,x,y,zz+H*1.6,seed,seed)
def saeng(f,yg,cl):
    """생물방 고임상"""
    x,y,z=109.6,424.2,.415;zt=z+.432;KD=('오색','대추','약과','감','다식','사과','떡','밤','오색','배')
    for i in range(10):goim(f,yg,x-1.80+.40*i,y+.36,zt+.002,KD[i],.42-.05*(i%2),.125,100+i)
    for i in range(8):goim(f,yg,x-1.60+.46*i,y-.06,zt+.002,('약과','귤','다식','대추','오색','밤','떡','감')[i],.22,.112,120+i)
    # 상보: 앞자락이 상 아래로 드리운다
    s=np.linspace(-2.03,2.03,220);v=np.r_[np.linspace(.55,-.375,60),np.linspace(-.385,-.402,6),np.full(18,-.408)];hz=np.r_[np.zeros(60),-.012*np.linspace(0,1,6)**2,-.012-np.linspace(.010,.17,18)];S,Vv=np.meshgrid(s,v);Z=np.broadcast_to(hz[:,None],S.shape);dr=np.clip(-Z/.18,0,1);N=wn(np.stack([S,Vv,0*S],-1),6,1.1);X=np.stack([x+S+.004*dr*np.sin(S*23),y+.12+Vv-.030*dr*(.5+.5*np.sin(S*17+2*np.sin(S*3)))-.004,zt+Z+.0012*N+.0014*np.exp(-((S*2.2)%1-.5)**2/.0004)*(dr<.02)],-1);cl.grid(X,lin('234a78')*(1+.05*N)[...,None],(.45,.9,.0,0),u=np.stack([S,Vv+Z,0*S],-1),flip=True)
    for i in range(3):cushion(cl,x+.2+i*.62,y-.76,z+.002,.54,.52,.075,('a8222c','2c5a40','38618a')[i],('c99a35','d9bf72','d8a4ac')[i])
# ── 부뚜막 ──────────────────────────────────────────────
def pots(ir,f,cy,wd):
    sx,sy=113.4,400.04;z0=G+.70-.055
    for i in(-1,0,1):
        x=sx+i*1.24;o=(x,sy,z0);bump=lambda X,s=i:.0016*wn(X,20+s,5.)+.0007*wn(X,30+s,24.)
        lathe(ir,[(0,-.27),(.22,-.24),(.35,-.10),(.404,0),(.414,.022),(.468,.026),(.506,.030),(.514,.040),(.506,.051),(.468,.054),(.430,.060),(.419,.078),(.416,.136),(.421,.150),(.413,.158),(.402,.150),(.398,.09),(.386,0),(.33,-.10),(0,-.2)],'2b2b2c',n=160,o=o,r=.008,st=.02,dis=bump,lob=lambda t,R,Z,i=i:1+.0035*np.sin(2*t+i)+.0025*np.sin(3*t+2*i))
        lathe(cy,[(.395,-.02),(.60,-.02),(.585,.004),(.55,.020),(.50,.026),(.45,.024),(.42,.016)],lambda R,Z,t:lin('9a8468')*(1-.62*_s(.56-R,0,.14))[...,None],(0,1,0,0),n=140,o=(x,sy,G+.655),r=.012,st=.012,dis=lambda X,s=i:.0085*wn(X,50+s,2.6)+.003*wn(X,60+s,9.))
        if i:lathe(ir,[(.425,.146),(.437,.150),(.441,.160),(.434,.171),(.404,.190),(.372,.206),(.366,.206),(.360,.212),(.300,.234),(.294,.233),(.288,.239),(.20,.262),(.10,.276),(.056,.281),(.046,.290),(.040,.306),(.045,.322),(.060,.334),(.064,.345),(.055,.355),(.03,.359),(0,.360)],'2b2b2c',n=160,o=o,r=.006,st=.012,dis=lambda X,s=i:.0022*wn(X,40+s,4.)+.0009*wn(X,44+s,22.))
    # 가운데 솥: 끓는 떡국
    g=R3(77);x,z=sx,z0+.098;t=np.linspace(0,tau,97)[:-1];s=np.linspace(1,0,40)[:,None];P=np.stack([.3985*s*np.cos(t),.3985*s*np.sin(t),0*s*t],-1);P[...,2]=.0022*wn(P,8,7.)+.0012*wn(P,9,19.);f.grid(P+A((x,sy,z)),lin('d2c3a0')*(1+.10*wn(P,10,4.))[...,None],(1.02,.12,.45,0),wrap=True)
    n=95;q=.375*np.sqrt(g.random(n));a=g.uniform(0,tau,n);pc=rbox(.046,.028,.0065,'f3eee0',(.72,.12,.55,0),e=.72,a=9,m=26);f.put(pc,np.c_[x+q*np.cos(a),sy+q*np.sin(a),z+g.uniform(-.0008,.0030,n)],rz(g.uniform(0,6,n))@rx(g.normal(0,.13,n))@ry(g.normal(0,.10,n)),g.uniform(.85,1.12,n))
    for k in range(6):   # 만두
        a=k*tau/6+.4;q=.17+.10*(k%2);u=np.linspace(0,pi,20);v=np.linspace(0,tau,15)[:-1];U,W=np.meshgrid(u,v,indexing='ij');rr=.021*np.sin(U)**.6;b=Bag();X=np.stack([.040*np.cos(U),(.016+rr*np.cos(W)*.9)*np.sin(U)**.35*1.0-.012,rr*np.sin(W)*.75+.004],-1);X[...,1]+=.004*np.sin(U*13)*(np.cos(W)>.6);b.grid(X,'efe4cb',(.80,.35,.60,0),wrap=True);f.put(b,(x+q*cos(a),sy+q*sin(a),z+.006),rz(g.uniform(0,6)))
    for k in range(46):q=.33*g.random()**.5;a=g.uniform(0,tau);b=rbox(.034,.0036,.0018,('d9a52c','e6c050','5a2f18')[k%3],(.7,.3,.3,0),e=.5,a=5,m=12);f.put(b,(x+q*cos(a),sy+q*sin(a),z+.0062),rz(g.uniform(0,6)))
    scallion(f,x,sy,z+.0055,.34,90,g);n=130;q=np.where(g.random(n)<.6,g.uniform(.33,.392,n),.36*np.sqrt(g.random(n)));a=g.uniform(0,tau,n);f.put(_c(orbs(10,6),'e6dcc2',(1.05,0,.5,0)),np.c_[x+q*np.cos(a),sy+q*np.sin(a),np.full(n,z)],None,g.uniform(.0022,.0078,n))
    s=np.linspace(0,1,24);P=np.c_[x+.10+.50*s,sy-.12+.20*s,z+.002+.205*s];tube(wd,P,.0125-.002*s,'8a6238',(.25,.3,0,0),m=12,dis=lambda L:.0008*wn(L,3,9.));lathe(b:=Bag(),[(0,-.018),(.030,-.014),(.046,.004),(.050,.016),(.045,.017),(.030,.0),(0,-.006)],'8a6238',(.25,.3,0,0),n=40,r=.006,st=.006);wd.put(b,(x+.080,sy-.128,z+.006),rz(.38)@ry(-.25))
def log(L,r,kind,seed,bark='56402e',core='c79a66'):
    """장작 하나: x축을 따라 누운다. 통나무, 반쪽, 네 쪽"""
    g=R3(seed);sp={'통':tau,'반':pi,'쪽':pi*.56}[kind];n=44;k=np.linspace(-sp/2,sp/2,n if kind=='통' else 26,endpoint=kind!='통');arc=np.c_[np.cos(k),np.sin(k)];bk=np.ones(len(arc))
    if kind!='통':a,b=arc[-1],arc[0];t=np.linspace(0,1,10)[1:-1,None];c=np.zeros(2) if kind=='쪽' else (a+b)/2;cut=np.r_[a+(c-a)*t,[c],c+(b-c)*t];arc=np.r_[arc,cut];bk=np.r_[bk,np.zeros(len(cut))]
    cen=arc.mean(0);arc=(arc-cen)*r;s=np.linspace(0,1,18);m=len(arc);X=np.zeros((18,m,3));X[...,0]=(s[:,None]-.5)*L;ax=np.c_[.012*np.sin(s*3+g.uniform(0,6)),.010*np.sin(s*4+g.uniform(0,6))]*L/.8;X[...,1:]=arc[None]*(1+.05*np.sin(s*5+seed))[:,None,None]+ax[:,None];nn=arc/np.linalg.norm(arc,axis=1)[:,None];w=wn(np.stack([X[...,0]*.35,X[...,1],X[...,2]],-1),seed,14.);X[...,1:]+=nn[None]*(w*(.0045*bk+.0028*(1-bk)))[...,None]
    C=np.where(bk[:,None]>.5,lin(bark),lin(core))[None]*(1+.20*w)[...,None];at=np.zeros((18,m,4));at[...,1]=np.where(bk>.5,1.,.5);b=Bag();b.grid(X,C,at,u=X,wrap=True)
    for e in(0,-1):   # 마구리: 나이테
        q=np.linspace(1,0,15)[:,None,None];E=X[e][None];cc=np.r_[E[0,:,0].mean(),(ax[e]+(0 if kind=='통' else 1)*(-cen*r))];E=cc+(E-cc)*q;E[...,0]=X[e][None,:,0]+.0022*wn(E,seed+2,22.);R=np.linalg.norm((E-cc)[...,1:],axis=-1);C=lin('d2aa74')*(.80+.20*np.sin(R*tau/.0085+1.5*wn(E,seed+4,9.)))[...,None];C[0]=lin(bark);b.grid(E,C,(0,.4,0,0),u=E[...,[1,0,2]],wrap=True,flip=e==0)
    return b
def firewood(wd):
    g=R3(91);sx,sy=113.4,400.04;K=[log(.62,.034,('통','쪽','반')[i%3],200+i) for i in range(6)]
    for i in(-1,0,1):
        for k in range(6):
            x=sx+i*1.24;p=A([x+g.uniform(-.12,.12),sy-.92+g.uniform(-.06,.05),G+.055+.034*(k//2)]);q=A([x+g.uniform(-.08,.08),sy-.32,G+.10+.030*k]);d=q-p;L=np.linalg.norm(d);wd.put(K[(k+i)%6],(p+q)/2,rz(math.atan2(d[1],d[0]))@ry(-math.asin(d[2]/L))@rx(g.uniform(0,6)),L/.62)
    Q=[log(.86,.088,('쪽','반','쪽','통','쪽','반')[i%6],220+i,bark=('56402e','4c3a2c','64503c')[i%3],core=('c79a66','b98652','d2a874')[i%3]) for i in range(12)]
    for j in range(7):
        n=9-j%2;x=116.98+.085*(j%2)
        for i in range(n):wd.put(Q[g.integers(0,12)],(x+.17*i+g.uniform(-.010,.010),400.43+g.uniform(-.035,.035),G+.075+j*.128+g.uniform(-.004,.004)),rz(pi/2+pi*g.integers(0,2)+g.normal(0,.025))@rx(g.uniform(0,6)),g.uniform(.92,1.06))
def pole(wd,p,q,r0,r1=None,c='8a6440',seed=0,bend=.012,m=18):
    """손질한 통나무: 조금 휘고 옹이가 있다"""
    p,q=A(p,float),A(q,float);L=np.linalg.norm(q-p);n=max(8,int(L/.07));s=np.linspace(0,1,n);d=(q-p)/L;u=np.cross(d,(0.3,1,.2));u/=np.linalg.norm(u);v=np.cross(d,u);P=p+(q-p)*s[:,None]+(u*np.sin(pi*s+0)[:,None]*np.sin(s*5+seed)[:,None]+v*(np.sin(pi*s)*np.cos(s*7+seed))[:,None])*bend*L*.6;g=R3(seed);r=r0+((r0*.86 if r1 is None else r1)-r0)*s
    for _ in range(int(L*1.6)):r=r*(1+.10*np.exp(-((s-g.random())*L/.045)**2))
    tube(wd,P,r,lin(c)*g.uniform(.88,1.10),(.12,.62,0,0),m=m,up=(.2,.3,1),dis=lambda L_:.0014*wn(L_*(.4,1,1),seed,11.))
def lash(wd,x,ax,r,n=5,c='c2a565',w=.010,seed=0):
    """새끼줄로 묶은 자리"""
    ax=A(ax,float);ax/=np.linalg.norm(ax);u=np.cross(ax,(.1,.2,1));u/=np.linalg.norm(u);v=np.cross(ax,u);t=np.linspace(0,n*tau,n*22);P=A(x)+ax*((t/(n*tau)-.5)*n*w*1.55)[:,None]+(u*np.cos(t)[:,None]+v*np.sin(t)[:,None])*(r+w*.5);tube(wd,P,w*(.5+.05*np.sin(t*9)),c,(0,.9,0,0),m=8,dis=lambda L:.0011*np.sin(L[...,0]*520+np.arctan2(L[...,2],L[...,1])*2))
# ── 곶감 ────────────────────────────────────────────────
def gotgam(seed):
    """곶감: 쪼그라들며 주름진 살, 하얗게 핀 분, 마른 꼭지"""
    g=R3(seed);m,n=30,46;p=np.linspace(-pi/2,pi/2,m)[:,None];t=np.linspace(0,tau,n+1)[:-1][None];S=np.cos(p);Z=np.sin(p);u=np.stack([S*np.cos(t),S*np.sin(t),Z*np.ones_like(t)],-1);k=g.integers(6,9);ph=g.uniform(0,6);w=wn(u*(1.,1.,.35),seed,1.0);fold=np.abs(np.sin(k*.5*t+ph+1.6*w+.9*Z))**.55;r=.040*(1-.15*(1-fold)*S-.035*np.abs(np.sin(k*1.5*t+3*w))+.07*w);h=.052*(1+.12*g.normal());X=u*np.stack([r,r,np.ones_like(r)*h],-1);X[...,:2]*=(1+.16*_s(Z,-.2,.8)-.26*_s(-Z,.2,1.))[...,None];X[...,0]+=.006*Z*g.normal();X[...,2]-=.012*np.exp(-(S/.30)**2)*(Z>0)
    c=lin(('8e3a10','7a2c0c','9c4614','66260c')[seed%4]);pw=np.clip(.10+.22*_s(wn(u*1.7,seed+7,1.4)+.3*fold,-.4,.9)+.10*_s(-Z,.2,1.),0,.40)*g.uniform(.3,1.15);C=c*(1-.50*(1-fold))[...,None]*(1-pw)[...,None]+lin('d8bfa2')*pw[...,None];at=np.zeros((m,n,4));at[...,0]=.62*(1-1.2*pw);at[...,1]=.55;at[...,2]=.30;b=Bag();b.grid(X,C,np.clip(at,0,1),wrap=True);top=h-.012
    for i in range(4):s=np.linspace(0,1,7)[:,None];q=np.linspace(-1,1,6)[None];a=i*pi/2+ph;L=.026*s;W=.012*np.sin(pi*np.clip(.1+.85*s,0,1))**.7*q;Y=np.stack([L*cos(a)-W*sin(a),L*sin(a)+W*cos(a),top+.004+.007*s*s+.002*np.sin(q*4+i)],-1);b.grid(Y,'5a4a2a',(.05,.8,0,0));b.grid(Y-(0,0,.0012),'4a3c22',(.05,.8,0,0),flip=True)
    tube(b,[(0,0,top-.002),(0,0,top+.014),(.003,0,top+.024)],[.0038,.0030,.0040],'4a3822',(0,.8,0,0),m=8);return b
def racks(f,wd):
    g=R3(55);K=[gotgam(s) for s in range(14)];Y=388.9;W=1.5
    for q,X0 in enumerate((101.4,105.2,124.0,127.8,72.6,76.4)):
        for e in(-1,1):
            for v in(-1,1):pole(wd,(X0+e*W,Y+v*.40,G-.02),(X0+e*W,Y-v*.055,2.46),.043,.034,('8a6440','7c5836')[v>0],q*10+e+v*2)
            lash(wd,(X0+e*W,Y,2.31),(1,0,0),.074,6,seed=q)
        pole(wd,(X0-W-.28,Y,2.315),(X0+W+.28,Y,2.315),.046,.040,'94703f',q+70,.006);pole(wd,(X0-W-.06,Y-.17,1.36),(X0+W+.06,Y-.17,1.36),.027,.023,'94703f',q+80,.006)
        for i in range(9):
            x=X0-W+.30+i*(2*W-.6)/8;n=6 if i%2 else 7
            for k in range(n):f.put(K[g.integers(0,14)],(x+g.uniform(-.010,.010),Y+g.uniform(-.010,.010),2.082-k*.128+g.uniform(-.008,.008)),rz(g.uniform(0,6))@rx(g.normal(0,.16)),g.uniform(.92,1.10),g.uniform(.80,1.14)*np.ones((1,3)))
# ── 고추 채반 ───────────────────────────────────────────
def chaeban():
    """채반: 대오리를 두 올씩 건너 엮은 바닥, 두 겹 테, 칡 껍질로 감아 묶은 자리. 반지름 .6"""
    b=Bag();g=R3(17);R=.592;pt=.0128;w=.0058;n=int(2*R/pt);c0=[lin(k) for k in('b98f50','c49c5c','a87c40','cda868','96703a')]
    for d in(0,1):
        for i in range(n):
            y=-R+pt*(i+.5);H=math.sqrt(max(0,R*R-y*y))
            if H<.02:continue
            x=np.arange(-n,n+1)*pt/2;x=x[np.abs(x)<H];x=np.r_[-H,x,H];j=np.floor((x+R)/pt);ph=((j+(i if d==0 else i+2)) if d==0 else (i-j))%4 if False else ((j+i)%4 if d==0 else (i+j)%4);up=(ph<2) if d==0 else (ph>=2);z=np.where(up,1.,-1.)*.0021;z=np.convolve(np.r_[z[0],z,z[-1]],(.25,.5,.25),'valid');z+=-.013*(1-(x*x+y*y)/R**2)
            q=A((-1,-.72,0,.72,1.))*w*g.uniform(.90,1.06);cr=A((-.0011,.0002,.0007,.0002,-.0011));yy=y+.0006*np.sin(x*9+i)+g.normal(0,.0004);P=np.stack([np.broadcast_to(x[:,None],(len(x),5)),yy[:,None]+q[None],z[:,None]+cr[None]],-1);U=np.stack([P[...,0]+i*.31,P[...,1]*2.5+d*3.,0*P[...,2]],-1);P=P if d==0 else P[...,[1,0,2]]
            C=c0[g.integers(0,5)]*g.uniform(.84,1.12);b.grid(P,C*np.where(np.abs(np.linspace(-1,1,5))>.9,.62,1.)[None,:,None],(.42,.75,0,0),u=U,flip=d==0);b.grid(P-(0,0,.0016),C*.6,(.3,.7,0,0),u=U,flip=d==1)
    t=np.linspace(0,tau,181)[:-1]
    for rr,zz,rad,fl,c in((.604,.017,.0060,3.6,'a87c40'),(.586,.019,.0045,3.9,'b98f50'),(.595,.0415,.0070,.62,'94703a')):tube(b,np.c_[rr*np.cos(t),rr*np.sin(t),zz+.0010*np.sin(t*5+rr*90)],rad,c,(.40,.75,0,0),m=16,flat=fl,sq=3.,closed=True)
    s=np.linspace(0,tau,23)[:-1]
    for i in range(46):
        a=i*tau/46+g.normal(0,.008);sk=.010*np.sin(s)
        for e in(-.0030,.0030):P=np.stack([(.595+.0165*np.cos(s))*np.cos(a+(sk+e)/.6),(.595+.0165*np.cos(s))*np.sin(a+(sk+e)/.6),.020+.0275*np.sin(s)],-1);tube(b,P,.0026,'5f4526',(.1,.8,0,0),m=7,closed=True)
    return b
def pepper(seed):
    """마른 고추 하나: 길이 1, 원점은 가운데 밑"""
    g=R3(seed);s=np.linspace(0,1,24);k=g.uniform(.25,1.1)*g.choice((-1,1));th=(s-.4)*k+.35*g.normal()*(s-.5)**2;P=np.c_[np.cumsum(np.cos(th)),np.cumsum(np.sin(th)),.10*np.sin(s*pi*g.uniform(.8,1.6))*g.uniform(-.4,1)]/24;P[:,2]*=1;P-=P.mean(0)
    r=np.interp(s,(0,.05,.16,.45,.80,.95,1),(.050,.074,.083,.070,.040,.016,.003))*g.uniform(.88,1.12);ph=g.uniform(0,6);b=Bag();w=lambda L:-.018*np.abs(np.sin(1.5*np.arctan2(L[...,2],L[...,1])+ph+5*L[...,0]))**.7*np.hypot(L[...,1],L[...,2])/.07+.010*wn(L,seed,4.5);c=lin(('7c0f0b','96140d','66100c','a51d10','5a0c0a')[seed%5]);C=c*(1+.25*np.sin(s*7+ph))[:,None]*np.ones(3);C=np.r_[C[:1],C[:1],C,C[-1:],C[-1:]]
    tube(b,P,r,C,(.60,.42,.14,0),m=18,flat=g.uniform(.62,.85),dis=w);d=P[0]-P[1];d/=np.linalg.norm(d);q=P[0]
    tube(b,[q-d*.045,q-d*.01,q+d*.025,q+d*.05],[.079,.074,.050,.020],'6b5c30',(.15,.6,0,0),m=14,dis=lambda L:.010*np.sin(5*np.arctan2(L[...,2],L[...,1])));e=A((-d[1],d[0],.4))*g.uniform(-.10,.10);tube(b,[q+d*.04,q+d*.12+e*.3,q+d*.20+e],[.016,.013,.017],'74643a',(.1,.6,0,0),m=8);return b,P,float(r.max())
def trays(f,mk):
    """채반마다 고추를 한 개씩 떨어뜨리듯 놓는다: 밑에 깔린 것 위에 얹힌다"""
    K=[pepper(s) for s in range(24)];out=[]
    for q,(x,y,R,k) in enumerate(((-86.6,623.0,.66,0),(-85.2,621.9,.60,0),(-84.9,625.0,.62,1),(-83.6,623.2,.56,0),(-87.6,644.6,.60,0))):
        g=R3(300+q);z=G+.435;S=R/.6;out.append((x,y,z,S));cs=.006;N=int(2*.75/cs);H=np.full((N,N),-1.);ii=(np.arange(N)+.5)*cs-.75;XX,YY=np.meshgrid(ii,ii,indexing='ij');H=-.013*S*(1-np.minimum(1,(XX**2+YY**2)/R**2))+.0030
        for i in range(int((300 if k==0 else 260)*(R/.6)**2)):
            a=g.uniform(0,tau);rr=R*.80*g.random()**.52
            if k==0:
                b,P,rm=K[g.integers(0,24)];L=g.uniform(.095,.140);fl=.70;rad=np.interp(np.linspace(0,1,24),(0,.16,.45,.8,1),(.05,.080,.070,.040,.004))*L*fl
            else:L=g.uniform(.055,.085);n=14;s=np.linspace(0,1,n);kk=g.uniform(-2.5,2.5);P=np.c_[np.cumsum(np.cos(kk*s)),np.cumsum(np.sin(kk*s)),.25*np.sin(s*6+i)]/n;P-=P.mean(0);b=Bag();w_=g.uniform(.055,.085);tube(b,P,w_,lin(('e6d6ae','d8c394','efe4c8')[i%3])*g.uniform(.85,1.05),(.25,.7,.35,0),m=10,sq=4,flat=.8,dis=lambda X:.012*wn(X,i,5.));rad=np.full(n,w_*L*.8)
            best=None
            for _ in range(14):
                a=g.uniform(0,tau);rr=R*.93*g.random()**.5;Q=rz(g.uniform(0,tau))[0];W=(P@Q.T)*L;c=A((rr*cos(a),rr*sin(a)));d=np.hypot(W[:,0]+c[0],W[:,1]+c[1]).max()
                if d>R*.945:c*=max(0,(R*.945-(d-np.hypot(*c))))/max(1e-6,np.hypot(*c))
                j=np.clip(((W[:,:2]+c+.75)/cs).astype(int),0,N-1);need=H[j[:,0],j[:,1]]+rad-W[:,2];n2=len(need)//2;tl=np.clip(need[n2:].max()-need[:n2].max(),-.045,.045);s=np.linspace(-1,1,len(need));base=(need-tl*s/2).max();gap=(base+tl*s/2-need).mean()   # 밑이 떠 있는 만큼
                if best is None or base+1.6*gap<best[0]:best=(base+1.6*gap,Q,W,c,j,tl,s,base)
            _,Q,W,c,j,tl,s,base=best;base-=.0016;zz=base+tl*s/2;dv=W[-1]-W[0];ang=math.atan2(tl,np.linalg.norm(dv[:2])+1e-6);ax=A((-dv[1],dv[0],0.));ax/=np.linalg.norm(ax)+1e-9;ca,sa=cos(-ang),sin(-ang);Kx=A([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);Rt=np.eye(3)+sa*Kx+(1-ca)*Kx@Kx
            f.put(b,(x+c[0],y+c[1],z+base),(Rt@Q)[None],L);top=W[:,2]+zz+rad*.72
            for u in(-1,0,1):
                for v in(-1,0,1):J=np.clip(j+(u,v),0,N-1);np.maximum.at(H,(J[:,0],J[:,1]),top-.0012*(abs(u)+abs(v)))
        for i in range(4):t=i*pi/2+.5;pole(mk,(x+R*.76*cos(t),y+R*.76*sin(t),G-.01),(x+R*.60*cos(t),y+R*.60*sin(t),z-.024),.021,.018,'7a5a38',q*7+i)
        for i in range(2):t=i*pi/2+.5;pole(mk,(x-R*.93*cos(t),y-R*.93*sin(t),z-.024-.016*i),(x+R*.93*cos(t),y+R*.93*sin(t),z-.024-.016*i),.016,.015,'8a6840',q*9+i,.004)
    return out
# ── 물감 독, 비단, 바느질 ───────────────────────────────
def vats(on,f,wd):
    for q,((x,y),c) in enumerate(zip(((17.0,489.6),(18.5,489.0),(16.6,491.2)),('2f5a9a','b8303c','e0ac3a'))):
        cc=lin(c)*.75;br=lin(('5a3a28','4b2f22','5e4030')[q]);S=[.030*sin(3*k+q) for k in range(4)]
        def col(R,Z,t):   # 전을 넘어 흘러내린 물감
            d=.10+.10*(np.sin(3*t+q)+np.sin(7*t+2*q)*.7+np.sin(13*t+q*3)*.6);k=_s(Z-(.775-np.clip(d,.012,.4)),-.004,.012)*(R>.28);k=np.where(R<.292,1.,k)*(Z>.40);return br*(1-.80*k)[...,None]+cc*(.80*k)[...,None]
        lathe(on,[(0,0),(.232,0),(.246,.010),(.292,.12),(.342,.27),(.366,.41),(.362,.52),(.366,.527),(.364,.540),(.352,.552),(.325,.635),(.306,.690),(.303,.715),(.322,.732),(.337,.750),(.335,.770),(.318,.779),(.299,.770),(.291,.745),(.293,.70),(.300,.64)],col,(.3,.4,0,0),n=144,o=(x,y,G),r=.014,st=.014,lob=lambda t,R,Z,q=q:1+.007*np.sin(2*t+q)+.004*np.sin(5*t+2*q),dis=lambda X,q=q:.0016*wn(X,70+q,4.))
        t=np.linspace(0,tau,97)[:-1];s=np.linspace(1,0,16)[:,None];P=np.stack([.299*s*np.cos(t),.299*s*np.sin(t),0*s*t],-1);P[...,2]=.0012*wn(P,q,6.);f.grid(P+A((x,y,G+.722)),lin(c)*.22*(1+.3*wn(P,q+4,3.))[...,None],(1.08,0,0,0),wrap=True)
        a=.8+2.1*q;s=np.linspace(0,1,20)[:,None];tube(wd,A((x-.10*cos(a),y-.10*sin(a),G+.45))+A((.52*cos(a),.52*sin(a),.78))*s,.0135,(1-_s(1-s,.55,.75))*lin('96744a')*np.ones(3)+_s(1-s,.55,.75)*cc if False else '96744a',(.1,.6,0,0),m=12,dis=lambda L:.001*wn(L,3,9.))
SILK=('a8343a','35588c','cf9f3e','4a8a62','6e4a88','cc7484','3c8090','e8dcc2')
def silk(cl,wd,rp,x,y,a,L,seed,H=2.75):
    """장대에 걸어 말리는 비단. 자리와 색, 길이는 v45와 같다"""
    rs=random.Random(seed);d=A((cos(a),sin(a),0.));n_=A((-d[1],d[0],0.));o=A((x,y,0.));z=A((0,0,1.))
    for e in(-1,1):
        t=o+d*(e*L/2)+z*H
        for k,(v,u) in enumerate(((-.75,.12),(.75,.12),(0,.62))):q=o+d*(e*(L/2+u))+n_*v;pole(wd,q-(0,0,.02),t+(t-q)*.10,.042,.032,('7c5434','8a6240','6e4a2e')[k],seed*10+k+(3 if e>0 else 0),.008,14)
        lash(rp,t-(0,0,.02),(0,0,1),.078,6,seed=seed)
    pole(wd,o-d*(L/2+.35)+z*H,o+d*(L/2+.35)+z*H,.036,.033,'a07c4a',seed+90,.0025,14);m=int(L/.92)
    for i in range(m):
        c=SILK[(i*3+seed)%8];u0=-L/2+(i+.5)*L/m;W=.74;F_,Bk=rs.uniform(2.0,2.35),rs.uniform(.8,1.5);ph=rs.uniform(0,6);am=rs.uniform(.03,.07);sw=rs.uniform(-.05,.16);C,R=43,62;q=np.linspace(0,1,C)[None];s=-Bk+(Bk+F_)*np.linspace(0,1,R)[:,None];k=np.abs(s);sg=np.where(s>0,1.,-1.)
        u=(q-.5)*W*(1-.05*np.minimum(1,k)-.05*np.minimum(1,k/1.6)*np.sin(s*1.7+ph));f=sg*np.minimum(.040,k*.6)+.95*am*np.minimum(1,k)*np.sin(3*tau*q/2+ph+.6*k)+.030*np.minimum(1,k*1.3)*np.sin(8.3*q*(1+.05*k)+ph*2+.5*np.sin(k*2.1))+.008*np.minimum(1,k*2)*np.sin(17*q+ph*3+1.1*np.sin(k*1.4+i))+sw*(k/2.3)**2*np.where(s>0,1,.4)
        f=f+sg*.010*np.exp(-((q-.5)*2)**12*0)*np.sin(k*3.1+ph)*np.minimum(1,k)*np.abs(q-.5)**2*8;zz=H+.040-k-.02*np.minimum(1,k)*np.sin(5*q+ph)+.004*np.sin(q*20+ph)*np.exp(-(k/.12)**2);X=o+d*(u0+u)[...,None]+n_*f[...,None]+z*zz[...,None];hem=np.where((k>np.where(s>0,F_,Bk)-.030)|(np.abs(q-.5)>.488),.80,1.);cl.grid(X,(A(lin(c))*rs.uniform(.94,1.06))*(hem*(1-.10*_s(k,1.2,2.3)))[...,None],(.62,.55,.30,0),u=np.stack([q*W*np.ones_like(s)+i*1.7,s*np.ones_like(q)+seed,0*s*q],-1))
def sewing(cl,wd,lq,ir,em,rp):
    """바느질 평상: 비단 필, 노랑 저고리, 개켜 둔 천, 반짇고리, 화로"""
    x,y,a,z=88.2,477.598,.06,G+.426;R0=rz(a)[0];T=lambda u,v,w=0.:A((x,y,z))+R0@A((u,v,w));g=R3(5)
    for k,(u,v,h) in enumerate(((-.95,-.45,0),(-.95,-.22,0),(-.95,.01,0),(-.95,-.335,1),(-.95,-.105,1),(-.95,-.22,2))):   # 비단 필: 끝에 감긴 결이 보인다
        c=lin(SILK[(k*3+1)%8]);n=90;th=np.linspace(0,tau,n+1)[:-1];L=.285+.006*sin(k*2.);rr=.1035;ov=1-.030*np.cos(2*(th-pi/2))*(1 if h==0 else .5);st=.0030*(1-((th-1.1*k)%tau)/tau);prof=np.r_[np.full(10,1.)];xs=np.r_[-L,-L+.004,np.linspace(-L+.012,L-.012,22),L-.004,L];rad=np.r_[rr-.004,rr-.001,np.full(22,rr),rr-.001,rr-.004][:,None]*ov+st;rad=rad+.0011*wn(np.stack([np.broadcast_to(xs[:,None],rad.shape),np.broadcast_to(np.cos(th)*.1,rad.shape),np.broadcast_to(np.sin(th)*.1,rad.shape)],-1),k,6.);X=np.stack([np.broadcast_to(xs[:,None],rad.shape),rad*np.cos(th),rad*np.sin(th)],-1);b=Bag();b.grid(X,c,(.62,.6,0,0),u=X,wrap=True)
        for e in(0,-1):
            q=np.linspace(1,.17,120)[:,None];E=X[e][None]*A((0,1,1))*q[...,None];rl=np.hypot(E[...,1],E[...,2]);sp=(rl/.0062-th[None]/tau)%1.;E[...,0]=X[e][None,:,0]+(1 if e else -1)*(.0026*np.sin(pi*sp)+.0018*wn(E,k+e,8.));b.grid(E,c*(.42+.75*np.sin(pi*sp)**.8)[...,None],(.3,.5,0,0),u=E,wrap=True,flip=e==0)
        cl.put(b,T(u,v,.105+.185*h),R0@rx(g.uniform(0,6))[0]);tube(wd,[T(u-L-.016,v,.105+.185*h),T(u+L+.016,v,.105+.185*h)],.0185,'9a7448',(.1,.5,0,0),m=20)
    jeogori(cl,T,R0)
    for i in range(5):cl.put(folded(.40-.022*i,.29-.008*i,SILK[(i*5+2)%8],400+i),T(.72+.02*i,-.52+.015*i,.002+.0205*i),R0@rz(g.normal(0,.09))[0])
    # 반짇고리
    c0=T(.98,.42);Rb=R0@rz(.2)[0];W=.44;H=.115;n=160;t=np.linspace(0,tau,n+1)[:-1];gg=lambda v:np.sign(v)*np.abs(v)**.22;C=np.c_[gg(np.cos(t)),gg(np.sin(t))]*W/2;X=np.stack([np.c_[C*s,np.full(n,h)] for s,h in((0,.004),(.97,.004),(.985,.008),(1.,.02),(1.,H-.004),(.995,H),(.955,H),(.948,H-.004),(.945,.020),(.93,.014),(0,.014))]);lq.grid(X@Rb.T+c0,'74180f',u=X,wrap=True);B=lambda u,v,w:c0+Rb@A((u,v,w))
    q=rbox(W*.93,.010,H*.72,'6c160e',e=.2);lq.put(q,B(0,.035,.055),Rb);lq.put(rbox(.010,W*.50,H*.72,'6c160e',e=.2),B(-.03,-.092,.055),Rb)
    lq.put(rbox(W*.93,W*.455,.007,'74180f',e=.2),B(0,.118,.053),Rb)   # 실패를 얹는 윗칸
    for i,(c,u,v,ly) in enumerate((('2f5a9a',-.16,.10,0),('e0ac3a',-.085,.13,0),('3f8a5a',-.01,.095,0),('b8303c',.07,.125,0),('7a4a9a',.150,.10,0),('efe6d0',.145,.165,1))):   # 실패
        M=Rb@(rx(pi/2)[0] if ly else np.eye(3))@rz(i)[0];w=Bag();e=.027;lathe(w,[(.010,-.036),(e,-.036),(e+.003,-.034),(e+.003,-.029),(e,-.027),(.012,-.027)],'c9a56c',(.3,.4,0,0),n=40,r=.0015,st=.01);lathe(w,[(.012,.027),(e,.027),(e+.003,.029),(e+.003,.034),(e,.036),(.006,.036),(.006,.02)],'c9a56c',(.3,.4,0,0),n=40,r=.0015,st=.01);p=B(u,v,.058+.036 if not ly else .091);wd.put(w,p,M);h=np.linspace(-.0265,.0265,56);s=Bag();lathe(s,np.c_[.0235+.0014*np.sin(h*pi/.0019/1.)+.0022*np.cos(h*60),h],lin(c),(.7,.2,0,0),n=40,r=0,st=1);cl.put(s,p,M)
    cl.put(rbox(.095,.095,.055,'b83040',(.6,.7,0,0),e=.75,a=16,m=48,dis=lambda X:-.0035*np.abs(np.cos(3*np.arctan2(X[...,1],X[...,0])))**8),B(-.13,-.10,.043),Rb);cl.put(folded(.15,.13,'3c8090',430),B(.10,-.10,.016),Rb@rz(.2)[0]);cl.put(folded(.13,.12,'e8dcc2',431),B(.11,-.09,.034),Rb@rz(-.15)[0]);wd.put(rbox(.475,.026,.005,'c9a56c',(.3,.45,0,0),e=.15),B(.02,-.105,H+.003),Rb@rz(-.10)[0])
    # 화로: 재 속의 숯불과 인두
    q=T(1.68,-.1);q=(q[0],q[1],G);lathe(ir,[(0,.105),(.10,.10),(.155,.115),(.200,.170),(.232,.245),(.243,.290),(.262,.300),(.270,.310),(.264,.321),(.240,.322),(.229,.312),(.222,.27),(.215,.25)],'2b2b2c',n=120,o=q,r=.010,st=.014,dis=lambda X:.0015*wn(X,3,7.))
    for t in(.5,2.6,4.7):s=np.linspace(0,1,12);tube(ir,np.c_[q[0]+(.135+.045*np.sin(s*2.4)-.01*s)*cos(t),q[1]+(.135+.045*np.sin(s*2.4)-.01*s)*sin(t),G+.135-.135*s],.026-.009*np.sin(pi*s*.8),'2b2b2c',m=14)
    t=np.linspace(0,tau,73)[:-1];s=np.linspace(1,0,30)[:,None];P=np.stack([.222*s*np.cos(t),.222*s*np.sin(t),0*s*t],-1);P[...,2]=.020*(1-s**2)+.006*wn(P,3,9.);rp.grid(P+A((q[0],q[1],G+.285)),lin('9a938a')*(1+.12*wn(P,8,14.))[...,None],(0,1,0,0),wrap=True)
    for i in range(20):rr=.135*g.random()**.5;b=g.uniform(0,tau);em.put(rbox(.060,.040,.034,'3a3430',e=.55,a=12,m=24,dis=lambda X:.005*wn(X,i,26.)),(q[0]+rr*cos(b),q[1]+rr*sin(b),G+.305+.010*(i%3)),rz(g.uniform(0,6))@rx(g.uniform(-.4,.4)),g.uniform(.7,1.05))
    tube(ir,[(q[0]+.03,q[1]+.02,G+.300),(q[0]+.13,q[1]+.09,G+.345),(q[0]+.24,q[1]+.17,G+.40)],.0052,'2b2b2c',m=10);tube(wd,[(q[0]+.24,q[1]+.17,G+.40),(q[0]+.29,q[1]+.205,G+.424),(q[0]+.345,q[1]+.245,G+.45)],[.010,.0125,.011],'8a5a34',(.3,.4,0,0),m=14)
def folded(w,d,c,seed):
    """개켜 둔 천: 네 겹으로 접힌 옆면이 보인다"""
    n=4;tk=.0046;P=[];s=0.
    for i in range(n):
        xs=np.linspace(-1,1,16)*(1 if i%2==0 else -1)*(w/2-tk/2);P+=[(v,tk*(i+.5)) for v in xs]
        if i<n-1:e=np.sign(xs[-1]);t=np.linspace(-pi/2,pi/2,9)[1:-1];P+=[(xs[-1]+e*tk/2*1.25*cos(q),tk*(i+1)+tk/2*sin(q)) for q in t]
    P=A(P);v=np.linspace(-1,1,34)*d/2;X=np.zeros((len(P),34,3));X[...,0]=P[:,:1];X[...,1]=v[None]*(1+.012*np.sin(np.arange(len(P))*.13+seed))[:,None];X[...,2]=P[:,1:];N=wn(X*(1,1,0),seed,3.2);X[...,2]+=.0016*N*(P[:,1:]/(n*tk))+.0010*np.sin(X[...,0]*40+seed);X[...,0]+=.0020*wn(X*(0,1,4.),seed+1,3.);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];b=Bag();b.grid(X,lin(c)*(1+.05*N)[...,None],(.60,.6,.04,0),u=np.stack([np.broadcast_to(L[:,None],X.shape[:2]),X[...,1],0*X[...,0]],-1));return b
def jeogori(cl,T,R0):
    """노랑 저고리: 도톰하게 부푼 길과 소매, 자주 깃과 끝동, 흰 동정, 풀어 둔 고름"""
    O=(.12,-.02);Y,J,W='d2a23a','7c1d38','efe8d8';pts=[]
    def panel(fn,nx,ny,z0,h,seed,col,wr=.0045,u0=0.,join=False):
        s=np.linspace(0,1,nx)[:,None]*np.ones((1,ny));t=np.linspace(0,1,ny)[None]*np.ones((nx,1));X,Y_=fn(s,t);ex=((1-s) if join else np.minimum(s,1-s))*nx*.9;ey=np.minimum(t,1-t)*ny*.9;e=np.clip(np.minimum(ex,ey)/5.5,0,1);r=np.sqrt(1-(1-e)**2);p=np.stack([X,Y_,0*X],-1);w=wn(p*(1.,.45,1),seed,3.1)+.6*wn(p*(.5,1.,1),seed+1,6.5);cr=np.abs(wn(p*(.8,.5,1),seed+2,3.4));w=w*.75-.9*np.exp(-(cr/.055)**2)
        Z=z0+(h*(.80+.20*np.sin(pi*t))+wr*w)*r;C=col(X,Y_,s,t);cl.grid(np.stack([X,Y_,Z],-1)@R0.T+T(*O),C*(1+.05*w)[...,None],(.58,.62,.03,0),u=np.stack([X+u0,Y_,0*X],-1));pts.append(np.stack([X,Y_,Z],-1).reshape(-1,3));return
    y_=lin(Y);j_=lin(J);w_=lin(W);mixc=lambda k,a,b:a*(1-k[...,None])+b*k[...,None]
    def body(s,t):q=(s-.5)*2;w=.205+.030*(1-t);return q*w,-.215+.018*q*q*(1-t)-.012*np.cos(q*pi)*(1-t)+t*(.415+.012*(1-q*q)*0)
    def cbody(X,Y_,s,t):k=_s(np.abs(X)-.150-.35*np.clip(.02-Y_,0,.1)*0,-.004,.004)*_s(.045-Y_,-.004,.006)*_s(Y_+.115,-.004,.004);v=((np.abs(X)<.070*np.clip((Y_-.02)/.18,0,1)))*1.;return mixc(v*.9,mixc(k,y_,j_),w_*.72)
    panel(body,90,80,0.,.0125,3,cbody)
    for e in(-1,1):
        def slv(s,t,e=e):
            x=.186+(.480)*s;top=.197-.027*s;bot=-.052-.030*np.sin(pi*np.clip(s*.95,0,1))**1.2+.088*s**1.8;return e*x,(bot+(top-bot)*t) if e>0 else (top+(bot-top)*t)
        def cs(X,Y_,s,t):k=_s(s,.845,.850);v=_s(s,.935,.940);return mixc(v,mixc(k,y_*np.ones(X.shape+(3,)),j_),w_)
        panel(slv,96,46,.0005,.0128,11+e,cs,.0050,u0=e*2.,join=True)
    def front(s,t):xl=-.070+.020*np.sin(t*2)-.012*(1-t);xr=.200+.028*(1-t);top=.045+.0*s;y0=-.217+.018*((xl+(xr-xl)*s)/.22)**2;return xl+(xr-xl)*s,y0+(np.clip(.030+.66*(xl+(xr-xl)*s+.070),.03,.150)-y0)*t
    panel(front,64,56,.0125,.0060,23,lambda X,Y_,s,t:mixc(_s(np.abs(X)-.150,-.004,.004)*_s(.045-Y_,-.004,.006)*_s(Y_+.115,-.004,.004),y_*np.ones(X.shape+(3,)),j_),.0030)
    P=np.concatenate(pts);cs=.006;N=260;H=np.zeros((N,N));q=np.clip(((P[:,:2]+(.78,.78))/cs).astype(int),0,N-1);np.maximum.at(H,(q[:,0],q[:,1]),P[:,2])
    for _ in range(3):H=np.maximum(H,(np.roll(H,1,0)+np.roll(H,-1,0)+np.roll(H,1,1)+np.roll(H,-1,1))/4)
    hz=lambda p:H[tuple(np.clip(((p+(.78,.78))/cs).astype(int),0,N-1).T)]
    def rib(path,w,c,lift=.0035,th=.12,seed=0,at=(.70,.5,.0,0),wave=.0):
        p=dens(path,.008);k=np.ones(9)/9;f=np.c_[np.convolve(np.pad(p[:,0],4,'edge'),k,'valid'),np.convolve(np.pad(p[:,1],4,'edge'),k,'valid')];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))];zz=np.max([hz(f+(u*w*.7,v*w*.7)) for u in(-1,0,1) for v in(-1,0,1)],0);zz=np.convolve(np.pad(zz,6,'edge'),np.ones(13)/13,'valid')+lift+wave*np.abs(np.sin(s*13+seed))**1.5;D=T(*O);Q=np.c_[f,zz]@R0.T+D;tube(cl,Q,w/2*(1+.05*np.sin(s*21+seed)),c,at,m=22,flat=th,sq=3.2)
    rib([(-.074,.205),(-.040,.13),(.004,.055)],.040,J,.002,.16);rib([(-.080,.192),(-.045,.226),(0,.236),(.045,.226),(.080,.192),(.064,.130),(.010,.055),(-.062,-.018)],.044,J,.0055,.17);rib([(-.064,.180),(-.036,.206),(0,.214),(.036,.206),(.064,.180),(.050,.128),(.006,.068)],.017,W,.0115,.22,at=(.3,.4,.0,0))
    rib([(-.055,-.005),(-.030,-.06),(-.060,-.14),(-.030,-.225),(-.075,-.315),(-.055,-.400)],.040,J,.0045,.09,1,wave=.004);rib([(-.050,.0),(-.105,-.05),(-.120,-.13),(-.165,-.20),(-.155,-.285)],.040,J,.0060,.09,2,wave=.005)
