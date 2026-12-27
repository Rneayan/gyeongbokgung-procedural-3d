"""v31 동십자각과 저녁 빛 다듬기. 경복궁 동남쪽 모서리에 있던 망루로, 지금은 담장과 떨어져 길 가운데 서 있다. v30까지는 상자 건물이었다.
자료로 확인한 것: 정면 3칸·측면 3칸의 익공계 사모지붕, 장대석 일곱 단으로 쌓은 네모난 축대, 십자 모양으로 뚫은 벽돌 여장, 서십자각과 대칭(한국민족문화대백과).
축대와 기둥의 치수, 공포의 크기, 십자 구멍의 수, 둘레의 화단과 소나무와 등불은 어림하거나 연출한 것이다."""
import bpy,bmesh,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Matrix,Vector
import nature as N,kkotdam as K,apmadang as AP,apgil as AG,bukjeong as BJ,jojeong as JJ,deungrong as DR,kkot,lib,hyang as HY,gates as GT
from lib import B,mul
from gates import S4,ST,BRK,U
A=np.asarray;RG=np.random.default_rng(3131);CN='36   동십자각  /  Corner tower';FL=.36;ZT=4.62;HX=4.9
def clear():
    """지도 외곽선으로 세운 상자 건물을 지우고 그 자리와 방향을 돌려준다"""
    o=bpy.data.objects['궁 밖 동네 · 지도 외곽선'];bm=bmesh.new();bm.from_mesh(o.data);M=o.matrix_world;S=[]
    for v in bm.verts:
        p=M@v.co
        if 218.<p.x<232.6 and 22.6<p.y<36. and p.z<5.6:S.append(v)
    P=A([(M@v.co)[:] for v in S]);s=set(S);best=(0,0.)
    for e in bm.edges:
        if e.verts[0] in s and e.verts[1] in s:
            a,b=(M@v.co for v in e.verts)
            if abs(a.z-b.z)<.05 and (b-a).length>best[0]:best=((b-a).length,math.atan2(b.y-a.y,b.x-a.x))
    bmesh.ops.delete(bm,geom=S,context='VERTS');bm.to_mesh(o.data);bm.free();c=(P.min(0)+P.max(0))/2;an=(best[1]+pi/4)%(pi/2)-pi/4;return float(c[0]),float(c[1]),an
def cross(y,f,a,c,o,z0):
    """전돌 여장: 십자 구멍을 벽돌 사이에 비워 둔다"""
    h=.088;m=10;w=c-a;Q=np.linspace(a+.95,c-.95,5)
    for j in range(m):
        hole=[(q-r,q+r) for q in Q for r in((.095,) if j in(2,3,6,7) else (.27,) if j in(4,5) else ())];e=[a]+[v for t in sorted(hole) for v in t]+[c]
        for p,q in zip(e[::2],e[1::2]):
            f.bz(y,(p+q)/2,o-.23,z0+h*j,z0+h*(j+1),q-p-.02,.38,'a39f95');n=max(1,round((q-p)/.30));k=[p+(q-p)*i/n for i in range(n+1)]
            if j%2 and n>1:k=[p]+[(u+v)/2 for u,v in zip(k,k[1:])]+[q]
            for u,v in zip(k,k[1:]):f.bx(y,(u+v)/2,o-.23,z0+h*(j+.5),v-u-.014,.44,h-.014,mul(random.choice(BRK),U(1.0,1.45)))
    z=z0+h*m;f.bz(y,(a+c)/2,o-.23,z,z+.07,w+.05,.58,'4a4e57');n=round(w/.8)
    for i in range(n):f.bz(y,a+w*(i+.5)/n,o-.23,z+.07,z+.15,w/n-.012,.50,mul('565b65',U(.88,1.12)))
