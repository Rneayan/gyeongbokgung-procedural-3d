"""v20 광화문 앞: 해치 한 쌍과 받침, 월대와 난간, 박석 광장, 잔디밭, 가로수, 궁 밖 담.
자료로 확인한 것: 월대 길이 48.7m·폭 29.7m, 가운데 어도 폭 7m, 어도 앞 계단 양쪽의 서수상, 월대 앞 양쪽의 해치상과 정수리의 안으로 말린 두 뿔 자국. 바닥과 잔디밭, 차도의 경계는 앞서 만든 지도 모양을 그대로 따른다.
해치의 표정과 비늘, 받침의 연꽃, 난간 기둥, 소나무와 꽃, 등불은 연출이다."""
import bpy,math,random,bmesh
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import lib,nature as N,kkotdam as K,apmadang as AP,jogak as J,geumcheon as GC,jibok as JB
from lib import B,mul
from jogak import V,el,cp,bx,sy,mix,spir
A=np.asarray;RG=np.random.default_rng(2020);CN='24   광화문 앞  /  Haechi plaza';G=.06
ST,DK,LT=GC.ST,GC.DK,GC.LT;HX=((-22.75,-55.12,1),(17.47,-57.60,-1));WT,WX,WY0,WY1=.60,14.9,-50.8,-7.05;TOP=.155
# ---------- 해치 ----------
def haechi(i,h=.0092):
    """앉은 해치. 머리가 -y 쪽이고 i에 따라 고개가 반대로 돈다"""
    b=V((-.60,-.92,-.03),(.60,.86,1.62),h,ST,90+i);D=mix(ST,DK,.45);L=mix(ST,'fff4dc',.25);S=lambda c,r,**k:sy(el(c,r,**k));w=(.20,-.20)[i];c0,s0=cos(w),sin(w)
    H=lambda x,y,z:(x*c0-(y+.20)*s0,x*s0+(y+.20)*c0-.20,z);HE=lambda c,r,rx=0:el(H(*c),r,rx,0,w)
    b.add(cp([(0,.34,.30),(0,.16,.48),(0,-.04,.70),(0,-.14,.90)],[.335,.340,.325,.27]),None,.05).add(el((0,-.22,.66),(.285,.215,.30)),None,.05)   # 몸과 가슴
    b.add(S((.265,.20,.25),(.20,.33,.265)),None,.05).add(sy(cp([(.34,.02,.20),(.37,-.16,.12)],[.155,.115])),None,.04).add(S((.36,-.20,.080),(.135,.20,.088)),None,.025)   # 뒷다리
    b.add(sy(cp([(.215,-.20,.74),(.255,-.31,.46),(.225,-.40,.20),(.225,-.42,.10)],[.150,.125,.112,.118])),None,.035).add(S((.225,-.50,.085),(.140,.185,.095)),None,.025)   # 앞다리
    for x0,y0 in((.225,-.635),(.36,-.365)):
        for d in(-.080,-.027,.027,.080):b.add(sy(el((x0+d,y0+abs(d)*.35,.062),(.036,.062,.058))),None,.007).add(sy(cp([(x0+d,y0-.045+abs(d)*.35,.055),(x0+d,y0-.092+abs(d)*.35,.022)],[.017,.005])),L,.003)
    P_=JB.catm([(0,-.06,1.02),(0,.10,.86),(0,.24,.62),(0,.38,.40),(0,.52,.22)],8);JB.pathscales(b,P_,.118,.034,DK,2.0,.10,.97,.33)
    PP=[]   # 목과 머리
    b.add(cp([(0,-.10,.86),H(0,-.20,1.02)],[.285,.29]),None,.05).add(HE((0,-.26,1.17),(.355,.325,.285)),None,.04)
    b.add(HE((0,-.56,1.055),(.255,.150,.125)),None,.04).add(HE((0,-.52,.915),(.235,.165,.080),.08),None,.025);[b.add(HE((e*.20,-.52,1.05),(.125,.115,.115)),None,.03) for e in(-1,1)]
    b.cut(HE((0,-.66,.978),(.245,.17,.030)),.008,mix(ST,'3a3029',.8));[b.cut(cp([H(e*.19,-.63,.980),H(e*.27,-.52,1.030),H(e*.30,-.42,1.075)],[.028,.024,.010]),.006,mix(ST,'3a3029',.8)) for e in(-1,1)]   # 웃는 입
    b.add(HE((0,-.46,.985),(.225,.125,.055)),mix(ST,'3a3029',.8),.004)
    for x in np.linspace(-.15,.15,7):b.add(HE((x,-.650+.45*x*x,.985),(.0215,.026,.024)),LT,.002)
    for e in(-1,1):b.add(cp([H(e*.185,-.610,1.000),H(e*.198,-.655,.930)],[.027,.006]),LT,.002)
    b.add(HE((0,-.705,1.130),(.080,.050,.052)),None,.012);[b.add(HE((e*.070,-.680,1.118),(.048,.046,.042)),None,.010) for e in(-1,1)];[b.cut(HE((e*.045,-.735,1.112),(.020,.024,.015)),.003,DK) for e in(-1,1)]
    for e in(-1,1):
        b.add(HE((e*.165,-.500,1.245),(.108,.085,.098)),L,.008).cut(HE((e*.172,-.605,1.240),(.034,.048,.040)),.006,'2c2723');t=np.arange(25)*tau/24;b.line([H(e*.165+.104*cos(q),-.555+.05*(abs(cos(q))**2),1.245+.094*sin(q)) for q in t],.011,.012,DK)
        b.add(cp([H(e*.045,-.575,1.340),H(e*.150,-.560,1.385),H(e*.290,-.440,1.375),H(e*.385,-.300,1.440)],[.035,.056,.046,.012]),None,.010)   # 불꽃 눈썹
        b.add(cp([H(e*.285,-.22,1.365),H(e*.385,-.12,1.420),H(e*.445,-.02,1.330)],[.070,.062,.018]),None,.015)   # 귀
        Q=spir(0,0,.082,.6 if e>0 else pi-.6,1.5,e);q=[(H(e*.105+x,-.235+y,0)[:2]) for x,y in Q];z=[p[2] for p in b.hit(q,'위')];b.add(cp([(p[0],p[1],zz) for p,zz in zip(q,z)],np.linspace(.034,.014,len(q))),L,.006)   # 정수리의 말린 뿔 자국
        R=[(-.36,.93,.105),(-.27,1.06,.095),(-.13,1.18,.090),(.00,1.26,.080),(-.24,.86,.105),(-.12,.97,.105),(.01,1.08,.095),(.09,1.18,.080),(-.36,1.10,.070)]
        for k,(y,z,q) in enumerate(R):   # 뺨과 목의 갈기 소용돌이
            r_=.335 if k<4 else .285 if k<8 else .345;p=H(e*(r_-.02*(k%2)),y,z);b.add(el(p,q),None,.010);PP.append((p,q,1.+k,e))
    for p,q,a0,e in PP:b.line(spir(p[1],p[2],q*.74,a0,1.0,1),.0240,.070,'4c463e','오' if e>0 else '왼',.95)
    for k,(x,z) in enumerate(((-.17,.99),(0,.96),(.17,.99),(-.10,1.12),(.10,1.12),(0,1.24))):   # 뒤통수
        p=H(x,.13-.05*(k>2)-.05*(k>4),z);b.add(el(p,.098),None,.012);Q=spir(p[0],p[2],.074,k,1.1,1);b.line(Q,.0230,.065,'4c463e','뒤',.95)
    # 목줄과 방울
    t=np.linspace(0,tau,41);C=[(.325*sin(q),-.13-.325*cos(q),.800-.105*cos(q)) for q in t];b.add(cp(C,np.full(41,.040)),mix(ST,'b9a684',.3),.006);[b.add(el(C[k],.047),L,.004) for k in range(0,40,4) if k]
    b.add(el((0,-.490,.640),(.095,.085,.100)),L,.006);b.cut(bx((0,-.565,.610),(.062,.05,.009),.002),.003,DK);b.cut(el((0,-.575,.610),(.020,.03,.020)),.003,DK)
    hug=lambda Q,q:b.add(sy(cp(b.hit(Q,'오'),q)),None,.012)   # 어깨와 엉덩이의 불꽃
    hug([(-.12,.74),(.02,.80),(.16,.80),(.30,.74)],[.052,.050,.038,.010]);hug([(-.10,.62),(.04,.66),(.17,.64),(.28,.57)],[.046,.042,.032,.010]);hug([(-.12,.50),(.00,.53),(.12,.50)],[.040,.034,.010])
    for v,e in(('오',1),('왼',-1)):
        for cy,cz,q in((.20,.27,.165),(-.14,.72,.095)):b.line(spir(cy,cz,q,.4,1.8,1),.022,.034,DK,v,.62)
    b.add(cp(JB.catm([(0,.60,.20),(0,.72,.36),(0,.66,.56),(0,.54,.70)],5),[.100,.110,.105,.060]),None,.03)   # 등에 붙은 꼬리
    for x,y,z,q in((-.13,.68,.44,.105),(.13,.68,.44,.105),(0,.74,.54,.110),(-.09,.62,.66,.090),(.09,.62,.66,.090),(0,.56,.80,.080)):b.add(el((x,y,z),q),None,.012);Q=spir(x,z,q*.74,x*9,1.1,1);b.line(Q,.0230,.065,'4c463e','뒤',.95)
    return b.floor(0).wob(.10,.0035)
