"""v28 태원전: 태원전 두 뜰과 건숙문 안뜰, 건숙문 앞마당, 문경전 터.
자료로 확인한 것: 태원전은 1867년 중건 때 처음 지어진 빈전이고, 앞면이 복도를 거쳐 경안문으로 이어지며, 앞쪽에 문경전이 있었다(한국민족문화대백과사전).
박석과 돌길, 잔디밭, 소나무와 흰 꽃, 터의 자리와 칸수, 등불은 연출이다. 태원전 축이 18.6도 틀어져 있어서 축에 맞춘 자리에서 지은 뒤 한꺼번에 돌린다."""
import bpy,math,random
import numpy as np
from math import pi,tau
from mathutils import Matrix
import nature as N,kkotdam as K,apmadang as AP,naejeon as NJ,apgil as AG,bukjeong as BJ,madang as M,deungrong as DR,jogak as J,kkot
from lib import B
A=np.asarray;RG=np.random.default_rng(2828);CN='33   태원전  /  Royal shrine';G=.05;AX=.3251;OX,OY=-247.77,677.14
def loc(u,v):c,s=math.cos(AX),math.sin(AX);return OX+c*u-s*v,OY+s*u+c*v
def pepper(p,x,y,z,a,L,c,dz=0.):
    """붉은 고추 한 개: 끝이 가늘고 살짝 굽은 몸통과 초록 꼭지"""
    d=A([math.cos(a),math.sin(a),dz]);d/=np.linalg.norm(d);q=A([x,y,z]);m=q+d*L*.55+A([-d[1],d[0],0])*L*.07;e=q+d*L
    p.beam(tuple(q),tuple(m),L*.085,c,6,L*.075);p.beam(tuple(m),tuple(e),L*.075,c,6,L*.012);p.beam(tuple(q-d*L*.13),tuple(q),L*.022,'5d7a3a',5,L*.05)
