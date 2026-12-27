"""v25 북쪽 안뜰: 흥복전 앞뜰, 전각이 사라진 영훈당 터와 자미당 터, 집경당과 함화당의 기단과 뒷마당, 궁 안 잔디밭의 풀.
자료로 확인한 것: 영훈당은 흥복전 북쪽에 있었고 서쪽으로 함화당과 집경당이 나란하다. 집경당 앞 공터가 영훈당이 있던 자리다(연합뉴스, 서울시). 자미당 터는 교태전 동쪽으로 어림했다.
주춧돌의 칸수와 자리, 잔디밭 모양, 돌길, 꽃과 소나무, 석련지, 등불은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
import nature as N,kkotdam as K,apmadang as AP,jojeong as JJ,naejeon as NJ,apgil as AG,mulga as MG,jogak as J,madang as M,deungrong as DR,kkot
from lib import B
from jogak import V,bx,el
A=np.asarray;RG=np.random.default_rng(2525);CN='30   북쪽 안뜰  /  Northern courts';G=.05;PAL=JJ.PAL;put=lambda *a:NJ_put(*a)
def NJ_put(nm,me,x,y,z,a=0.,s=1.):
    o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(s,)*3 if not hasattr(s,'__len__') else s;N.coll(CN).objects.link(o);return o
def rrect(x0,x1,y0,y1,r,wob=.18,n=96):
    """모서리가 둥근 네모 잔디밭 외곽"""
    c=A([(x0+x1)/2,(y0+y1)/2]);t=np.linspace(0,tau,n+1)[:-1];w,h=(x1-x0)/2,(y1-y0)/2;p=2+2.4*max(0,1-r/min(w,h));R_=(np.abs(np.cos(t)/w)**p+np.abs(np.sin(t)/h)**p)**(-1/p)+wob*np.sin(t*3+x0)+wob*.7*np.sin(t*5+y0);P=np.c_[c[0]+np.cos(t)*R_,c[1]+np.sin(t)*R_];return np.r_[P,P[:1]],c
# ---------- 석련지와 주춧돌 ----------
def seokji(h=.0145):
    """석련지: 돌로 깎은 네모 물통. 옆면에 안상과 넝쿨"""
    b=V((-.98,-.98,-.02),(.98,.98,1.0),h,JJ.ST,2501);b.add(bx((0,0,.10),(.86,.86,.13),.04)).add(bx((0,0,.58),(.90,.90,.36),.11),JJ.LT,.05).cut(bx((0,0,.86),(.70,.70,.34),.09))
    for a in range(4):
        c,s=cos(a*pi/2),sin(a*pi/2)
        for u in np.linspace(-.62,.62,5):b.add(el((c*.90-s*u,s*.90+c*u,.34),(.055+.10*abs(s),.055+.10*abs(c),.085)),None,.02)
        for u,z,r in((0,.64,.20),(-.50,.62,.14),(.50,.62,.14)):
            for k in range(6):q=k*tau/6;b.add(el((c*.905-s*(u+r*.62*cos(q)),s*.905+c*(u+r*.62*cos(q)),z+r*.62*sin(q)),(.050*abs(c)+r*.31*abs(s),.050*abs(s)+r*.31*abs(c),r*.31)),None,.012)
            b.add(el((c*.915-s*u,s*.915+c*u,z),(.058*abs(c)+r*.27*abs(s),.058*abs(s)+r*.27*abs(c),r*.27)),'d8cdb8',.01)
    return b.wob(.03,.0018).floor(0)
def jucho(i):
    """주춧돌: 네모 바닥돌 위에 둥글거나 네모난 자리"""
    h=.0125;b=V((-.56,-.56,-.04),(.56,.56,.42),h,JJ.ST,2510+i);b.add(bx((0,0,.08),(.44+.03*(i%2),.44,.13),.05));b.add(el((0,0,.20),(.38,.38,.34)),None,.025) if i<2 else b.add(bx((0,0,.26),(.27,.27,.10),.04),None,.03);b.cut(bx((0,0,.45),(.6,.6,.10),.012));return b.wob(.05,.004).floor(0)
def seat(x,y,s=1.):
    """석련지 하나와 물, 수련잎"""
    put('석련지',AP.proto('석련지',seokji,'화강암 조각'),x,y,G,RG.normal(0,.05),s)
    w=B('석련지 물','Water',CN,(x,y,G+.76*s));k=.69*s;w.mesh([(-k,-k,0),(k,-k,0),(k,k,0),(-k,k,0)],[(0,1,2,3)],'16343a');w.done()
def pads(lf,fl,L):
    """물통의 수련잎과 꽃 한 송이"""
    rs=random.Random(26)
    for x,y,s in L:
        for i in range(6):
            a=rs.uniform(0,tau);r=rs.uniform(.12,.44)*s;u,v=x+r*cos(a),y+r*sin(a);q=rs.uniform(.11,.17)*s;t=np.linspace(.25,tau-.25,15)+rs.uniform(0,tau);z=G+.775*s+i*.002;P=np.c_[u+q*np.cos(t),v+q*np.sin(t),np.full(15,z)];O=np.tile([u,v,z-.004],(15,1));lf.grid(np.stack([O,P])[None],AP.rgb(rs.choice(('4d8a3f','5f9c48','6ea651'))))
        for k,(m,r0,h0) in enumerate(((8,.105,.05),(6,.066,.09))):
            for j in range(m):
                a=j*tau/m+k*.4;c,sn=cos(a),sin(a);P=[[(x+c*r-sn*w,y+sn*r+c*w,G+.79*s+z) for w in(-wd,0,wd)] for r,z,wd in((.012,.01,.010),(r0*.6,h0*.55,.030),(r0,h0,.004))];fl.grid(A(P)[None],AP.rgb(('f3a9c4','fbd3e0')[k]))
def remains(s,gs,cx,cy,nx,ny,a,w,bay=2.55,rs=random):
    """전각 터: 장대석 한 단을 두르고 안은 잔디, 칸마다 주춧돌"""
    c,sn=cos(a),sin(a);W,D=nx*bay/2+1.15,ny*bay/2+1.05;T=lambda u,v:(cx+c*u-sn*v,cy+sn*u+c*v);R=lambda u,v:(c*u-sn*v,sn*u+c*v)
    for p,q,no in(((-W,-D),(W,-D),(0,-1)),((W,-D),(W,D),(1,0)),((W,D),(-W,D),(0,1)),((-W,D),(-W,-D),(-1,0))):JJ.wall(s,T(*p),T(*q),R(*no),[(-.05,.20,.05,1.1,2.1)]);JJ.rim(s,T(*p),T(*q),R(*no),.40,.03,.46,.20)
    P=A([[T(-W+.3,-D+.3),T(W-.3,-D+.3)],[T(-W+.3,D-.3),T(W-.3,D-.3)]]);gs.grid(np.concatenate([P,np.full((2,2,1),.335)],-1)[None],AP.rgb('6f8a45'));x=np.arange(-W+.55,W-.5,.50);y=np.arange(-D+.55,D-.5,.50);X,Y=np.meshgrid(x,y);X=X.ravel()+RG.uniform(-.13,.13,X.size);Y=Y.ravel()+RG.uniform(-.13,.13,Y.size)
    F=[(i,j) for i in range(nx+1) for j in range(ny+1) if i in(0,nx) or j in(0,ny) or (j==ny//2 and i%2==0)];Q=A([((i-nx/2)*bay,(j-ny/2)*bay) for i,j in F]);k=np.min(np.hypot(X[:,None]-Q[:,0],Y[:,None]-Q[:,1]),1)>.62;w.append(np.c_[cx+c*X-sn*Y,cy+sn*X+c*Y,np.full(len(X),.33),RG.uniform(.75,1.05,len(X))][k])
    for i,(u,v) in enumerate(Q):
        if rs.random()<.07:continue
        x_,y_=T(u,v);j=(0 if i%3 else 1) if i%5 else 2;put('주춧돌',AP.proto(f'주춧돌 {j}',lambda j=j:jucho(j),'화강암 조각'),x_,y_,.31,a+rs.gauss(0,.05),rs.uniform(.92,1.06))
    n=0
    for _ in range(int(nx*ny*.8)):
        u,v=rs.uniform(-W+.8,W-.8),rs.uniform(-D+.8,D-.8)
        if min(math.hypot(u-p,v-q) for p,q in Q)>.8:x_,y_=T(u,v);kkot.bush(rs.choice(('들꽃','들꽃','들꽃','영산홍')),x_,y_,.30,rs.uniform(.34,.55),CN,rs);n+=1
    for f in(-1,1):x_,y_=T(0,f*(D+.05));JJ.steps(s,x_,y_,R(0,f),((-1.2,1.2),),.37,.40,2,.36)
    return n
def pine(x,y,h,rs,z=G+.05):
    P=[o for o in bpy.data.objects if o.name.startswith('광화문 앞 소나무')];me=P[rs.randrange(len(P))].data if P else bpy.data.objects['소나무 0'].data;t=max(v.co.z for v in me.vertices);put('안뜰 소나무',me,x,y,z,rs.uniform(0,tau),h/t)
# ---------- 궁 안 잔디 ----------
def blades(box,skip,name='궁 안 잔디결',cn=CN):
    """평평하던 '궁 안 잔디'에 잔디결을 심는다. 면마다 넓이에 맞춰 점을 뿌린다"""
    o=bpy.data.objects['궁 안 잔디'];m=o.data;m.calc_loop_triangles();n=len(m.loop_triangles);t=np.empty(n*3,np.int32);m.loop_triangles.foreach_get('vertices',t);v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)+A(o.location);T=v[t.reshape(-1,3)][:,:,:2];ar=np.abs(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))/2;x0,x1,y0,y1=box;O=[]
    for tr,a in zip(T,ar):
        lo,hi=tr.min(0),tr.max(0)
        if hi[0]<x0 or lo[0]>x1 or hi[1]<y0 or lo[1]>y1:continue
        k=int(a*5.6+RG.random());u,w=RG.random((2,k));f=u+w>1;u[f],w[f]=1-u[f],1-w[f];O.append(tr[0]+u[:,None]*(tr[1]-tr[0])+w[:,None]*(tr[2]-tr[0]))
    P=np.concatenate(O);P=P[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)];P=P[skip(P[:,0],P[:,1])];g=N.noise(P[:,0]*.09,P[:,1]*.09,3.,3,9);N.scatter(name,np.c_[P,np.full(len(P),.085)],np.clip(.62+1.0*g,.80,1.30)*RG.uniform(.88,1.12,len(P)),'잔디결',cn);return P,g
def lamps(L,U):
    w,q,b=B('안뜰 등대','단청 나무',CN),B('안뜰 등 받침','화강암 v06',CN),B('안뜰 등 비단','등 비단',CN,smooth=True);D={}
    def light(x,y,z,en,r=.2):
        if en not in D:d=D[en]=bpy.data.lights.new(f'안뜰 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('안뜰 등 빛',D[en]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for i,(x,y,e) in enumerate(L):DR.stand(w,q,b,x,y,G-.01,e,2600+i);light(x-e*.27,y,1.2,180)
    for x,y in U:light(x,y,.55,125,.35)
    DR.nolight([w.done(),DR.soft(b.done())]);q.done()
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2525);rs=random.Random(2525);AP.turfproto();s,soil,gs,w,lf,fl=(K.Q() for _ in range(6));bk=B('안뜰 속돌','화강암 v06',CN);NJ.bases(s,bk,['흥복전 몸채 기단','집경당 몸채 기단','함화당 기단','전각 279961705 기단','전각 279970703 기단','전각 446766906 기단','예성문 기단']);bk.done()
    T_,E_,W_,g,PS=[],[],[],[],[];m=0;TR=AP.trees((-110,115,435,665));skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.1
    def bed(x0,x1,y0,y1,r=3.,hole=None):
        nonlocal m
        P,c=rrect(x0,x1,y0,y1,r);h=hole or (lambda x,y:np.ones(np.shape(x),bool));m+=AG.lawn(s,gs,P,c,lambda x,y:skip(x,y)&h(x,y),rs,T_,E_);PS.append(P)
    box=lambda cx,cy,W,D:(lambda x,y:(np.abs(x-cx)>W)|(np.abs(y-cy)>D))
    # 흥복전 앞뜰
    NJ.lane(s,-4.0,490.,524.0);NJ.lane  # 남북 길
    g+=[M.flags('흥복전 박석',(-24,22,508,525),lambda x,y:np.maximum(NJ.path(-22,20.5,511.2,514.8)(x,y),NJ.path(-17,9.5,519.5,523.4)(x,y))*(np.abs(x+4)>2.75),.74,q=s,und=soil)]
    bed(-24.0,-8.6,491.5,508.6);bed(.6,9.4,491.5,508.6,2.4)
    for x,y,h in((-20.5,496.5,7.2),(-13.0,503.5,5.6),(-21.0,504.8,4.6),(5.2,500.2,6.4)):pine(x,y,h,rs)
    # 영훈당 터
    a=.035;bed(-39.2,-8.4,567.2,595.6,2.6,box(-23.5,582.2,11.45,5.0));bed(-.2,16.0,567.2,591.6,2.4,box(8.2,578.6,5.1,3.75))
    m+=remains(s,gs,-23.5,582.2,8,3,a,W_,rs=rs)+remains(s,gs,8.2,578.6,3,2,a,W_,rs=rs);g+=[M.flags('영훈당 터 박석',(-9,2,557,598),lambda x,y:NJ.path(-6.6,-2.0,558,594.5)(x,y),.74,q=s,und=soil)]
    for x,y,h in((-36.0,592.0,7.6),(-11.6,570.8,5.0),(13.2,588.6,6.6),(-37.0,570.6,5.2)):pine(x,y,h,rs)
    # 자미당 터
    bed(30.5,53.5,455.5,482.5,3.2,box(42,468.8,10.2,5.0));m+=remains(s,gs,42,468.8,7,3,0.,W_,rs=rs);U=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.0
    for P in([(27.6,441.),(27.6,470.),(28.4,486.),(35.,493.5),(46.,495.2),(57.,501.5)],[(28.,451.4),(43.,451.0),(57.2,452.4)]):g.append(AP.pave(s,AP.smooth(P,2),2.6,.60,.95,ok=U,und=soil)[::2])
    for x,y,h in((50.6,479.2,5.6),(33.6,458.4,6.4)):pine(x,y,h,rs)
    # 집경당과 함화당 뒷마당, 두 집 사이 안마당
    g+=[M.flags('집경당 박석',(-60,6,611,656),lambda x,y:np.maximum(NJ.path(-57,2.5,641.6,644.8)(x,y)*(y>640.6)*~((np.abs(x+7.3)<8.6)&(y<644.6)),NJ.path(-51,-10,614.6,618.4)(x,y)),.74,q=s,und=soil)]
    # 석련지, 괴석, 화분
    S_=[(-9.6,517.2,1.),(1.6,517.2,1.),(-29.4,646.6,1.),(-3.9,597.2-1.2,.9)];[seat(*p) for p in S_];pads(lf,fl,S_)
    gm=[q for q in bpy.data.meshes if q.name.startswith('원형 괴석')] or [o.data for o in bpy.data.objects if o.name.startswith('괴석')];ds=AP.proto('드므 받침',lambda:J.dais(.80,.26,.0135),'화강암 v06')
    for i,(x,y) in enumerate(((-16.8,494.2),(7.6,494.4),(-15.0,517.0),(7.4,517.0),(-44.0,646.4),(-20.4,646.6))):put('괴석 받침',ds,x,y,G,.3);put('괴석',gm[i%len(gm)],x,y,G+.24,i*1.7,.66)
    j_=K.Q()
    for i,(x,y) in enumerate(((-13.4,522.6),(5.3,522.6),(-10.6,522.6),(2.4,522.6),(-40.2,639.9),(-52.6,639.9),(-24.2,635.9),(-30.0,635.4))):
        AP.stones(s,x,y,.84,.84,0,0,.36,AP.col(PAL,1),.04);M.pot(j_,x,y,1.22,('39424a','e8e4da','b8693a')[i%3]);kkot.bush(('모란','영산홍','철쭉')[i%3],x,y,G+.74,.50,CN,rs)
    K.make('안뜰 화분',[(j_,'옹기')],CN)
    P,ns=blades((-112,115,436,664),lambda x,y:skip(x,y)&~AP.inpoly(PS[-1][:-1],x,y));print('궁 안 잔디결',len(P))
    k=np.nonzero((ns>.55)&(RG.random(len(P))<.011))[0];c=0
    for i in k[:420]:   # 잔디밭의 들꽃과 떨기
        x,y=P[i];q=rs.choice(('들꽃','들꽃','풀','철쭉','영산홍'));(kkot.green(x,y,G+.02,rs.uniform(.4,.8),CN,rs) if q=='풀' else kkot.bush(q,x,y,G+.02,rs.uniform(.38,.72),CN,rs));c+=1
    k=np.nonzero(RG.random(len(P))<.0022)[0];AP.stones(s,P[k,0],P[k,1],RG.uniform(.25,.75,len(k)),RG.uniform(.2,.5,len(k)),RG.uniform(0,pi,len(k)),.0,RG.uniform(.16,.36,len(k)),AP.col(PAL,len(k)),.12)
    lamps([(-7.4,y,-1) for y in(495.,504.,519.)]+[(-.6,y,1) for y in(495.,504.,519.)]+[(-7.6,y,-1) for y in(563.,574.,585.)]+[(-1.0,y,1) for y in(563.,574.,585.)]+[(-31.,565.2,-1),(-18.,565.2,1),(9.,565.2,1)]+[(26.2,y,-1) for y in(447.,460.,474.)]+[(x,646.0,1) for x in(-50.,-36.,-14.)]+[(40.,497.6,1),(51.,500.4,1)],[(-19.2,497.6),(-12.,502.2),(6.4,501.4),(-34.6,590.8),(12.,587.2),(34.8,459.6),(-23.5,579.4),(-23.5,585.),(42,466.6)])
    T_=np.concatenate(T_+W_);N.scatter('안뜰 잔디결',T_[:,:3],T_[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.75];q=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('안뜰 풀',q,RG.uniform(.35,1.05,len(q)),'풀',CN)
    K.make('안뜰 돌',[(s,'화강암 v06')],CN);K.make('안뜰 흙',[(soil,'마사토')],CN);K.make('안뜰 잔디 땅',[(gs,'grass_path_2')],CN);K.make('석련지 수련',[(lf,'Leaf'),(fl,'Leaf')],CN);random.setstate(st);print('안뜰 꽃',m+c,'잔디결',len(T_),'풀',len(q))
