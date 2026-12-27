"""v35 자경전 앞뜰, 흠경각 뒤뜰, 흥복전 동쪽 뜰: v34까지 맨흙이던 내전 둘레의 세 뜰.
자료로 확인한 것: 흠경각은 세종 때 물시계 옥루를 둔 전각으로 강녕전 서쪽, 함원전 앞에 있고, 자경전은 대비의 거처다(한국민족문화대백과, 한국학중앙연구원).
혼천의와 측우기를 이 뜰에 둔 것, 물들인 비단 널기, 바느질 평상, 돌길, 화단, 등불은 모두 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import nature as N,kkotdam as K,madang as M,apmadang as AP,apgil as AG,bukjeong as BJ,jojeong as JJ,deungrong as DR,kkot,lib
from lib import B,mul
A=np.asarray;RG=np.random.default_rng(3535);CN='41   자경전과 흠경각 뜰  /  Jagyeongjeon yards';G=BJ.G
SILK=('a8343a','35588c','cf9f3e','4a8a62','6e4a88','cc7484','3c8090','e8dcc2')
def silk(w,p,x,y,a,L,seed,H=2.75):
    """장대에 걸어 말리는 물들인 비단"""
    rs=random.Random(seed);d=Vector((cos(a),sin(a),0));n_=Vector((-d.y,d.x,0));o=Vector((x,y,0))
    for e in(-1,1):
        t=o+d*(e*L/2)+Vector((0,0,H))
        for v,u in((-.75,.12),(.75,.12),(0,-.62)):w.beam(o+d*(e*(L/2+u))+n_*v,t+(t-(o+d*(e*(L/2+u))+n_*v))*.10,.045,'8a5a36',8,.036)
        w.line([t+Vector((.075*cos(k),.075*sin(k),-.05+.012*k)) for k in np.linspace(0,9,30)],.013,'d8c08a',5)
    w.beam(o-d*(L/2+.35)+Vector((0,0,H)),o+d*(L/2+.35)+Vector((0,0,H)),.040,'b18052',10);m=int(L/.92)
    for i in range(m):
        c=SILK[(i*3+seed)%8];u0=-L/2+(i+.5)*L/m;W=.74;F_,Bk=rs.uniform(2.0,2.35),rs.uniform(.8,1.5);ph=rs.uniform(0,6);am=rs.uniform(.03,.07);sw=rs.uniform(-.05,.16);P=[];C=17;R=19
        for r in range(R):
            s_=-Bk+(Bk+F_)*r/(R-1);k=abs(s_)
            for q in range(C):
                u=(q/(C-1)-.5)*W*(1-.05*min(1,k));f=(1 if s_>0 else -1)*min(.045,k*.5)+am*min(1,k)*sin(3.0*tau*q/(C-1)/2+ph+.6*k)+sw*(k/2.3)**2*(1 if s_>0 else .4);P.append(tuple(o+d*(u0+u)+n_*f+Vector((0,0,H+.045-k-.02*min(1,k)*sin(5*q/(C-1)+ph)))))
        p.mesh(P,[(r*C+q,r*C+q+1,(r+1)*C+q+1,(r+1)*C+q) for r in range(R-1) for q in range(C-1)],mul(c,rs.uniform(.94,1.06)))
def vat(w,p,x,y,c,h=.78):
    """물감 독"""
    for a,b_,r0,r1 in((0,.30,.24,.35),(.30,.52,.35,.37),(.52,.90,.37,.29),(.90,1.,.31,.32)):w.beam((x,y,G+a*h),(x,y,G+b_*h),r0,'5a3a28',26,r1)
    p.beam((x,y,G+.93*h),(x,y,G+h+.004),.265,mul(c,.7),24)
def honcheon(s,m,x,y):
    """혼천의: 돌 받침, 네 다리, 겹고리"""
    for r,z,h in((1.15,0,.22),(.80,.20,.24)):t=tau*(np.arange(8)+.5)/8;AP.stones(s,x+r*.60*np.cos(t),y+r*.60*np.sin(t),2*r*sin(pi/8)*.98,r*.72,t+pi/2,z-.03,h+.03,AP.col(JJ.PAL,8),.03)
    z=G+.44;C=Vector((x,y,z+1.12));Z='c09a4a';D='8f6e30';R=.74
    for e in(-1,1):m.beam((x-e*.0-.62,y+e*.62,z+.04),(x+.62,y+e*.62,z+.04),.045,D,10);m.beam((x+e*.62,y-.62,z+.04),(x+e*.62,y+.62,z+.04),.045,D,10)
    for i in range(4):   # 용 모양을 줄여 구부린 다리
        a=pi/4+i*pi/2;v=Vector((cos(a),sin(a),0));pts=[Vector((x,y,z))+v*(.86-.30*sin(t*pi)*.9-.02*t)+Vector((0,0,.05+1.02*t)) for t in np.linspace(0,1,13)];m.line(pts,.046,D,9);q=pts[-1];m.orb(q.x,q.y,q.z+.02,.075,.075,.085,Z,12,8);q=pts[0];m.orb(q.x,q.y,q.z,.085,.085,.06,Z,12,8)
        for e in(-1,1):m.line([pts[-1]+Vector((-v.y,v.x,0))*e*.03+Vector((0,0,.05+.07*t))+v*(.05*t*t) for t in np.linspace(0,1,6)],.012,Z,5)
    m.beam((x,y,z),(x,y,z+.42),.06,D,12);m.orb(x,y,z+.44,.09,.09,.06,Z,12,8)
    def ring(r,ax,th,c,w_=1.):
        ax=Vector(ax).normalized();u=ax.orthogonal().normalized();v=ax.cross(u)
        for k in((-.5,.5) if w_>1 else (0,)):m.line([C+(u*cos(t)+v*sin(t))*r+ax*(k*.05) for t in np.linspace(0,tau,97)],th,c,10)
        return u,v
    L=math.radians(37.5);pol=Vector((0,cos(L),sin(L)));ec=Vector((sin(math.radians(23.5)),cos(L)*cos(math.radians(23.5)),sin(L)*cos(math.radians(23.5))))
    u,v=ring(R,(0,0,1),.030,Z,2);ring(R,(1,0,0),.026,Z,2);ring(R*.93,pol,.022,D,2);ring(R*.85,(1,.0,.0),.018,Z);ring(R*.85,(.5,-.62*sin(L),.62*cos(L)),.018,Z);ring(R*.80,ec,.022,'d9b45a',2);ring(R*.62,(-.7,.4*sin(L),-.4*cos(L)),.016,D)
    for t in np.linspace(0,tau,25)[:-1]:q=C+(u*cos(t)+v*sin(t))*R;m.beam(q+Vector((0,0,.025)),q+Vector((0,0,.05)),.010,'e6c86a',5)
    m.beam(C-pol*R*1.04,C+pol*R*1.04,.016,D,8);m.orb(C.x,C.y,C.z,.105,.105,.105,'5a7a9a',16,10)
def cheugugi(s,m,x,y):
    """측우대와 측우기"""
    AP.stones(s,x,y,.96,.62,0,-.03,.17,AP.col(JJ.PAL,1),.03);AP.stones(s,x,y,.74,.44,0,.13,.46,AP.col(JJ.PAL,1),.02);z=G+.56;m.beam((x,y,z),(x,y,z+.36),.095,'4a5058',24)
    for k in(.01,.18,.355):m.beam((x,y,z+k-.012),(x,y,z+k+.012),.104,'5c636c',24)
    m.beam((x,y,z+.352),(x,y,z+.369),.080,'20262c',24);m.beam((x+.02,y,z+.2),(x+.03,y,z+.60),.008,'b18052',6)
def pyeong(w,x,y,a,W=2.6,D=1.7,H=.40):
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v)
    for u in(-W/2+.14,W/2-.14):
        for v in(-D/2+.12,D/2-.12):w.box(*T(u,v),G+H/2-.01,.12,.12,H,'7a4a2c',a)
    n=round(W/.22)
    for i in range(n):w.box(*T(-W/2+W/n*(i+.5),0),G+H,W/n-.012,D,.05,('a8764a','b18052','9c6c42')[i%3],a)
    for v in(-D/2,D/2):w.box(*T(0,v),G+H-.07,W+.02,.07,.13,'8a5834',a)
    return T,G+H+.026
def sewing(w,p,j,x,y,a):
    """바느질 평상: 비단 필, 반짇고리, 짓다 만 저고리, 화로"""
    T,z=pyeong(w,x,y,a);ca,sa=cos(a),sin(a);d=Vector((ca,sa,0));rs=random.Random(77)
    for k,(u,v,h) in enumerate([(-.95,-.45,0),(-.95,-.22,0),(-.95,.01,0),(-.95,-.335,1),(-.95,-.105,1),(-.95,-.22,2)]):   # 비단 필
        q=Vector((*T(u,v),z+.105+.185*h));c=SILK[(k*3+1)%8];p.beam(q-d*.28,q+d*.28,.105,c,18)
        for e in(-1,1):p.beam(q+d*e*.281,q+d*e*.286,.075,'f7f0dc',16);w.beam(q+d*e*.284,q+d*e*.292,.022,'8a5834',8)
    L=[(0,.30),(.16,.32),(.66,.30),(.67,.08),(.25,.05),(.25,-.30),(0,-.33)];P=[T(.12+u,v-.10) for u,v in L]+[T(.12-u,v-.10) for u,v in L[::-1][1:-1]]   # 저고리
    for k,(zz,c) in enumerate(((.006,'e8b84a'),)):p.mesh([(*q,z+zz) for q in P],[tuple(range(len(P)))],c)
    for e in(-1,1):p.box(*T(.12+e*.70,.09),z+.008,.075,.22,.006,'f7f0dc',a);p.box(*T(.12+e*.64,.09),z+.0085,.05,.22,.006,'b8303c',a)
    p.box(*T(.12,.20),z+.010,.20,.05,.006,'f7f0dc',a);p.box(*T(.18,-.04),z+.010,.045,.34,.005,'b8303c',a+.12);p.box(*T(.08,-.06),z+.010,.045,.36,.005,'b8303c',a-.10)
    q=T(.98,.42);w.box(*q,z+.075,.44,.44,.15,'8f2c20',a+.2)   # 반짇고리
    for i,c in enumerate(('2f5a9a','e0ac3a','3f9a6a','e07a8c','7a4a9a','b8303c')):t=tau*i/6;o=(q[0]+.12*cos(t),q[1]+.12*sin(t),z+.15);p.beam(o,(o[0],o[1],z+.215),.042,c,10);w.beam((o[0],o[1],z+.21),(o[0],o[1],z+.222),.048,'e6d0a0',10)
    for i in range(5):p.box(*T(.72+.02*i,-.52+.015*i),z+.008+.012*i,.42-.03*i,.30,.011,SILK[(i*5+2)%8],a+rs.gauss(0,.12))
    q=T(1.68,-.1);w.beam((*q,G+.10),(*q,G+.30),.15,'34302f',22,.24);w.beam((*q,G+.30),(*q,G+.325),.265,'443e3c',22);[w.beam((q[0]+.13*cos(t),q[1]+.13*sin(t),G),(q[0]+.13*cos(t),q[1]+.13*sin(t),G+.13),.025,'34302f',7) for t in(.5,2.6,4.7)];p.beam((*q,G+.31),(*q,G+.332),.215,'8a8078',20);[p.orb(q[0]+rs.uniform(-.13,.13),q[1]+rs.uniform(-.13,.13),G+.34,.035,.035,.025,rs.choice(('e2602a','5a3a34','f0a040')),7,5) for _ in range(26)]
def edge(nm,x,y0,y1):
    """기단 앞선: 남쪽에서 북으로 가며 처음 만나는 기단"""
    o=bpy.data.objects[nm];I=o.matrix_world.inverted();dg=bpy.context.evaluated_depsgraph_get();h=o.ray_cast(I@Vector((x,y0,.32)),(I.to_3x3()@Vector((0,1,0))).normalized(),distance=y1-y0);return (o.matrix_world@h[1]).y if h[0] else None
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(3535);rs=random.Random(3535);AP.turfproto();s,soil,gs,j=(K.Q() for _ in range(4));T_,E_,g=[],[],[];m=0
    w,p,Qs,b=B('내전 뜰 나무 살림','단청 나무',CN),B('내전 뜰 비단과 소품','회벽',CN),B('내전 뜰 등 받침','화강암 v06',CN),B('내전 뜰 등 비단','등 비단',CN,smooth=True);mt=B('혼천의','단청 나무',CN)
    TR=A(list(AP.trees((8,50,482,512)))+[(0,0)]);skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.1;dl={}
    def light(x,y,z,en,r=.2):
        if (en,r) not in dl:d=dl[en,r]=bpy.data.lights.new('내전 뜰 등 빛','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('내전 뜰 등 빛',dl[en,r]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    def bed(x0,x1,y0,y1,r):
        nonlocal m
        P,c=BJ.rrect(x0,x1,y0,y1,r);m+=AG.lawn(s,gs,P,c,skip,rs,T_,E_)
    # 1 자경전 앞뜰
    yb=edge('자경전 기단',82,466,490) or 480.7;print('자경전 기단 앞선',yb);n=round((yb-.9-464.6)/.82);y=np.linspace(464.6,yb-.75,n+1)
    for u,l in((-.62,1.2),(.62,1.2)):AP.stones(s,np.full(n,82+u),(y[:-1]+y[1:])/2,l,np.diff(y)-.03,RG.normal(0,.006,n),-.05,.16,AP.col(JJ.PAL,n),.04)
    for i in range(2):AP.stones(s,82,yb-.18-.34*i,2.8,.36,0,-.05,.05+.56*(2-i)/3,AP.col(JJ.PAL,1),.03)
    g+=[M.flags('자경전 앞 박석',(70.2,92.0,yb-3.6,yb-.2),lambda x,y:((np.abs(x-82)>1.35)&(y<yb-.35)&(y>yb-2.9+.35*np.sin(x*.9)))*1.,.70,q=s,und=soil)]
    bed(70.4,79.4,466.2,yb-4.6,2.2);bed(84.6,91.8,466.2,yb-4.6,2.2);bed(101.6,110.8,466.2,474.2,2.2)
    BJ.pine(73.0,469.2,5.2,rs);BJ.pine(108.2,470.4,5.8,rs)
    sewing(w,p,j,88.2,yb-2.2,.06);light(87.2,yb-3.2,1.6,85.,.4)
    for i,(x,yy) in enumerate(((79.6,yb-.9),(84.4,yb-.9),(74.2,yb-.9),(71.4,yb-1.0),(102.4,476.4),(106.0,476.4))):AP.stones(s,x,yy,.84,.84,0,0,.32,AP.col(JJ.PAL,1),.04);M.pot(j,x,yy,1.15,('e8e4da','39424a')[i%2]);kkot.bush(('모란','영산홍','철쭉')[i%3],x,yy,G+.68,.50,CN,rs)
    # 2 흠경각 뒤뜰(함원전 앞)
    hx,hy=-43.6,434.6;t=lambda x,y,k:np.hypot(x-hx,(y-hy)/k)
    g+=[M.flags('흠경각 뒤뜰 박석',(-51.4,-29.6,430.4,441.0),lambda x,y:((t(x,y,.92)<3.7)|(np.abs(y-hy-.2-.5*np.sin(x*.4))<1.15)&(x>-43)&(x<-30.2)|(np.abs(x+38.4)<1.2)&(y>434)&(y<440.4))*1.,.70,q=s,und=soil)]
    honcheon(s,mt,hx,hy);cheugugi(s,mt,-38.9,432.2);bed(-36.6,-30.0,436.9,440.6,1.3);bed(-51.6,-48.4,430.6,440.6,1.3);light(hx+1.5,hy-1.7,.55,70.,.3);light(hx-1.6,hy-1.2,.55,45.,.3)
    # 3 흥복전 동쪽 뜰
    bed(15.6,37.0,497.0,505.4,2.8);BJ.pine(19.2,502.4,7.2,rs);BJ.pine(33.2,500.6,5.6,rs);BJ.pine(23.6,499.4,4.2,rs)
    g+=[M.flags('비단 널기 박석',(14.6,29.0,487.6,496.2),lambda x,y:((np.abs(x-21.4)/6.4)**4+(np.abs(y-491.8)/3.7)**4<1)*1.,.74,q=s,und=soil)]
    silk(w,p,20.6,493.9,.03,7.6,2);silk(w,p,22.0,491.0,-.05,5.8,5)
    for (x,y),c in zip(((17.0,489.6),(18.5,489.0),(16.6,491.2)),('2f5a9a','b8303c','e0ac3a')):vat(w,p,x,y,c)
    for x,y,e in((14.9,488.0,1),(15.0,495.6,1)):DR.stand(w,Qs,b,x,y,G-.01,e,3600+int(x));light(x-e*.27,y,1.2,165.)
    for x,y in((20.4,489.4),(24.2,488.8)):light(x,y,1.3,95.,.5)
    for i,(x,y,e) in enumerate(((79.9,466.0,1),(84.2,471.6,-1),(100.6,475.2,-1),(-46.4,440.7,1),(-31.0,432.0,-1))):DR.stand(w,Qs,b,x,y,G-.01,e,3650+i);light(x-e*.27,y,1.2,165.)
    DR.nolight([DR.soft(b.done())]);[q.done() for q in(w,p,Qs,mt)]
    T=np.concatenate(T_);N.scatter('내전 뜰 잔디결',T[:,:3],T[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.45];q=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('내전 뜰 풀',q,RG.uniform(.35,1.,len(q)),'풀',CN)
    K.make('내전 뜰 독',[(j,'옹기')],CN);K.make('내전 뜰 돌',[(s,'화강암 v06')],CN);K.make('내전 뜰 흙',[(soil,'마사토')],CN);K.make('내전 뜰 잔디 땅',[(gs,'grass_path_2')],CN);random.setstate(st);print('내전 뜰: 꽃',m,'잔디결',len(T),'풀',len(q))
