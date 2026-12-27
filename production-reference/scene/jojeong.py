"""v21 근정전 조정과 월대: 거친 박석과 차일 고리, 품계를 새긴 품계석, 난간의 사신·십이지, 봉황 답도와 해태, 드므, 청동 향로.
자료로 확인한 것: 정1품~정9품을 새긴 품계석, 앞마당에 남은 차일 고리, 정면 서쪽 계단 옆의 무쇠 드므, 정면 좌우의 청동 향로, 월대 난간의 사신과 십이지 조각.
박석의 갈라진 모양과 고리 자리, 짐승의 자세와 표정, 향로의 무늬는 연출이다. 동서남북에 청룡·백호·주작·현무를 두었다(일반 방위 기준, 난간의 정확한 자리는 확인하지 못했다)."""
import bpy,math,random,bmesh
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector,Matrix
import lib,nature as N,kkotdam as K,apmadang as AP,jogak as J,dolsaegim as DM
from lib import B
from jogak import V,el,cp,bx,sy,mix,spir,lat
A=np.asarray;RG=np.random.default_rng(2121);CN='26   근정전 조정  /  Throne court'
Y=290.8;X0=49.4;YS,YN=207.95,326.2;WD=((26.4,Y-34.2,Y+21.9),(21.75,Y-27.7,Y+17.5));HW=1.5
ST,DK,LT='c2b6a3','6b665e','dcd2c1'
# ---------- 박석 ----------
def flags(q):
    """거칠게 다듬은 박석. 이웃한 줄이 같은 물결 경계를 나눠 써서 틈이 일정하다"""
    ys=[YS]
    while ys[-1]<YN:ys.append(ys[-1]+RG.uniform(.66,1.02))
    ph=RG.uniform(0,tau,(len(ys),3));yb=lambda j,x:ys[j]+.050*np.sin(x*.83+ph[j,0])+.045*np.sin(x*2.1+ph[j,1])+.022*np.sin(x*4.9+ph[j,2])
    a0,a1,jj=[],[],[]
    for j in range(len(ys)-1):
        m=(ys[j]+ys[j+1])/2;s=3.62 if m<WD[0][1]-.45 else 26.32 if WD[0][1]-.45<m<WD[0][2]+.1 else 0.
        for e in(-1,1):
            x=np.cumsum(np.r_[s,RG.uniform(.72,1.75,110)]);x=np.r_[x[x<X0-.5],X0];a0.append(e*x[:-1] if e>0 else -x[1:]);a1.append(e*x[1:] if e>0 else -x[:-1]);jj.append(np.full(len(x)-1,j))
    a0,a1,jj=map(np.concatenate,(a0,a1,jj));n=len(a0);g=RG.uniform(.016,.034,n);sl=RG.normal(0,.055,(n,2));k=A([.07,.34,.66,.93]);S=np.r_[k,np.ones(4),k[::-1],np.zeros(4)];Tt=np.r_[np.zeros(4),k,np.ones(4),k[::-1]]
    S,Tt=np.r_[S,S[:1]],np.r_[Tt,Tt[:1]];t=Tt[None];l=a0[:,None]+g[:,None]+sl[:,:1]*(t-.5);r=a1[:,None]-g[:,None]+sl[:,1:]*(t-.5);x=l+(r-l)*S[None];b=np.empty_like(x);u=np.empty_like(x)
    for j in range(len(ys)-1):k=jj==j;b[k]=yb(j,x[k])+g[k][:,None];u[k]=yb(j+1,x[k])-g[k][:,None]
    y=b+(u-b)*t;jx,jy=RG.normal(0,.011,x.shape),RG.normal(0,.011,x.shape);jx[:,-1],jy[:,-1]=jx[:,0],jy[:,0];x,y=x+jx,y+jy;cx,cy=x[:,:-1].mean(1,keepdims=True),y[:,:-1].mean(1,keepdims=True);z0=.120+RG.uniform(0,.034,n);tl=RG.normal(0,.011,(n,2));P=[]
    for f,h,w in((0.,.010,0),(.45,.008,.0045),(.82,.004,.0045),(.96,-.006,.003),(1.,-.026,0),(1.,-.075,0)):
        xx,yy=cx+(x-cx)*f,cy+(y-cy)*f;zz=z0[:,None]+h+(xx-cx)*tl[:,:1]+(yy-cy)*tl[:,1:];q_=RG.normal(0,1,x.shape)*w;q_[:,-1]=q_[:,0];P.append(np.stack([xx,yy,zz+q_],-1))
    c=AP.col(['b3a795','bfb3a1','a5998a','c9beac','ada290','b9ab98'],n);q.grid(np.stack(P,1),c[:,None,None]*A([1.02,1,1,.97,.80,.58])[None,:,None,None])
    print('조정 박석',n);return np.r_[np.c_[a0,(b[:,1]+u[:,1])/2+RG.uniform(-.3,.3,n)],np.c_[(a0+a1)/2+RG.uniform(-.4,.4,n),b[:,2]-g]]