def pedestal(s,q,x,y):
    """해치 받침: 두 단의 연꽃 띠와 안상을 새긴 몸돌"""
    c=lambda:AP.col(['cfc4b1','c5b9a5','d6ccba'],1);S1=lambda w,d,z,h,ed:AP.stones(s,[x],[y],w,d,0,z,h,c(),ed)
    for e in(-1,1):AP.stones(s,[x+e*.74],[y],1.46,3.95,0,TOP-.10,.30,c(),.05)
    S1(2.62,3.50,.34,.22,.05);S1(2.26,3.12,.56,.24,.10);S1(2.04,2.90,.78,.88,.03);S1(2.30,3.16,1.64,.22,.10);S1(2.60,3.46,1.84,.24,.045)
    for a,hw,hd in((-pi/2,1.02,1.45),(pi/2,1.02,1.45),(0,1.45,1.02),(pi,1.45,1.02)):
        o=lambda k,f=K.Face(x,y,a):lambda u,r,z:f(u,hd+k+r,z);f=o(0);n=max(5,round(2*hw/.29));U=(np.arange(n)+.5)/n*2*hw-hw;K_=rgb_('d9cfbd');k2=rgb_('a99d8a')
        q.relief(o(.04),U,.665,.155,.115,0,-.02,.085,K_,k2,'petal');q.relief(o(.05),U,1.755,.155,.105,0,-.02,.085,K_,k2,'petal')
        m=1 if hw<1.2 else 2
        for j in range(m):   # 안상: 구름 모양 테와 넝쿨
            cu=(j+.5)/m*2*hw-hw;wd=hw/m-.13;t=np.linspace(0,tau,61);E=.62+.38*np.abs(np.cos(t));ux=cu+wd*np.sign(np.cos(t))*np.abs(np.cos(t))**.55;zz=1.215+.315*np.sign(np.sin(t))*np.abs(np.sin(t))**.55*(1-.10*np.cos(8*t));q.stroke(f,np.c_[ux[:-1],zz[:-1],ux[1:],zz[1:]],.036,-.01,.040,rgb_('ddd3c1'))
            for e in(-1,1):
                for cx,cz,r,a0 in((.30,1.20,.150,0),(.66,1.24,.115,2),(.55,1.05,.085,4)):Q=spir(cu+e*cx*wd,cz,r,a0,1.35,e);q.stroke(f,np.c_[Q[:-1],Q[1:]],.026,-.01,.032,rgb_('d3c8b5'))
            q.relief(f,cu,1.215,.085,.085,0,-.01,.06,K_,k2)
