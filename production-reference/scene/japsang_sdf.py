"""SDF 시험: 추녀마루 맨 앞의 대당사부 잡상 하나.
비례 근거: 경복궁 지붕에 있던 대당사부 잡상(동아대학교 석당박물관, 높이 37cm·폭 27cm). 사진은 비례와 차림만 참고했다.
길이는 실물의 2배로 적는다(높이 .74). 정면은 -y, 위는 z."""
import sys,time
import numpy as np
from math import sin,cos,pi,tau
import jogak as J,seoksang as K_
from jogak import V,P,cp,el,bx,lat,ext,sy,mix,rgb,sst
from seoksang import E,K,dense,flat,Rm,U,ray,nrm,both
A=np.asarray;CL='4b535f';GR='23272d';LL=mix(CL,'aab2ba',.35)
class Pile(V):
    """비교용: 같은 부품을 잇지도 파지도 않고 겹쳐 놓기만 한다"""
    def add(s,p,c=None,k=.012):return V.add(s,p,c,1e-5)
    def cut(s,*a,**k):return s
    def line(s,*a,**k):return s
    def wob(s,*a,**k):return s
def along(Q,X,Y,Z):
    """꺾은선에서 가장 가까운 자리의 비율 t와 거리"""
    Q=A(Q,float);L=np.linalg.norm(np.diff(Q,axis=0),axis=1);c=np.r_[0,np.cumsum(L)]/L.sum();D=T=None
    for i,(a,b) in enumerate(zip(Q[:-1],Q[1:])):
        d=b-a;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1);e=np.sqrt((X-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2);g=c[i]+t*(c[i+1]-c[i])
        D,T=(e,g) if D is None else (np.where(e<D,e,D),np.where(e<D,g,T))
    return T,D
def sleeve(Q,ts,rs,lo=0.,hi=1.):
    """길이를 따라 굵기가 계단처럼 바뀌는 관: 겹쳐 입은 소매와 갑옷"""
    Q=dense(Q,18);m=max(rs)
    def f(X,Y,Z):t,d=along(Q,X,Y,Z);return (d-np.interp(t,ts,rs))*.75
    return P(f,np.r_[Q.min(0)-m,Q.max(0)+m])
def band(p,off,g):
    """p의 겉을 off만큼 부풀린 껍질 가운데 g<0인 곳만"""
    return P(lambda X,Y,Z:np.maximum(p.f(X,Y,Z)-off,g(X,Y,Z)),np.r_[p.b[:3]-off,p.b[3:]+off])
def scales(b,a,e,R,d,amp,lo=0.,hi=1.,a0=0.,aw=9.,tol=.03,ref=(0,-1,0)):
    """축 a→e를 도는 겉면에 겹친 미늘을 돋운다. lo~hi는 축 비율, a0±aw는 도는 각"""
    if isinstance(b,Pile):return b
    a,e=A(a,float),A(e,float);L=np.linalg.norm(e-a);t=(e-a)/L;n=U(A(ref,float)-t*(A(ref,float)@t));q=np.cross(t,n);i0=np.clip(np.floor((np.minimum(a,e)-R*1.6-b.lo)/b.h).astype(int),0,b.n);i1=np.clip(np.ceil((np.maximum(a,e)+R*1.6-b.lo)/b.h).astype(int),0,b.n);ix=tuple(slice(p,r) for p,r in zip(i0,i1));DD=b.D[ix];k=np.argwhere(np.abs(DD)<6*b.h);X=b.lo+(k+i0)*b.h-a;s=X@t;W=X-s[:,None]*t;r=np.linalg.norm(W,axis=1);th=np.arctan2(W@q,W@n);w=np.clip((s/L-lo)/.05,0,1)*np.clip((hi-s/L)/.05,0,1)*np.clip((aw-np.abs((th-a0+pi)%tau-pi))/.12,0,1)*np.clip((tol-np.abs(r-R))/.006,0,1)
    m=w>0;k,s,th,w=k[m],s[m],th[m],w[m];u=th*R/d;v=s/d;i=np.floor(v);ht=np.zeros(len(u));got=np.zeros(len(u),bool)
    for j in(0,1):o=((i+j)%2)*.5;c=np.round(u-o)+o;g=np.sqrt(((u-c)/.60)**2+((v-i-j)/1.10)**2);z=(g<1)&~got;ht[z]=(.25+.75*g[z]**2)*(1 if j==0 else .75);got|=z
    x=tuple(k.T);H=np.zeros(DD.shape,'f');H[x]=amp*(ht-.35)*w
    for q_ in range(3):H=(np.roll(H,1,q_)+2*H+np.roll(H,-1,q_))/4
    DD-=H;g=(np.where(got,np.clip((.42-ht)*1.6,0,1),1.)*w*.55)[:,None];CC=b.C[ix];CC[x]=CC[x]*(1-g)+rgb(GR)*g;return b
def coat(b,D0,off,g,k=.004):
    """옷 입히기: 저장해 둔 몸 D0를 off만큼 부풀리고 g<0인 곳만 남겨 덧붙인다"""
    G=np.meshgrid(*b.ax,indexing='ij',sparse=True);d=np.maximum(D0-off,g(*G)).astype('f');k=1e-5 if isinstance(b,Pile) else k;h=np.clip(.5+.5*(b.D-d)/k,0,1);b.D=(b.D*(1-h)+d*h-k*h*(1-h)).astype('f');return b
def smooth(Q,n=3):
    """닫힌 외곽선의 모서리를 굴린다"""
    Q=A(Q,float)
    for _ in range(n):N=np.roll(Q,-1,0);Q=np.stack([Q*.75+N*.25,Q*.25+N*.75],1).reshape(-1,2)
    return Q
def daedang(h=.003,cls=V):
    keep={n:getattr(K_,n) for n in('LL','GR')};K_.LL,K_.GR=mix(CL,'aab2ba',.18),GR   # 얼굴도 같은 흙빛으로
    try:return _daedang(cls((-.30,-.27,-.03),(.30,.25,.78),h,CL,810))
    finally:[setattr(K_,n,v) for n,v in keep.items()]
def _daedang(b):
    S2=lambda p,c=None,k=.012:b.add(sy(p),c,k);t=np.linspace(0,tau,41)
    # 받침
    b.add(bx((0,-.018,.028),(.250,.204,.027),.020))
    # 몸통: 가슴과 배를 부풀리고 미늘을 돋운다
    T=cp([(0,.050,.05),(0,.045,.20),(0,.035,.31),(0,.028,.41),(0,.020,.465),(0,.012,.535)],[.110,.104,.090,.096,.076,.050],(1,.80,1));B_=el((0,-.034,.312),(.086,.070,.058));TB=P(lambda X,Y,Z:np.minimum(T.f(X,Y,Z),B_.f(X,Y,Z)),T.b+A([0,-.03,0,0,0,0]))
    b.add(T,None,.03).add(el((0,-.022,.400),(.090,.068,.062)),None,.03).add(B_,None,.03);body=b.D.copy()
    scales(b,(0,.030,.440),(0,.030,.255),.100,.0235,.0088,-.2,1.2,0,9,.06)
    # 다리: 벌리고 앉은 허벅지와 굵은 종아리, 신
    th=[(.060,.030,.215),(.130,-.030,.240),(.194,-.092,.236)];tq=dense(th,14);TH=cp(tq,np.linspace(.066,.056,14));S2(TH,None,.026)
    S2(cp(dense([(.194,-.092,.236),(.214,-.100,.160),(.210,-.098,.090),(.206,-.104,.050)],10),[.056,.047,.044,.054]),None,.022)
    S2(E((.204,-.146,.064),(.043,.064,.030),Rm(.12,0,.14)),None,.014);S2(E((.207,-.196,.066),(.026,.020,.018),Rm(-.5,0,.14)),None,.014)
    for z,r in((.118,.0085),(.133,.0070)):S2(cp(np.c_[.211+.046*np.sin(t),-.099-.047*np.cos(t),z+.006*np.cos(t)],r),None,.005)   # 신목
    for i in range(4):z=.158+.018*i;S2(cp(np.c_[.211+.0475*np.sin(t),-.099-.0475*np.cos(t),z+.010*np.sin(t)],.0042),None,.0035)   # 행전
    # 허벅지를 덮은 갑옷 자락 두 겹: 허벅지를 부풀려 껍질로 뜨고 끝을 물결로 자른다
    wv=lambda X,Y,Z,c:along(tq,X,Y,Z)[0]-c-.030*np.cos((Z-.236)*105)
    S2(band(TH,.0075,lambda X,Y,Z:wv(X,Y,Z,.74)*.16),None,.003);S2(band(TH,.0115,lambda X,Y,Z:(np.abs(wv(X,Y,Z,.725))-.028)*.16),None,.002)
    S2(band(TH,.0150,lambda X,Y,Z:wv(X,Y,Z,.46)*.16),None,.003)
    for e in(-1,1):scales(b,(e*.060,.030,.215),(e*.194,-.092,.236),.078,.0225,.0072,.0,.66,0,9,.022,(0,-.4,1))
    S2(band(TH,.0185,lambda X,Y,Z:(np.abs(wv(X,Y,Z,.445))-.026)*.16),None,.002)
    # 가운데 치마: 굵기가 다른 세로 관을 매끈하게 이어 골을 만든다
    b.add(bx((0,-.018,.145),(.092,.066,.105),.034),None,.02)
    for x,r in zip(np.linspace(-.088,.088,7),(.019,.021,.018,.024,.018,.021,.019)):b.add(cp(dense([(x*.80,-.066+abs(x)*.25,.246),(x*.98,-.090+abs(x)*.30,.160),(x*1.12,-.104+abs(x)*.35,.052)],8),[r*.8,r,r*1.12]),None,.010)
    for a,r in zip(np.linspace(-1.9,1.9,10),(.022,.026,.020,.025,.022,.024,.021,.027,.021,.023)):b.add(cp(dense([(.088*sin(a),.046+.066*cos(a),.262),(.100*sin(a),.050+.080*cos(a),.150),(.114*sin(a),.050+.094*cos(a),.052)],8),[r*.7,r,r*1.15]),None,.012)
    # 팔: 바깥으로 둥글게 벌려 무릎을 짚는다. 팔과 몸통 사이는 뚫린다
    arm=[(.080,.018,.446),(.156,.022,.424),(.212,.006,.350),(.213,-.048,.296),(.198,-.098,.276)]
    S2(sleeve(arm,[0,.05,.30,.315,.44,.455,.56,.57,.64,.655,.72,.735,.80,.815,.90,1.],[.046,.054,.063,.051,.057,.046,.051,.040,.045,.036,.041,.033,.039,.028,.027,.026]),None,.020)
    for e in(-1,1):scales(b,(e*.080,.020,.450),(e*.196,.014,.385),.058,.0215,.0066,.0,.62,0,9,.024,(e*.4,0,1))
    # 손: 손등과 무릎을 감싼 손가락
    S2(E((.194,-.128,.290),(.033,.040,.018),Rm(.42,0,.05)),None,.010)
    for i,l in enumerate((.92,1.,.98,.84)):x=.194+(i-1.5)*.0168;S2(cp(dense([(x,-.142,.292),(x*1.01,-.160,.276),(x*1.015,-.164-.002*l,.276-.044*l)],9),[.0092,.0094,.0074]),None,.0022)
    S2(cp(dense([(.166,-.122,.288),(.146,-.138,.272),(.143,-.146,.250)],8),[.0105,.0100,.0075]),None,.005)
    # 허리띠: 몸통 껍질을 앞이 처진 띠로 자른다. 가운데에 둥근 고리 장식
    g=lambda X,Y,Z:Z-.262-.13*(Y+.05);coat(b,body,.0175,lambda X,Y,Z:np.abs(g(X,Y,Z))-.018,.003);[coat(b,body,.0220,lambda X,Y,Z,o=o:np.abs(g(X,Y,Z)-o)-.0035,.002) for o in(-.0130,.0130)]
    y=b.hit([(0,.258)])[0][1];b.add(E((0,y+.001,.257),(.027,.012,.027)),None,.003).cut(E((0,y-.013,.257),(.0140,.011,.0140)),.002,GR).add(E((0,y-.006,.257),(.0075,.007,.0075)),None,.001)
    # 어깨를 덮은 천: 몸을 부풀린 껍질을 앞이 처진 곡선으로 자르고, 늘어진 주름을 겹겹이 돋운다
    AR=sy(sleeve(arm,[0,1],[.054,.058]));AD=np.full(b.D.shape,.2,'f');i,G=b.w(AR.b,.02);AD[i]=AR.f(*G);SH=np.minimum(body,AD);del AD
    hem=lambda X,Y,Z:(.392-Z+2.3*X*X*np.where(Y<.02,1,.45)-.009*np.cos(X*82))*.8;coat(b,SH,.0110,lambda X,Y,Z:np.maximum(hem(X,Y,Z),np.abs(X)-.152),.004);coat(b,SH,.0155,lambda X,Y,Z:np.maximum(np.abs(hem(X,Y,Z)+.004)-.0042,np.abs(X)-.152),.003)
    for z0,w,d in((.436,.100,.026),(.456,.094,.026),(.474,.084,.022)):x=np.linspace(-w,w,17);b.line(np.c_[x,z0-d*np.cos(x/w*pi/2)],.0090,.0085,None,up=True);b.line(np.c_[x*.97,z0-.0115-d*np.cos(x/w*pi/2)],.0048,.0050,GR,a=.30)
    p=b.hit([(0,.392)])[0]
    for e in(-1,1):b.add(cp(dense([p+A([e*.004,-.004,.0]),p+A([e*.026,-.012,.012]),p+A([e*.040,-.004,-.004]),p+A([e*.014,-.008,-.008])],14),.0072),None,.003);b.add(cp(dense([p+A([e*.004,-.006,-.004]),p+A([e*.016,-.010,-.032]),p+A([e*.022,-.006,-.062])],10),[.0085,.0095,.0060]),None,.003)
    b.add(E(p+A([0,-.004,0]),(.013,.013,.012)),None,.002)
    # 목깃
    b.add(cp(np.c_[.074*np.sin(t),.012-.064*np.cos(t),.482-.014*np.cos(t)],.0140),None,.008).add(cp(np.c_[.062*np.sin(t),.010-.055*np.cos(t),.497-.012*np.cos(t)],.0100),None,.003)
    # 머리: 불거진 눈, 넓적한 코, 웃는 입
    k=K(b,(0,-.004,.572),.080,0.,.03);k.add(k.e((0,.10,.04),(.88,.90,.98)),None,.2).add(k.e((0,-.22,-.42),(.70,.60,.48)),None,.22).E2((.46,-.52,-.28),(.34,.32,.28),k=.14).add(k.e((0,-.72,-.74),(.28,.18,.14)),None,.10)
    k.add(k.t([(0,-.76,.32),(0,-.90,.10),(0,-1.02,-.10)],[.125,.140,.185]),None,.10).add(k.e((0,-1.04,-.15),(.21,.17,.165)),None,.05).E2((.235,-.90,-.185),(.150,.155,.125),0,0,.35,k=.035);k.C2((.125,-1.00,-.310),(.060,.085,.055),col=GR,k=.02);k.l2([(.17,-.02),(.30,-.06),(.40,-.17),(.36,-.30)],.026,.032,c=GR,a=.35);k.mouth([(-.60,-.36),(-.44,-.49),(-.22,-.55),(0,-.535),(.22,-.55),(.44,-.49),(.60,-.36)],.034,.066,1.2,1.25,c=GR)
    k.eye(.42,.17,.255,.20,1.22,.24,.32,sink=.30,iris=.50);k.brow([(.10,.34),(.36,.56),(.66,.70),(.90,.66)],[.085,.125,.10,.045],None,.03,.40)
    k.l2([(.36,-.08),(.60,-.22),(.70,-.46)],.030,.038,c=GR,a=.35);k.l2([(.05,.42),(.07,.56),(.05,.66)],.026,.034,c=GR,a=.35)
    # 귀를 덮는 드림, 목덜미 드림, 챙 모자
    q=ext(smooth([(.054,.660),(.084,.654),(.128,.572),(.112,.538),(.080,.526),(.060,.556)]),-.014,.034,.012);S2(q,None,.006);S2(cp(dense([(.078,-.016,.636),(.103,-.017,.584),(.094,-.016,.548)],10),[.0045,.0055,.0035]),None,.003)
    b.add(E((0,.060,.560),(.088,.046,.108)),None,.012)
    w=lat(smooth([(-.02,.632),(.066,.632),(.090,.640),(.1005,.652),(.0985,.664),(.076,.677),(.044,.687),(-.02,.690)],2));b.add(P(lambda X,Y,Z:w.f(X,(Y+.002)/.92,Z-.07*(Y+.002))*.92,w.b),None,.004)
    b.add(cp(np.c_[.0975*np.sin(t),-.002-.090*np.cos(t),.6590-.0063*np.cos(t)],.0060),None,.003).add(E((0,-.002,.706),(.0170,.0170,.031)),None,.005).add(cp(np.c_[.0175*np.sin(t),-.002-.0175*np.cos(t),np.full(41,.692)],.0052),None,.002)
    # ---- 새김 ----
    for x in(-.050,-.025,0,.025,.050):b.line([(x*.8,.640),(x*1.1,.560),(x*1.0,.475)],.0050,.0055,GR,'뒤',.35)
    for a in(-.34,0,.34):b.line([(.018*sin(a*2.6),.698),(.060*sin(a),.676)],.0026,.0022,GR,a=.25)
    b.cut(cp([(0,-.30,-.300),(0,.30,-.300)],.316),.006);b.cut(el((0,-.150,.052),(.013,.014,.030)),.004,GR)   # 기왓등에 얹히는 홈, 못 구멍
    # 흙을 손으로 누르고 물손질한 자국
    b.wob(.050,.0012).wob(.012,.00040);l=b.C@A([.25,.55,.20],'f');c=rgb(CL);b.C=(l[...,None]*(c/(c@A([.25,.55,.20])))).astype('f');b.D=np.maximum(b.D,-.004-b.ax[2][None,None,:]);return b