def tower():
    s=B('동십자각 축대','Granite',CN);y=B('동십자각 여장','Granite',CN);b=B('동십자각 목조','Dancheong',CN);t=B('동십자각 지붕','Blue tile',CN);q=B('동십자각 절병통','Granite',CN)
    zs=[FL-.35]+[FL+(ZT-.22-FL)*i/7 for i in range(8)]
    for f in S4:
        GT.ashlar(s,f,-HX+(.02 if f.k%2 else 0),HX-(.02 if f.k%2 else 0),zs,HX,lo=.9,hi=1.6,old=.14);n=8
        for i in range(n):f.bz(s,-HX-.12+(2*HX+.24)*(i+.5)/n,HX-.33,ZT-.215,ZT+.012,(2*HX+.24)/n-.012,.94,mul(random.choice(ST),U(.93,1.06)))
        for x in(-2.4,2.4):f.bx(s,x,HX+.26,ZT-.60,.28,.50,.24,mul(ST[0],.98));f.bx(s,x,HX+.515,ZT-.58,.14,.02,.12,'2a2622')
        cross(y,f,-HX+.36,HX-.36,HX-.04,ZT)
    for x in(-1,1):
        for e in(-1,1):s.box(x*(HX-.20),e*(HX-.20),ZT+.52,.42,.42,1.06,ST[1]);s.box(x*(HX-.20),e*(HX-.20),ZT+1.09,.50,.50,.10,ST[3]);s.orb(x*(HX-.20),e*(HX-.20),ZT+1.24,.16,.16,.15,ST[0],14,8)
    s.box(0,0,(ZT+FL)/2-.1,2*HX-.9,2*HX-.9,ZT-FL-.1,'8f887c');nx=22
    for i in range(nx):
        for j in range(nx):y.box(-HX+.6+(2*HX-1.2)*(i+.5)/nx,-HX+.6+(2*HX-1.2)*(j+.5)/nx,ZT-.01,(2*HX-1.2)/nx-.012,(2*HX-1.2)/nx-.012,.05+U(-.004,.004),mul(random.choice(BRK),U(1.1,1.5)))
    X=[-2.85,-1.05,1.05,2.85];z0=ZT+.03;h=2.30;k=.60;zp=GT.storey(b,s,z0,X,X,h,.175,k,.38,.18,1.05)
    for x in(-1.05,1.05):
        for e in(-1.05,1.05):GT.col(b,s,x,e,z0,zp+.7,.19)
    for f in S4:   # 낮은 난간
        for a,c in zip(X,X[1:]):
            u,w=(a+c)/2,c-a-.34;[f.bx(b,u,2.85,z0+z,w,.075,.075,'9b2f20') for z in(.16,.62)];n=max(3,round(w/.24));[f.bx(b,u-w/2+w*(i+.5)/n,2.85,z0+.39,.05,.045,.42,'2f8a6e') for i in range(n)]
    b.box(0,0,zp+.44,5.6,5.6,.06,'2a5f50')
    for i in range(9):
        for j in range(9):   # 우물반자
            x,e=(i-4)*.60,(j-4)*.60;b.box(x,e,zp+.40,.50,.50,.02,'2f7a66');[b.orb(x+.12*cos(a),e+.12*sin(a),zp+.385,.065,.065,.012,('e8a0a8','f0dcb8')[(i+j)%2],7,3) for a in np.linspace(0,tau,7)[:-1]];b.orb(x,e,zp+.38,.05,.05,.014,'e6a93c',7,3)
    for i in range(10):x=(i-4.5)*.60;b.box(x,0,zp+.385,.08,5.5,.07,'8f2b20');b.box(0,x,zp+.385,5.5,.08,.07,'8f2b20')
    e=zp+1.17*k-.10;W=X[-1]+2.35;rise=3.05;lib.roof(t,e,W,W,.10,rise,X[-1],X[-1],True,1.15,figs=0,G=1,ridge=False,inn=1.17*k+.55-(1.17*k-.10)+.30);GT.ridges(b,t,GT.ptf(e,W,W,.10,rise,1.15,0.),.93,w=.32,h=.48,figs=4,k=.82)
    HY.finial(q);r=[m.done().name for m in(s,y,b,t,q)];HY.finish([n for n in r if n in bpy.data.objects]);f=bpy.data.objects['동십자각 절병통'];f.scale=(.80,)*3;f.location.z=e+rise-.10-8.93*.80+.14;return zp