def clear():
    """옛 박석판과 품계석, 향로, 틈의 풀을 뺀다. 바탕판과 삼도는 남긴다"""
    o=bpy.data.objects['마당 박석'];M=o.matrix_world;bm=bmesh.new();bm.from_mesh(o.data);D=[]
    for f in bm.faces:
        p=[M@v.co for v in f.verts];c=sum(p,Vector())/len(p)
        if 204<c.y<YN+2 and f.calc_area()<4 and max(v.z for v in p)<(.31 if abs(c.x)<3.6 and c.y<Y-36.4 else .165):D.append(f)
    bmesh.ops.delete(bm,geom=D,context='FACES');bm.to_mesh(o.data);bm.free();n=0
    for o in list(bpy.data.objects):
        if o.name.startswith('박석 틈 풀') or o.name in('품계석','근정전 향로','근정전 월대'):bpy.data.objects.remove(o,do_unlink=True);n+=1
    print('뺀 옛 박석 면',len(D),'옛 소품',n)
def rings():
    """차일을 매던 쇠고리"""
    q=K.Q();u=np.linspace(0,tau,41);v=np.linspace(0,tau,13)
    def tube(P,T,N,r,c):   # 가운뎃길 P, 두 법선으로 관을 두른다
        q.grid((P[:,None]+r*(np.cos(v)[None,:,None]*T[:,None]+np.sin(v)[None,:,None]*N[:,None]))[None],AP.rgb(c)*np.ones((1,1,1,3))*(1-.25*(np.sin(v)<-.3))[None,None,:,None])
    for e in(-1,1):
        for x,y in((7.2,250.9),(15.6,251.2),(24.3,250.6),(7.4,236.4),(15.9,236.9),(24.6,236.1),(15.5,222.5),(33.8,243.6)):
            x=x*e+RG.normal(0,.12);a=RG.uniform(0,tau);X,Y_,Z=A([cos(a),sin(a),.0]),A([-sin(a),cos(a),.10]),A([0,0,1.]);o=A([x,y,.172]);R=np.cos(u)[:,None]*X+np.sin(u)[:,None]*Y_;tube(o+R*.125,R,np.tile(Z,(41,1)),.0165,'4b423a')
            w=np.linspace(0,pi,21);R=np.cos(w)[:,None]*Y_+np.sin(w)[:,None]*Z;tube(o+X*.125-Z*.035+R*.052,R,np.tile(X,(21,1)),.0145,'3f3731')
    K.make('차일 고리',[(q,'옹기')],CN)
# ---------- 품계석 ----------
RANK=['正一品','從一品','正二品','從二品','正三品','從三品','正四品','正五品','正六品','正七品','正八品','正九品']
def pumgye(h=.0088):
    b=V((-.40,-.30,-.05),(.40,.30,1.10),h,ST,310);b.add(bx((0,0,.075),(.35,.235,.095),.030),mix(ST,DK,.22)).add(bx((0,0,.185),(.285,.170,.030),.015),mix(ST,DK,.1),.012).add(bx((0,0,.56),(.232,.122,.42),.045),None,.012).add(el((0,0,.965),(.200,.100,.055)),None,.035)
    b.line([(-.168,.300),(-.168,.880),(-.120,.930),(.120,.930),(.168,.880),(.168,.300),(-.168,.300)],.0125,.020,DK,a=.8);return b.wob(.016,.0010).wob(.09,.0040).floor(0)
def letters(t):
    me=bpy.data.meshes.get('품계 '+t)
    if me:return me
    cu=bpy.data.curves.new('tmp','FONT');cu.body='\n'.join(t);cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.205;cu.space_line=.93;cu.extrude=.009;cu.offset=.0035;o=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.name='품계 '+t;bpy.data.objects.remove(o);bpy.data.curves.remove(cu);v=A([q.co[:] for q in me.vertices]);v-=np.r_[(v.min(0)+v.max(0))[:2]/2,0];v=np.c_[v[:,0],-.1265-v[:,2],v[:,1]+.610];me.vertices.foreach_set('co',v.astype('f').ravel())
    a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.tile(np.r_[AP.rgb('4a433a'),1.],len(v)).astype('f'));me.materials.clear();me.materials.append(bpy.data.materials['화강암 v06']);return me
def ranks():
    me=AP.proto('품계석',pumgye,'화강암 v06')
    for i,t in enumerate(RANK):
        for e in(-1,1):
            y=213.5+i*3.32;a=RG.normal(0,.018)
            for m in(me,letters(t)):o=bpy.data.objects.new('품계석 '+t,m);o.location=(e*9.5,y,.105);o.rotation_euler[2]=a;N.coll(CN).objects.link(o)