rgb_=AP.rgb
# ---------- 월대 ----------
def woldae(s):
    cl=AP.col;P2=['c9bfae','bfb5a4','d3c9b8','b8ae9e'];s_=B('월대 속돌','화강암 v06',CN);s_.box(0,(WY0+WY1)/2,(WT-.12)/2,2*WX-.5,WY1-WY0-.3,WT-.12,'8d8577',0);s_.done()
    for y in np.arange(WY0+1.30,WY1-.2,.96):   # 윗면 박석과 가운데 어도
        for e in(-1,1):
            x=3.62
            while x<WX-1.0:
                L=min(RG.uniform(.95,1.9),WX-.86-x)
                if L>.25:AP.stones(s,A([e*(x+L/2)]),A([y+RG.normal(0,.012)]),L-.03,.93,0,WT-.13,.13+RG.normal(0,.005),cl(P2,1),.03)
                x+=max(L,.3)
        for x,w in((0,2.5),(-2.42,2.26),(2.42,2.26)):AP.stones(s,A([x]),A([y]),w,.935,0,WT-.12,.19 if x==0 else .165,cl(['e6decf','dcd3c2','e2d9c9'],1),.03)
    for e in(-1,1):   # 옆 석축과 갑석
        n=int((WY1-WY0)/1.45);yy=np.linspace(WY0,WY1,n+1);c_=(yy[:-1]+yy[1:])/2;L=np.diff(yy)-.025
        AP.stones(s,np.full(n,e*(WX-.30)),c_,L,.62,pi/2,.0,WT-.17,cl(P2,n),.03);AP.stones(s,np.full(n,e*(WX-.34)),c_+.3,L,.86,pi/2,WT-.17,.21,cl(['d8cebd','cfc5b3'],n),.035)
    st=WT/5
    for j in range(5):   # 앞 계단 다섯 단
        z=WT-st*j;y=WY0+.62-.62*j
        for a,b_ in((-WX+.8,-4.05),(-3.45,3.45),(4.05,WX-.8)):
            n=max(2,round((b_-a)/1.7));xs=np.linspace(a,b_,n+1);up=.02 if abs(a)<4 else 0;AP.stones(s,(xs[:-1]+xs[1:])/2+.35*(j%2),np.full(n,y+.05),np.diff(xs)-.02,.62 if j else .76,0,-.02,z-.03+up,cl(['8d8271','978b7a','847a6a'],n),.01);AP.stones(s,(xs[:-1]+xs[1:])/2,np.full(n,y),np.diff(xs)-.02,.70 if j else .84,0,z-.045+up,.065,cl(['ddd4c3','d3c9b8'] if abs(a)<4 else ['cbc0ae','c0b5a3'],n),.05)
    for e in(-1,1):   # 계단 양옆 소맷돌
        for x,w in((3.75,.56),(WX-.42,.80)):
            for j in range(5):AP.stones(s,A([e*x]),A([WY0+.62-.62*j]),w,.625,0,-.02,WT-st*j+.17,cl(['cfc5b3'],1),.03)
