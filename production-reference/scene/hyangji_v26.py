"""v26 향원지와 건청궁: 못가의 잔디와 꽃창포, 연꽃, 열상진원 샘, 능수버들, 물에 띄운 연등, 단청을 걷어낸 건청궁과 앞뜰.
자료로 확인한 것: 연못 서북쪽 모서리에 다듬은 돌로 쌓은 열상진원 샘이 있고 우물 뚜껑 옆면에 글자를 새겼다. 물은 동그란 홈과 좁은 수로를 지나며 잔잔해진다(서울시, 한국학중앙연구원 위키). 건청궁은 단청을 하지 않은 백골집이다(서울시).
샘의 치수와 홈의 순서, 연꽃과 꽃창포 자리, 연등, 돌길, 화분, 나무 색의 진하기는 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
import nature as N,nature9 as NT,kkotdam as K,apmadang as AP,jojeong as JJ,naejeon as NJ,apgil as AG,bukjeong as BJ,madang as M,deungrong as DR,plan_real as R,kkot
from lib import B
from jogak import V,bx,el,lat,cp
A=np.asarray;RG=np.random.default_rng(2626);CN='31   향원지와 건청궁  /  Hyangwonji';G=.05;ZW=.12;rgb=AP.rgb;PAL=JJ.PAL
SX,SY=-54.7,752.9   # 샘 가운데
def put(nm,me,x,y,z,a=0.,s=1.):
    o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(s,)*3 if not hasattr(s,'__len__') else s;N.coll(CN).objects.link(o);return o
def pond():
    po={i:p for i,t,p in R.W}['r13407146'];return A(po[0][1][:-1],float),A(po[1][1][:-1],float)
# ---------- 건청궁: 백골집 ----------
def bare():
    """단청 색을 나무색으로 바꾼다. 원래 색의 밝기만 남겨 기둥과 창살이 구분되게 한다"""
    W0,W1,PL=(A(rgb(c)) for c in('3f2a1e','b98a5e','efe6d2'));n=0;wd=bpy.data.materials['단청 나무']
    for o in bpy.data.objects:
        if o.type!='MESH' or not len(o.data.vertices) or not any(k in o.name for k in('목조','지붕','머리초')):continue
        c=sum((o.matrix_world@__import__('mathutils').Vector(v) for v in o.bound_box),__import__('mathutils').Vector())/8
        if not(-48<c.x<30 and 764<c.y<850):continue
        m=o.data;L=len(m.loops);n+=1
        if '머리초' in o.name:
            a=m.color_attributes.get('Pigment') or m.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER');a.data.foreach_set('color',np.tile(np.r_[W0*.35+W1*.65,1].astype('f'),L));m.color_attributes.active_color=a;m.materials.clear();m.materials.append(wd);m.polygons.foreach_set('material_index',np.zeros(len(m.polygons),'i'));m.update();continue
        a=m.color_attributes['Pigment'];C=np.empty(L*4,'f');a.data.foreach_get('color',C);C=C.reshape(-1,4);mi=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',mi);t=np.empty(len(m.polygons),'i');m.polygons.foreach_get('loop_total',t);mi=np.repeat(mi,t);Y=C[:,:3]@A([.2126,.7152,.0722],'f')
        for i,mt in enumerate(m.materials):
            k=mi==i
            if mt.name=='단청 나무':
                X=C[:,:3].max(1);k=k&~(((X-C[:,:3].min(1))/np.maximum(X,1e-4)<.45)&(Y>.18)&(Y<.70));q=np.clip(Y[k]/.27,0,1)[:,None]**.8;C[k,:3]=W0*(1-q)+W1*q
            elif mt.name=='회벽':C[k,:3]=PL*np.clip(Y[k]/.60,.75,1.05)[:,None]
        a.data.foreach_set('color',C.ravel());m.update()
    return n
# ---------- 열상진원 샘 ----------
def saem(h=.0185):
    b=V((-1.75,-2.3,-.06),(3.95,2.3,1.16),h,JJ.ST,2601);b.add(bx((0,0,.14),(1.58,2.12,.20),.05)).add(bx((2.55,-1.32,.14),(1.28,.80,.20),.05),JJ.DK,.01)
    b.add(bx((0,1.12,.56),(.88,.84,.27),.035),JJ.LT,.012).cut(bx((0,1.10,.62),(.60,.56,.56),.03)).add(bx((0,1.56,.93),(1.06,.56,.125),.045),JJ.LT,.01)   # 우물 틀과 뚜껑돌
    b.add(el((0,-.86,.30),(.70,.70,.125)),None,.04).cut(el((0,-.86,.40),(.49,.49,.27)),.01)   # 동그란 홈
    b.cut(bx((0,.22,.42),(.135,.62,.19),.03)).cut(cp([(.1,-.86,.36),(1.2,-1.02,.36),(2.4,-1.40,.36),(4.2,-1.66,.33)],.125),.01)   # 좁은 수로
    for y in(-1.45,-.2):b.cut(bx((-1.0,y,.345),(.60,.008,.03),0));b.cut(bx((1.05,y+.55,.345),(.55,.008,.03),0))
    return b.wob(.05,.0028).wob(.4,.006).floor(0)
def letters(t='源眞上洌'):
    """뚜껑돌 옆면의 글자. 오른쪽에서 왼쪽으로 읽는다"""
    cu=bpy.data.curves.new('tmp','FONT');cu.body=' '.join(t);cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.205;cu.extrude=.004;cu.offset=.0035;o=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(o);me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.name='샘 글자'
    v=A([q.co[:] for q in me.vertices]);v=np.c_[v[:,0],-v[:,2]+.996,v[:,1]+.925];me.vertices.foreach_set('co',v.astype('f').ravel());a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.tile(np.r_[A(rgb('4a4238')),1].astype('f'),len(v)));me.color_attributes.active_color=a;me.materials.clear();me.materials.append(bpy.data.materials['화강암 v06']);me.update();put('샘 글자',me,SX,SY,0)
def spring(s,soil):
    AG.drop('향원지 석축',lambda x,y,z:(np.hypot(x+52.0,y-751.4)<1.75)&(y>749.9))
    put('열상진원 샘',AP.proto('열상진원 샘',saem,'화강암 조각'),SX,SY,0.);letters();w=B('샘물','Water',CN,(SX,SY,0))
    w.mesh([(-1.5,-2.0,.285),(1.5,-2.0,.285),(1.5,1.9,.285),(-1.5,1.9,.285)],[(0,1,2,3)],'16343a');w.mesh([(1.5,-2.05,.285),(3.76,-2.05,.268),(3.76,-.6,.268),(1.5,-.6,.285)],[(0,1,2,3)],'16343a')
    P=[(3.76,.268),(3.88,.262),(3.97,.22),(4.02,.12)];w.mesh([(x,-1.63+e*.10,z) for x,z in P for e in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)],'3a6468');w.done()
    g=B('샘 앞 물','Water',CN);g.face([(-51.0,751.45,ZW-.002),(-53.4,751.6,ZW-.002),(-53.4,747.5,ZW-.002),(-52.5,747.5,ZW-.002)],'16343a');g.done();bpy.data.objects['샘 앞 물'].data.materials[0]=bpy.data.objects['향원지 물'].data.materials[0]
    return [M.flags('샘 박석',(-58.6,-51,748.5,757),lambda x,y:(((x+54.7)/3.4)**2+((y-752.7)/3.6)**2<1)*~((np.abs(x-SX)<1.75)&(np.abs(y-SY)<2.3))*~((x>-53.3)&(y<752.6)),.62,q=s,und=soil)]
# ---------- 연꽃, 꽃창포, 연등 ----------
def lotus(q,fl,out,inn):
    """물 위로 솟은 연잎과 꽃. 무리 자리는 연출"""
    P=[]
    for cx,cy,r,m in((-39.5,674.5,4.6,210),(-22.5,675.4,2.9,95),(2.,678.6,3.0,100),(26.,689.,4.6,200),(20.5,712.,3.6,130),(8.6,738.,3.8,140),(-44.8,742.,4.0,150),(-44.6,706.,3.0,100)):
        a=RG.uniform(0,tau,m*3);d=r*np.sqrt(RG.random(m*3))*(.72+.42*np.sin(2*a+cx));P.append(np.c_[cx+d*np.cos(a)*1.25,cy+d*np.sin(a),RG.uniform(.20,.40,m*3),RG.random(m*3)])
    P=np.concatenate(P);o_=np.r_[out,out[:1]];i_=np.r_[inn,inn[:1]];P=P[AP.inpoly(out,P[:,0],P[:,1])&~AP.inpoly(inn,P[:,0],P[:,1])&(AP.dseg(o_,P[:,0],P[:,1])>1.15)&(AP.dseg(i_,P[:,0],P[:,1])>.9)];O=[]
    for p in P:
        if all((p[0]-o[0])**2+(p[1]-o[1])**2>((p[2]+o[2])*.74)**2 for o in O[-260:]):O.append(p)
    P=A(O);n=len(P);x,y,r,u=P.T;h=np.where(u<.22,.03,.18+.62*u);t=RG.uniform(0,tau,n)[:,None]+np.linspace(0,tau,17)[None];tx,ty=RG.normal(0,.16,(2,n));tx,ty=tx*(h>.1),ty*(h>.1);lay=[]
    for k,z in((.0,.0),(.12,.012),(.5,.045),(.85,.15),(1.,.235)):
        X,Y=k*np.cos(t),k*np.sin(t);lay.append(np.stack([x[:,None]+r[:,None]*X,y[:,None]+r[:,None]*Y,ZW+h[:,None]+r[:,None]*(z*(h>.1)[:,None]*1.2+tx[:,None]*X+ty[:,None]*Y+(.055*np.sin(3*t+x[:,None])+.03*np.sin(7*t+y[:,None]) if k>.8 else 0))],-1))
    q.grid(np.stack(lay,1),AP.col(['5c8f58','6fa468','4c7f56','83b070','5f9a6c'],n)[:,None,None]*A([1.25,1.12,1.,1.02,.86])[None,:,None,None])
    def stem(q,x,y,z1,c,r=.011):
        a=np.linspace(0,tau,6);q.grid(np.stack([np.stack([x[:,None]+r*np.cos(a),y[:,None]+r*np.sin(a),np.broadcast_to(np.asarray(z)[...,None],(len(x),6))],-1) for z in(np.full(len(x),ZW-.02),z1)],1),rgb(c))
    k=h>.1;stem(q,x[k],y[k],ZW+h[k],'9cc078',.013);f=P[(u>.35)&(RG.random(n)<.17)];m=len(f);z=ZW+.42+.62*f[:,3]+RG.uniform(0,.15,m);stem(q,f[:,0]+.05,f[:,1],z,'a6c684',.012);bud=RG.random(m)<.3
    for j,(c,L,e,w) in enumerate(((8,.185,.42,.070),(8,.170,.80,.066),(6,.135,1.15,.052))):
        for i in range(c):
            a=tau*(i+.5*j)/c;d,s_,up=A([cos(a),sin(a),0]),A([-sin(a),cos(a),0]),A([0,0,1.]);E=np.where(bud,1.42,e)[:,None];o=np.c_[f[:,0]+.05,f[:,1],z];l=(L*np.where(bud,.85,1.))[:,None];rr=[]
            for p,wd in((0.,.25),(.35,.85),(.7,1.),(.92,.55),(1.,.05)):b_=np.where(bud,.45,1.)[:,None];rr.append(np.stack([o+d*l*np.cos(E)*p*1.05+up*l*(np.sin(E)*p+.10*p*p)+s_*w*wd*g*b_+up*.012*abs(g) for g in(-1.,0.,1.)],1))
            fl.grid(np.stack(rr,1)[:,:,::-1],A([rgb(v) for v in('fff2e4','fde4e6','f9cbd6','f4a9c0','ec86a8')])[None,:,None]*(1-.03*j))
    print('연잎',n,'연꽃',m)
def iris(i):
    """꽃창포 한 포기: 칼 모양 잎과 보라 꽃"""
    nm=f'원형 꽃창포 {i}';o=bpy.data.objects.get(nm)
    if o:return o.data
    g=np.random.default_rng(260+i);n=34;a=g.uniform(0,tau,n);b=g.uniform(0,.17,n);h=g.uniform(.42,.80,n);ln=g.uniform(.05,.24,n);w=g.uniform(.010,.016,n);u=np.linspace(0,1,6);d=np.c_[np.cos(a),np.sin(a)];s_=np.c_[-np.sin(a),np.cos(a)];V_,F,C=[],[],[];c=0;lo,hi=A(rgb('3f6a34')),A(rgb('9dbb62'))
    for j in range(n):
        x=d[j]*(b[j]+ln[j]*u[:,None]**2.2);wd=w[j]*np.array([.8,1,1,.85,.5,.05])[:,None]
        for e in(-1,1):V_.append(np.c_[x+s_[j]*wd*e,h[j]*u*(1-.12*u*ln[j]*4)])
        F+=[(c+k,c+k+1,c+k+7,c+k+6) for k in range(5)];c+=12;cc=(lo*(1-u[:,None])+hi*u[:,None])*g.uniform(.85,1.12);C+=[cc,cc]
    for j in range(5):
        a=g.uniform(0,tau);r=g.uniform(.02,.16);x0,y0,z0=r*cos(a),r*sin(a),g.uniform(.66,.92);V_.append(A([(x0-.006,y0,0),(x0+.006,y0,0),(x0+.005,y0,z0),(x0-.005,y0,z0)]));F.append((c,c+1,c+2,c+3));C.append(np.tile(lo*1.2,(4,1)));c+=4
        for k in range(6):
            t=tau*k/6+a;out=k%2==0;D=A([cos(t),sin(t)]);S=A([-sin(t),cos(t)]);Pz=((.0,0.,.008),(.032,.022,.022),(.070,-.002,.030),(.092,-.045,.006)) if out else ((0.,0.,.006),(.016,.035,.014),(.024,.068,.013),(.020,.088,.003))
            for p,z,w_ in Pz:
                for e in(-1,1):V_.append(A([[x0+D[0]*p+S[0]*w_*e,y0+D[1]*p+S[1]*w_*e,z0+z]]))
            for q in range(3):F.append((c+2*q,c+2*q+1,c+2*q+3,c+2*q+2))
            pc=[rgb(v) for v in(('f4d254','8a68c8','6a48b4','5a3aa0') if out else ('b49be0','9a7cd4','8463c6','7a58bc'))];C.append(A(pc).repeat(2,0)*g.uniform(.92,1.08));c+=8
    o=N.fast(nm,np.concatenate(V_),A(F),np.concatenate(C),'나뭇잎','원형 꽃');g_=bpy.data.collections['원형 꽃'];g_.use_fake_user=True
    for q in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g_.name in q.children:q.children.unlink(g_)
    return o.data
def lantern(q,x,y,a,s=1.):
    """물에 띄운 종이 연등"""
    for j,(c,L,e,w,h) in enumerate(((9,.30,.30,.105,'f0a2a8'),(8,.27,.78,.10,'f8c4b8'),(7,.22,1.12,.085,'fcdcc0'),(5,.15,1.35,.065,'fff0c8'))):
        for i in range(c):
            t=tau*(i+.5*j)/c+a;d,s_,up=A([cos(t),sin(t),0]),A([-sin(t),cos(t),0]),A([0,0,1.]);o=A([x,y,ZW+.03]);q.grid(np.stack([np.stack([o+s*(d*(.05+L*cos(e)*p)+up*L*(sin(e)*p+.16*p*p)+s_*w*wd*g+up*.018*abs(g)) for g in(-1.,0,1.)]) for p,wd in((0,.4),(.4,.95),(.75,.9),(1.,.06))])[None,:,::-1],A([A(rgb(h))*v for v in(1.12,1.05,.95,.84)])[None,:,None])
    t=np.linspace(0,tau,13);q.grid(np.stack([np.c_[x+r*s*np.cos(t),y+r*s*np.sin(t),np.full(13,ZW+z)] for r,z in((.02,.035),(.24,.03),(.26,.005))])[None],rgb('4f8a4a'))
def willow(i):
    """잎줄기가 촘촘한 능수버들"""
    me=bpy.data.meshes.get(f'못가 버들 {i}')
    if me:return me
    src=__import__('inspect').getsource(NT.willow).replace('n=900','n=2300').replace("f'버들 {i}'","f'못가 버들 {i}'").replace('R.uniform(.11,.2,k)','R.uniform(.13,.24,k)');ns=dict(NT.__dict__);exec(src,ns);o=ns['willow'](i);me=o.data;me.name=f'못가 버들 {i}'
    for c in list(o.users_collection):c.objects.unlink(o)
    o.use_fake_user=True;return me
def isle_turf():
    """섬 잔디에 잔디결"""
    o=bpy.data.objects['향원정 섬 잔디'];m=o.data;m.calc_loop_triangles();v=A([q.co[:] for q in m.vertices])+A(o.location);T=v[A([t.vertices[:] for t in m.loop_triangles])];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;k=RG.choice(len(T),int(ar.sum()*8.5),p=ar/ar.sum());u,w=RG.random((2,len(k)));f=u+w>1;u[f],w[f]=1-u[f],1-w[f];P=T[k,0]+u[:,None]*(T[k,1]-T[k,0])+w[:,None]*(T[k,2]-T[k,0])
    b=bpy.data.objects.get('향원정 디딤돌');q=A([c.co[:2] for c in b.data.vertices])+A(b.location)[:2] if b else np.zeros((1,2));q=q[::3];k=np.concatenate([np.min(np.hypot(p[:,None,0]-q[None,:,0],p[:,None,1]-q[None,:,1]),1)>.20 for p in np.array_split(P[:,:2],12)]);P=P[k&(np.hypot(P[:,0]+10.78,P[:,1]-716.45)>5.2)];N.scatter('섬 잔디결',P-[0,0,.012],RG.uniform(.70,1.02,len(P)),'잔디결',CN);return len(P)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2626);rs=random.Random(2626);AP.turfproto();out,inn=pond();s,soil,lf,fl,lq,lt,j_=(K.Q() for _ in range(7));bk=B('건청궁 속돌','화강암 v06',CN);NJ.bases(s,bk,['장안당 몸채 기단','추수부용루 기단','전각 279970701 기단']);bk.done();nb=bare();TR=AP.trees((-112,115,640,850));skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.0;g=spring(s,soil);n=0
    for i,o in enumerate([o for o in bpy.data.objects if o.name.startswith('버들 ') and o.users_collection and o.location.y>640]):o.data=willow(i%2);n+=1
    # 못가 잔디와 꽃창포
    P,ns=BJ.blades((-112,115,664,850),lambda x,y:skip(x,y)&(((x+54.7)/4.4)**2+((y-752.7)/4.9)**2>1),'못가 잔디결',CN);nt=isle_turf();o_=np.r_[out,out[:1]];E=AP.res(o_,.62);D=np.roll(E,-1,0)-E;nn=np.c_[D[:,1],-D[:,0]]/np.maximum(np.linalg.norm(D,axis=1),1e-6)[:,None];sg=1 if not AP.inpoly(out,*(E[5]+nn[5]*.3)[:,None])[0] else -1;w=N.noise(E[:,0]*.11,E[:,1]*.11,3.,3,26);c=0
    for p,d,v in zip(E,nn*sg,w):
        near=lambda x,y,r:math.hypot(p[0]-x,p[1]-y)<r
        if near(1.5,746.5,4.5) or near(-52.5,751,5.5):continue
        if v>.50:
            for _ in range(2):q=p+d*rs.uniform(1.15,1.9)+[rs.gauss(0,.2)]*2;put('꽃창포',iris(rs.randrange(3)),q[0],q[1],G+.01,rs.uniform(0,tau),rs.uniform(.80,1.15));c+=1
        elif v<.44 and rs.random()<(.95 if v<.36 else .45):q=p-d*rs.uniform(.62,1.55)+[rs.gauss(0,.22),rs.gauss(0,.22)];put('꽃창포',iris(rs.randrange(3)),q[0],q[1],ZW-.03,rs.uniform(0,tau),rs.uniform(.95,1.30));c+=1
    k=np.nonzero((ns>.56)&(RG.random(len(P))<.010))[0];m=0
    for i in k[:300]:
        x,y=P[i];q=rs.choice(('들꽃','들꽃','풀','철쭉','영산홍'));(kkot.green(x,y,G+.02,rs.uniform(.4,.8),CN,rs) if q=='풀' else kkot.bush(q,x,y,G+.02,rs.uniform(.38,.70),CN,rs));m+=1
    for a in(-2.7,-2.35,-.55,-.2,.35,.8,2.0,2.4,2.9):r=10.2+rs.uniform(-.7,.5);kkot.bush(rs.choice(('철쭉','영산홍')),-10.5+r*cos(a),715.3+r*sin(a),.84,rs.uniform(.45,.7),CN,rs)
    lotus(lf,lq,out,inn)
    # 연등과 못가 등대
    dl={}
    def light(x,y,z,en,r=.2):
        if en not in dl:d=dl[en]=bpy.data.lights.new(f'못가 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.60,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('못가 등 빛',dl[en]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for x,y in((-15.5,682),(-9.2,686.5),(-20.,689.),(-3.5,691.5),(-13.,694.8),(-28.,684.5),(5.,686.),(-31.,697.),(9.,697.5),(-35.5,712.),(12.5,720.),(-34.,728.),(-27.,738.),(-14.,740.),(16.,704.),(-24.5,694.)):
        x+=rs.uniform(-.6,.6);lantern(lt,x,y,rs.uniform(0,tau),rs.uniform(.95,1.25));light(x,y,ZW+.42,7,.12)
    W,Qs,b=B('못가 등대','단청 나무',CN),B('못가 등 받침','화강암 v06',CN),B('못가 등 비단','등 비단',CN,smooth=True)
    for i,(x,y,e) in enumerate(((-33.,665.6,1),(-22.,667.4,1),(-3.4,670.6,-1),(9.5,674.2,-1),(24.,678.6,-1),(37.4,688.,-1),(33.6,704.,-1),(28.,722.,-1),(20.4,740.,-1),(-52.4,682.,1),(-53.6,700.,1),(-55.2,718.,1),(-57.,736.,1),(-4.8,757.4,-1),(3.6,757.2,1),(-16.,759.2,1),(-32.,761.4,1),(-59.8,757.6,1),(-31.,776.8,1),(-13.6,776.8,-1),(8.,783.,1))):
        if min(math.hypot(x-u,y-v) for u,v in TR)<.8:x+=1.3
        DR.stand(W,Qs,b,x,y,G-.01,e,2700+i);light(x-e*.27,y,1.2,150)
    for x,y in((-54.7,750.2),(-46.,754.),(-43.,680.),(29.,694.),(-19.5,667.6),(-7.5,669.6)):light(x,y,.8,60,.35)
    DR.nolight([W.done(),DR.soft(b.done())]);Qs.done()
    # 다리에서 샘까지 돌길
    U=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in TR],0)>1.0
    g.append(AP.pave(s,AP.smooth([(.1,756.8),(-4,760.4),(-14,762.3),(-30,763.2),(-46,762.9),(-60.5,761.)],2),2.3,.60,.95,ok=U,und=soil)[::2])
    # 장안당 앞뜰
    g+=[M.flags('장안당 박석',(-34,-9,770,785.5),lambda x,y:np.maximum(NJ.path(-31,-10.5,780.6,783.6)(x,y),NJ.path(-20.6,-17.4,771.,783.)(x,y))*~((x<-22.6)&(y>778.4)),.72,q=s,und=soil)]
    BJ_=[(-14.6,777.4,.95)];[BJ.seat(*p) for p in BJ_];BJ.pads(lf,fl,BJ_)
    for i,(x,y) in enumerate(((-24.2,783.6),(-13.0,784.0),(-10.6,784.4),(-22.0,783.8))):AP.stones(s,x,y,.84,.84,0,0,.30,AP.col(PAL,1),.04);M.pot(j_,x,y,1.16,('39424a','e8e4da','b8693a')[i%3]);kkot.bush(('모란','영산홍','철쭉')[i%3],x,y,G+.68,.48,CN,rs)
    for i in range(16):x=-32.5+i*1.35+rs.uniform(-.3,.3);kkot.bush(rs.choice(('모란','철쭉','영산홍','들꽃')),x,771.5+rs.uniform(-.2,.4),G,rs.uniform(.5,.85),CN,rs)
    BJ.pine(-28.4,774.2,6.2,rs)
    g=np.concatenate([A(q)[:,:2] for q in g if len(q)]);g=g[RG.random(len(g))<.7];N.scatter('못가 틈 풀',np.c_[g,np.full(len(g),G+.02)],RG.uniform(.35,.95,len(g)),'풀',CN)
    K.make('못가 돌',[(s,'화강암 v06')],CN);K.make('못가 흙',[(soil,'마사토')],CN);K.make('장안당 화분',[(j_,'옹기')],CN);K.make('향원지 연꽃',[(lf,'Leaf'),(fl,'Leaf'),(lq,'나뭇잎')],CN);K.make('연등',[(lt,'등 비단')],CN)
    random.setstate(st);print('향원지: 백골집',nb,'버들',n,'꽃창포',c,'못가 잔디결',len(P),'섬',nt,'꽃',m)