# ---------- 난간의 사신과 십이지 ----------
HOOF=(1,6,7,11)
def sit(b,k):
    """앉은 몸. 머리 자리는 십이지신상과 같다"""
    S=lambda c,r,**q:sy(el(c,r,**q));D=mix(ST,DK,.45);b.add(bx((0,-.02,.022),(.245,.270,.024),.012),D,.004)
    if k==5:   # 뱀: 똬리
        for r,z,q in((.165,.115,.082),(.140,.250,.076),(.112,.375,.070),(.085,.490,.064)):t=np.linspace(0,tau,27);b.add(cp(np.c_[r*np.cos(t),.03+r*np.sin(t),z+.030*t/tau],q),None,.010)
        b.add(cp([(.06,.03,.50),(.03,.06,.62),(0,.04,.72)],[.066,.068,.072]),None,.02).add(cp([(-.16,.10,.09),(-.23,-.04,.07),(-.19,-.17,.055)],[.055,.036,.010]),None,.012)
        for z in(.115,.250,.375):[b.line([(x,z+.05),(x+.035,z-.005),(x,z-.055)],.007,.012,DK) for x in np.linspace(-.17,.14,6)]
        return
    if k==9:   # 닭: 둥근 몸과 접은 날개, 치켜든 꼬리깃
        b.add(cp([(0,.12,.34),(0,.02,.40),(0,-.04,.56),(0,-.02,.74)],[.165,.185,.150,.115]),None,.05);b.add(sy(cp([(.075,-.02,.26),(.080,-.05,.08)],[.040,.028])),D,.012);[b.add(sy(cp([(.080,-.05,.065),(.080+x,-.16+.6*abs(x),.052)],[.022,.012])),D,.004) for x in(-.05,0,.05)]
        b.add(sy(cp([(.165,-.08,.50),(.200,.06,.42),(.170,.24,.36)],[.055,.090,.030],(.55,1,1))),None,.012)
        for v in('오','왼'):[b.line([(-.06,.52-.055*j),(.08,.46-.055*j),(.22,.40-.030*j)],.008,.016,DK,v,.7) for j in range(4)]
        for j in range(5):a=.35+.30*j;b.add(cp([(0,.18,.40),(0,.18+.17*sin(a),.40+.17*cos(a)),(0,.17+.30*sin(a+.30),.40+.31*cos(a+.30))],[.045,.050,.018],(.55,1,1)),None,.006)
        return
    b.add(cp([(0,.10,.17),(0,.065,.34),(0,.01,.54),(0,-.01,.70)],[.188,.182,.158,.122]),None,.03).add(cp([(0,.0,.68),(0,-.01,.80)],[.108,.096]),None,.03).add(S((.140,.070,.155),(.098,.170,.140)),None,.035)
    b.add(S((.160,-.105,.080),(.062,.105,.046)),None,.018).add(sy(cp([(.098,-.070,.52),(.112,-.150,.30),(.104,-.185,.110)],[.070,.057,.048])),None,.022).add(S((.104,-.222,.082),(.060,.074,.044)),None,.014)
    for x0,y0 in((.104,-.292),(.160,-.205)):
        if k in HOOF:b.line([(x0,.125),(x0,.050)],.008,.016,DK,mir=True)
        else:[b.line([(x0+d,.112),(x0+d*1.2,.052)],.0065,.013,DK,mir=True) for d in(-.020,.020)]
    for v in('오','왼'):b.line(spir(.075,.165,.088,.4,1.25,1),.0125,.024,DK,v,.7);b.line([(-.17,.60),(-.06,.66),(.05,.63)],.012,.018,DK,v,.6);b.line([(-.15,.52),(-.05,.57),(.05,.54)],.011,.017,DK,v,.6)
    if k in(2,):   # 호랑이 줄무늬
        for v in('오','왼'):[b.line([(.20-.02*j,.34+.085*j),(.10,.30+.085*j),(.02,.335+.085*j)],.0105,.016,DK,v,.8) for j in range(4)]
    if k in(4,):   # 용 비늘
        for v in('오','왼','뒤'):
            for r in range(6):[b.line(np.c_[u+.030*np.cos(np.linspace(pi,tau,9)),.32+.062*r+.034*np.sin(np.linspace(pi,tau,9))],.0070,.013,DK,v,.7) for u in np.arange(-.06 if v!='뒤' else -.12,.16,.060)+(.03 if r%2 else 0)]
    T={0:([(0,.24,.10),(.10,.31,.06),(.22,.24,.06),(.26,.08,.055)],[.030,.024,.018,.007]),3:([(0,.27,.16),(0,.31,.19)],[.055,.045]),10:([(0,.24,.16),(.03,.31,.30),(-.04,.30,.42),(-.06,.23,.44)],[.050,.052,.044,.018]),11:([(0,.26,.22),(.03,.31,.27),(-.01,.32,.31)],[.026,.022,.010])}.get(k,([(0,.23,.14),(.02,.32,.28),(-.02,.30,.46),(.03,.22,.58)],[.055,.052,.056,.016]))
    b.add(cp(J_(T[0]),T[1]),None,.02)
def J_(P):
    import jibok as JB
    return JB.catm(P,5)
def seated(i):
    """십이지신상의 머리를 앉은 몸에 얹는다"""
    o=J.robe;J.robe=sit
    try:b=J.zodiac(i,.0074)
    finally:J.robe=o
    return b