def rail(b,x,Y,z0):
    """낮은 돌난간: 봉오리 기둥, 둥근 돌대, 연잎 받침"""
    pc=lambda:mul(random.choice(('cfc4b1','c4b8a4','d8cebc')),random.uniform(.94,1.05))
    for i,y in enumerate(Y):
        end=i in(0,len(Y)-1);w=.42 if end else .32;hh=1.0 if end else .92;b.box(x,y,z0+hh/2,w,w,hh,pc(),0);b.box(x,y,z0+.07,w+.12,w+.12,.14,pc(),0);b.box(x,y,z0+hh+.03,w+.09,w+.09,.09,pc(),0)
        if not end or i:b.beam((x,y,z0+hh+.07),(x,y,z0+hh+.15),.10,'c5baa7',14,.17);b.orb(x,y,z0+hh+.27,.185,.185,.155,'d5cab8',16,10);b.beam((x,y,z0+hh+.39),(x,y,z0+hh+.51),.075,'c5baa7',12,.012)
    for y0,y1 in zip(Y[:-1],Y[1:]):
        m=(y0+y1)/2;b.beam((x,y0,z0+.78),(x,y1,z0+.78),.115,'cfc4b1',8);b.box(x,m,z0+.20,.20,abs(y1-y0)-.34,.36,pc(),0)
        for k in((-.25,.25) if abs(y1-y0)>1.9 else (0,)):t=m+(y1-y0)*k;b.beam((x,t,z0+.36),(x,t,z0+.48),.085,'c0b4a0',12,.10);b.beam((x,t,z0+.48),(x,t,z0+.62),.10,'d5cab8',12,.20);b.beam((x,t,z0+.62),(x,t,z0+.70),.20,'d5cab8',12,.15)
