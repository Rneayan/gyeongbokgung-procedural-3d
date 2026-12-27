"""v33 잔디밭과 숲길: v32까지 납작한 초록 면이던 궁 안 잔디밭 전체에 잔디결과 들꽃을 심고, 동쪽 숲길과 서쪽 길을 꾸민다.
잔디밭과 길의 모양은 지도(OpenStreetMap)를 그대로 따른다. 등불, 돌탑, 바둑 평상, 그네와 널, 들꽃 자리는 모두 연출이다."""
import bpy,math,random,re
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import nature as N,kkotdam as K,madang as M,apmadang as AP,bukjeong as BJ,jojeong as JJ,deungrong as DR,kkot,lib
from lib import B,mul
A=np.asarray;RG=np.random.default_rng(3333);CN='39   잔디밭과 숲길  /  Lawns and woodland path';G=BJ.G
E1=[(145,298),(145.6,326),(148.4,342),(148.6,395),(146.4,416)];E2=[(163.4,425),(165.2,441),(165,458),(160.2,482),(157,500),(154.2,518),(151,540)];W1=[(-258.5,490),(-255,462),(-251.5,440),(-246,408),(-242.5,385)]
def free(P):
    """잔디 위를 덮은 것(돌, 새 잔디밭, 기단)이 있으면 뺀다"""
    dg=bpy.context.evaluated_depsgraph_get();ok=np.ones(len(P),bool);n=0
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.users_collection or o.users_collection[0].name.startswith(('원형','나무 원형')) or not len(o.data.polygons):continue
        if not re.search('돌|땅|흙|박석|기단|바닥|월대|계단|섬|못|석축|화단|텃밭|밭',o.name) or o.name.startswith(('담장','담 ')) or '북악' in o.name:continue
        q=A([o.matrix_world@Vector(c) for c in o.bound_box]);a,b=q.min(0),q.max(0)
        if b[2]<.095 or a[2]>1.5:continue
        k=np.nonzero(ok&(P[:,0]>a[0])&(P[:,0]<b[0])&(P[:,1]>a[1])&(P[:,1]<b[1]))[0]
        if not len(k):continue
        t=BVHTree.FromObject(o,dg);I=o.matrix_world.inverted();n+=1;d=(I.to_3x3()@Vector((0,0,-1))).normalized()
        for i in k:
            h=t.ray_cast(I@Vector((P[i,0],P[i,1],1.6)),d)
            if h[0] and (o.matrix_world@h[0]).z>.095:ok[i]=False
    print('잔디 가림 확인',n,'개, 뺀 점',int((~ok).sum()));return ok
def cairn(s,x,y,h,rs):
    """돌탑: 납작한 돌을 쌓아 올린다"""
    z=G-.03;r=h*.30
    while z<G+h:
        n=max(1,round(tau*r*.62/.26));t=rs.uniform(0,tau);H=rs.uniform(.055,.095)
        for i in range(n):
            a=t+tau*i/n;q=r*.62 if n>1 else 0;AP.stones(s,x+q*cos(a),y+q*sin(a),rs.uniform(.26,.36)*(1 if n>1 else .7),rs.uniform(.22,.30)*(1 if n>1 else .7),a+rs.uniform(-.4,.4)+pi/2,z,H+.012,AP.col(JJ.PAL,1),.03)
        if r>.22:AP.stones(s,x,y,r*1.2,r*1.1,t,z,H,AP.col(JJ.PAL,1),.03)
        z+=H;r=max(.05,r-h*.30*H/h*1.02)
    s_=.10;AP.stones(s,x,y,s_*1.6,s_*1.2,rs.uniform(0,3),z,.10,AP.col(JJ.PAL,1),.03)