def hyeonmu(h=.0085):
    """현무: 거북을 뱀이 감고 있다"""
    b=V((-.44,-.62,-.02),(.44,.52,.92),h,ST,330);S=lambda c,r,**q:sy(el(c,r,**q));D=mix(ST,DK,.45);L=mix(ST,'fff4dc',.25);b.add(bx((0,-.03,.022),(.30,.40,.024),.012),D,.004)
    b.add(el((0,.04,.20),(.290,.345,.130)),None,.02).add(el((0,.05,.26),(.262,.320,.225)),None,.012)
    for x0,y0 in((.225,-.22),(.225,.27)):b.add(S((x0,y0,.095),(.085,.105,.065)),None,.02);[b.add(S((x0+d,y0-.095,.060),(.022,.032,.024)),L,.004) for d in(-.04,0,.04)]
    for u,w in((0,.10),(0,.0),(0,-.10)):pass
    for cx,cy in [(0,.06),(0,-.10),(0,.22),(.145,-.02),(-.145,-.02),(.145,.14),(-.145,.14)]:t=np.arange(7)*tau/6+pi/6;b.line(np.c_[cx+.086*np.cos(t),cy+.086*np.sin(t)],.018,.036,DK,'위',.8);b.line(np.c_[cx+.045*np.cos(t),cy+.045*np.sin(t)],.016,.026,DK,'위',.6)
    b.add(cp([(0,-.25,.24),(0,-.38,.36),(0,-.42,.47)],[.095,.080,.080]),None,.03).add(el((0,-.445,.515),(.105,.125,.090)),None,.02).add(el((0,-.545,.490),(.070,.060,.050)),None,.015);b.cut(bx((0,-.580,.468),(.070,.055,.008),.003),.004,'4d4640');b.add(S((.066,-.500,.565),(.032,.028,.032)),L,.004);b.cut(S((.069,-.530,.566),(.011,.014,.013)),.002,DK)
    b.add(sy(cp([(.045,-.40,.590),(.075,-.32,.660),(.070,-.25,.690)],[.024,.018,.006])),L,.006)
    Q=[(.10,.44,.10),(-.20,.40,.16),(-.32,.14,.24),(-.18,-.08,.50),(.10,-.02,.56),(.30,.12,.36),(.24,.32,.36),(.02,.30,.58),(-.06,.14,.72),(-.03,-.02,.78)];q=J_(Q);b.add(cp(q,np.linspace(.030,.052,len(q))),mix(ST,DK,.20),.008);b.add(el((-.02,-.115,.800),(.078,.115,.056)),mix(ST,DK,.12),.016).add(el((-.02,-.215,.785),(.052,.060,.036)),mix(ST,DK,.12),.016);b.cut(bx((-.02,-.245,.776),(.060,.055,.006),.002),.003,'4d4640');[b.add(el((-.02+e*.052,-.165,.838),.021),L,.003) for e in(-1,1)];[b.cut(el((-.02+e*.058,-.182,.842),.0085),.002,DK) for e in(-1,1)];[b.line([(-.02+x,.05),(-.02+x*.6,-.02),(-.02+x,-.08)],.007,.012,DK,'위',.6) for x in(-.04,.04)]
    return b.wob(.016,.0011).wob(.07,.0018).floor(0)
def beasts():
    KD='쥐 소 호랑이 토끼 용 뱀 말 양 원숭이 닭 개 돼지'.split();ms={};n=0
    for o in list(bpy.data.objects):
        if not o.name.startswith('돌짐승 '):continue
        p=o.matrix_world.translation
        if not(abs(p.x)<30 and 250<p.y<318):continue
        k=o.name.split()[1].split('.')[0];hm=k=='쥐' and p.z>3.5
        if (k,hm) not in ms:ms[(k,hm)]=AP.proto('난간 현무' if hm else '난간 '+k,hyeonmu if hm else (lambda i=KD.index(k):seated(i)),'화강암 v06')
        o.data=ms[(k,hm)];o.rotation_euler[2]-=pi;s=(1.12 if hm else .98)*(1.12 if p.z>3.5 and k in('용','호랑이','닭') else 1.);o.scale=(s,)*3;o.location.z+=.035;o.name='난간 현무' if hm else '난간 '+k;n+=1
    print('난간 돌짐승',n)
# ---------- 드므와 향로 ----------
def deumeu(h=.011):
    c='3d3a38';b=V((-.86,-.86,-.03),(.86,.86,.86),h,c,340);b.add(lat([(0,.06),(.34,.06),(.52,.14),(.64,.32),(.685,.54),(.700,.66),(.755,.70),(.755,.755),(.655,.755),(.625,.66),(.60,.50),(.54,.30),(.40,.17),(0,.15)]))
    b.add(lat([(0,.13),(.38,.17),(.53,.31),(.595,.50),(.622,.635),(0,.635)]),'24424c',.0)
    for i in range(4):a=tau*i/4+.4;b.add(el((.50*cos(a),.50*sin(a),.06),(.10,.10,.07)),None,.02);b.add(cp([(.70*cos(a-.13),.70*sin(a-.13),.52),(.80*cos(a),.80*sin(a),.46),(.70*cos(a+.13),.70*sin(a+.13),.52)],.024),None,.01)
    for z in(.40,.58):b.add(cp(np.c_[(.662 if z<.5 else .694)*np.cos(np.linspace(0,tau,49)),(.662 if z<.5 else .694)*np.sin(np.linspace(0,tau,49)),np.full(49,z)],.012),mix(c,'8a8070',.35),.004)
    return b.wob(.03,.0014).floor(0)