# ---------- 바닥 ----------
def polys(nm):
    o=bpy.data.objects.get(nm);return [A([(o.matrix_world@o.data.vertices[v].co)[:2] for v in f.vertices]) for f in o.data.polygons if f.normal.z>.5 and f.area>1.] if o else []
def under(nm):
    """그 자리의 아래에 nm이 깔려 있는지 광선으로 본다"""
    o=bpy.data.objects.get(nm)
    if not o:return lambda x,y:np.zeros(np.shape(x),bool)
    from mathutils.bvhtree import BVHTree
    t=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons]);d=Vector((0,0,-1));return lambda x,y:A([t.ray_cast(Vector((a,b,9.)),d)[0] is not None for a,b in zip(np.ravel(x),np.ravel(y))],bool).reshape(np.shape(x))
def wall_y(x):x=A(x,float);return np.where(np.abs(x)<23.2,-7.1+4.9*(np.abs(x)>18.2),np.where(x<0,-1.33,-1.54+(x-28)*.0638))
def plaza(s,X=66.):
    LW=[p for p in polys('육조마당 · 사직로 녹지와 정원') if p[:,1].max()>-75 and p[:,1].min()<0 and p[:,0].max()>-X and p[:,0].min()<X];RD=polys('서울 지도 · 차도');near=[p for p in RD if p[:,0].max()>-X-5 and p[:,0].min()<X+5 and p[:,1].max()>-90 and p[:,1].min()<5];road=under('서울 지도 · 차도')
    ring=lambda p:np.r_[p,p[:1]]
    def ok(x,y,d=.0):
        x,y=A(x,float),A(y,float);k=(np.abs(x)<X)&(y<wall_y(x)-.12)&~((np.abs(x)<WX+.10+d)&(y>WY0-2.25-d))
        for p in LW:k&=~AP.inpoly(p,x,y)&(AP.dseg(ring(p),x,y)>.13+d)
        for hx,hy,_ in HX:k&=~((np.abs(x-hx)<1.50)&(np.abs(y-hy)<2.0))
        return k
    def lay(x,y,L,W):
        c=np.ones(len(x),bool)
        for a,b in((0,0),(1,1),(1,-1),(-1,1),(-1,-1),(0,1),(0,-1),(1,0),(-1,0)):c&=ok(x+a*L/2,y+b*W/2)
        for a,b in((0,0),(1,1),(1,-1),(-1,1),(-1,-1)):i=np.where(c)[0];c[i]&=~road((x+a*(L/2+.16))[i],(y+b*(W/2+.16))[i])
        return c
    xs=[];ys=[];Ls=[]
    for y in np.arange(-84,0,1.02):x=np.cumsum(np.r_[-X+RG.uniform(-1,0),RG.uniform(1.05,2.2,90)]);x=x[x<X];xs.append((x[:-1]+x[1:])/2);Ls.append(np.diff(x));ys.append(np.full(len(x)-1,y))
    x,y,L=map(np.concatenate,(xs,ys,Ls));k=lay(x,y,L-.03,.99);n=int(k.sum());PV=['9c9080','a89b8a','93887a','b1a594','a19282'];AP.stones(s,x[k],y[k],L[k]-.03,.99,0,-.03,TOP+.03+RG.normal(0,.005,n),AP.col(PV,n),.03);gap=np.c_[x[k]-L[k]/2,y[k]+RG.uniform(-.5,.5,n)]
    u=[];v=[]
    for a,b,l in zip(x[~k],y[~k],L[~k]):m=max(2,round(l/.48));t=(np.arange(m)+.5)/m*l-l/2+a;u+=[*t,*t];v+=[b-.255]*m+[b+.255]*m   # 가장자리는 작은 돌로 메운다
    u,v=A(u),A(v);k=lay(u,v,.36,.36);n2=int(k.sum());AP.stones(s,u[k],v[k],.455,.485,RG.normal(0,.02,n2),-.03,TOP+.025+RG.normal(0,.007,n2),AP.col(['8d8273','9a8e7e','857b6d'],n2),.04)
    reg=lambda x,y:(np.abs(x)<X)&(y<wall_y(x))&(y>-86)
    def edge(x,y):
        h=sum(road(A(x)+.5*cos(t),A(y)+.5*sin(t)).astype(int) for t in np.arange(6)*tau/6+.3);return(h>0)&(h<6)
    for p in LW:AP.curb(s,ring(p),.20,.17,1.05,ok=reg)
    for p in near:AP.curb(s,ring(p),.30,.135,1.15,ok=lambda x,y:reg(x,y)&edge(x,y))
    print('광장 돌',n,n2,'잔디밭',len(LW),'차도',len(near));return LW,near,gap,ok