def baduk(w,p,x,y,a):
    """나무 그늘의 바둑 평상"""
    ca,sa=cos(a),sin(a);T=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v);bx=lambda u,v,z,W,D,H,c,b=w,r=0.:b.box(*T(u,v),z,W,D,H,c,a+r)
    for u in(-1.25,1.25):
        for v in(-.85,.85):bx(u,v,G+.18,.12,.12,.38,'7a4a2c')
    for i in range(12):bx(-1.32+i*.24,0,G+.40,.228,1.96,.05,('a8764a','b18052','9c6c42')[i%3])
    for v in(-.96,.96):bx(0,v,G+.34,2.9,.07,.13,'8a5834')
    bx(0,0,G+.55,.46,.50,.17,'c79a5a');[bx(e*.17,f*.19,G+.45,.07,.07,.07,'8a5834') for e in(-1,1) for f in(-1,1)]
    for i in range(19):t=(i-9)*.0225;bx(t,0,G+.6365,.0022,.41,.002,'3a2a1c',p);bx(0,t,G+.6365,.41,.0022,.002,'3a2a1c',p)
    rs=random.Random(19);S=set()
    while len(S)<58:i,j=int(np.clip(rs.gauss(0,4.2),-9,9)),int(np.clip(rs.gauss(0,4.2),-9,9));S.add((i,j))
    for k,(i,j) in enumerate(sorted(S,key=lambda q:rs.random())):q=T(i*.0225,j*.0225);p.orb(*q,G+.641,.0105,.0105,.005,'1e2126' if k%2 else 'f4f1e8',9,5)
    for e in(-1,1):
        q=T(e*.62,.30*e);w.beam((*q,G+.425),(*q,G+.52),.085,'8f4a2c',14,.095);w.beam((*q,G+.515),(*q,G+.523),.080,'5a2e1c',14)
        for k in range(26):r,t=.066*math.sqrt(rs.random()),rs.uniform(0,tau);p.orb(q[0]+r*cos(t),q[1]+r*sin(t),G+.527+.004*(k%3),.0105,.0105,.006,'1e2126' if e>0 else 'f4f1e8',8,5)
        bx(e*.86,-.10*e,G+.455,.56,.56,.06,('3d6f9c','a8443a')[e>0],p);bx(e*.86,-.10*e,G+.488,.44,.44,.012,'d9b45a',p)