def hyangno(h=.0112):
    """세발 청동 향로: 짐승 얼굴 다리, 팔괘를 두른 배, 치켜든 손잡이"""
    c='655536';g='476f62';b=V((-1.02,-1.02,-.03),(1.02,1.02,2.12),h,c,350);b.add(lat([(0,.74),(.40,.74),(.62,.86),(.76,1.06),(.79,1.26),(.735,1.44),(.665,1.54),(.665,1.62),(.735,1.68),(.80,1.71),(.80,1.77),(.70,1.77),(.60,1.62),(0,1.58)]))
    R=lambda z:float(np.interp(z,[.86,1.06,1.26,1.44],[.62,.76,.79,.735]));t=np.linspace(0,tau,73)
    for z,w in((.98,.016),(1.40,.016),(1.74,.022)):r=.80 if z>1.6 else R(z);b.add(cp(np.c_[r*np.cos(t),r*np.sin(t),np.full(73,z)],w),'9a8052',.004)
    for i in range(8):   # 팔괘
        a0=tau*i/8+pi/8
        for j in range(3):
            z=1.10+.085*j;w=.15/R(z);gap=(i>>j)&1
            for s0,s1 in(((-1,-.16),(.16,1)) if gap else ((-1,1),)):u=np.linspace(s0*w,s1*w,8)+a0;b.add(cp(np.c_[(R(z)+.004)*np.cos(u),(R(z)+.004)*np.sin(u),np.full(8,z)],.019),'a88d5c',.004)
    for i in range(3):
        a=tau*i/3+pi/2;q=lambda r,z,o=0:(cos(a)*r-sin(a)*o,sin(a)*r+cos(a)*o,z);b.add(cp([q(.52,.98),q(.72,.80),q(.70,.52),q(.60,.26),q(.68,.06)],[.13,.150,.105,.088,.120]),None,.04).add(el(q(.80,.86),(.10,.10,.085)),None,.03);[b.add(el(q(.845,.905,o),.034),'b89a62',.006) for o in(-.058,.058)];b.add(el(q(.885,.83),(.036,.036,.030)),None,.012);[b.add(cp([q(.78,.93,o),q(.80,1.0,o*1.6),q(.74,1.05,o*1.9)],[.032,.026,.008]),None,.01) for o in(-.06,.06)];[b.add(el(q(.775,.045,o),(.040,.040,.040)),None,.008) for o in(-.07,0,.07)]
    for e in(-1,1):b.add(cp(J_([(e*.72,0,1.66),(e*.90,0,1.72),(e*.95,0,1.90),(e*.84,0,2.04),(e*.72,0,1.98)]),[.055,.060,.055,.050,.030]),'8a7148',.012)
    X_,Y_,Z_=np.meshgrid(*b.ax,indexing='ij',sparse=True);f=np.clip(J.n3(np.stack(np.broadcast_arrays(X_,Y_,Z_),-1).reshape(-1,3)[::1]*3.2,9).reshape(b.D.shape)*3.4-1.45,0,1)*.70;b.C=(b.C*(1-f[...,None])+AP.rgb(g)*f[...,None]).astype('f')   # 푸른 녹
    return b.wob(.03,.0012).floor(0)
# ---------- 월대 몸체, 계단, 난간 ----------
PAL=['c9beac','bdb19f','d2c8b7','b5aa98','c3b7a2']
def cut(L,lo,hi):
    n=max(1,round(L/((lo+hi)/2)));w=RG.uniform(lo,hi,n);return np.r_[0,np.cumsum(w)]*L/w.sum()
def wall(q,p0,p1,no,rows,ed=.028):
    """담 앞면에 돌을 줄 세워 쌓는다. rows=(아래, 위, 나옴, 짧은 길이, 긴 길이)"""
    p0,p1,no=A((*p0,0.)),A((*p1,0.)),A((*no,0.));d=p1-p0;L=np.linalg.norm(d);d/=L
    for z0,z1,pr,lo,hi in rows:
        x=cut(L,lo,hi);n=len(x)-1;t=K.Q();AP.stones(t,(x[1:]+x[:-1])/2,np.full(n,(z0+z1)/2),np.diff(x)-.012,z1-z0-.012,0,0,.20,AP.col(PAL,n),ed);P=t.V[0].reshape(n,5,13,3);C=t.C[0].reshape(n,5,13,3);q.grid(p0+d*P[...,:1]+A([0,0,1.])*P[...,1:2]+no*(P[...,2:]-.20+pr),C)
def rim(q,p0,p1,no,z,out=.14,inn=.52,h=.26):
    """갑석 한 줄"""
    p0,p1,no=A(p0,float),A(p1,float),A(no,float);d=p1-p0;L=np.linalg.norm(d);d/=L;x=cut(L,1.5,2.5);n=len(x)-1;m=(x[1:]+x[:-1])/2;c=p0+d*m[:,None]+no*(out-inn)/2;AP.stones(q,c[:,0],c[:,1],np.diff(x)-.012,out+inn,math.atan2(d[1],d[0]),z-h,h,AP.col(PAL,n),.03)
def steps(q,cx,cy,no,runs,h,z,n=7,dp=.34):
    """돌계단. no=내려가는 방향"""
    no=A(no,float);d=A([-no[1],no[0]]);a=math.atan2(d[1],d[0]);st=h/n
    for i in range(n):
        top=z-st*(i+1) if i<n-1 else z-h+.05
        for u0,u1 in runs:x=cut(u1-u0,.95,1.55);k=len(x)-1;m=u0+(x[1:]+x[:-1])/2;c=A([cx,cy])+d*m[:,None]+no*(dp*(i+.5)-.03);AP.stones(q,c[:,0],c[:,1],np.diff(x)-.008,dp+.07,a,top-st*1.02,st*1.0,AP.col(PAL,k),.022)