def strip(X=66.):
    """지도에서 온 옛 경계석을 구역 안에서만 뺀다"""
    o=bpy.data.objects.get('경계 석재 · 수경시설')
    if not o:return
    bm=bmesh.new();bm.from_mesh(o.data);M=o.matrix_world;D=[f for f in bm.faces if abs((M@f.calc_center_median()).x)<X and -86<(M@f.calc_center_median()).y<4];print('뺀 옛 경계석',len(D));bmesh.ops.delete(bm,geom=D,context='FACES');bm.to_mesh(o.data);bm.free()
def wall_hit(x):
    d=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.startswith('궁장') and '기와' not in o.name and abs(o.matrix_world.translation.y)<400:
            im=o.matrix_world.inverted()
            for z in(.6,2.):
                h,l,n,i=o.ray_cast(im@Vector((x,-9.,z)),(im.to_3x3()@Vector((0,1,0))).normalized(),distance=12.)
                if h:d.append((o.matrix_world@l).y)
    return min(d) if d else 99.
def outerwall():
    """궁 밖 담 앞면을 큰 돌로 쌓는다"""
    q=K.Q();PAL=['b9ae9d','c6bba9','a99e8e','d0c6b5','b1a594','9f9585']
    for x0,x1,a,y in((-110,-22.3,0.,-1.33),(22.3,110,.0638,0)):
        c=(x0+x1)/2;yl=lambda x:y if y else -1.54+(x-28)*.0638;off=min([0]+[wall_hit(x)-yl(x) for x in np.arange(x0+.5,x1,1.)]);print('담 앞면 이동',round(off,2));f=K.Face(c,yl(c)+off,-pi/2+a);U0,U1,Z,W,H=[],[],[],[],[];hw=(x1-x0)/2/cos(a);z=.02
        for j,h in enumerate((.52,.50,.46,.42,.38,.36,.34,.32,.30,.28,.26)):
            e=np.cumsum(np.r_[-hw-RG.uniform(0,.5),RG.uniform(.62,1.5,400)*(1.15-.045*j)]);e=np.r_[-hw,e[(e>-hw+.3)&(e<hw-.3)],hw];U0.append((e[:-1]+e[1:])/2);W.append(np.diff(e)-.028);Z.append(np.full(len(e)-1,z+h/2));H.append(np.full(len(e)-1,h-.028));z+=h
        for u,w,zz,h in zip(U0,W,Z,H):q.pillow(f,u,zz,w,float(h[0]),-.03,.085+RG.normal(0,.008),K.col(PAL,len(u),.84,1.12),.10,5,.12)
    return q
