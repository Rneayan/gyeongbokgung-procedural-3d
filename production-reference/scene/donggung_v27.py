"""v27 동궁과 수정전: 자선당 뜰, 비현각 글방 뜰, 계조당과 수정전의 월대, 궐내각사 터.
자료로 확인한 것: 자선당은 세자와 세자빈이 살던 곳, 비현각은 세자가 공부하던 곳이다(서울시). 수정전은 경회루 남쪽에 있고 높고 넓은 월대 위에 섰으며 궐내각사 권역에서 남은 건물은 수정전뿐이다(백과사전, 서울시).
월대의 치수와 계단 자리, 꽃밭, 파초와 대나무, 평상과 책, 잔디밭, 터의 주춧돌, 등불은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
import nature as N,kkotdam as K,apmadang as AP,jojeong as JJ,naejeon as NJ,apgil as AG,bukjeong as BJ,mulga as MG,madang as M,deungrong as DR,jogak as J,kkot
from lib import B
A=np.asarray;RG=np.random.default_rng(2727);CN='32   동궁과 수정전  /  Crown prince';G=.05;rgb=AP.rgb;PAL=JJ.PAL
def put(nm,me,x,y,z,a=0.,s=1.):
    o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(s,)*3 if not hasattr(s,'__len__') else s;N.coll(CN).objects.link(o);return o
def leafproto(nm,V_,F,C):
    o=N.fast(nm,np.concatenate(V_),A(F),np.concatenate(C),'나뭇잎','원형 꽃');g=bpy.data.collections['원형 꽃'];g.use_fake_user=True
    for q in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g.name in q.children:q.children.unlink(g)
    return o.data
def pacho(i):
    """파초: 활처럼 휘는 넓은 잎"""
    nm=f'원형 파초 {i}';o=bpy.data.objects.get(nm)
    if o:return o.data
    g=np.random.default_rng(270+i);V_,F,C=[],[],[];c=0;u=np.linspace(0,1,13);lo,hi=A(rgb('3f7a3c')),A(rgb('a6cc68'))
    t=np.linspace(0,tau,9)[:-1]
    for k in range(4):   # 줄기
        r=[.12,.10,.08,.06][k];V_.append(np.c_[r*np.cos(t),r*np.sin(t),np.full(8,k*.34)]);C.append(np.tile(A(rgb('9aa65e'))*(.7+.12*k),(8,1)))
        if k:F+=[(8*(k-1)+j,8*(k-1)+(j+1)%8,8*k+(j+1)%8,8*k+j) for j in range(8)]
    c=32
    for j in range(9):
        a=j*2.4+g.uniform(-.3,.3);L=g.uniform(1.35,2.05)*(.75+.25*(j>2));up=g.uniform(.95,1.45) if j<6 else 1.5;d=A([cos(a),sin(a)]);s_=A([-sin(a),cos(a)]);x=L*(.95*u**1.25)*(1. if j<6 else .55);z=.92+L*(up*u*.78-.62*u**2.4*(1.15 if j<6 else .4));w=.30*np.sin(np.pi*np.clip((u-.10)/.92,0,1))**.62*(u>.10)+.014;rows=[]
        for e,dz,k in((-1,.075,1.02),(-.5,.05,.94),(0,-.012,1.35),(.5,.05,.94),(1,.075,1.02)):
            rag=1+.10*np.sin(u*46+j*2+e)*(abs(e)==1);rows.append(np.c_[d[0]*x+s_[0]*w*e*rag,d[1]*x+s_[1]*w*e*rag,z+dz*np.minimum(w/.3,1)]);C.append((lo*(1-u[:,None])*.9+hi*(.35+.65*u[:,None]))*k*g.uniform(.88,1.1))
        V_+=rows;n=len(u);F+=[(c+r*n+q,c+r*n+q+1,c+(r+1)*n+q+1,c+(r+1)*n+q) for r in range(4) for q in range(n-1)];c+=5*n
    return leafproto(nm,V_,F,C)
def bamboo(i):
    """대나무 한 무더기"""
    nm=f'원형 대숲 {i}';o=bpy.data.objects.get(nm)
    if o:return o.data
    g=np.random.default_rng(280+i);V_,F,C=[],[],[];c=0;t=np.linspace(0,tau,7)[:-1];P=[]
    for j in range(15):
        x,y=g.normal(0,.34,2);H=g.uniform(3.0,4.7);lx,ly=g.normal(0,.10,2);r=g.uniform(.018,.028);zs=np.arange(0,H,.29);col=A(rgb(('7fa04c','8fae58','6f9446')[j%3]));m=len(zs)
        for k,z in enumerate(zs):
            q=z/H;px,py=x+lx*q*q*H*.6,y+ly*q*q*H*.6
            for zz,rr,cc in((z,r*1.25*(1-.55*q),1.25),(z+.03,r*(1-.55*q),.86)):V_.append(np.c_[px+rr*np.cos(t),py+rr*np.sin(t),np.full(6,zz)]);C.append(np.tile(col*cc,(6,1)))
            if q>.32:P+=[(px,py,z)]*int(7+16*q)
        F+=[(c+6*k+a,c+6*k+(a+1)%6,c+6*(k+1)+(a+1)%6,c+6*(k+1)+a) for k in range(2*m-1) for a in range(6)];c+=12*m
    P=A(P);n=len(P);P=P+g.normal(0,1,(n,3))*[.20,.20,.09];a=g.uniform(0,tau,n);dn=g.uniform(.15,.75,n);d=np.c_[np.cos(a),np.sin(a),-dn];d/=np.linalg.norm(d,axis=1)[:,None];s_=np.c_[-np.sin(a),np.cos(a),np.zeros(n)];L=g.uniform(.14,.25,n)[:,None];Q=np.stack([P,P+d*L*.45+s_*L*.085,P+d*L,P+d*L*.45-s_*L*.085],1);V_.append(Q.reshape(-1,3));F+=[(c+4*k,c+4*k+1,c+4*k+2,c+4*k+3) for k in range(n)];w=g.random(n)[:,None];C.append(np.repeat(A(rgb('4b7a38'))*(1-w)+A(rgb('a8c66a'))*w,4,0))
    return leafproto(nm,V_,F,C)
def woldae(s,x0,x1,y0,y1,H,runs,side=()):
    """월대: 장대석 면과 갑석, 박석 바닥, 앞 계단과 옆 계단. 북쪽은 전각 기단에 붙는다"""
    m=max(1,round((H-.21)/.34));h=(H-.21)/m;rows=[(-.05 if j==0 else j*h,(j+1)*h,.04 if j==0 else 0.,1.1,2.1) for j in range(m)]
    for p,q,no in(((x0,y0),(x1,y0),(0,-1)),((x1,y0),(x1,y1),(1,0)),((x0,y1),(x0,y0),(-1,0))):JJ.wall(s,p,q,no,rows);JJ.rim(s,p,q,no,H,.07,.50,.21)
    MG.floor(s,x0+.42,x1-.42,y0+.42,y1,H-.012);n=max(2,round((H-G)/.17));cx=(x0+x1)/2;JJ.steps(s,cx,y0-.05,(0,-1),runs,H-G,H,n,.34)
    for x,no in side:JJ.steps(s,x0-.05 if no<0 else x1+.05,x,(no,0),((-1.1,1.1),),H-G,H,n,.34)
def desk(w,p,x,y,a):
    """글방 평상: 서안과 책, 붓통"""
    c,sn=cos(a),sin(a);T=lambda u,v:(x+c*u-sn*v,y+sn*u+c*v);bx_=lambda u,v,z,W,D,H,col,b=w,r=0.:b.box(*T(u,v),z,W,D,H,col,a+r)
    for u in(-1.15,1.15):
        for v in(-.72,.72):bx_(u,v,G+.18,.10,.10,.38,'7a4a2c')
    for i in range(11):bx_(-1.2+i*.24,0,G+.40,.228,1.66,.05,('a8764a','b18052','9c6c42')[i%3])
    for v in(-.80,.80):bx_(0,v,G+.35,2.6,.06,.12,'8a5834')
    bx_(-.15,.12,G+.72,1.02,.36,.035,'6a3a22');[bx_(-.15+e*.44,.12,G+.57,.04,.30,.27,'5c3220') for e in(-1,1)]
    bx_(-.15,.10,G+.748,.46,.28,.012,'f3ead2',p,.05);bx_(-.265,.10,G+.757,.20,.26,.010,'fbf4e0',p,.05);bx_(-.035,.10,G+.757,.20,.26,.010,'f6eed8',p,.05);[bx_(-.265+(j%2)*.23-.07+.045*(j//2),.10,G+.763,.006,.20,.002,'4a4038',p,.05) for j in range(8)]
    for i,(u,v,k) in enumerate(((.72,.28,5),(.78,-.28,3),(-.95,.35,4))):
        for j in range(k):bx_(u+RG.normal(0,.012),v+RG.normal(0,.012),G+.448+.045*j,.30,.22,.040,('2f5a8a','c9a24e','a8443a','3f7a62','d8c8a0')[(i*2+j)%5],p,RG.normal(0,.10));bx_(u+.004,v,G+.448+.045*j,.302,.205,.026,'f1e8d0',p)
    q=T(.24,.20);w.beam((*q,G+.74),(*q,G+.87),.048,'b8893a',10,.05);[w.beam((q[0]+.012*i,q[1]-.01*i,G+.80),(q[0]+.035*i,q[1]+.02*i,G+1.02),.006,'5a3a22',5) for i in(-1,0,1)];bx_(-.62,.12,G+.752,.12,.18,.03,'2b2b30')
    bx_(-.15,-.42,G+.455,.62,.55,.06,'3d6f9c',p);bx_(-.15,-.42,G+.488,.50,.43,.012,'d9b45a',p)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2727);rs=random.Random(2727);AP.turfproto();s,soil,gs,j_,lf,fl=(K.Q() for _ in range(6));bk=B('동궁 속돌','화강암 v06',CN);NJ.bases(s,bk,['자선당 기단','비현각 기단','계조당 기단','수정전 기단']);bk.done();T_,E_,W_,g,PS=[],[],[],[],[];m=0;TR=AP.trees((-140,150,190,372));skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.1
    def bed(x0,x1,y0,y1,r=2.,hole=None):
        nonlocal m
        P,c=BJ.rrect(x0,x1,y0,y1,r);h=hole or (lambda x,y:np.ones(np.shape(x),bool));m+=AG.lawn(s,gs,P,c,lambda x,y:skip(x,y)&h(x,y),rs,T_,E_);PS.append(P)
    w,p,Qs,b=B('동궁 등대','단청 나무',CN),B('글방 책','회벽',CN),B('동궁 등 받침','화강암 v06',CN),B('동궁 등 비단','등 비단',CN,smooth=True);dl={}
    def light(x,y,z,en,r=.2):
        if en not in dl:d=dl[en]=bpy.data.lights.new(f'동궁 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('동궁 등 빛',dl[en]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    def pots(L):
        for i,(x,y) in enumerate(L):AP.stones(s,x,y,.84,.84,0,0,.32,AP.col(PAL,1),.04);M.pot(j_,x,y,1.18,('39424a','e8e4da','b8693a')[i%3]);kkot.bush(('모란','영산홍','철쭉')[i%3],x,y,G+.70,.50,CN,rs)
    # 자선당 뜰
    g.append(M.flags('자선당 박석',(68,97,324.6,341.6),lambda x,y:np.maximum(NJ.path(69.5,95,336.4,340.6)(x,y),NJ.path(80.1,83.9,325,338)(x,y)),.70,q=s,und=soil));bed(69.2,78.6,326.6,335.0);bed(85.4,95.2,326.6,335.0)
    S_=[(76.6,338.4,.95),(87.4,338.4,.95)];[BJ.seat(*q) for q in S_];BJ.pads(lf,fl,S_)
    for x,y,h in((71.4,332.8,5.0),(92.8,331.6,5.8)):BJ.pine(x,y,h,rs)
    pots([(72.4,340.8),(91.6,340.8),(80.6,341.4),(83.4,341.4)])
    for x,y in((76.2,328.6),(88.2,333.0),(93.6,328.4)):kkot.bush('모란',x,y,G+.06,.95,CN,rs)
    # 비현각 글방 뜰
    g.append(M.flags('비현각 박석',(113,136,328.8,341.6),lambda x,y:np.maximum(NJ.path(114.5,134.5,337.8,341.0)(x,y),NJ.path(121.4,124.8,329.4,339)(x,y)),.70,q=s,und=soil))
    bed(113.8,119.6,329.8,336.4,1.4);bed(127.0,134.6,329.8,336.4,1.4);desk(w,p,130.6,333.2,-.42)
    for i,(x,y,k) in enumerate(((115.2,331.4,1.05),(116.6,333.8,.92),(133.2,335.0,1.1),(133.6,331.0,.95),(134.0,333.0,.85))):put('파초',pacho(i%3),x,y,G+.02,rs.uniform(0,tau),k*1.1)
    for i in range(9):put('대숲',bamboo(i%3),113.6+rs.uniform(-.15,.25),329.6+i*1.18 if i<7 else 330+(i-7)*2,G,rs.uniform(0,tau),rs.uniform(.80,1.0)) if i<7 else put('대숲',bamboo(i%3),134.9,330.4+(i-7)*4.4,G,rs.uniform(0,tau),.92)
    gm=[q for q in bpy.data.meshes if q.name.startswith('원형 괴석')] or [o.data for o in bpy.data.objects if o.name.startswith('괴석')];ds=AP.proto('드므 받침',lambda:J.dais(.80,.26,.0135),'화강암 v06')
    for i,(x,y) in enumerate(((118.4,331.2),(79.0,327.2),(-104.4,313.4),(-81.6,313.4))):put('괴석 받침',ds,x,y,G,.3);put('괴석',gm[i%len(gm)],x,y,G+.24,i*1.7,.68)
    pots([(115.4,341.0),(130.8,341.0)])
    # 계조당 월대와 앞뜰
    woldae(s,75.2,89.4,207.6,213.2,.80,((-1.4,1.4),));NJ.lane(s,82.3,203.4,205.6);pots([(73.4,209.4),(91.2,209.4)])
    # 수정전 월대와 앞뜰
    woldae(s,-105.2,-80.9,317.2,328.1,.94,((-7.6,-5.2),(-1.9,1.9),(5.2,7.6)),((322.6,-1),(322.6,1)));NJ.lane(s,-93.05,299.,315.4);g.append(M.flags('수정전 박석',(-112,-74,310.6,316.6),lambda x,y:NJ.path(-108,-78,312.6,315.8)(x,y)*(np.abs(x+93.05)>2.7),.78,q=s,und=soil))
    bed(-116.5,-97.4,299.6,311.4,2.6);bed(-88.6,-72.6,299.6,311.4,2.6)
    for x,y,h in((-113.0,303.2,7.4),(-101.0,308.2,5.4),(-85.4,308.4,5.2),(-75.8,303.6,7.0)):BJ.pine(x,y,h,rs)
    a_=0.;hole=lambda x,y:(np.abs(x+121.4)>3.75)|(np.abs(y-330.)>7.7);bed(-128.4,-114.4,319.4,340.6,2.4,hole);m+=BJ.remains(s,gs,-121.4,330.,5,2,pi/2,W_,rs=rs)
    dm=[q for q in bpy.data.meshes if q.name.startswith('원형 드므') and '받침' not in q.name]
    if dm:
        for x in(-103.6,-82.5):put('드므',dm[0],x,318.8,.94)
    for i,(x,y,e) in enumerate(((79.2,329.,1),(84.8,329.,-1),(79.2,335.4,1),(84.8,335.4,-1),(119.9,337.2,1),(126.4,331.2,-1),(79.6,204.4,1),(85.,204.4,-1),(-96.6,301.,1),(-89.5,301.,-1),(-96.6,307.6,1),(-89.5,307.6,-1),(-96.6,314.6,1),(-89.5,314.6,-1),(-107.4,321.,1),(-78.6,321.,-1),(-113.2,331.,1))):DR.stand(w,Qs,b,x,y,G-.01,e,2800+i);light(x-e*.27,y,1.2,165)
    for x,y in((72.,331.),(92.4,330.),(116.,333.),(131.,334.8),(-112.,304.6),(-100.,306.6),(-84.6,306.6),(-76.8,305.),(-121.4,326.),(-121.4,334.)):light(x,y,.6,110,.35)
    for x in(-101.,-93.,-85.):light(x,326.4,1.9,46,.3)
    DR.nolight([DR.soft(b.done())]);w.done();p.done();Qs.done()
    T_=np.concatenate(T_+W_);N.scatter('동궁 잔디결',T_[:,:3],T_[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.7];q=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('동궁 풀',q,RG.uniform(.35,1.0,len(q)),'풀',CN)
    K.make('동궁 돌',[(s,'화강암 v06')],CN);K.make('동궁 흙',[(soil,'마사토')],CN);K.make('동궁 잔디 땅',[(gs,'grass_path_2')],CN);K.make('동궁 화분',[(j_,'옹기')],CN);K.make('동궁 수련',[(lf,'Leaf'),(fl,'Leaf')],CN);random.setstate(st);print('동궁: 꽃',m,'잔디결',len(T_),'드므',len(dm))