def somae(h=.0145,L=2.42,H=1.5):
    """계단 옆 소맷돌: 비스듬한 등과 소용돌이 북, 구름 새김. +x가 내려가는 쪽"""
    b=V((-.06,-.23,-.04),(L+.42,.23,H+.22),h,ST,370);cx,cz,r=L-.02,.36,.335;b.add(J.ext([(0,-.02),(0,H+.13),(.10,H+.13),(cx+.02,cz+.20),(cx,0),(cx,-.02)],-.165,.165,.03));b.add(J.lat([(0,-.185),(r-.02,-.185),(r,-.165),(r,.165),(r-.02,.185),(0,.185)],(cx,0,cz),'y'),None,.02).add(bx((cx,0,.03),(.40,.20,.05),.02),None,.012)
    for v in('앞','뒤'):
        b.line(spir(cx,cz,r*.80,2.4,1.9,-1,n=60),.030,.034,DK,v,.75);sl=lambda x,o:(x,H+.13-(x-.10)*(H+.13-cz-.20)/(cx-.08)-o)
        b.line([sl(.14,.09),sl(cx-.34,.09)],.018,.022,DK,v,.7);b.line([sl(.14,.17),sl(cx-.46,.17)],.014,.018,DK,v,.6)
        for x,z,q,e,a0 in((.36,.62,.23,1,.6),(.86,.44,.20,-1,2.2),(1.32,.34,.155,1,.8),(.34,1.12,.13,-1,2.6)):b.line(spir(x,z,q,a0,1.5,e,n=40),.024,.030,DK,v,.75)
        b.line([(.10,.20),(.40,.27),(.80,.17),(1.20,.21),(1.62,.14)],.020,.026,DK,v,.7);b.line([(.10,.10),(1.75,.10)],.014,.018,DK,v,.6)
    return b.wob(.018,.0012).wob(.09,.003).floor(0)
def newel(an=False,h=.0118):
    """난간 기둥: 연꽃 봉오리 또는 짐승 자리"""
    w=.185 if an else .150;b=V((-.34,-.34,-.02),(.34,.34,1.14 if an else 1.66),h,ST,380+an);b.add(bx((0,0,.50),(w,w,.54),.028)).add(bx((0,0,.075),(w+.055,w+.055,.085),.022),None,.010)
    b.add(bx((0,0,1.035),((.285 if an else w+.040),)*2+(.045,),.018),None,.008).add(bx((0,0,.955),(w+(.055 if an else .015),)*2+(.030,),.012),None,.012)
    for v in('앞','뒤','오','왼'):u=w*.62;b.line([(-u,.24),(-u,.84),(0,.885),(u,.84),(u,.24),(-u,.24)],.024,.042,DK,v,.75)
    if not an:
        b.add(lat([(0,1.05),(.105,1.06),(.090,1.115),(.150,1.165),(.185,1.205),(.17,1.235),(0,1.235)]),None,.010).add(el((0,0,1.355),(.182,.182,.158)),None,.008).add(cp([(0,0,1.47),(0,0,1.535),(0,0,1.60)],[.085,.040,.010]),None,.045)
        for k,(z0,z1,o,wd) in enumerate(((1.235,1.455,0,.50),(1.225,1.350,pi/8,.36))):
            for i in range(8):
                u=np.linspace(-1,1,15);z=z0+(z1-z0)*(1-np.abs(u)**2.6);a=i*tau/8+o+u*wd*.76*(1-.25*(z-z0)/(z1-z0));r=.183*np.sqrt(np.clip(1-((z-1.355)/.158)**2,.02,1));b.line(np.c_[r*np.cos(a),r*np.sin(a),z],.024,.048,DK,a=.8)
    return b.wob(.016,.0011).wob(.08,.0030).floor(0)
def leafpost(h=.0118):
    """돌란대를 받치는 하엽동자. x가 난간 방향"""
    b=V((-.36,-.22,-.02),(.36,.22,.80),h,ST,384);b.add(bx((0,0,.095),(.205,.150,.105),.025)).add(cp([(0,0,.19),(0,0,.32),(0,0,.46)],[.120,.080,.095]),None,.03).add(el((0,0,.585),(.205,.135,.095)),None,.05).add(sy(cp([(.10,0,.62),(.20,0,.640),(.262,0,.600)],[.070,.062,.045],(1,1.6,1))),None,.02)
    for v in('앞','뒤'):
        for u in(-.80,-.42,0,.42,.80):b.line([(u*.05,.46),(u*.17,.56),(u*.30,.645)],.0235,.040,DK,v,.7)
        b.line(spir(.232,.603,.040,2.,1.2,-1),.0235,.036,DK,v,.75);b.line(spir(-.232,.603,.040,1.1,1.2,1),.0235,.036,DK,v,.75)
    b.line([(-.085,.335),(0,.320),(.085,.335)],.0235,.036,DK,'앞',.7);return b.wob(.016,.0011).wob(.08,.0026).floor(0)