def jang(rs):
    """장고: 돌길, 고추 말리는 채반, 메주 걸이, 금줄, 물통, 등불. 세 구역으로 나뉜 배치는 그대로 둔다"""
    s,soil=K.Q(),K.Q();w,p,r,Qs,b=B('장고 나무','단청 나무',CN),B('장고 고추','회벽',CN),B('장고 짚','회벽',CN,smooth=True),B('장고 등 받침','화강암 v06',CN),B('장고 등 비단','등 비단',CN,smooth=True);g=[]
    for nm,box,f in(('장고 앞 박석',(-94,-83,611,631),lambda x,y:np.maximum(NJ.path(-91.4,-88.4,617.4,629.4)(x,y),NJ.path(-90,-84.6,619,621.6)(x,y)*.9)),('장고 가운데 박석',(-93,-88,626,641),lambda x,y:NJ.path(-91.0,-89.4,633.2,638.8)(x,y)),('장고 뒤 박석',(-94,-86,641,660),lambda x,y:NJ.path(-91.8,-88.8,642.6,655.6)(x,y))):g.append(M.flags(nm,box,f,.62,q=s,und=soil))
    # 고추 채반
    red=('c8281c','b01f18','d83a22','9c1a16','c23420')
    for x,y,R,k in((-86.6,623.0,.66,0),(-85.2,621.9,.60,0),(-84.9,625.0,.62,1),(-83.6,623.2,.56,0),(-87.6,644.6,.60,0)):
        z=G+.42
        for i in range(4):t=i*pi/2+.5;w.beam((x+R*.72*math.cos(t),y+R*.72*math.sin(t),G),(x+R*.60*math.cos(t),y+R*.60*math.sin(t),z),.028,'8a6238',6)
        for i in range(2):t=i*pi/2+.5;w.beam((x-R*.8*math.cos(t),y-R*.8*math.sin(t),z-.02),(x+R*.8*math.cos(t),y+R*.8*math.sin(t),z-.02),.024,'8a6238',6)
        w.beam((x,y,z),(x,y,z+.03),R*.97,'c79a5a',28,R);t=np.linspace(0,tau,29);w.line([(x+R*math.cos(q),y+R*math.sin(q),z+.055) for q in t],.036,'b07f42',7)
        n=int(150*(R/.6)**2)
        for i in range(n):
            q=RG.random()**.5*R*.86;a=RG.uniform(0,tau);u,v=x+q*math.cos(a),y+q*math.sin(a);h=z+.05+.045*RG.random()*(1-q/R)
            if k:p.box(u,v,h,.075,.032,.022,('f3ead0','e9dcb8','f8f2e0')[i%3],RG.uniform(0,pi))
            else:pepper(p,u,v,h,RG.uniform(0,tau),RG.uniform(.10,.15),red[i%5],RG.uniform(-.12,.12))
    # 메주 걸이
    X0,Y0,Y1=-82.5,619.6,622.4
    for y in(Y0,Y1):w.beam((X0-.34,y,G),(X0,y,1.95),.042,'7a5230',7);w.beam((X0+.34,y,G),(X0,y,1.95),.042,'7a5230',7)
    w.beam((X0,Y0-.25,1.92),(X0,Y1+.25,1.92),.045,'8a6238',8)
    for i in range(6):
        y=Y0+.26+i*(Y1-Y0-.52)/5
        for j in range(2):
            z=1.40-j*.52;p.box(X0,y,z,.24,.20,.17,('b98a4c','a87a40','c2965a')[(i+j)%3],rs.uniform(-.25,.25));[r.beam((X0+e*.05,y,z+.09),(X0,y,z+(.50 if j==0 else .42)),.010,'d9c48a',5) for e in(-1,1)];r.line([(X0+.125*math.cos(q)*1.02,y+.105*math.sin(q)*1.02,z) for q in np.linspace(0,tau,9)],.011,'d9c48a',5)
    # 물통
    for x,y in((-87.4,626.4),(-88.0,650.6)):
        w.beam((x,y,G),(x,y,G+.40),.19,'a87848',14,.23);w.beam((x,y,G+.36),(x,y,G+.405),.20,'3f6f8a',14,.20);t=np.linspace(0,tau,17)
        for h,q in((.09,.205),(.32,.227)):w.line([(x+q*math.cos(i),y+q*math.sin(i),G+h) for i in t],.013,'4a3524',5)
        w.line([(x+.22*math.cos(i),y,G+.40+.24*math.sin(i)) for i in np.linspace(0,pi,9)],.014,'6a4a2c',6)
    # 금줄: 독 목에 새끼줄을 두르고 고추, 숯, 흰 종이를 끼운다
    L=[o for o in bpy.data.objects if o.name.split('.')[0]=='독' and o.dimensions.z>.9];key=lambda o:(o.location.x>-95.5)*2+(o.dimensions.z>1.2)+rs.random();L=sorted(L,key=key,reverse=True)[:22];prof={}
    for o in L:
        me=o.data
        if me.name not in prof:v=A([q.co[:] for q in me.vertices]);H=v[:,2].max();q=np.hypot(v[:,0],v[:,1]);prof[me.name]=(H*.70,q[np.abs(v[:,2]-.70*H)<.03*H].max())
        h,R=prof[me.name];k=o.scale.x;x,y,z=o.location;h=h*o.scale.z;R=R*k+.018;t=np.linspace(0,tau,41);ph=rs.uniform(0,tau)
        for f in(0,1):r.line([(x+(R+.010*math.cos(q*22+f*pi))*math.cos(q),y+(R+.010*math.cos(q*22+f*pi))*math.sin(q),z+h+.012*math.sin(q*22+f*pi)-.02*math.cos(q*3+ph)) for q in np.linspace(0,tau,133)],.014,('dcc890','c9b06e')[f],5)
        for i in range(9):
            q=ph+i*tau/9;u,v=x+(R+.03)*math.cos(q),y+(R+.03)*math.sin(q);zz=z+h-.03
            if i%3==0:pepper(p,u,v,zz,q,.17,red[i%5],-3.2)
            elif i%3==1:p.beam((u,v,zz+.02),(u+.02*math.cos(q),v+.02*math.sin(q),zz-.12),.020,'26221f',6,.017)
            else:p.box(u+.012*math.cos(q),v+.012*math.sin(q),zz-.075,.012,.055,.15,'fbf6e8',q)
    for x,y in((-84.4,626.6),(-103.6,613.6),(-101.8,612.6),(-93.6,615.6),(-88.6,657.2),(-96.4,656.2),(-109.6,650.4),(-104.6,625.8)):kkot.bush(rs.choice(('들꽃','모란','영산홍')),x,y,G,rs.uniform(.6,.85),CN,rs)
    d=bpy.data.lights.new('장고 등 빛','POINT');d['밤 세기']=165.;d.color=(1,.62,.30);d.shadow_soft_size=.2
    for i,(x,y,e) in enumerate(((-93.4,615.2,1),(-88.0,628.4,-1),(-92.6,625.6,1),(-90.2,639.2,1),(-93.,642.8,1),(-88.4,653.6,-1))):DR.stand(w,Qs,b,x,y,G-.01,e,2960+i);o=bpy.data.objects.new('장고 등 빛',d);o.visible_glossy=False;o.location=(x-e*.27,y,1.2);N.coll(CN).objects.link(o)
    e2=bpy.data.lights.new('장고 은은한 빛','POINT');e2['밤 세기']=95.;e2.color=(1,.66,.36);e2.shadow_soft_size=.6
    for x,y,z in((-87.2,622.4,2.2),(-95.,617.,2.6),(-91.4,636.2,2.2),(-90.,648.,2.2)):o=bpy.data.objects.new('장고 은은한 빛',e2);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    DR.nolight([DR.soft(b.done())]);[q.done() for q in(w,p,r,Qs)];K.make('장고 돌',[(s,'화강암 v06')],CN);K.make('장고 흙',[(soil,'마사토')],CN);print('장고: 금줄',len(L))
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2828);rs=random.Random(2828);AP.turfproto();s0=K.Q();bk=B('태원전 속돌','화강암 v06',CN);NJ.bases(s0,bk,['태원전 기단','경안문 기단','건숙문 기단','공묵재 기단','영사재 기단','숙문당 기단']);bk.done();K.make('태원전 기단 돌',[(s0,'화강암 v06')],CN)
    old=set(bpy.data.objects);s,soil,gs,j_,lf,fl=(K.Q() for _ in range(6));T_,E_,W_,g=[],[],[],[];m=0
    PN=[(-26.,-18.6,7.6),(-20.4,-11.4,6.2),(12.6,-11.,6.8),(-14.,16.2,5.6),(-19.2,43.4,6.4),(-18.2,34.4,4.8),(15.4,43.,5.4)];skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v,_ in PN],0)>.7
    def bed(x0,x1,y0,y1,r=2.,hole=None):
        nonlocal m
        P,c=BJ.rrect(x0,x1,y0,y1,r);h=hole or (lambda x,y:np.ones(np.shape(x),bool));m+=AG.lawn(s,gs,P,c,lambda x,y:skip(x,y)&h(x,y),rs,T_,E_)
    for x,y,h in PN:BJ.pine(x,y,h,rs)
    w,Qs,b=B('태원전 등대','단청 나무',CN),B('태원전 등 받침','화강암 v06',CN),B('태원전 등 비단','등 비단',CN,smooth=True);dl={}
    def light(x,y,z,en,r=.2):
        if en not in dl:d=dl[en]=bpy.data.lights.new(f'태원전 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('태원전 등 빛',dl[en]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    flag=lambda nm,box,f,sp=.72:g.append(M.flags(nm,box,f,sp,q=s,und=soil))
    # 건숙문 앞마당
    NJ.lane(s,.4,-29.,-5.4);flag('태원전 앞 박석',(-19,-1,-31,-23.5),lambda x,y:NJ.path(-17.5,-2.4,-28.6,-25.4)(x,y),.78);bed(-32,-5.4,-22.6,-8.6,2.6);bed(6.,18.4,-19.6,-7.,2.4)
    # 건숙문 안뜰
    flag('태원전 안뜰 박석',(-16,7,4,23),lambda x,y:np.maximum(NJ.path(-3.4,2.2,5.4,21.4)(x,y),NJ.path(-14.5,4.6,18.6,21.2)(x,y)));bed(-16.4,-5.8,5.8,16.8);S_=[(3.9,9.4,.95)]
    # 태원전 서쪽 뜰과 동쪽 뜰
    flag('태원전 서쪽 박석',(-23,-5.4,30.5,48),lambda x,y:np.maximum(NJ.path(-11.4,-6.4,31.6,46.6)(x,y),NJ.path(-21,-7,44.6,46.8)(x,y)));bed(-21.4,-13.4,31.8,43.2,1.8)
    flag('태원전 동쪽 박석',(3.6,20,31.5,48),lambda x,y:np.maximum(NJ.path(4.8,8.8,32.4,46.8)(x,y),NJ.path(5,18.6,44.8,46.8)(x,y)));bed(11.,18.8,33.,43.4,1.8)
    S_+=[(-13.6,46.2,.9)];[BJ.seat(*q) for q in S_];BJ.pads(lf,fl,S_)
    for x,y in((-15.4,40.6),(-20.2,38.6),(-14.6,33.4),(12.6,35.),(17.4,37.6),(12.4,40.8),(-7.4,7.6),(-14.2,8.),(-6.8,15.),(8.2,-9.2),(-8.2,-20.),(-29.2,-11.)):kkot.bush(('모란','들꽃','모란')[int(abs(x*7))%3],x,y,G+.06,rs.uniform(.75,1.0),CN,rs)
    ds=AP.proto('드므 받침',lambda:J.dais(.80,.26,.0135),'화강암 v06');gm=[q for q in bpy.data.meshes if q.name.startswith('원형 괴석')] or [o.data for o in bpy.data.objects if o.name.startswith('괴석')]
    def put(nm,me,x,y,z,a=0.,k=1.):o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(k,)*3;N.coll(CN).objects.link(o)
    for i,(x,y) in enumerate(((-9.6,11.4),(14.8,36.2),(-20.,-13.4))):put('괴석 받침',ds,x,y,G+.05,.3);put('괴석',gm[(i+1)%len(gm)],x,y,G+.29,i*2.1,.66)
    dm=[q for q in bpy.data.meshes if q.name.startswith('원형 드므') and '받침' not in q.name]
    for x,y in((-6.9,29.6-24.3),(-12.6,47.4),(8.2,47.6)):
        if dm:put('드므 받침',ds,x,y,G,.2,1.1);put('드므',dm[0],x,y,G+.27)
    # 문경전 터
    m+=BJ.remains(s,gs,15.2,-28.2,4,2,0.,W_,rs=rs);flag('문경전 터 디딤돌',(5,11,-27,-22.5),lambda x,y:NJ.path(5.6,9.6,-25.,-24.)(x,y)*.8,.7)
    L=[(-2.9,-24.6,1),(3.7,-24.6,-1),(-2.9,-17.4,1),(3.7,-17.4,-1),(-2.9,-9.,1),(3.7,-9.,-1),(-4.2,8.6,1),(3.,14.,-1),(-4.2,17.4,1),(-12.4,34.,1),(-12.4,40.4,1),(-7.,47.2,1),(9.6,35.,-1),(9.6,41.,-1),(-15.6,-26.8,1)]
    for i,(x,y,e) in enumerate(L):DR.stand(w,Qs,b,x,y,G-.01,e,2900+i);light(x-e*.27,y,1.2,165)
    for x,y in((-17.4,37.6),(15.,39.),(-11.,11.),(-22.,-15.),(-12.,-17.),(12.,-13.),(12.6,-28.2),(18.,-28.2)):light(x,y,.6,110,.35)
    DR.nolight([DR.soft(b.done())]);w.done();Qs.done()
    T_=np.concatenate(T_+W_);N.scatter('태원전 잔디결',T_[:,:3],T_[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.7];q=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('태원전 풀',q,RG.uniform(.35,1.0,len(q)),'풀',CN)
    K.make('태원전 돌',[(s,'화강암 v06')],CN);K.make('태원전 흙',[(soil,'마사토')],CN);K.make('태원전 잔디 땅',[(gs,'grass_path_2')],CN);K.make('태원전 수련',[(lf,'Leaf'),(fl,'Leaf')],CN)
    bpy.context.view_layer.update();MX=Matrix.Translation((OX,OY,0))@Matrix.Rotation(AX,4,'Z')
    for o in set(bpy.data.objects)-old:
        if o.users_collection and not o.parent and not any(q.name.startswith('원형') for q in o.users_collection):o.matrix_world=MX@o.matrix_world
    # 둘레 잔디밭의 잔디결 (터와 새 잔디밭 자리는 비운다)
    def free(x,y):
        c,sn=math.cos(AX),math.sin(AX);u,v=c*(x-OX)+sn*(y-OY),-sn*(x-OX)+c*(y-OY);return ~((np.abs(u-15.2)<6.5)&(np.abs(v+28.2)<3.9))
    P,_=BJ.blades((-300,-196,588,684),free,'태원전 앞 잔디결',CN);jang(rs);random.setstate(st);print('태원전: 꽃',m,'잔디결',len(T_),'앞 잔디결',len(P))
