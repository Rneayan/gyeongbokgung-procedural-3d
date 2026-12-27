"""v34 서쪽 각사 마당: 근정전 서쪽, 나란히 선 네 채와 작은 한 채 앞의 큰 빈 마당. v33까지는 흙바닥뿐이었고 전각에 섬돌도 없었다.
전각의 자리와 모양은 지도(OpenStreetMap)를 따랐고, 이 일대가 궐 안 관청(궐내각사) 자리라는 점만 자료를 따랐다. 네 채가 어느 관청이었는지는 확인하지 못해 현판을 달지 않았다.
돌길, 섬돌, 화단, 큰 나무, 책판 찍는 마당, 가마, 등불은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import nature as N,kkotdam as K,madang as M,apmadang as AP,apgil as AG,bukjeong as BJ,jojeong as JJ,chunbang as CB,deungrong as DR,kkot,lib
from lib import B,mul
A=np.asarray;RG=np.random.default_rng(3434);CN='40   서쪽 각사 마당  /  Western offices yard';G=BJ.G
YP=234.6;H4=((-168.1,241.1),(-157.0,241.5),(-145.8,241.7),(-134.7,241.7),(-117.0,250.6));CX,CY=-146.,223.2;TX,TY=-167.6,224.4
WD=('5a3a26','644430','4e3222','70503a')
def block(w,p,x,y,z,a,ink=0,up=0):
    """책판 한 장. up이면 세워 꽂은 모양"""
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v);c='1e1c1e' if ink else random.choice(WD)
    if up:w.box(x,y,z+.13,.034,.50,.25,c,a);[w.box(*T(0,e*.262),z+.13,.052,.034,.275,'8a5834',a) for e in(-1,1)];return
    w.box(x,y,z+.018,.50,.25,.036,c,a);[w.box(*T(e*.262,0),z+.022,.034,.275,.054,'8a5834',a) for e in(-1,1)]
    for i in range(17):   # 돋을새김 글줄
        if i==8:continue
        v=.105
        while v>-.10:l=random.uniform(.012,.020);w.box(*T(-.215+.0269*i,v-l/2),z+.038,.016,l,.006,'2c2628' if ink else mul('9a7450',random.uniform(.9,1.1)),a);v-=l+.007
def shelf(w,p,x,y,a,L=3.0):
    """책판을 세워 꽂은 시렁"""
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v)
    for u in np.linspace(-L/2,L/2,4):
        for v in(-.27,.27):w.box(*T(u,v),G+.98,.085,.085,1.98,'7a4a2c',a)
    for k in range(4):
        z=G+.24+.44*k
        for v in(-.27,.27):w.box(*T(0,v),z-.035,L+.12,.065,.075,'8a5834',a)
        w.box(*T(0,0),z-.012,L,.50,.024,'9c6c42',a)
        if k<4:
            u=-L/2+.10
            while u<L/2-.08:
                if random.random()>.07:block(w,p,*T(u,random.uniform(-.012,.012)),z,a+random.gauss(0,.012),0,1)
                u+=.062
                if any(abs(u-q)<.06 for q in np.linspace(-L/2,L/2,4)):u+=.10
    # 비를 막는 널지붕
    for e in(-1,1):
        n=Vector((-sa*e,ca*e,0));o=Vector((*T(0,0),G+2.36))
        for i in range(round((L+.7)/.20)):
            u=-(L+.7)/2+.10+i*.20;q=o+Vector((ca*u,sa*u,0));w.beam(q,q+n*.62+Vector((0,0,-.30)),.045+.008*(i%2),('8a5a36','9c6c42','7a4a2c')[i%3],4,.045)
    w.beam((*T(-(L+.8)/2,0),G+2.40),(*T((L+.8)/2,0),G+2.40),.07,'5a3a26',10)
    for u in(-L/2,L/2):w.beam((*T(u,0),G+1.9),(*T(u,0),G+2.36),.05,'7a4a2c',8);w.box(*T(u,0),G+1.95,.08,.66,.08,'8a5834',a)
def press(w,p,x,y,a):
    """책판을 찍는 평상: 먹 묻힌 책판, 종이, 먹그릇, 솔, 갓 찍은 장"""
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v)
    for u in(-1.05,1.05):
        for v in(-.55,.55):w.box(*T(u,v),G+.19,.11,.11,.40,'7a4a2c',a)
    for i in range(11):w.box(*T(-1.1+i*.22,0),G+.41,.208,1.34,.045,('a8764a','b18052','9c6c42')[i%3],a)
    for v in(-.65,.65):w.box(*T(0,v),G+.35,2.44,.06,.12,'8a5834',a)
    z=G+.434;block(w,p,*T(-.10,-.10),z,a,1)
    P=[];n=9   # 책판에서 떼어 올리는 종이
    for i in range(n):
        t=i/(n-1);u=-.10-.25+.50*t;h=.046+max(0,t-.35)**1.8*.62;P+=[(*T(u-.10*max(0,t-.6),-.10+v),z+h) for v in(-.15,.15)]
    p.mesh(P,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],'faf4e4')
    for k in range(14):p.box(*T(.72+random.gauss(0,.004),.12+random.gauss(0,.004)),z+.004+.007*k,.56,.36,.006,mul('f6eedb',random.uniform(.96,1.02)),a+random.gauss(0,.012))
    for k,(u,v) in enumerate(((-.78,.22),(-.80,-.30))):   # 찍어 낸 장
        for j in range(3):p.box(*T(u+random.gauss(0,.012),v+random.gauss(0,.012)),z+.003+.004*j,.54,.32,.003,'faf4e4',a+random.gauss(0,.05))
        for i in range(17):
            if i!=8:p.box(*T(u-.215+.0269*i,v-.004*(i%3)),z+.0135,.012,.20-.02*(i%4),.0012,'2c2628',a)
    q=T(.18,.42);w.beam((*q,z),(*q,z+.07),.12,'2f3338',18,.14);p.beam((*q,z+.06),(*q,z+.072),.125,'141416',18)
    for u,v,b in((.42,.44,.5),(-.02,.46,2.2)):
        q=T(u,v);d=Vector((cos(a+b),sin(a+b),0));o=Vector((*q,z+.035));w.beam(o-d*.11,o+d*.07,.022,'b18052',8);w.beam(o+d*.07,o+d*.15,.040,'2a2624',10,.050)
def gama(w,p,g_,x,y):
    """받침 위에 내려놓은 가마"""
    for e in(-1,1):w.box(x,y+e*.62,G+.13,1.25,.16,.26,'8a5834');w.beam((x+e*.47,y-1.95,G+.46),(x+e*.47,y+1.95,G+.46),.045,'7a2a1e',12);[w.beam((x+e*.47,y+f*1.78,G+.46),(x+e*.47,y+f*1.96,G+.46),.052,'d9a53a',12) for f in(-1,1)]
    z=G+.50;w.box(x,y,z,.98,1.06,.10,'6a241a');w.box(x,y,z+.62,.84,.92,1.14,'2a3a4a')
    for e in(-1,1):
        for f in(-1,1):w.box(x+e*.45,y+f*.49,z+.62,.075,.075,1.20,'8f2c20')
    for h in(.08,.40,1.17):
        for e in(-1,1):w.box(x+e*.45,y,z+h,.06,.98,.06,'8f2c20');w.box(x,y+e*.49,z+h,.90,.06,.06,'8f2c20')
    for e in(-1,1):   # 아래 널: 꽃무늬, 위: 발
        for k in(-1,0,1):
            q=(x+e*.452,y+k*.29);w.box(*q,z+.24,.03,.25,.25,('2f7a5e','2f5a8a','2f7a5e')[k+1]);[p.orb(q[0]+e*.020,q[1]+.055*cos(t),z+.24+.055*sin(t),.012,.034,.034,'e2788a' if k else 'e6c04a',8,5) for t in np.linspace(0,tau,6)[:-1]];p.orb(q[0]+e*.026,q[1],z+.24,.014,.026,.026,'e6a93c',8,5)
        for i in range(22):w.box(x+e*.45,y,z+.46+.031*i,.016,.86,.017,('c9a654','d8b868')[i%2])
        for f in(-.28,0,.28):p.box(x+e*.462,y+f,z+.78,.006,.022,.70,'a8332a')
        for i in range(22):w.box(x,y+e*.49,z+.46+.031*i,.80,.016,.017,('c9a654','d8b868')[i%2])
        w.box(x,y+e*.49,z+.24,.80,.03,.25,'2f5a8a');[p.orb(x+.06*cos(t),y+e*.512,z+.24+.06*sin(t),.036,.012,.036,'e2788a',8,5) for t in np.linspace(0,tau,6)[:-1]];p.orb(x,y+e*.518,z+.24,.028,.014,.028,'e6a93c',8,5)
    n=9;m=13;V=[];F=[];zt=z+1.22   # 지붕: 네 귀가 들린 곡선
    for i in range(n):
        t=i/(n-1);k=(1-t);r=.09+.60*k;h=.44*t**.72
        for j in range(4*m):
            s_,u=divmod(j,m);v=-1+2*u/m;X,Y=[(v,-1),(1,v),(-v,1),(-1,-v)][s_];V.append((x+X*r,y+Y*(r+.06*k),zt+h+.085*k*k*(max(abs(X),abs(Y))*min(abs(X),abs(Y)))**3))
    for i in range(n-1):
        for j in range(4*m):a,b=i*4*m+j,i*4*m+(j+1)%(4*m);F.append((a,b,b+4*m,a+4*m))
    w.mesh(V,F,'23262e');w.box(x,y,zt-.005,1.22,1.32,.03,'8f2c20')
    for j in range(4):
        L=[Vector(V[i*4*m+j*m]) for i in range(n)];w.line([q+Vector((0,0,.012)) for q in L],.024,'d9a53a',7);q=L[0];w.orb(q.x,q.y,q.z+.02,.04,.04,.04,'e6b84a',9,6)
        c=q+Vector((0,0,-.03));p.line([c,c+Vector((0,0,-.16))],.007,'c4322a',5);p.orb(c.x,c.y,c.z-.18,.028,.028,.028,'e6a93c',8,6)
        for k in range(9):t=tau*k/9;p.beam((c.x+.012*cos(t),c.y+.012*sin(t),c.z-.20),(c.x+.024*cos(t),c.y+.024*sin(t),c.z-.36),.006,'c4322a',4)
    for r,h in((.12,.46),(.075,.54),(.10,.62),(.05,.71)):w.orb(x,y,zt+h,r,r,r*.62,'d9a53a',14,8)
    AP.stones(g_,x-1.15,y+.1,.85,.48,pi/2,0,.24,AP.col(JJ.PAL,1),.05)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(3434);rs=random.Random(3434);AP.turfproto();CB.RG=np.random.default_rng(3435);s,soil,gs=(K.Q() for _ in range(3));T_,E_,g=[],[],[];m=0
    w,p,Qs,b=B('각사 나무 살림','단청 나무',CN),B('각사 소품','회벽',CN),B('각사 등 받침','화강암 v06',CN),B('각사 등 비단','등 비단',CN,smooth=True);TR=np.r_[AP.trees((-186,-104,208,262)),[[TX,TY]]];skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.1
    CB.lane(s,-177.6,-106.4,YP)
    for x,yb in H4:   # 섬돌과 어귀 돌길
        n=max(3,round((yb-1.5-YP-1.75)/.86));y=np.linspace(YP+1.78,yb-1.42,n+1);AP.stones(s,np.full(n,x),(y[:-1]+y[1:])/2,1.9,(y[1]-y[0])-.03,RG.normal(0,.008,n),-.05,.17,AP.col(JJ.PAL,n),.04)
        for i in range(4):AP.stones(s,x,yb-.16-.33*i,2.7,.35,0,-.05,.05+.90*(4-i)/5,AP.col(JJ.PAL,1),.03)
        for e in(-1,1):AP.stones(s,x+e*1.50,yb-.68,1.36,.30,pi/2,-.05,.48,AP.col(JJ.PAL,1),.05)
    for x0,x1,y0,y1 in((-177.4,-157.6,216.4,231.4),(-134.4,-112.4,216.4,231.4)):P,c=BJ.rrect(x0,x1,y0,y1,3.0);m+=AG.lawn(s,gs,P,c,skip,rs,T_,E_)
    for x,y,h in((-175.0,219.0,5.2),(-117.2,227.6,6.6),(-130.6,220.0,5.6),(-121.6,219.2,4.4)):BJ.pine(x,y,h,rs)
    q=bpy.data.objects.get('큰 느티 0');h=max(c[2] for c in q.bound_box);o=bpy.data.objects.new('각사 회화나무',q.data);o.location=(TX,TY,G);o.rotation_euler[2]=.7;o.scale=(13.2/h,)*3;N.coll(CN).objects.link(o)
    g+=[M.flags('각사 마당 박석',(-156.6,-135.4,214.6,232.9),lambda x,y:((np.abs(x-CX)/8.8)**4+(np.abs(y-CY)/7.4)**4<1)|(np.abs(x-CX)<1.7)&(y>CY)&(y<232.6),.74,q=s,und=soil)]
    g+=[M.flags('가마 자리 박석',(-130.4,-121.0,236.2,243.6),lambda x,y:((np.abs(x+125.7)/3.5)**3+(np.abs(y-239.9)/3.0)**3<1)*1.,.70,q=s,und=soil)]
    shelf(w,p,-151.4,226.6,pi/2-.04);shelf(w,p,-147.2,228.9,.03,2.6);press(w,p,-147.4,223.6,.10);press(w,p,-143.6,221.6,-.22);gama(w,p,s,-125.7,239.5)
    for x,y,a in((-148.9,221.9,.3),(-144.9,219.9,-.2)):   # 찍을 책판 더미
        for k in range(6):block(w,p,x+rs.gauss(0,.012),y+rs.gauss(0,.012),G+.03+.056*k,a+rs.gauss(0,.05))
    j=K.Q()
    for i,(x,yb) in enumerate(H4):
        for e in(-1,1):X,Y=x+e*2.45,yb-.85;AP.stones(s,X,Y,.84,.84,0,0,.34,AP.col(JJ.PAL,1),.04);M.pot(j,X,Y,1.18,('39424a','e8e4da','b8693a','2f5a6a','39424a')[i]);kkot.bush(('모란','영산홍','철쭉','모란','영산홍')[i],X,Y,G+.71,.50,CN,rs)
    K.make('각사 화분',[(j,'옹기')],CN);dl={}
    def light(x,y,z,en,r=.2):
        if (en,r) not in dl:d=dl[en,r]=bpy.data.lights.new('각사 등 빛','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('각사 등 빛',dl[en,r]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for i,(x,y,e) in enumerate(((-174.6,236.9,1),(-162.5,236.9,-1),(-154.2,236.9,1),(-140.2,236.9,-1),(-131.8,236.9,-1),(-110.2,236.9,-1),(-156.2,232.4,1),(-135.8,232.4,-1),(-154.6,218.4,1),(-137.6,218.6,-1))):DR.stand(w,Qs,b,x,y,G-.01,e,3500+i);light(x-e*.27,y,1.2,165.)
    for x,y in((TX+1.8,TY-1.8),(TX-1.6,TY+1.9)):light(x,y,1.0,170.,.5)
    for x,y,e in((-149.6,225.4,75.),(-145.2,222.6,75.),(-126.8,237.4,70.)):light(x,y,1.7,e,.5)
    DR.nolight([DR.soft(b.done())]);[q.done() for q in(w,p,Qs)]
    T=np.concatenate(T_);N.scatter('각사 잔디결',T[:,:3],T[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.45];q=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('각사 풀',q,RG.uniform(.35,1.,len(q)),'풀',CN)
    K.make('각사 돌',[(s,'화강암 v06')],CN);K.make('각사 흙',[(soil,'마사토')],CN);K.make('각사 잔디 땅',[(gs,'grass_path_2')],CN);random.setstate(st);print('각사 마당: 꽃',m,'잔디결',len(T),'풀',len(q))