def swing(w,p,x,y,a):
    """그네 틀과 널"""
    ca,sa=cos(a),sin(a);T=lambda u,v,z=0.:Vector((x+ca*u-sa*v,y+sa*u+ca*v,z));H=5.6
    for e in(-1,1):
        for f in(-1,1):w.beam(T(e*2.05,f*1.35,G-.05),T(e*1.55,0,H+.12),.105,'9b2f20',12,.085)
        w.beam(T(e*1.80,-.68,H*.50),T(e*1.80,.68,H*.50),.055,'2f8a6e',9);q=T(e*1.55,0,H+.16);w.orb(q.x,q.y,q.z,.13,.13,.13,'e6a93c',12,8)
    w.beam(T(-1.95,0,H),T(1.95,0,H),.10,'9b2f20',12)
    for u in np.linspace(-1.8,1.8,7):w.beam(T(u-.05,0,H),T(u+.05,0,H),.106,('e6a93c','2f5a8a','2f8a6e')[int(abs(u*3))%3],12)
    for e in(-1,1):
        w.line([T(e*.26,.02*math.sin(z),z) for z in np.linspace(G+.50,H-.04,15)],.021,'d8c08a',7)
        for k,z in enumerate((2.0,2.16)):q=T(e*.26,0,z);p.beam(q+Vector((0,0,-.05)),q+Vector((0,0,.05)),.034,('c4322a','2f5a8a')[k],9)
        for k in range(3):q=T(e*.26,0,2.0);p.line([q+Vector((.05*sin(i*.9+k)*ca,.05*sin(i*.9+k)*sa,-.055*i)) for i in range(9)],.010,('c4322a','2f5a8a','e6c04a')[k],5)
    w.box(*T(0,0)[:2],G+.49,.62,.24,.045,'a8764a',a)
    q=T(4.7,.4);  # 널
    for i in range(3):w.beam(q+Vector((-sa*(-.42),ca*(-.42),.11+.15*i)),q+Vector((-sa*.42,ca*.42,.11+.15*i)),.15-.02*i,('d8b868','c9a654','e2c67c')[i],12)
    d=Vector((ca*cos(.13),sa*cos(.13),sin(.13)));o=q+Vector((0,0,.50));n=Vector((-sa,ca,0));V=[]
    for u in(-1.55,1.55):
        for v in(-.19,.19):
            for z in(0,.06):V.append(tuple(o+d*u+n*v+Vector((0,0,z))))
    w.mesh(V,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)],'b18052');[w.beam(o+d*u-n*.20+Vector((0,0,.03)),o+d*u+n*.20+Vector((0,0,.03)),.036,'9b2f20',8) for u in(-1.45,1.45)]
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(3333);rs=random.Random(3333);bpy.context.view_layer.update();TR=AP.trees((-320,262,0,870))
    from mathutils.kdtree import KDTree
    kd=KDTree(max(1,len(TR)));[kd.insert((*q,0),i) for i,q in enumerate(TR)];kd.balance()
    done=lambda x,y:(x>-112)&(x<115)&(y>436)&(y<850)|(x>-300)&(x<-196)&(y>588)&(y<684);H=[]
    def keep(x,y):
        k=~done(x,y);i=np.nonzero(k)[0]
        for j in i:
            if len(TR) and kd.find((x[j],y[j],0))[2]<.9:k[j]=False
        return k
    old=N.scatter;cap={};N.scatter=lambda nm,P,S,kind,cn:cap.update(P=P,S=S)   # 점만 받아 가린 곳을 뺀 뒤 심는다
    try:_,ns=BJ.blades((-320,262,0,870),keep,'궁 안 잔디결 바깥',CN)
    finally:N.scatter=old
    P,S=cap['P'],cap['S'];k=free(P);P,S,ns=P[k],S[k],ns[k];N.scatter('궁 안 잔디결 바깥',P,S,'잔디결',CN);c=0
    for i in np.nonzero((ns>np.quantile(ns,.68))&(RG.random(len(P))<.0046))[0][:1400]:
        x,y=P[i,:2];q=rs.choice(('들꽃','들꽃','풀','풀','철쭉','영산홍'));(kkot.green(x,y,G+.02,rs.uniform(.4,.85),CN,rs) if q=='풀' else kkot.bush(q,x,y,G+.02,rs.uniform(.38,.75),CN,rs));c+=1
    s=K.Q();k=np.nonzero(RG.random(len(P))<.0011)[0];AP.stones(s,P[k,0],P[k,1],RG.uniform(.25,.8,len(k)),RG.uniform(.2,.55,len(k)),RG.uniform(0,pi,len(k)),.0,RG.uniform(.16,.38,len(k)),AP.col(JJ.PAL,len(k)),.12)
    w,p,Qs,b=B('숲길 나무 살림','단청 나무',CN),B('숲길 소품','회벽',CN),B('숲길 등 받침','화강암 v06',CN),B('숲길 등 비단','등 비단',CN,smooth=True);dl={};n=0
    def light(x,y,z,en,r=.2):
        if (en,r) not in dl:d=dl[en,r]=bpy.data.lights.new('숲길 등 빛','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('숲길 등 빛',dl[en,r]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for L in(E1,E2,W1):
        q=AP.res(AP.smooth(L,2),11.5);D=np.gradient(q,axis=0)
        for i,((x,y),(u,v)) in enumerate(zip(q,D)):
            l=math.hypot(u,v);e=1 if i%2 else -1;X,Y=x-v/l*2.5*e,y+u/l*2.5*e;DR.stand(w,Qs,b,X,Y,G-.01,1 if X<x else -1,3400+n);light(X+(.27 if X<x else -.27),Y,1.2,175.);n+=1
    for x,y,h in((170.9,446.2,1.35),(171.9,447.6,.85),(171.2,444.6,.62),(159.8,452.0,1.0),(159.0,453.4,.6),(-248.0,447.5,1.2),(-247.4,448.7,.7)):cairn(s,x,y,h,rs);light(x-1.2,y-1.1,.5,15.,.25)
    baduk(w,p,154.6,373.2,.5);light(153.4,372.0,1.6,70.,.4);swing(w,p,-242.4,440.6,1.4)
    for x,y in((-245.4,438.),(-239.,442.8)):light(x,y,1.5,150.,.4)
    DR.nolight([DR.soft(b.done())]);[q.done() for q in(w,p,Qs)];K.make('숲길 돌',[(s,'화강암 v06')],CN);random.setstate(st);print('숲길: 잔디결',len(P),'들꽃',c,'등',n)