def terraces(s):
    """두 단 월대와 난간, 계단, 전각 기단"""
    bk=B('월대 속','화강암 v06',CN);n=len(range(0));sm=AP.proto('소맷돌',somae,'화강암 v06');nw=AP.proto('난간 기둥',newel,'화강암 v06');na=AP.proto('난간 짐승 기둥',lambda:newel(True),'화강암 v06');lf=AP.proto('하엽동자',leafpost,'화강암 v06');rl=B('월대 돌란대','화강암 v06',CN)
    for k,(w,y0,y1) in enumerate(WD):
        z0,z=HW*k,HW*(k+1);bk.box(0,(y0+y1)/2,(z0+z)/2-.05,2*w-.30,y1-y0-.30,HW-.06,'7d7466');R=[(z0-.04,z0+.21,.10,1.6,2.6),(z0+.21,z0+.74,.0,1.2,2.2),(z0+.74,z0+1.25,.0,1.2,2.2)]
        for a,c,no in(((-w,y0),(w,y0),(0,-1)),((w,y0),(w,y1),(1,0)),((w,y1),(-w,y1),(0,1)),((-w,y1),(-w,y0),(-1,0))):wall(s,a,c,no,R)
        g=.14;rim(s,(-w-g,y0),(w+g,y0),(0,-1),z);rim(s,(w+g,y1),(-w-g,y1),(0,1),z);rim(s,(w,y0+.52),(w,y1-.52),(1,0),z);rim(s,(-w,y1-.52),(-w,y0+.52),(-1,0),z)
        steps(s,0,y0-.12,(0,-1),((-3.32,-.96),(.96,3.32)),HW,z);steps(s,0,y1+.12,(0,1),((-1.5,1.5),),HW,z);S=[(e*3.50,y0-.10,-pi/2) for e in(-1,1)]+[(e*1.68,y1+.10,pi/2) for e in(-1,1)]
        for e in(-1,1):
            for yy in(Y,Y-14.4):steps(s,e*(w+.12),yy,(e,0),((-1.45,1.45),),HW,z);S+=[(e*(w+.10),yy+f*1.62,0 if e>0 else pi) for f in(-1,1)]
        for x,y,a in S:put('소맷돌',sm,x,y,z0+(.10 if k==0 else .0),a)
        x=w-.30;a0,a1=y0+.30,y1-.30;an=[(-x,a0),(x,a0),(-3.7,a0),(3.7,a0),(-x,a1),(x,a1),(-1.7,a1),(1.7,a1)]+[(e*x,Y+q) for e in(-1,1) for q in(-16,-12.8,-1.6,1.6)];done=set()
        L=[((-x,a0),(-3.7,a0)),((3.7,a0),(x,a0)),((-x,a1),(-1.7,a1)),((1.7,a1),(x,a1))]+[((e*x,a),(e*x,b)) for e in(-1,1) for a,b in((a0,Y-16),(Y-12.8,Y-1.6),(Y+1.6,a1))]
        for p,q in L:
            p,q=A(p),A(q);D=np.linalg.norm(q-p);m=max(1,round(D/2.35));an_=math.atan2(*(q-p)[::-1]);T=[p+(q-p)*i/m for i in range(m+1)]
            for t in T:
                key=(round(t[0],1),round(t[1],1))
                if key in done:continue
                done.add(key);sit_=min(np.hypot(t[0]-u,t[1]-v) for u,v in an)<.15;put('난간 기둥',na if sit_ else nw,t[0],t[1],z+.005,0)
            for u,v in zip(T,T[1:]):
                rl.beam((*u,z+.795),(*v,z+.795),.118,'cbc0ad' if RG.random()<.5 else 'c2b6a2',8)
                for f in(.27,.73):c=u+(v-u)*f;put('하엽동자',lf,c[0],c[1],z+.005,an_)
    fw,fd=17.15,12.6
    for a,c,no in(((-fw,Y-fd),(fw,Y-fd),(0,-1)),((fw,Y-fd),(fw,Y+fd),(1,0)),((fw,Y+fd),(-fw,Y+fd),(0,1)),((-fw,Y+fd),(-fw,Y-fd),(-1,0))):
        wall(s,a,c,no,[(2.99,3.36,.05,1.3,2.3)]);rim(s,A(a)+A(no)*.0,A(c),no,3.575,.13,.70,.23)
    for x in(-6.6,0,6.6):AP.stones(s,[x-1.1,x+1.1],Y-13.02,2.18,.80,0,3.0,.29,AP.col(PAL,2),.03)
    bk.done();rl.done()
def lanes(s):
    """어도와 양옆 길: 가운데가 한 단 높다"""
    def row(xa,xb,z,lo,hi,h):y=208.1+cut(46.2,lo,hi);n=len(y)-1;AP.stones(s,np.full(n,(xa+xb)/2),(y[1:]+y[:-1])/2,xb-xa-.014,np.diff(y)-.014,0,z-h,h+RG.uniform(-.004,.004,n),AP.col(PAL,n),.024)
    for a,b in((-1.18,-.40),(-.40,.40),(.40,1.18)):row(a,b,.275,.9,1.7,.16)
    for e in(-1,1):
        for a,b,z,lo,hi,h in((1.18,1.46,.29,1.3,2.2,.22),(1.46,2.36,.205,.9,1.6,.11),(2.36,3.26,.205,.9,1.6,.11),(3.26,3.52,.22,1.3,2.2,.18)):row(*sorted((e*a,e*b)),z,lo,hi,h)