# ---------- 심는 것 ----------
def plant(LW,near,gap,ok):
    rs=random.Random(20);AP.turfproto();T=[];S_=[];E=[];cn=CN
    for p in LW:
        lo,hi=np.maximum(p.min(0),(-66,-80)),np.minimum(p.max(0),(66,0))
        if (hi-lo).min()<.5:continue
        gx,gy=np.meshgrid(np.arange(lo[0],hi[0],.52),np.arange(lo[1],hi[1],.52));gx=(gx+RG.uniform(-.14,.14,gx.shape)).ravel();gy=(gy+RG.uniform(-.14,.14,gy.shape)).ravel();d=AP.dseg(np.r_[p,p[:1]],gx,gy);k=AP.inpoly(p,gx,gy)&(d>.30)
        for hx,hy,_ in HX:k&=~((np.abs(gx-hx)<1.55)&(np.abs(gy-hy)<2.05))
        T.append(np.c_[gx,gy,np.full(len(gx),.13)][k]);S_.append(np.where(d<.62,.55,1.05)[k]*RG.uniform(.9,1.12,k.sum()));e=AP.res(np.r_[p,p[:1]],.14);e=e+RG.normal(0,.09,e.shape);e=e[(np.abs(e[:,0])<66)&(e[:,1]>-80)];E.append(np.c_[e,np.full(len(e),.12)])
    if T:N.scatter('광화문 앞 잔디결',np.concatenate(T),np.concatenate(S_),'잔디결',cn);print('잔디결',sum(map(len,T)))
    k=RG.random(len(gap))<.55;g=np.r_[np.concatenate(E),np.c_[gap[k],np.full(k.sum(),.10)]];N.scatter('광화문 앞 풀',g,RG.uniform(.35,1.05,len(g)),'풀',cn)
    inside=lambda x,y,d=.7:any(AP.inpoly(p,A([x]),A([y]))[0] and AP.dseg(np.r_[p,p[:1]],A([x]),A([y]))[0]>d for p in LW) and all(math.hypot(x-hx,y-hy)>3.0 for hx,hy,_ in HX)
    pn=list(bpy.data.collections['원형 소나무'].objects);c=0
    for x,y,k in((-21.5,-20,1.1),(-24.8,-27,.92),(-46,-20,1.25),(-51,-27,1.05),(-41.5,-29,.95),(-57,-18,1.2),(34,-15,1.2),(39.5,-22,1.0),(46,-13,1.25),(52,-20,1.05),(30.5,-24,.85),(58,-14,1.15)):
        if inside(x,y,1.0):o=bpy.data.objects.new('광화문 앞 소나무',pn[c%len(pn)].data);z=max(v.co.z for v in o.data.vertices);o.location=(x,y,.10);o.scale=(7.4*k/z,)*3;o.rotation_euler[2]=rs.uniform(0,tau);N.coll(cn).objects.link(o);c+=1
    m=0
    for p in LW:   # 잔디밭 가장자리의 꽃과 떨기나무, 자연석
        q=AP.res(np.r_[p,p[:1]],2.3);ce=p.mean(0)
        for x,y in q[:-1]:
            if RG.random()<.42 or abs(x)>62 or y<-78:continue
            v=ce-(x,y);v=v/np.linalg.norm(v);x1,y1=x+v[0]*1.15,y+v[1]*1.15
            if not inside(x1,y1,.55):continue
            for _ in range(rs.randrange(2,5)):
                k=rs.choice(('철쭉','영산홍','모란','진달래','풀','풀'));a,b,s=x1+rs.gauss(0,.75),y1+rs.gauss(0,.55),rs.uniform(.5,.95)
                if inside(a,b,.45):(AP.kkot.green if k=='풀' else lambda *u:AP.kkot.bush(k,*u))(a,b,.09,s,cn,rs);m+=1
    print('소나무',c,'꽃떨기',m);n=0;KS=['큰 은행 8','큰 느티 0','큰 은행 8','큰 느티 1','큰 회화 5']
    for o in bpy.data.objects:   # 옛 가로수를 새 나무로 바꾼다. 자리와 키는 그대로
        if not o.name.startswith('가로수') or o.type!='MESH':continue
        p=o.matrix_world.translation
        if abs(p.x)>130 or p.y<-330:continue
        h=o.dimensions.z;q=bpy.data.objects.get(KS[int(abs(p.x*7+p.y*3))%5])
        if not q:continue
        if abs(p.x)<30 and p.y>-60:h*=.78
        hz=max(c[2] for c in q.bound_box);o.data=q.data;o.scale=(h/hz,)*3;o.rotation_euler=(0,0,(p.x*13.7+p.y)%tau);n+=1
    print('바꾼 가로수',n)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2020)
    for n in('해치 한 쌍과 서수','화강석 기단과 어도'):
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o,do_unlink=True)
    strip();s=K.Q();q=K.Q();woldae(s);LW,near,gap,ok=plaza(s)
    for i,(x,y,e) in enumerate(HX):
        pedestal(s,q,x,y);me=AP.proto(f'해치 {i}',lambda i=i:haechi(i),'화강암 v06');o=bpy.data.objects.new('해치상',me);o.location=(x,y+.02,2.075);o.scale=(1.92,)*3;N.coll(CN).objects.link(o)
    for e,i in((-1,0),(1,2)):   # 어도 계단의 서수 한 쌍
        me=bpy.data.meshes.get(f'서수 {i}') or AP.proto(f'어도 서수 {i}',lambda i=i:GC.cheonrok(i),'화강암 v06');o=bpy.data.objects.new('어도 서수',me);AP.stones(s,A([e*4.02]),A([WY0+.75]),1.06,2.34,0,WT-.02,.24,AP.col(['d6ccba'],1),.05);o.location=(e*4.02,WY0+.52,WT+.215);o.scale=(1.06,)*3;N.coll(CN).objects.link(o)
    b=B('월대 난간','화강암 v06',CN,bevel=.012) if 'bevel' in B.__init__.__code__.co_varnames else B('월대 난간','화강암 v06',CN)
    for e in(-1,1):rail(b,e*(WX-.36),np.linspace(WY0+.35,WY1-.35,20),WT+.03)
    b.done();K.make('광화문 앞 돌',[(s,'화강암 v06'),(q,'화강암 v06')],CN);K.make('궁 밖 담돌',[(outerwall(),'화강암 v06')],CN);plant(LW,near,gap,ok)
    import deungrong as DR
    w,s2,b2=B('광화문 앞 등대','단청 나무',CN),B('광화문 앞 등 받침','화강암 v06',CN),B('광화문 앞 등 비단','등 비단',CN,smooth=True);L={}
    def light(nm,x,y,z,en,r=.2):
        d=L.get((nm,en)) or bpy.data.lights.new(nm,'POINT');L[(nm,en)]=d;d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r;o=bpy.data.objects.new(nm,d);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    n=0
    for e in(-1,1):
        for y in(-49,-38,-27,-16):DR.stand(w,s2,b2,e*16.4,y,TOP-.02,-e,2000+n);light('광화문 앞 등 빛',e*16.4+e*.27,y,1.3,70);n+=1
        for x,y in((7.6,-57.5),(13.4,-63.5),(27.,-63.5),(38.,-60.)):
            if e<0 and x>30:x,y=33.,-66.
            DR.stand(w,s2,b2,e*x,y,TOP-.02,-e,2000+n);light('광장 등 빛',e*x-e*.27,y,1.45,120);n+=1
        for y in np.linspace(-46,-12,5):light('월대 낮은 빛',e*(WX-1.0),y,WT+.35,16,.12)
    for x,y,e in HX:light('해치 빛',x-1.3,y-3.5,2.5,330,.35);light('해치 빛',x+1.9,y-3.0,.80,170,.25);light('해치 등 빛',x,y+2.6,1.0,80,.25)
    DR.nolight([w.done(),DR.soft(b2.done())]);s2.done();random.setstate(st)
    import dolsaegim as DM;DM.finish()