def corner(cx,cy,an):
    """끊긴 찻길 위에 모서리 보도를 덮고 횡단보도와 차선을 그린다(연출)"""
    P=A([(181,7.5),(214,9.2),(226,12.6),(230.6,17),(232.2,24),(232.6,40),(232.8,66),(206.2,66),(196,47),(184.5,24.5),(181,17.5),(181,7.5)]);H=.30;s=K.Q();b=B('모서리 보도 속','화강암 v06',CN);n=len(P)-1;b.mesh([(x,y,z) for z in(-.10,H-.05) for x,y in P[:-1]],[tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'8d877b');b.done()
    X,Y=[],[];y=7.
    while y<66.5:
        x=180+(0. if int(y/.9)%2 else .7)
        while x<233.5:X.append(x);Y.append(y);x+=1.4
        y+=.9
    X,Y=A(X),A(Y);c_,s_=cos(an),sin(an);u,v=c_*(X-cx)+s_*(Y-cy),-s_*(X-cx)+c_*(Y-cy);k=AP.inpoly(P[:-1],X,Y)&(AP.dseg(P,X,Y)>.62)&~((np.abs(u)<9.0)&(np.abs(v)<9.0));m=int(k.sum());AP.stones(s,X[k],Y[k],1.375,.875,0,H-.16,.19+RG.uniform(-.006,.006,m),AP.col(['c9c4b8','bdb8ad','d2cdc1','b2aea5','c4bcac'],m),.02)
    for (x0,y0),(x1,y1) in zip(P[:7],P[1:7]):   # 경계석
        L=math.hypot(x1-x0,y1-y0);n=max(1,round(L/1.1));t=(np.arange(n)+.5)/n;AP.stones(s,x0+(x1-x0)*t,y0+(y1-y0)*t,L/n-.02,.34,math.atan2(y1-y0,x1-x0),-.10,H+.14,AP.col(['cfcabe','d9d4c8','c3beb3'],n),.04)
    K.make('모서리 보도',[(s,'화강암 v06')],CN);rd=[o for o in(bpy.data.objects.get('궁 밖 길'),bpy.data.objects.get('서울 지도 · 차도')) if o];w=B('모서리 노면 표시','회벽',CN)
    def z(x,y):
        r=[(o.matrix_world@h[1]).z for o in rd for h in [o.ray_cast(o.matrix_world.inverted()@Vector((x,y,9.)),Vector((0,0,-1)))] if h[0]];return max(r) if r else None
    def strip(x0,y0,x1,y1,wd):
        d=Vector((x1-x0,y1-y0,0)).normalized();e=Vector((-d.y,d.x,0))*wd/2;Q=[Vector((x0,y0,0))-e,Vector((x1,y1,0))-e,Vector((x1,y1,0))+e,Vector((x0,y0,0))+e];h=[z(p.x,p.y) for p in Q]
        if None not in h:w.face([(p.x,p.y,a+.012) for p,a in zip(Q,h)],'ece9e0')
    for i in range(16):strip(233.6+1.05*i,13.2,233.6+1.05*i,17.8,.55)   # 동쪽으로 건너는 횡단보도
    for i in range(14):strip(240.4,24+6*i,240.4,27+6*i,.16)
    for i in range(1,40):strip(232.9,19+1.2*i,232.9,20.2+1.2*i,.12)
    w.done();s2,gs=K.Q(),K.Q();T_,E_=[],[];rs=random.Random(3132)   # 담 앞 화단과 큰 나무
    for x0,x1,y0,y1,pn in((186.5,199.5,12.6,18.8,((190.2,15.6,6.6),(196.4,16.4,5.2))),(203.4,209.6,36.,49.,((206.2,40.,6.2),(207.,46.2,5.4))),(212.,221.,49.5,58.5,((216.6,54.2,7.2),))):
        P_,c=BJ.rrect(x0,x1,y0,y1,2.2);AG.lawn(s2,gs,P_,c,lambda x,y:np.min([np.hypot(x-u,y-v) for u,v,_ in pn],0)>.7,rs,T_,E_)
        for x,y,h in pn:BJ.pine(x,y,h,rs,H)
        for u in np.linspace(.2,.8,4):kkot.bush(('모란','영산홍','들꽃','철쭉')[int(u*40)%4],x0+(x1-x0)*u,y0+(y1-y0)*(.5+rs.uniform(-.28,.28)),H,rs.uniform(.7,.95),CN,rs)
    k1=K.make('모서리 화단 돌',[(s2,'화강암 v06')],CN);k2=K.make('모서리 화단 땅',[(gs,'grass_path_2')],CN);k1.location.z=k2.location.z=H-.05;T=np.concatenate(T_);N.scatter('모서리 잔디결',np.c_[T[:,:2],T[:,2]+H-.05],T[:,3],'잔디결',CN)
    for i,(x,y,nm) in enumerate(((230.2,45.,'큰 은행 8'),(230.4,54.,'큰 느티 0'),(230.5,63.,'큰 은행 8'),(206.,12.4,'큰 느티 1'),(218.4,13.2,'큰 은행 8'))):
        q=bpy.data.objects.get(nm)
        if q:o=bpy.data.objects.new('모서리 큰 나무',q.data);k=(8.6 if i!=4 else 7.)/max(c[2] for c in q.bound_box);o.location=(x,y,H-.04);o.rotation_euler[2]=i*1.7;o.scale=(k,)*3;N.coll(CN).objects.link(o)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(3131);rs=random.Random(3131);AP.turfproto();det,dn=lib.DETAIL,lib.DENS;lib.DENS=.9;cx,cy,an=clear();old=set(bpy.data.objects);zp=tower();s,gs=K.Q(),K.Q();T_,E_=[],[]
    # 둘레: 돌을 깐 섬과 네 귀 화단
    R=9.0;e=np.linspace(-R,R,16)
    for j,y in enumerate(np.arange(-R+.42,R,.84)):
        n=14+j%2;x=np.linspace(-R,R,n+1);x[1:-1]+=RG.uniform(-.10,.10,n-1);m=(x[:-1]+x[1:])/2;k=~((np.abs(m)<HX-.4)&(abs(y)<HX-.4));AP.stones(s,m[k],np.full(k.sum(),y),np.diff(x)[k]-.02,.82,0,-.05,FL+.05,AP.col(JJ.PAL,int(k.sum())),.025)
    for d in range(4):
        c_,s_=cos(d*pi/2),sin(d*pi/2);u=np.linspace(-R+.6,R-.6,15);v=np.full(15,-R-.14);AP.stones(s,c_*u-s_*v,s_*u+c_*v,1.24,.30,d*pi/2,-.05,FL+.12,AP.col(JJ.PAL,15),.05)
    w,Qs,b=B('동십자각 등대','단청 나무',CN),B('동십자각 등 받침','화강암 v06',CN),B('동십자각 등 비단','등 비단',CN,smooth=True);g,qg=B('동십자각 등 유리','등불 빛',CN),B('동십자각 등 술','등 비단',CN,smooth=True);dl={}
    def light(x,y,z,en,r=.2):
        if (en,r) not in dl:d=dl[en,r]=bpy.data.lights.new('동십자각 빛','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('동십자각 빛',dl[en,r]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    fl=0
    for x0,x1,y0,y1,p in((-8.7,-5.4,-8.7,-2.2,4.6),(5.4,8.7,2.0,8.7,5.2),(-8.7,-2.4,5.5,8.7,4.9)):
        P,c=BJ.rrect(x0,x1,y0,y1,1.3,.08);P=A(P);c=A(c);n0=len(T_);fl+=AG.lawn(s,gs,P,c,lambda x,y:np.ones(np.shape(x),bool),rs,T_,E_);px,py=(x0+x1)/2+.2,(y0+y1)/2;BJ.pine(px,py,p,rs,FL)
        for k_ in('모란','영산홍'):kkot.bush(k_,px+rs.uniform(-.7,.7),py+rs.choice((-1,1))*(y1-y0)*.30,FL+.04,rs.uniform(.65,.85),CN,rs)
    up=(FL-.05);[setattr(o.location,'z',o.location.z) for o in ()]
    for i,(x,y,e_) in enumerate(((-6.4,-7.9,-1),(6.8,-6.9,-1),(7.6,.4,-1),(-6.9,1.2,1),(.6,-7.6,1),(1.2,7.4,-1))):DR.stand(w,Qs,b,x,y,FL-.01,e_,3200+i);light(x-e_*.27,y,FL+1.15,165.)
    DR.glassbox(w,g,qg,0,0,zp-.42,zp+.30,1.25,0,7);light(0,0,zp-1.0,190.,.3)
    for f in S4:
        for x in(-2.6,0,2.6):p=f.p(x,4.3);light(p.x,p.y,zp-.5,75.,.4)
        for x in(-3.4,3.4):p=f.p(x,HX+.9);light(p.x,p.y,FL+.5,120.,.2)
    DR.nolight([DR.soft(b.done()),w.done(),DR.lit(g.done())]);qg.done();Qs.done()
    T=np.concatenate(T_);N.scatter('동십자각 잔디결',np.c_[T[:,:2],T[:,2]+FL-.05],T[:,3],'잔디결',CN);q=np.concatenate(E_);N.scatter('동십자각 풀',np.c_[q,np.full(len(q),FL)],RG.uniform(.3,.7,len(q)),'풀',CN)
    # 화단 돌과 잔디 땅은 섬 높이로 올린다
    K.make('동십자각 바닥',[(s,'화강암 v06')],CN);K.make('동십자각 잔디 땅',[(gs,'grass_path_2')],CN).location.z=FL-.05
    bpy.context.view_layer.update();MX=Matrix.Translation((cx,cy,0))@Matrix.Rotation(an,4,'Z')
    for o in set(bpy.data.objects)-old:
        if o.users_collection and not o.parent and not any(q.name.startswith('원형') for q in o.users_collection):o.matrix_world=MX@o.matrix_world
    corner(cx,cy,an);lib.DETAIL,lib.DENS=det,dn;random.setstate(st);print('동십자각',round(cx,2),round(cy,2),round(an,4),'꽃',fl)
def eve():
    """저녁에 화면 앞쪽 바닥이 묻히던 장면에 은은한 빛을 더한다. 낮에는 꺼진다"""
    import toon
    if '저녁 보탬 빛' in bpy.data.lights:return
    CE='37   저녁 보탬 빛  /  Night fill';N.coll(CE);n=0
    for key,en,dist,side in(('81_',95.,6.5,4.),('143_',85.,6.,4.),('145_',95.,6.,4.),('150_',95.,6.,4.5),('171_',80.,7.,5.),('173_',85.,5.,2.6),('170_',70.,7.,4.),('186_',70.,4.,1.6),('93_',26.,1.2,.5)):
        C=[v for k,v in toon.CAM.items() if k.startswith(key)]
        if not C:print('카메라 없음',key);continue
        a,b=Vector(C[0][0]),Vector(C[0][1]);d=b-a;d.z=0;d.normalize();r=Vector((d.y,-d.x,0));l=bpy.data.lights.get(f'저녁 보탬 빛 {en:.0f}') or bpy.data.lights.new(f'저녁 보탬 빛 {en:.0f}','POINT');l['밤 세기']=en;l.color=(1,.70,.42);l.shadow_soft_size=.7
        for e in(-1,1):p=a+d*dist+r*side*e;o=bpy.data.objects.new('저녁 보탬 빛',l);o.location=(p.x,p.y,a.z+.55);o.visible_glossy=False;N.coll(CE).objects.link(o);n+=1
    print('저녁 보탬 빛',n)