# ---------- 월대 윗면과 앞 계단 ----------
def decks(s):
    """월대 윗면 돌판"""
    P=['c9beac','bdb19f','d2c8b7','b5aa98'];n=0
    def fill(xa,xb,ya,yb,z):
        nonlocal n
        m=max(1,round((yb-ya)/.98));d=(yb-ya)/m
        for j in range(m):
            x=np.cumsum(np.r_[xa,RG.uniform(1.0,1.95,80)]);x=np.r_[x[x<xb-.6],xb];k=len(x)-1;n+=k;AP.stones(s,(x[:-1]+x[1:])/2,np.full(k,ya+(j+.5)*d)+RG.normal(0,.004,k),np.diff(x)-.018,d-.018,0,z-.05,.075+RG.normal(0,.003,k),AP.col(P,k),.018)
    (w0,a0,b0),(w1,a1,b1)=WD;fill(-w0+.52,w0-.52,a0+.52,a1-.02,HW)
    for e in(-1,1):fill(*sorted((e*(w1+.02),e*(w0-.52))),a1,b1,HW);fill(*sorted((e*17.3,e*(w1-.52))),Y-12.7,Y+12.7,2*HW)
    fill(-w0+.52,w0-.52,b1+.02,b0-.52,HW);fill(-w1+.52,w1-.52,a1+.52,Y-13.45,2*HW);fill(-w1+.52,w1-.52,Y+12.7,b1-.52,2*HW);print('월대 돌판',n)
class Id:M=Matrix.Identity(4)
def front():
    """앞 계단 가운데의 봉황 답도와 양옆의 해태"""
    w_=B('답도 받침','화강암 v06',CN)
    for k,(w,y0,y1) in enumerate(WD):
        z=HW*(k+1);a,d=Vector((0,y0,z+.125)),Vector((0,y0-2.4,z-HW+.125));v=(d-a);L=v.length;v/=L;n=Vector((1,0,0)).cross(v);n=n if n.z>0 else -n;DM.panel(Id,d+n*.02,v,n,.92,L);V_=[Vector((x,y,zz)) for x,y,zz in((-.955,y0+.02,z+.115),(.955,y0+.02,z+.115),(.955,y0-2.44,z-HW+.115),(-.955,y0-2.44,z-HW+.115))];w_.mesh(V_+[Vector((p.x,p.y,z-HW-.05)) for p in V_],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'bfb39f')
        for e in(-1,1):DM.beast(Id,e*4.42,y0-.42,z-HW+(.12 if k==0 else .02),0,1.42)
    w_.done()
def put(nm,me,x,y,z,a=0.,s=1.):o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(s,)*3;N.coll(CN).objects.link(o);return o
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2121);clear();s=K.Q();gap=flags(s);lanes(s);terraces(s);decks(s);K.make('조정 돌',[(s,'화강암 v06')],CN);rings();ranks();beasts();front();DM.finish()
    k=RG.random(len(gap));g=gap[(k<.42)&(np.abs(gap[:,0])<X0-.2)];N.scatter('조정 틈 풀',np.c_[g,np.full(len(g),.088)],RG.uniform(.25,.85,len(g))*(.6+.7*(N.noise(g[:,0]*.09,g[:,1]*.09,1.,3,7)>.5)),'풀',CN);print('틈 풀',len(g))
    ds=AP.proto('드므 받침',lambda:J.dais(.80,.26,.0135),'화강암 v06');put('드므 받침',ds,-9.6,Y-15.1,3.02,.2);put('드므',AP.proto('드므',deumeu,'옹기'),-9.6,Y-15.1,3.27,.3)
    dh=AP.proto('향로 받침',lambda:J.dais(1.0,.34,.0145),'화강암 v06');hn=AP.proto('청동 향로',hyangno,'옹기')
    for e in(-1,1):put('향로 받침',dh,e*18.9,Y-15.6,3.02);put('청동 향로',hn,e*18.9,Y-15.6,3.35,0,.92)
    L={}
    for nm,x,y,z,en,r in [('월대 새김 빛',e*x,y,z,en,.18) for e in(-1,1) for x,y,z,en in((2.6,Y-38.6,.75,90),(6.6,Y-37.6,.6,70),(2.6,Y-31.6,2.1,80),(14.,Y-36.6,.6,60),(22.,Y-36.6,.6,60),(18.9,Y-18.2,3.9,60))]:
        d=L.get(en) or bpy.data.lights.new(nm,'POINT');L[en]=d;d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r;o=bpy.data.objects.new(nm,d);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for nm,en,r,ps in(('조정 등불',150,.22,[(e*5.6,y,2.3) for e in(-1,1) for y in(213,222,231,240,249)]),('조정 옆 등불',260,.35,[(e*x,y,3.2) for e in(-1,1) for x,y in((20,218),(20,240),(37,230))])):
        d=bpy.data.lights.new(nm,'POINT');d['밤 세기']=float(en);d.color=(1,.60,.29);d.shadow_soft_size=r
        for p in ps:o=bpy.data.objects.new(nm,d);o.visible_glossy=False;o.location=p;N.coll(CN).objects.link(o)
    random.setstate(st)
