"""v32 춘방 터와 은행나무 마당: 건춘문 안쪽의 큰 빈 마당. v31까지는 흙바닥뿐이었다.
자료로 확인한 것: 세자궁에는 세자를 가르치던 세자시강원(춘방)과 지키던 세자익위사(계방)가 함께 있었고(한국민족문화대백과), 동궁의 일부였던 두 자리는 발굴 조사를 마치고 복원 중이다(서울시).
두 터의 정확한 자리와 칸수는 확인하지 못해 동궁과 건춘문 사이로 어림했다. 은행나무와 둥근 돌걸상, 나무 아래 글방, 책 말리기(포쇄), 말 매는 자리, 돌길, 등불은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import nature as N,kkotdam as K,madang as M,apmadang as AP,apgil as AG,bukjeong as BJ,jojeong as JJ,donggung as DG,deungrong as DR,kkot,lib
from lib import B,mul
A=np.asarray;RG=np.random.default_rng(3232);CN='38   춘방 터  /  Crown Prince tutors yard';G=BJ.G
YP=253.2;TX,TY=177.,266.6   # 길 가운데, 은행나무
BC=['2f5a8a','c9a24e','a8443a','3f7a62','6a4a7a']
def lane(s,x0,x1,y,W=3.0):
    """동서로 난 세 갈래 돌길. 가운데가 조금 높다"""
    for v,w,h,l in((-1.02,.92,.15,1.35),(0,1.08,.20,1.55),(1.02,.92,.15,1.35)):
        n=round((x1-x0)/l);e=np.linspace(x0,x1,n+1);e[1:-1]+=RG.uniform(-.18,.18,n-1);AP.stones(s,(e[:-1]+e[1:])/2,np.full(n,y+v),np.diff(e)-.022,w,0,-.05,h,AP.col(JJ.PAL,n),.03)
    for v in(-1.62,1.62):n=round((x1-x0)/1.2);x=np.linspace(x0,x1,n+1);AP.stones(s,(x[:-1]+x[1:])/2,np.full(n,y+v),(x1-x0)/n-.02,.22,0,-.05,.20,AP.col(JJ.PAL,n),.05)
def book(p,x,y,z,a,c,k=1.):
    """펼쳐 놓은 옛 책"""
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v);p.box(*T(0,0),z+.006,.40*k,.27*k,.012,c,a)
    V=[];t=np.linspace(0,1,7)
    for e in(-1,1):
        P=np.stack([[(*T(e*(.004+.185*q)*k,v*k),z+.014+.030*k*(math.sin(min(1,q*1.25)*pi)*.75+.25*(1-q))) for q in t] for v in(-.125,.125)]);W=[tuple(w) for w in P.reshape(-1,3)];n=len(t);f=[(i,i+1,n+i+1,n+i) if e>0 else (i,n+i,n+i+1,i+1) for i in range(n-1)];p.mesh(W,f,mul('f7efd9',U_(.94,1.02)))
        for j in range(6):   # 세로쓰기 글줄
            q=.14+.145*j;zz=z+.0155+.030*k*(math.sin(min(1,q*1.25)*pi)*.75+.25*(1-q));l=.20*k*random.uniform(.55,1.);p.box(*T(e*(.004+.185*q)*k,(.10*k-l/2)),zz+.001,.0075*k,l,.0012,'3c342e',a)
def U_(a,b):return random.uniform(a,b)
def rack(w,p,x,y,a,n=7):
    """책 말리는 낮은 평상"""
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v);L=n*.46+.16
    for u in(-L/2+.12,0,L/2-.12):
        for v in(-.40,.40):w.box(*T(u,v),G+.17,.08,.08,.36,'7a4a2c',a)
    for v in(-.45,.45):w.box(*T(0,v),G+.36,L,.06,.09,'8a5834',a)
    for i in range(round(L/.16)):w.box(*T(-L/2+.08+i*.16,0),G+.385,.12,.90,.03,('a8764a','b18052','9c6c42')[i%3],a)
    p.box(*T(0,0),G+.405,L-.10,.80,.010,'e6d9b8',a)
    for i in range(n):
        for v in(-.20,.20):
            if random.random()<.08:continue
            book(p,*T(-L/2+.31+i*.46+U_(-.02,.02),v+U_(-.015,.015)),G+.41,a+U_(-.07,.07),random.choice(BC),U_(.94,1.05))
def line(w,p,x0,y0,x1,y1,seed):
    """줄에 널어 말리는 서화"""
    rs=random.Random(seed);a=Vector((x0,y0,0));b=Vector((x1,y1,0));L=(b-a).length;d=(b-a)/L;nrm=Vector((-d.y,d.x,0));H=1.95
    for q in(a,b):
        w.beam(q+Vector((0,0,-.02)),q+Vector((0,0,H+.12)),.042,'7d5130',9,.034);w.orb(q.x,q.y,H+.14,.05,.05,.05,'9c6c42',9,6)
        for e in(-1,1):w.beam(q+nrm*e*.42+Vector((0,0,0)),q+Vector((0,0,1.15)),.022,'8a5a36',7)
    sag=lambda t:H-.10*4*t*(1-t);w.line([a+d*(L*t)+Vector((0,0,sag(t))) for t in np.linspace(0,1,17)],.009,'c8b48a')
    n=int(L/.66);inks=('2f3a34','3a342e')
    for i in range(n):
        t=(i+.5)/n;W=.46;Z=sag(t)-.005;Hh=rs.uniform(.98,1.22);o=a+d*(L*t);am=rs.uniform(-.05,.09);F=lambda u,v:o+d*(u*W/2)+nrm*(am*v*v+.018*math.sin(3.1*u+i))+Vector((0,0,Z-Hh*v));m=9
        P=[tuple(F(u,v)) for v in np.linspace(0,1,m) for u in np.linspace(-1,1,5)];p.mesh(P,[(j*5+k,j*5+k+1,j*5+k+6,j*5+k+5) for j in range(m-1) for k in range(4)],mul('faf4e4',rs.uniform(.95,1.02)))
        for v in(.01,.99):q0,q1=F(-1.06,v),F(1.06,v);w.beam(q0,q1,.012,('8f3a2c','2f5a7a','6a4a2c')[i%3],7)
        for e in(-1,1):
            nn=nrm*(.004*e)
            if i%3==0:   # 난초
                for k in range(9):
                    r=rs.uniform(-1,1);c0=F(.05,.80);pts=[c0+(F(.05+r*.8*s_,.80-.55*s_+.28*abs(r)*s_*s_)-c0)+nn for s_ in np.linspace(0,1,8)];p.line(pts,.0045,inks[0],4)
                q=F(.32,.36)+nn;[p.orb(q.x+d.x*.022*cos(g),q.y+d.y*.022*cos(g),q.z+.022*sin(g),.016,.016,.016,'c4473c',6,4) for g in np.linspace(0,tau,6)[:-1]]
            elif i%3==1:   # 세로글
                for c_ in(-.55,-.05,.45):
                    v=.14
                    while v<.82:l=rs.uniform(.045,.075);p.beam(F(c_-.10,v)+nn,F(c_+.12,v+.004)+nn,.006,inks[1],4);p.beam(F(c_+.01,v-.012)+nn,F(c_-.02,v+l)+nn,.007,inks[1],4);v+=l+.035
                q=F(-.62,.90)+nn;p.orb(q.x,q.y,q.z,.022,.022,.022,'c4322a',4,3)
            else:   # 매화 가지
                pts=[F(-.7+1.3*s_,.86-.62*s_+.10*math.sin(7*s_))+nn for s_ in np.linspace(0,1,9)];p.line(pts,.010,inks[1],5)
                for s_ in(.3,.45,.6,.72,.85,.97):q=pts[int(s_*8)]+Vector((0,0,rs.uniform(-.05,.06)))+d*rs.uniform(-.04,.04);[p.orb(q.x+d.x*.020*cos(g),q.y+d.y*.020*cos(g),q.z+.020*sin(g),.017,.017,.017,'e2788a',6,4) for g in np.linspace(0,tau,6)[:-1]];p.orb(q.x,q.y,q.z,.010,.010,.010,'e6a93c',5,3)
def horse(s,w):
    """말 매는 자리: 돌말뚝, 하마석, 구유"""
    for i,x in enumerate((176.2,178.8,181.4,184.0)):
        AP.stones(s,x,241.6,.34,.34,.05*i,0,.98,AP.col(JJ.PAL,1),.07);AP.stones(s,x,241.6,.25,.25,.05*i,.96,.16,AP.col(JJ.PAL,1),.06);c=Vector((x,241.6+.21,.80));w.line([c+Vector((.085*cos(t),.02,-.085+.085*sin(t))) for t in np.linspace(0,tau,17)],.012,'3a3d44',7)
    for (x,y,h) in((174.2,248.0,.26),(174.2,247.5,.52)):AP.stones(s,x,y,1.15,.62,.0,0,h,AP.col(JJ.PAL,1),.05)
    for x in(178.2,182.4):   # 구유
        y=244.2;c=AP.col(JJ.PAL,1);AP.stones(s,x,y,2.3,.78,0,0,.20,c,.05)
        for e in(-1,1):AP.stones(s,x,y+e*.32,2.3,.15,0,.12,.44,c,.04);AP.stones(s,x+e*1.07,y,.16,.56,0,.12,.44,c,.04)
        q=B('구유 물','Water',CN,(x,y,G+.43));q.mesh([(-1.,-.25,0),(1.,-.25,0),(1.,.25,0),(-1.,.25,0)],[(0,1,2,3)],'16343a');q.done()
def hay(w,x,y,R,H,rs):
    """건초 더미와 나무 물통"""
    for r,z,h,c in((R*.80,0,H*.5,'a88a48'),(R*.55,H*.42,H*.42,'b2944e')):w.beam((x,y,G+z),(x,y,G+z+h),r,c,14,r*.55)
    for _ in range(620):
        t=rs.random()**.8;a=rs.uniform(0,tau);r=R*(1-t)**.72*rs.uniform(.86,1.04);z=G+H*t*.95+.02;q=Vector((x+r*cos(a),y+r*sin(a),z));d=Vector((cos(a)*.6+rs.gauss(0,.5),sin(a)*.6+rs.gauss(0,.5),-1.1+rs.gauss(0,.35))).normalized()*rs.uniform(.16,.34);w.beam(q-d*.4,q+d*.6,.0085,mul(rs.choice(('d8b868','c9a654','e2c67c','b8964a')),rs.uniform(.85,1.1)),4)
def pail(w,x,y,s=1.,a=0.):
    for i in range(14):t=tau*i/14;w.beam((x+.15*s*cos(t),y+.15*s*sin(t),G),(x+.18*s*cos(t),y+.18*s*sin(t),G+.30*s),.036*s,('9c6c42','a8764a','8a5a36')[i%3],6)
    for z in(.07,.22):w.line([(x+(.178+.09*z)*s*cos(t),y+(.178+.09*z)*s*sin(t),G+z*s) for t in np.linspace(0,tau,23)],.010*s,'c8a868',5)
    w.beam((x,y,G+.05),(x,y,G+.22*s),.14*s,'22343a',14);w.line([(x+.19*s*cos(t)*cos(a),y+.19*s*cos(t)*sin(a),G+.28*s+.20*s*sin(t)) for t in np.linspace(0,pi,13)],.011*s,'6a4a2c',6)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(3232);rs=random.Random(3232);AP.turfproto();s,soil,gs=(K.Q() for _ in range(3));T_,E_,W_,g=[],[],[],[];m=0
    w,p,Qs,b=B('춘방 나무 살림','단청 나무',CN),B('춘방 책과 서화','회벽',CN),B('춘방 등 받침','화강암 v06',CN),B('춘방 등 비단','등 비단',CN,smooth=True);TR=np.r_[AP.trees((138,200,234,290)),[[TX,TY]]];skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.1
    def bed(x0,x1,y0,y1,r,hole=None):
        nonlocal m
        P,c=BJ.rrect(x0,x1,y0,y1,r);h=hole or (lambda x,y:np.ones(np.shape(x),bool));m+=AG.lawn(s,gs,P,c,lambda x,y:skip(x,y)&h(x,y),rs,T_,E_)
    box=lambda cx,cy,W,D:(lambda x,y:(np.abs(x-cx)>W)|(np.abs(y-cy)>D))
    lane(s,138.6,191.6,YP)
    # 춘방 터와 계방 터
    bed(141.6,167.4,257.6,274.2,2.6,box(154.4,265.8,10.2,5.0));m+=BJ.remains(s,gs,154.4,265.8,7,3,0.,W_,rs=rs)
    bed(145.6,168.6,240.6,250.6,2.2,box(157.2,245.7,7.6,3.8));m+=BJ.remains(s,gs,157.2,245.7,5,2,0.,W_,rs=rs)
    for x,y,h in((143.6,272.4,6.8),(166.0,259.4,5.0),(147.2,249.0,5.4)):BJ.pine(x,y,h,rs)
    # 은행나무와 둥근 돌걸상
    q=bpy.data.objects.get('큰 은행 8');h=max(c[2] for c in q.bound_box);o=bpy.data.objects.new('춘방 은행나무',q.data);o.location=(TX,TY,G);o.rotation_euler[2]=2.1;o.scale=(15.2/h,)*3;N.coll(CN).objects.link(o)
    t=np.linspace(0,tau,65);P=np.c_[TX+2.75*np.cos(t),TY+2.75*np.sin(t)];m+=AG.lawn(s,gs,P,A([TX,TY]),lambda x,y:np.hypot(x-TX,y-TY)>1.2,rs,T_,E_);n=18;a=tau*(np.arange(n)+.5)/n
    AP.stones(s,TX+3.05*np.cos(a),TY+3.05*np.sin(a),2*3.05*sin(pi/n)-.03,.50,a+pi/2,-.05,.50,AP.col(JJ.PAL,n),.05)
    g+=[M.flags('은행나무 박석',(170.6,191.,258.4,274.8),lambda x,y:((np.hypot(x-TX,y-TY)<6.4)&(np.hypot(x-TX,y-TY)>3.45)|(np.abs(x-TX)<1.5)&(y<262)&(y>255.2)|(np.hypot((x-185.2)/1.35,y-261.2)<3.9)&(y>255.6))*1.,.72,q=s,und=soil)]
    g+=[M.flags('말 매는 자리 박석',(171.4,187.6,239.6,251.4),lambda x,y:((np.abs(x-179.4)<7.2)&(np.abs(y-244.6)<4.4)|(np.abs(x-179.4)<1.4)&(y>248)&(y<251.0))*1.,.74,q=s,und=soil)];horse(s,w);hay(w,185.2,247.2,1.05,1.25,rs);hay(w,183.7,248.3,.62,.62,rs);[pail(w,*v) for v in((180.4,245.3,1.,.4),(180.95,245.0,.92,1.3),(176.4,243.6,1.,.9))]
    DG.desk(w,p,180.9,267.4,-1.35);DG.desk(w,p,179.2,262.9,-.55)
    # 책 말리기
    for x,y,a in((183.2,259.1,.03),(187.4,259.2,-.04),(185.2,261.0,.02)):rack(w,p,x,y,a)
    line(w,p,181.2,263.1,184.9,263.3,1);line(w,p,186.0,263.4,189.7,262.9,2)
    ds=AP.proto('드므 받침',lambda:0,'화강암 v06') if False else None;j=K.Q()
    for i,(x,y) in enumerate(((171.6,256.0),(182.0,256.0),(188.8,256.2),(172.0,250.6))):AP.stones(s,x,y,.84,.84,0,0,.36,AP.col(JJ.PAL,1),.04);M.pot(j,x,y,1.22,('39424a','e8e4da','b8693a')[i%3]);kkot.bush(('모란','영산홍','철쭉')[i%3],x,y,G+.74,.50,CN,rs)
    K.make('춘방 화분',[(j,'옹기')],CN)
    for x,y in((170.4,272.6),(183.8,272.4),(189.6,264.8),(186.8,240.6),(172.2,240.4)):kkot.bush(rs.choice(('모란','영산홍','들꽃')),x,y,G+.02,rs.uniform(.7,.95),CN,rs)
    dl={}
    def light(x,y,z,en,r=.2):
        if (en,r) not in dl:d=dl[en,r]=bpy.data.lights.new('춘방 등 빛','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('춘방 등 빛',dl[en,r]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for i,(x,y,e) in enumerate(((190.9,258.6,-1),(174.6,255.6,1),(161.,255.6,-1),(147.,255.6,1),(181.,250.8,-1),(167.6,250.9,1),(153.,250.9,-1),(173.2,261.4,1),(182.6,270.6,-1),(180.4,257.2,1))):DR.stand(w,Qs,b,x,y,G-.01,e,3300+i);light(x-e*.27,y,1.2,165.)
    for x,y in((TX+1.9,TY-1.9),(TX-1.9,TY+1.9),(TX,TY+2.2)):light(x,y,1.1,190.,.5)   # 은행나무를 아래에서 비추는 빛
    for x,y,e in((183.0,261.6,34.),(187.8,261.6,34.),(185.2,257.6,80.)):light(x,y,1.4,e,.5)
    for x,y in((180.3,242.6),(176.6,246.2)):light(x,y,1.1,95.,.4)
    for x,y in((150.,265.8),(158.8,265.8),(157.2,245.7)):light(x,y,1.0,80.,.6)
    DR.nolight([DR.soft(b.done())]);[q.done() for q in(w,p,Qs)]
    T=np.concatenate(T_+W_);N.scatter('춘방 잔디결',T[:,:3],T[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.45];q=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('춘방 풀',q,RG.uniform(.35,1.,len(q)),'풀',CN)
    K.make('춘방 돌',[(s,'화강암 v06')],CN);K.make('춘방 흙',[(soil,'마사토')],CN);K.make('춘방 잔디 땅',[(gs,'grass_path_2')],CN);random.setstate(st);print('춘방 터: 꽃',m,'잔디결',len(T),'풀',len(q))
