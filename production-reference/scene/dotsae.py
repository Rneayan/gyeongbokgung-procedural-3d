"""v16 돋을새김. 평면 도안에서 높이와 색을 계산해 한 판의 얕은 부조로 새긴다(numpy만 쓴다).
덩어리를 붙이는 대신 외곽선까지의 거리로 모서리를 굴리고, 비늘·깃털·잎맥은 선으로 판다.
미리 보기: python3 dotsae.py 출력폴더 [이름 …]"""
import math
import numpy as np
from math import sin,cos,pi,tau
A=np.asarray
def rgb(h):
    if not isinstance(h,str):return A(h,float)
    c=A([int(h[i:i+2],16)/255 for i in(0,2,4)]);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mix(a,b,t):return rgb(a)*(1-t)+rgb(b)*t
def sp(P,closed=True,n=7):
    """점을 지나는 매끈한 곡선. 점에 셋째 값 1을 주면 그 점은 모난다"""
    c=A([len(p)>2 and p[2]>0 for p in P]);P=A([p[:2] for p in P],float);N=len(P);nx=np.roll(P,-1,0);pv=np.roll(P,1,0)
    if not closed:nx[-1]=P[-1];pv[0]=P[0]
    m=(nx-pv)*.5;mo=np.where(c[:,None],(nx-P)*.9,m);mi=np.where(c[:,None],(P-pv)*.9,m);t=np.arange(n)/n;h=[2*t**3-3*t**2+1,t**3-2*t**2+t,-2*t**3+3*t**2,t**3-t**2];K=N if closed else N-1
    o=[h[0][:,None]*P[i]+h[1][:,None]*mo[i]+h[2][:,None]*P[(i+1)%N]+h[3][:,None]*mi[(i+1)%N] for i in range(K)]
    if not closed:o.append(P[-1:])
    return np.concatenate(o)
class T:
    """도안 자리: 옮기기·크기·뒤집기·돌리기"""
    def __init__(s,x,y,k=1.,e=1,r=0.):s.x,s.y,s.k,s.e,s.r=x,y,k,e,r
    def __call__(s,P):
        P=A([p[:2] for p in P],float)*A([s.e,1.])*s.k;c,q=cos(s.r),sin(s.r);return np.c_[P[:,0]*c-P[:,1]*q+s.x,P[:,0]*q+P[:,1]*c+s.y]
    def at(s,x,y,k=1.,e=1,r=0.):p=s([(x,y)])[0];return T(p[0],p[1],s.k*k,s.e*e,s.r+r*s.e if s.e>0 else s.r-r)
class S:
    """거리장. 안쪽이 양수"""
    def __init__(s,f,b):s.f,s.b=f,b
def seg(X,Y,P,Q_):
    d=Q_-P;l=(d*d).sum(1)+1e-12;x=X[...,None]-P[:,0];y=Y[...,None]-P[:,1];t=np.clip((x*d[:,0]+y*d[:,1])/l,0,1);return np.sqrt((x-t*d[:,0])**2+(y-t*d[:,1])**2),t
def poly(P):
    P=A(P,float);Q_=np.roll(P,-1,0)
    def f(X,Y):
        d,_=seg(X,Y,P,Q_);y=Y[...,None];x=X[...,None];c=(P[:,1]>y)!=(Q_[:,1]>y);w=(Q_[:,0]-P[:,0])*(y-P[:,1])/np.where(Q_[:,1]==P[:,1],1e-9,Q_[:,1]-P[:,1])+P[:,0];i=(c&(x<w)).sum(-1)%2==1;m=d.min(-1);return np.where(i,m,-m)
    return S(f,(*P.min(0),*P.max(0)))
def limb(P,r,sm=0):
    """굵기가 변하는 줄기·팔다리"""
    P=A(P,float);r=np.broadcast_to(A(r,float),len(P)) if np.ndim(r)==0 or len(np.atleast_1d(r))==len(P) else np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(r)),r)
    if len(P)==1:P=np.r_[P,P+1e-6];r=np.r_[r,r]
    def f(X,Y):d,t=seg(X,Y,P[:-1],P[1:]);return (r[:-1]+(r[1:]-r[:-1])*t-d).max(-1)
    m=r.max();return S(f,(*(P.min(0)-m),*(P.max(0)+m)))
def ell(x,y,a,b,r=0.):
    c,q=cos(r),sin(r);m=max(a,b)
    def f(X,Y):
        u=((X-x)*c+(Y-y)*q)/a;v=(-(X-x)*q+(Y-y)*c)/b;k=np.sqrt(u*u+v*v)+1e-9;g=np.sqrt((u/a)**2+(v/b)**2)+1e-9;return np.where(k<.35,min(a,b)*(1-k),k*(1-k)/g)
    return S(f,(x-m,y-m,x+m,y+m))
def U(*q,k=0.):
    """합치기. k>0이면 이음새가 부드럽다"""
    def f(X,Y):
        d=q[0].f(X,Y)
        for z in q[1:]:
            e=z.f(X,Y)
            if k:h=np.clip(k-np.abs(d-e),0,None)/k;d=np.maximum(d,e)+h*h*k*.25
            else:d=np.maximum(d,e)
        return d
    b=A([z.b for z in q]);return S(f,(b[:,0].min()-k,b[:,1].min()-k,b[:,2].max()+k,b[:,3].max()+k))
def cutby(a,b):return S(lambda X,Y:np.minimum(a.f(X,Y),b.f(X,Y)),a.b)
def minus(a,b):return S(lambda X,Y:np.minimum(a.f(X,Y),-b.f(X,Y)),a.b)
sst=lambda t:t*t*(3-2*t)
class R:
    """새김판. w×h(m), px=꼭짓점 간격"""
    def __init__(s,w,h,px,base,seed=0,tone=.05,m=0.):
        s.w,s.h,s.m,s.br=w,h,m,[];s.nx,s.ny=round((w+2*m)/px)+1,round((h+2*m)/px)+1;s.px=(w+2*m)/(s.nx-1);s.X,s.Y=np.meshgrid(np.linspace(-m,w+m,s.nx),np.linspace(-m,h+m,s.ny),indexing='ij');s.H=np.zeros(s.X.shape);s.g=np.random.default_rng(seed);n=s.wob(.10)*.6+s.wob(.022)*.4;s.C=rgb(base)*(1+tone*n[...,None]*2);s.H+=n*.0011;s.grey=False
    def wob(s,k):
        """부드러운 얼룩"""
        a,b=int((s.w+2*s.m)/k)+4,int((s.h+2*s.m)/k)+4;g=s.g.normal(0,1,(a,b));u=(s.X+s.m)/k+1;v=(s.Y+s.m)/k+1;i=u.astype(int);j=v.astype(int);p=sst(u-i);q=sst(v-j);return (g[i,j]*(1-p)+g[i+1,j]*p)*(1-q)+(g[i,j+1]*(1-p)+g[i+1,j+1]*p)*q
    def bx(s,k):
        """테두리에서 k만큼 들어온 네모"""
        a=s.m;return S(lambda X,Y:np.minimum(np.minimum(X+a-k,s.w+a-k-X),np.minimum(Y+a-k,s.h+a-k-Y)),(k-a,k-a,s.w+a-k,s.h+a-k))
    def stalk(s,x,y,c,w=.006,lv=0.):
        """가장 가까운 가지에서 꼭지를 잇는다"""
        P=np.concatenate(s.br);i=np.argmin(np.hypot(P[:,0]-x,P[:,1]-y)+.25*np.maximum(0,P[:,1]-y));p=P[i];q=A([x,y]);d=q-p;m=(p+q)/2+A([-d[1],d[0]])*.18;s.put(limb(sp([p,m,q],False,6),[w*1.3,w,w*.8]),c,.012,w,c1=mix(c,'2a1a16',.35),lv=lv)
    def sub(s,b,m):
        b=(b[0]+s.m,b[1]+s.m,b[2]+s.m,b[3]+s.m);i0,i1=max(0,int((b[0]-m)/s.px)),min(s.nx,int((b[2]+m)/s.px)+2);j0,j1=max(0,int((b[1]-m)/s.px)),min(s.ny,int((b[3]+m)/s.px)+2);return (slice(i0,i1),slice(j0,j1)) if i1>i0 and j1>j0 else None
    def put(s,q,c,h=.018,bev=.012,dome=0.,dw=.05,c1=None,lv=0.,over=False,ring=None,gap=.0045,shade=.78,var=.05):
        """조각 하나를 얹는다. c=가운데, c1=가장자리, ring=(간격,깊이) 외곽을 따라 파는 결"""
        w=s.sub(q.b,gap+s.px*2)
        if not w:return
        d=q.f(s.X[w],s.Y[w]);cov=np.clip(d/s.px+.5,0,1);p=np.clip(d,0,None);t=np.clip(p/bev,0,1);z=h*(1-(1-t)**2)**.85+dome*(1-np.exp(-p/dw));H=s.H[w];z=z+(H if over else lv)
        c=rgb(c);k=np.clip(p/(bev*2.2),0,1)[...,None];e=c*shade if c1 is None else rgb(c1);C=e*(1-k)+c*k
        if ring:
            u=(p%ring[0])/ring[0];g=np.exp(-((u-.5)/.16)**2)*np.clip((p-ring[0]*.35)/(ring[0]*.3),0,1);z=z-ring[1]*g;C=C*(1-.42*g[...,None])
        C=C*(1+var*s.g.normal());o=np.clip(1+d/gap,0,1)*(d<0);H=H-.0022*o*(0 if over else 1);C0=s.C[w]*(1-.22*o[...,None]);s.H[w]=H*(1-cov)+z*cov;s.C[w]=C0*(1-cov[...,None])+C*cov[...,None]
    def line(s,P,w,dp,c=None,within=None,a=.75,up=False,taper=False):
        """선을 판다(up이면 돋운다). w=반폭"""
        P=A(P,float);r=w*(np.sin(np.linspace(.12,pi-.12,len(P)))**.6 if taper else np.ones(len(P)));q=limb(P,r);b=s.sub(q.b,s.px*2)
        if not b:return
        X,Y=s.X[b],s.Y[b];d=np.clip(q.f(X,Y)/w,0,1);w0=max(w,s.px*1.2);g=np.clip(sst(np.clip((q.f(X,Y)+w0*.5)/(w0*1.2),0,1)),0,1)
        if within is not None:g=g*np.clip(within.f(X,Y)/(s.px*2),0,1)
        s.H[b]+=(dp if up else -dp)*g
        if c is not None:s.C[b]=s.C[b]*(1-a*g[...,None])+rgb(c)*a*g[...,None]
        else:s.C[b]*=(1+.25*g if up else 1-.40*g)[...,None]
    def paint(s,q,c,a=.7,soft=.02,within=None):
        """색만 물들인다"""
        b=s.sub(q.b,soft)
        if not b:return
        g=sst(np.clip((q.f(s.X[b],s.Y[b])+soft*.5)/soft,0,1))*a
        if within is not None:g=g*np.clip(within.f(s.X[b],s.Y[b])/(s.px*2),0,1)
        s.C[b]=s.C[b]*(1-g[...,None])+rgb(c)*g[...,None]
    def dot(s,x,y,r,c,h=.008,over=True,c1=None):s.put(ell(x,y,r,r),c,h,r*.9,over=over,c1=c1,gap=.002)
    def stone(s,lo,hi,z0,z1):
        """한 가지 돌로 새긴 판: 높이에 따라 밝기만 바꾼다"""
        t=np.clip((s.H-z0)/(z1-z0),0,1)[...,None];v=(s.C.mean(-1,keepdims=True)/max(1e-6,s.C.mean()));s.C=(rgb(lo)*(1-t)+rgb(hi)*t)*np.clip(v,.45,1.35)**.45*(1+.05*(s.wob(.05)+s.wob(.012)*.7)[...,None])
def spiral(x,y,r,a0,turn,n=22,e=1,k=.12):
    t=np.linspace(0,1,n);a=a0+e*turn*tau*t;q=r*(1-t*(1-k));return np.c_[x+q*np.cos(a),y+q*np.sin(a)]
def leafp(x,y,an,l,w,bend=0.,n=9,tip=.0,fat=.42):
    """잎 하나의 외곽. an=방향, l=길이, w=반폭"""
    t=np.linspace(0,1,n);g=np.sin(pi*t**(math.log(.5)/math.log(fat)))**.9*w;g[-1]=tip*w;a=an+bend*t;st=l/(n-1);cx=x+np.r_[0,np.cumsum(np.cos(a[:-1])*st)];cy=y+np.r_[0,np.cumsum(np.sin(a[:-1])*st)];nx,ny=-np.sin(a),np.cos(a);return np.r_[np.c_[cx+nx*g,cy+ny*g],np.c_[cx-nx*g,cy-ny*g][::-1]],np.c_[cx,cy]
def leaf(b,x,y,an,l,w,c,c1=None,bend=0.,lv=0.,h=.014,vein=True,side=0,over=False,fat=.42,vc=None):
    P,M=leafp(x,y,an,l,w,bend,fat=fat);q=poly(P);b.put(q,c,h,w*.75,c1=c1 or mix(c,'16302a',.32),lv=lv,over=over)
    if vein:b.line(M[1:-1],max(.0016,w*.07),.0035,vc,q)
    for i in range(side):
        t=(i+1)/(side+1.4);k=int(t*8);p=M[k]
        for e in(-1,1):b.line([p,p+A([cos(an+bend*t+e*.75),sin(an+bend*t+e*.75)])*w*.85],max(.0012,w*.04),.0022,vc,q)
    return q
def lobed(x,y,an,r,n=5,dp=.35,w=1.):
    """갈래 잎(포도·모란·국화)"""
    t=np.linspace(-pi,pi,n*2*5+1)[:-1];u=np.abs(((t+pi)/tau*n)%1-.5)*2;q=r*(1-dp*(1-u)**1.0)*(1-.35*np.exp(-((np.abs(t)-pi)/.35)**2));q=q*(1+.05*np.sin(t*n*4));X=q*np.cos(t);Y=q*np.sin(t)*w;return np.c_[x+X*cos(an)-Y*sin(an),y+X*sin(an)+Y*cos(an)]
def lobeleaf(b,x,y,an,r,c,n=5,dp=.35,lv=0.,h=.014,w=1.,c1=None):
    q=poly(lobed(x,y,an,r,n,dp,w));b.put(q,c,h,r*.32,.006,r*.4,c1=c1 or mix(c,'17332a',.35),lv=lv);o=A([x-cos(an)*r*.55,y-sin(an)*r*.55])
    for i in range(n):a=an+(i-(n-1)/2)*tau/n*.86;b.line([o,A([x+cos(a)*r*.78,y+sin(a)*r*.78*w])],max(.0016,r*.022),.0035,None,q)
    return q
def petals(b,x,y,r,n,l,w,c,c1,lv=0.,h=.014,a0=0.,r0=.12,sq=1.,vein=False,round_=.62):
    """둥글게 둘러선 꽃잎 한 겹"""
    for i in range(n):
        a=a0+tau*i/n;P,M=leafp(0,0,0,r*l,r*w,0,fat=round_,tip=.0);X=P[:,0]+r*r0;Y=P[:,1];Q_=np.c_[x+X*cos(a)-Y*sin(a),y+(X*sin(a)+Y*cos(a))*sq];q=poly(Q_);b.put(q,c,h,r*w*.85,c1=c1,lv=lv)
        if vein:b.line([(x+r*(r0+.12)*cos(a),y+r*(r0+.12)*sin(a)*sq),(x+r*(r0+l*.72)*cos(a),y+r*(r0+l*.72)*sin(a)*sq)],max(.0014,r*w*.10),.003,None,q)
def plum(b,x,y,r,c,c1,lv=0.,cen='f2c65a',a0=None,st=True):
    """매화·복사꽃: 둥근 다섯 잎과 꽃술"""
    a0=b.g.uniform(0,tau) if a0 is None else a0
    for i in range(5):a=a0+tau*i/5;b.put(ell(x+r*.56*cos(a),y+r*.56*sin(a),r*.47,r*.43,a),c,.013,r*.34,c1=c1,lv=lv,gap=.003)
    b.put(ell(x,y,r*.24,r*.24),mix(c1,cen,.5),.004,r*.2,lv=lv+.010,gap=.001)
    if st:
        for i in range(10):a=a0+tau*(i+.5)/10;q=(x+r*.50*cos(a),y+r*.50*sin(a));b.line([(x+r*.15*cos(a),y+r*.15*sin(a)),q],max(.0013,r*.022),.002,'fbe9c4',None,.8,True);b.dot(*q,max(.0026,r*.060),cen,.004)
def bark(b,P,r,c,c1,lv=0.,h=.026,scale=0,q=None):
    """줄기. scale=비늘 수"""
    P=A(P,float);b.br.append(P);q=q or limb(P,r);b.put(q,c,h,max(.008,np.max(r)*.8),c1=c1,lv=lv);d=np.linalg.norm(np.diff(P,axis=0),axis=1);t=np.r_[0,np.cumsum(d)];R_=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r))
    if scale:
        for i in range(scale):
            for j in(-1,0,1):
                s_=t[-1]*(i+.5+(j%2)*.5)/scale;x,y,rr=np.interp(s_,t,P[:,0]),np.interp(s_,t,P[:,1]),np.interp(s_,t,R_)
                if rr<.012:continue
                k=min(len(d)-1,np.searchsorted(t,s_)-1 if s_>0 else 0);u=(P[k+1]-P[k])/d[k];v=A([-u[1],u[0]]);o=A([x,y])+v*rr*.62*j;g=np.linspace(-1.25,1.25,7);L=[o+v*rr*.36*np.sin(a)-u*rr*.42*np.cos(a) for a in g];b.line(L,max(.0018,rr*.05),.005,'5a2f22',q,.55)
    return q
def rock(b,x,y,w,h,c,c1,lv=0.,n=3,seed=0,hole=False):
    """모난 층이 진 바위. 옆 봉우리를 먼저, 가운데를 앞에"""
    g=np.random.default_rng(seed);E=[(-.52,0,1),(-.50,.20),(-.40,.27,1),(-.41,.47),(-.29,.56,1),(-.29,.80),(-.13,.95,1),(.02,1.0),(.12,.90,1),(.15,.72),(.29,.62,1),(.30,.42),(.44,.31,1),(.52,.13),(.54,0,1)]
    for i in ([0,2,1] if n==3 else range(n)):
        k=i-(n-1)/2 if n>1 else 0;hh=h*(1-.42*abs(k))*g.uniform(.88,1.05);cx=x+k*w*.30;ww=w*(.50 if n>1 else .95)*(1-.12*abs(k));e=-1 if g.random()<.5 else 1
        J=[(px*e+g.normal(0,.016),max(0,py+(g.normal(0,.018) if py>0 else 0)),*q) for px,py,*q in E];M=lambda a,d,o=0:[(cx+ww*(p[0]*a+o),y+hh*p[1]*d,*p[2:]) for p in J];q=poly(sp(M(1,1),True,4));l=lv+.004*(i==1);b.put(q,mix(c,c1,g.uniform(0,.25)),.022,.012,.004,.05,c1=mix(c,'1f2b36',.45),lv=l)
        f=poly(sp([(p[0]+ww*.05*e,p[1],*p[2:]) for p in M(.62,.84)],True,4));b.put(f,mix(c,'f2ecd9',.30),.008,.010,over=True,c1=mix(c,'2a3642',.30),gap=.003);f=poly(sp([(p[0]+ww*.09*e,p[1],*p[2:]) for p in M(.30,.58)],True,4));b.put(f,mix(c,'f2ecd9',.52),.006,.008,over=True,c1=mix(c,'2a3642',.15),gap=.003)
        for u,z0,z1 in((-.40,.22,.06),(-.33,.46,.20),(-.24,.72,.36),(.20,.60,.30),(.37,.33,.10),(.02,.92,.70)):b.line([(cx+ww*u*e,y+hh*z0),(cx+ww*(u*1.10)*e,y+hh*z1)],max(.0018,w*.006),.005,None,q,taper=True)
        b.paint(S(lambda X,Y:y+hh*.16-Y,q.b),c1,.65,hh*.22,q)
        if hole and i==1:
            for u,z,r in((-.17,.60,.075),(.12,.42,.060),(-.05,.27,.050)):b.put(ell(cx+ww*u*e,y+hh*z,ww*r*1.0,ww*r*1.5,.3),'39424c',.003,.006,lv=0,gap=.006)
def waves(b,x0,x1,y,r,rows,lv=0.,c=('2f8f98','57b3b0'),foam='f4f3e6'):
    """물결 비늘"""
    for j in range(rows):
        yy=y+r*.62*(rows-1-j);n=int((x1-x0)/(r*1.7))+2
        for i in range(n):
            x=x0+(i+(j%2)*.5)*r*1.7
            if x-r>x1:continue
            q=cutby(ell(x,yy,r,r),S(lambda X,Y,a=x0,d=x1:np.minimum(X-a,d-X),(x0,0,x1,9)));b.put(q,mix(c[0],c[1],b.g.uniform(0,1)),.012,r*.30,lv=lv+.0035*j,c1=foam,gap=.002)
            for k in(.60,.30):b.line(np.c_[x+r*k*np.cos(np.linspace(.15,pi-.15,11)),yy+r*k*np.sin(np.linspace(.15,pi-.15,11))],r*.055,.003,foam,q,.85)
def cloud(b,x,y,k,c,c1,e=1,lv=0.,h=.013,n=3):
    """영지 모양 머리가 이어진 구름"""
    t=T(x,y,k,e);L=[(-.34,.02,.13),(-.12,.12,.17),(.14,.07,.15),(.34,-.02,.10)][:n+1];q=U(*[ell(*t([(a,d)])[0],r*k,r*k*.86) for a,d,r in L],limb(t(sp([(-.40,-.07),(0,-.05),(.42,-.09),(.74,-.03)],False,5)),A([.055,.05,.045,.004])*k),k=.05*k);b.put(q,c,h,.028*k+.004,c1=c1,lv=lv)
    for a,d,r in L:p=t([(a,d)])[0];b.line(spiral(p[0],p[1],r*k*.66,-pi*.35 if e>0 else pi*1.35,1.05,20,e),max(.0018,.013*k),.0045,mix(c1,'5a6070',.35),q,.55)
    b.line(t(sp([(-.30,-.06),(0,-.045),(.40,-.085)],False,5)),max(.0016,.010*k),.003,mix(c1,'5a6070',.35),q,.5,taper=True)
def yeongji(b,x,y,k,e=1,lv=0.,c='c8503a',c1='f0c8a0'):
    """불로초"""
    t=T(x,y,k,e)
    for (sx,sy),(a,d),r in(((0,0),(-.02,.66),.30),((-.02,0),(-.34,.38),.23),((.03,0),(.32,.44),.21)):
        b.put(limb(t(sp([(sx,sy),(a*.55+sx,d*.50),(a,d)],False,6)),A([.042,.034,.030])*k),'9b5a3a',.013,.03*k,lv=lv,c1='5e3324');q=U(ell(*t([(a-r*.62,d+.02)])[0],r*.55*k,r*.44*k),ell(*t([(a+r*.62,d+.02)])[0],r*.55*k,r*.44*k),ell(*t([(a,d+r*.38)])[0],r*.72*k,r*.56*k),k=.05*k);b.put(q,c,.017,.05*k,c1=c1,lv=lv+.004,ring=(r*.26*k,.0045))
def pinefan(b,x,y,r,rot=0.,lv=0.,c='3f8455',c1='1f5140',tipc='b8cf86'):
    """솔잎 한 무더기: 부채꼴로 뻗은 바늘"""
    t=np.linspace(-.12*pi,1.12*pi,46);q_=r*(1+.055*np.cos(t*11));P=np.c_[q_*np.cos(t),q_*np.sin(t)*.74-.10*r];P=np.r_[P,[[-.55*r,-.40*r],[0,-.30*r],[.55*r,-.40*r]][::1]] if 0 else np.r_[P,A([[-.45*r,-.36*r],[0,-.27*r],[.45*r,-.36*r]])];a,d=cos(rot),sin(rot);q=poly(np.c_[x+P[:,0]*a-P[:,1]*d,y+P[:,0]*d+P[:,1]*a]);b.put(q,c,.020,r*.26,.008,r*.5,c1=c1,lv=lv)
    for i in range(15):
        g=-.06*pi+i*1.12*pi/14
        for k0,k1 in((.16,.92),):p=A([[r*k0*cos(g),r*k0*sin(g)*.74-.18*r],[r*k1*cos(g),r*k1*sin(g)*.74-.10*r]]);b.line(np.c_[x+p[:,0]*a-p[:,1]*d,y+p[:,0]*d+p[:,1]*a],max(.0016,r*.020),.0045,tipc,q,.80,True)
def pine(b,x,y,k,e=1,lv=0.):
    t=T(x,y,k,e);tr=t(sp([(-.02,-.02),(.05,.14),(.00,.30),(-.09,.44),(-.03,.58),(.10,.69),(.13,.80)],False,8));r=A([.066,.052,.046,.042,.036,.026,.018])*k
    for P,w in(([(-.07,.40),(-.17,.47),(-.27,.60),(-.36,.66)],(.030,.024,.018,.012)),([(.0,.30),(.13,.35),(.25,.34),(.36,.40)],(.028,.022,.017,.011)),([(-.05,.54),(-.12,.68),(-.10,.80)],(.022,.017,.011)),([(.06,.66),(.20,.66),(.31,.70)],(.022,.016,.010)),([(.03,.17),(-.10,.22),(-.22,.29),(-.32,.31)],(.030,.022,.016,.010))):bark(b,t(sp(P,False,6)),A(w)*k,'a4583c','6b3626',lv,.020)
    for a in(-.13,.13,-.05,.06):b.put(limb(t([(a*.25,.05),(a,-.025)]),A([.045,.012])*k),'a4583c',.018,.03*k,c1='6b3626',lv=lv)
    bark(b,tr,r,'b0623f','74392a',lv+.002,.028,15)
    for a,d,q,o in((-.40,.66,.125,.12),(-.24,.72,.10,-.05),(-.28,.60,.095,.1),(.42,.40,.125,-.08),(.27,.43,.105,.05),(-.14,.86,.125,.05),(-.02,.80,.085,.1),(.36,.72,.115,-.06),(.21,.76,.10,.05),(-.36,.33,.11,.08),(-.22,.36,.085,-.05),(.13,.90,.135,-.03)):pinefan(b,*t([(a,d)])[0],q*k,o*e,lv+.012+.004*(abs(a)<.25),c=mix('3f8455','5b9a5c',b.g.uniform(0,.7)))
def deer(b,x,y,k,e=1,buck=True,lv=0.,c='c9804c'):
    """사슴"""
    t=T(x,y,k,e);dk=mix(c,'5e3420',.45);L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k)
    for P in([(-.24,.42),(-.17,.31),(-.265,.19),(-.235,.03)],[(.20,.46),(.31,.33),(.255,.20)]):b.put(L(P,[.060,.036,.021,.017] if len(P)>3 else [.050,.028,.018]),dk,.012,.02*k,lv=lv)
    for a,d in((-.232,.018),(.250,.185)):b.put(ell(*t([(a,d)])[0],.026*k,.024*k),'3a2620',.013,.014*k,lv=lv)
    if buck:
        for o in(.035,0):
            for P,w in(([(.355,.955),(.31,1.08),(.345,1.20),(.42,1.29)],(.018,.015,.012,.006)),([(.315,1.07),(.40,1.115),(.44,1.17)],(.013,.010,.005)),([(.335,1.17),(.27,1.235)],(.011,.005)),([(.33,1.02),(.40,1.03)],(.011,.005))):b.put(L([(p+o,q-o*.3) for p,q in P],w),mix('d9b98c','7b5638',.55 if o else 0),.012,.012*k,lv=lv+(.0 if o else .006))
    b.put(poly(t(sp([(-.40,.565,1),(-.455,.60),(-.475,.66),(-.425,.655),(-.375,.60)],True,5))),'f3e6cf',.014,.02*k,lv=lv,c1='c8a67c')
    bd=U(L([(-.29,.505),(-.08,.485),(.14,.515)],[.128,.108,.122]),L([(.17,.56),(.285,.72),(.365,.875)],[.105,.064,.047]),L([(-.30,.50),(-.275,.38),(-.235,.30)],[.115,.082,.045]),L([(-.235,.30),(-.355,.185),(-.335,.025)],[.044,.024,.018]),L([(.165,.45),(.175,.24),(.165,.025)],[.070,.030,.019]),k=.05*k);b.put(bd,c,.026,.055*k,.006,.06*k,c1=dk,lv=lv+.004)
    b.paint(L([(-.20,.375),(0,.375),(.16,.40)],[.03,.035,.04]),'f3e2c4',.75,.05*k,bd);b.paint(L([(.26,.60),(.36,.80)],[.022,.018]),'f3e2c4',.6,.04*k,bd)
    b.line(t(sp([(-.20,.55),(-.175,.44),(-.22,.33)],False,6)),.009*k,.006,None,bd,taper=True);b.line(t(sp([(.08,.57),(.115,.46),(.115,.38)],False,6)),.008*k,.005,None,bd,taper=True)
    for i in range(7):
        for j,(d,q) in enumerate(((.575,.0),(.515,.035),(.455,.0))):
            a=-.36+i*.085+q
            if j==2 and not -.10<a<.10:continue
            b.dot(*t([(a,d-.02*sin((i+1)*.55))])[0],.0155*k,'fbf0da',.005)
    for a,d in((-.335,.018),(.165,.018)):b.put(ell(*t([(a+.006,d)])[0],.028*k,.025*k),'3a2620',.020,.014*k,lv=lv)
    b.put(poly(t(sp([(.335,.925,1),(.265,.985),(.225,.985),(.255,.925),(.32,.885)],True,5))),c,.014,.02*k,lv=lv+.010,c1=dk);b.paint(poly(t(sp([(.315,.925),(.265,.965),(.245,.965),(.27,.925)],True,5))),'f0c9a4',.7,.015*k)
    hd=U(L([(.365,.905),(.455,.885),(.545,.845)],[.060,.047,.030]),k=.03*k);b.put(hd,c,.026,.04*k,.005,.04*k,c1=dk,lv=lv+.009);b.paint(L([(.42,.848),(.54,.826)],[.018,.016]),'f6e8d0',.8,.025*k,hd);b.put(ell(*t([(.566,.848)])[0],.018*k,.016*k),'2e2220',.006,.01*k,over=True);b.put(ell(*t([(.425,.912)])[0],.0165*k,.0165*k),'fbf3e2',.004,.01*k,over=True);b.dot(*t([(.428,.912)])[0],.0105*k,'1c1818',.003);b.line(t([(.565,.825),(.50,.830)]),.004*k,.003,None,hd)
def feather(b,p,an,l,w,c,tipc=None,bend=0.,lv=0.,h=.010,tl=.38):
    P,M=leafp(p[0],p[1],an,l,w,bend,11,.34,.62);q=poly(P);b.put(q,c,h,w*.8,c1=mix(c,'6d7480',.35),lv=lv,gap=.0025)
    if tipc:b.paint(limb(M[int(len(M)*(1-tl)):],w*1.4),tipc,.95,w*.9,q)
    b.line(M[1:-1],max(.0011,w*.10),.0024,None,q)
WH='f6f1e6';BK='33363f'
def crane_fly(b,x,y,k,e=1,lv=0.,rot=0.,herb=False):
    """나는 학"""
    t=T(x,y,k,e,rot);an=lambda a:(a if e>0 else pi-a)+rot;L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k)
    for d in(-.012,.016):b.put(L([(-.20,.0+d),(-.40,-.035+d),(-.58,-.03+d*2)],[.016,.010,.007]),'4a4a50',.009,.01*k,lv=lv)
    for i in range(9):   # 먼 날개
        u=i/8;p=t([(.10+.16*u,.05+.20*u)])[0];feather(b,p,an(2.05-1.25*u),(.30+.13*sin(pi*(.25+.6*u)))*k,.034*k,WH,BK if i>2 else None,-.18*e,lv+.001*i)
    for i in range(5):p=t([(.09+.15*i/4,.045+.17*i/4)])[0];feather(b,p,an(1.95-1.05*i/4),.155*k,.032*k,'fffaf0',None,0,lv+.012)
    for i in range(5):feather(b,t([(-.14,.0)])[0],an(pi+.34-.17*i),(.23-.02*abs(i-2))*k,.026*k,WH if i%2 else 'dcd8d0',None,0,lv+.002)
    bd=U(L([(-.17,.0),(.02,.015),(.17,.045)],[.050,.088,.060]),L([(.17,.05),(.29,.085),(.40,.055),(.50,.075)],[.055,.032,.024,.026]),k=.04*k);b.put(bd,WH,.024,.045*k,.004,.05*k,c1='bfc3c6',lv=lv+.008);b.paint(L([(.27,.075),(.38,.048),(.455,.055)],[.022,.022,.012]),BK,.9,.02*k,bd)
    b.put(L([(.525,.075),(.66,.052)],[.015,.003]),'c9a355',.016,.01*k,lv=lv+.004);b.paint(ell(*t([(.507,.094)])[0],.024*k,.012*k),'d23a2c',1,.008*k);b.dot(*t([(.520,.079)])[0],.0055*k,'1a1a1e',.003)
    for i in range(10):   # 가까운 날개
        u=i/9;p=t([(.06-.10*u,.055+.23*u)])[0];feather(b,p,an(pi+.30-1.62*u),(.27+.17*sin(pi*(.2+.6*u)))*k,.037*k,WH,BK if i>3 else None,.16*e,lv+.014+.0012*i)
    for i in range(6):u=i/5;p=t([(.065-.085*u,.055+.21*u)])[0];feather(b,p,an(pi+.15-1.40*u),.170*k,.036*k,'fffaf0',None,0,lv+.026)
    for i in range(5):u=i/4;p=t([(.07-.07*u,.05+.19*u)])[0];feather(b,p,an(pi-.05-1.15*u),.090*k,.032*k,'fff7ea',None,0,lv+.034)
    if herb:yeongji(b,*t([(.70,-.06)])[0],.17*k,e,lv+.004)
def crane_stand(b,x,y,k,e=1,lv=0.,down=False):
    t=T(x,y,k,e);an=lambda a:a if e>0 else pi-a;L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k)
    for P in([(-.03,.40),(.03,.23),(.0,.02)],[(.05,.40),(.09,.24),(.115,.02)]):
        b.put(L(P,[.022,.013,.010]),'4c4a4e',.012,.010*k,lv=lv);q=P[-1];[b.put(limb(t([q,(q[0]+a,q[1]-.012)]),A([.010,.004])*k),'4c4a4e',.010,.008*k,lv=lv) for a in(.07,.035,-.04)];b.put(ell(*t([P[1]])[0],.018*k,.018*k),'4c4a4e',.014,.012*k,lv=lv)
    for i in range(6):feather(b,t([(-.16+.02*i,.50-.012*i)])[0],an(pi+.42+.13*i),(.27-.018*i)*k,.036*k,BK,None,.30*e,lv+.002*i)
    N_=[(.13,.57),(.235,.66),(.215,.80),(.225,.90),(.285,.955)] if not down else [(.13,.55),(.26,.60),(.33,.52),(.36,.40),(.42,.33)];bd=U(L([(-.17,.50),(-.02,.485),(.12,.545)],[.080,.135,.092]),L(N_,[.070,.036,.026,.024,.028]),k=.05*k);b.put(bd,WH,.026,.055*k,.005,.06*k,c1='bcc1c6',lv=lv+.006);b.paint(L(N_[1:-1]+[(N_[-1][0]-.02,N_[-1][1]-.02)],[.030,.030,.028,.016]),BK,.92,.022*k,bd);h=N_[-1]
    d=(1,-.10) if not down else (.62,-.80);b.put(L([(h[0]+d[0]*.02,h[1]+d[1]*.02),(h[0]+d[0]*.17,h[1]+d[1]*.17)],[.016,.003]),'c9a355',.016,.01*k,lv=lv+.006);b.paint(ell(*t([(h[0]+.004,h[1]+.022)])[0],.026*k,.013*k),'d23a2c',1,.008*k,bd);b.dot(*t([(h[0]+.018,h[1]+.002)])[0],.0060*k,'1a1a1e',.003)
    for i in range(6):feather(b,t([(.07-.035*i,.565-.010*i)])[0],an(pi+.30+.04*i),(.27-.012*i)*k,.036*k,'fffaf0' if i<4 else 'e9e6de',None,.10*e,lv+.018+.002*(5-i))
    for i in range(5):feather(b,t([(.105-.045*i,.585-.016*i)])[0],an(pi+.22),.115*k,.034*k,'fff8ec',None,0,lv+.030)
def turtle(b,x,y,k,e=1,lv=0.,breath=True):
    t=T(x,y,k,e);L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k);sk='7f9a5e'
    for P,r in(([(.20,.12),(.31,.06),(.36,.02)],[.065,.050,.030]),([(-.20,.12),(-.31,.06),(-.36,.02)],[.062,.048,.026]),([(.08,.09),(.13,.01)],[.050,.030]),([(-.10,.09),(-.14,.01)],[.050,.030])):b.put(L(P,r),sk,.015,.03*k,c1='4d6a44',lv=lv)
    b.put(poly(t(sp([(-.30,.16,1),(-.42,.15),(-.50,.20,1),(-.42,.20),(-.30,.22,1)],True,5))),sk,.012,.02*k,lv=lv,c1='4d6a44')
    hd=U(L([(.24,.19),(.36,.25),(.42,.32)],[.062,.050,.050]),L([(.42,.33),(.50,.325)],[.052,.034]),k=.04*k);b.put(hd,sk,.022,.04*k,.004,.04*k,c1='4d6a44',lv=lv+.002);b.put(ell(*t([(.445,.352)])[0],.019*k,.019*k),'fbf3e2',.004,.012*k,over=True);b.dot(*t([(.451,.352)])[0],.011*k,'1c1818',.003);b.line(t([(.525,.31),(.47,.30)]),.005*k,.003,None,hd)
    for j in range(3):b.line(t([(.27+.03*j,.235+.035*j),(.31+.03*j,.185+.035*j)]),.004*k,.003,None,hd)
    sh=poly(t(sp([(-.33,.13,1),(-.31,.25),(-.17,.385),(.0,.42),(.17,.385),(.30,.25),(.32,.13,1),(.0,.085)],True,7)));b.put(sh,'5e8a86',.028,.05*k,.016,.10*k,c1='2f5560',lv=lv+.006)
    q=.098
    for j in range(-2,3):
        for i in range(-3,4):
            cx=i*q*1.732+(j%2)*q*.866;cy=.265+j*q*1.5
            P=t([(cx+q*sin(m*pi/3),cy+q*cos(m*pi/3)) for m in range(7)]);b.line(P,.0105*k,.006,'d8d9a8',sh,.85);b.line(t([(cx+q*.42*sin(m*pi/3),cy+q*.42*cos(m*pi/3)) for m in range(7)]),.006*k,.003,'a9c2a4',sh,.6)
    b.put(cutby(limb(t(sp([(-.33,.135),(-.17,.10),(0,.085),(.17,.10),(.32,.135)],False,6)),.030*k),S(lambda X,Y:np.ones_like(X),(0,0,1,1))),'c9b06a',.024,.02*k,lv=lv+.012,c1='7e6a3c')
    if breath:b.put(L([(.55,.36),(.66,.42),(.74,.52),(.68,.60),(.62,.55),(.66,.51)],[.012,.016,.018,.015,.011,.006]),'efe4cf',.009,.012*k,lv=lv,c1='c7ae90')
def bamboo(b,x,y,k,lv=0.,stems=((-.09,.94,.02),(.05,1.0,-.03),(.15,.80,.05)),c=('5f9c55','3d7f6a','87b45c'),n=5,sz=1.,lo=2,both=3):
    t=T(x,y,k)
    for si,(sx,hh,ln) in enumerate(stems):
        m=6;ys=np.linspace(0,hh,m+1);col=mix(c[si%2],'cdd98a',.25)
        for i in range(m):a,d=ys[i]+.008,ys[i+1]-.008;b.put(limb(t([(sx+ln*a,a),(sx+ln*d,d)]),A([.021,.019])*k),col,.018,.016*k,c1=mix(c[si%2],'16382e',.4),lv=lv)
        for i in range(1,m):b.put(limb(t([(sx+ln*ys[i]-.018,ys[i]),(sx+ln*ys[i]+.018,ys[i])]),.0075*k),'c9d48c',.022,.007*k,lv=lv)
    for si,(sx,hh,ln) in enumerate(stems):
        for i in range(lo,7):
            d=hh*i/6
            for e in((-1,1) if (i+si)%2 else (1,-1))[:2 if i>both else 1]:
                ox=sx+ln*d+e*.13*sz;oy=d+.035;b.put(limb(t(sp([(sx+ln*d,d-.01),(sx+ln*d+e*.06,d+.03),(ox,oy)],False,5)),A([.008,.006,.004])*k),mix(c[1],'2f5a3c',.4),.012,.006*k,lv=lv+.004)
                for j in range(n):a=(-pi/2+e*(.15+.40*j-.25)) ;leaf(b,*t([(ox-e*.012*j,oy)])[0],a+b.g.normal(0,.10),k*sz*b.g.uniform(.17,.25),k*sz*.021,mix(c[(si+j)%3],'2d6a4e',.2),bend=-e*.25,lv=lv+.010+.002*j,h=.012,fat=.36)
def lotus(b,x,y,r,c='e58fa0',c1='c04a68',lv=0.,an=0.):
    """연꽃"""
    for n,l,sp_,o,m in((6,1.0,1.18,0.,0),(5,.92,.80,.010,1),(3,.74,.40,.020,2)):
        for i in range(n):
            a=pi/2+an+(i-(n-1)/2)*sp_*2/(n-1);P,M=leafp(x,y-r*.10,a,r*l,r*(.25 if m<2 else .27),0,fat=.52);q=poly(P);b.put(q,mix(c,'fbe9e4',.18*m),.015,r*.2,c1=c1,lv=lv+o);b.paint(limb(M[-4:],r*.10),c1,.55,r*.14,q)
            for u in(-.10,0,.10):b.line([M[1],A([M[-2][0]-sin(a)*r*u,M[-2][1]+cos(a)*r*u])],max(.0012,r*.012),.0022,c1,q,.5)
def lotusleaf(b,x,y,rx,ry,rot=0.,lv=0.,c='4f8f6c',c1='28594c'):
    t=np.linspace(0,tau,61)[:-1];w=1+.055*np.sin(t*7)+.03*np.sin(t*12+1);X=rx*w*np.cos(t);Y=ry*w*np.sin(t);q=poly(np.c_[x+X*cos(rot)-Y*sin(rot),y+X*sin(rot)+Y*cos(rot)]);b.put(q,c,.020,rx*.20,.006,rx*.5,c1=mix(c,'c9d98e',.55),lv=lv);b.paint(ell(x,y+ry*.12,rx*.55,ry*.5,rot),c1,.55,rx*.5,q);o=(x,y+ry*.15)
    for i in range(13):a=tau*i/13+.1;b.line(sp([o,(x+rx*.5*cos(a),y+ry*.5*sin(a)+ry*.06),(x+rx*.92*cos(a),y+ry*.92*sin(a))],False,5),max(.0018,rx*.013),.0045,'c6dba0',q,.65,True)
    b.dot(*o,rx*.07,'c6dba0',.005)
def stemdots(b,P,r,c,lv=0.):
    P=sp(P,False,8);b.put(limb(P,r),c,.014,r*.9,c1=mix(c,'1d4034',.4),lv=lv)
    for i in range(2,len(P)-1,2):b.dot(P[i][0]+(-1)**(i//2)*r*.3,P[i][1],r*.20,'d5e0a8',.002)
def duck(b,x,y,k,e=1,lv=0.,c='d98a3e'):
    """원앙"""
    t=T(x,y,k,e);L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k);an=lambda a:a if e>0 else pi-a
    b.put(poly(t(sp([(-.40,.20,1),(-.52,.30,1),(-.34,.33)],True,4))),'3f5b7a',.012,.03*k,lv=lv);bd=U(L([(-.26,.16),(0,.13),(.20,.17)],[.10,.15,.12]),L([(.22,.20),(.27,.32),(.30,.42)],[.10,.07,.085]),k=.06*k);b.put(bd,'efe2c8',.024,.06*k,.004,.06*k,c1='b99b72',lv=lv+.004);b.paint(L([(.18,.14),(.27,.26)],[.08,.06]),'8a3f4e',.85,.05*k,bd);b.paint(L([(.24,.47),(.34,.46)],[.045,.030]),'2f7a70',.9,.03*k,bd);b.paint(L([(.20,.40),(.13,.32)],[.045,.02]),c,.9,.03*k,bd)
    b.put(L([(.37,.41),(.46,.385)],[.026,.010]),'d6572e',.018,.015*k,lv=lv+.004);b.dot(*t([(.325,.435)])[0],.013*k,'1a1a1e',.003)
    for i in range(5):feather(b,t([(.08-.05*i,.22-.008*i)])[0],an(pi-.12+.07*i),.26*k,.052*k,mix(c,'3f5b7a',i/5),None,0,lv+.016+.001*(5-i))
    b.put(poly(t(sp([(-.12,.25,1),(-.20,.34),(-.13,.41,1),(-.01,.31)],True,5))),c,.016,.03*k,lv=lv+.024,c1='f4ddb0')
def grape(b,x,y,k,c='6f4a8c',c1='34234f',lv=0.):
    R_=[(4,0),(5,-.5),(4,0),(3,.5),(2,1),(1,1.5)];u=.115*k;j=0
    for r,(n,_) in list(enumerate(R_))[::-1]:
        for i in range(n):X=x+(i-(n-1)/2)*u*1.72+b.g.normal(0,u*.06);Y=y-r*u*1.50;b.put(ell(X,Y,u,u),mix(c,'a87ab8',b.g.uniform(0,.45)),.022,u*.95,c1=c1,lv=lv+.002*(5-r),gap=.002);b.paint(ell(X-u*.30,Y+u*.34,u*.24,u*.18,.6),'e9d8f2',.75,u*.2)
def tendril(b,P,x,y,r,e=1,c='8a9a50',lv=0.,w=.0055):b.put(limb(np.r_[sp(P,False,7),spiral(x,y,r,pi/2,1.35,26,e)],[w,w,w*.55]),c,.010,w*.9,lv=lv)
def peony(b,x,y,r,c='d9597a',c1='8f2648',lv=0.):
    """모란"""
    g=b.g
    for n,q,w,o,cc in((9,1.0,.36,0.,0),(8,.78,.34,.009,.16),(6,.55,.30,.018,.32),(5,.34,.22,.026,.5)):
        a0=g.uniform(0,tau)
        for i in range(n):
            a=a0+tau*i/n+g.normal(0,.08);px,py=x+r*q*.56*cos(a),y+r*q*.56*sin(a)*.94;t=np.linspace(0,tau,22)[:-1];rr=r*(q*.46)*(1+.10*np.sin(t*5+a));P=np.c_[px+rr*np.cos(t)*cos(a)-rr*w/.36*.95*np.sin(t)*sin(a),py+rr*np.cos(t)*sin(a)+rr*w/.36*.95*np.sin(t)*cos(a)];s_=poly(P);b.put(s_,mix(c,'fbd7d6',cc),.014,r*.13,c1=mix(c1,c,.25),lv=lv+o);b.paint(limb([(px+r*q*.36*cos(a)-r*.12*sin(a)*k,py+r*q*.36*sin(a)+r*.12*cos(a)*k) for k in(-1,0,1)],r*.04),'fbe3e2',.42,r*.12,s_)
            for k in(-.35,0,.35):b.line([(px-r*q*.30*cos(a),py-r*q*.30*sin(a)),(px+r*q*.26*cos(a+k),py+r*q*.26*sin(a+k))],max(.0011,r*.010),.0022,c1,s_,.22)
    for i in range(9):a=tau*i/9;b.dot(x+r*.10*cos(a),y+r*.10*sin(a),r*.045,'f4c84e',.007)
    b.dot(x,y,r*.07,'c8d06a',.008)
def mum(b,x,y,r,c='eab23c',c1='9c5a1c',lv=0.,cen='c98a2a'):
    """국화"""
    for n,l,w,o,k in((20,.90,.105,0.,0),(16,.70,.105,.007,.22),(12,.48,.10,.014,.42),(8,.27,.085,.021,.6)):petals(b,x,y,r,n,l,w,mix(c,'fff3cf',k),c1,lv+o,.010,b.g.uniform(0,1),.06,.97,True,.68)
    b.dot(x,y,r*.10,cen,.010,c1=c1)
def butterfly(b,x,y,k,rot=0.,c='f0a03c',c1='5a2c22',lv=0.):
    t=T(x,y,k,1,rot)
    for e in(-1,1):
        for P in([(.02,.05,1),(.18,.42),(.46,.52),(.56,.34),(.40,.12),(.08,.0,1)],[(.03,-.02,1),(.30,.02),(.42,-.16),(.28,-.36),(.12,-.24)]):
            q=poly(t(sp([(p[0]*e,*p[1:]) for p in P],True,6)));b.put(q,c,.012,.06*k,c1=c1,lv=lv);m=A([[p[0]*e,p[1]] for p in P]).mean(0);b.dot(*t([m])[0],.055*k,'fff2c8',.003)
            for z in P[1:-1]:b.line([t([(e*.03,.02)])[0],t([(z[0]*e*.9,z[1]*.9)])[0]],.010*k,.002,c1,q,.6)
        b.put(limb(t(sp([(.01*e,.16),(.08*e,.34),(.18*e,.42)],False,5)),.010*k),c1,.008,.008*k,lv=lv)
    b.put(limb(t([(0,-.24),(0,.16)]),A([.022,.040])*k),c1,.018,.03*k,lv=lv+.006)
def bird(b,x,y,k,e=1,c='3f86b8',c1='1f466e',belly='e8a45a',lv=0.):
    """물총새"""
    t=T(x,y,k,e);L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k);an=lambda a:a if e>0 else pi-a
    for i in range(3):feather(b,t([(-.22,.0)])[0],an(pi+.28+.13*i),.36*k,.040*k,mix(c,c1,.3*i),None,0,lv+.001*i)
    bd=U(L([(-.20,.02),(.0,.06),(.13,.16)],[.085,.145,.12]),ell(*t([(.20,.29)])[0],.125*k,.115*k),k=.06*k);b.put(bd,c,.024,.06*k,.004,.06*k,c1=c1,lv=lv+.004);b.paint(L([(-.08,-.04),(.10,.04),(.20,.16)],[.05,.075,.05]),belly,.95,.05*k,bd);b.paint(ell(*t([(.27,.255)])[0],.05*k,.035*k),'fdf3dd',.9,.03*k,bd)
    b.put(L([(.30,.29),(.52,.265)],[.032,.004]),'3a2c28',.018,.018*k,lv=lv+.006);b.dot(*t([(.245,.315)])[0],.022*k,'15151a',.004);b.dot(*t([(.252,.322)])[0],.007*k,'ffffff',.001)
    for i in range(5):feather(b,t([(.06-.035*i,.17-.030*i)])[0],an(pi+.42+.03*i),.30*k,.050*k,mix(c,c1,.12+.15*i),None,.1*e,lv+.018+.001*(5-i))
    for a in(-.02,.05):b.put(limb(t([(a,-.08),(a+.01,-.15)]),.010*k),'7a4a2c',.010,.008*k,lv=lv)
# ---------- 십장생 그림판 ----------
def frame(b,w,c='b4532e',c2='efe4cd',h=.030):
    """벽돌 테와 흰 줄"""
    m=b.m;W,H=b.w+m,b.h+m;b.put(minus(b.bx(0),b.bx(w)),c,h,.008,lv=0,gap=.004,c1=mix(c,'5a2414',.3),var=0);n=max(1,int((W+m)/.27));k=max(1,int((H+m)/.27))
    for i in range(1,n):   # 테의 벽돌 이음
        for y in((-m,w-m),(H-w,H)):x=-m+i*(W+m)/n;b.line([(x,y[0]),(x,y[1])],.003,.007,'e8d8bd',None,.8)
    for i in range(1,k+1):
        for x in((-m,w-m),(W-w,W)):y=-m+i*(H+m)/(k+1);b.line([(x[0],y),(x[1],y)],.003,.007,'e8d8bd',None,.8)
    b.put(minus(b.bx(w),b.bx(w+.016)),c2,.012,.005,gap=.003,var=0)
def sipjang(px=.003):
    W,H=3.84,1.24;b=R(W,H,px,'ead9bb',77,.06);X=lambda t:.075+(W-.15)*t;Y=lambda t:.075+(H-.15)*t;k=H-.15
    # 하늘: 해와 구름 띠
    b.put(ell(X(.505),Y(.90),.135,.135),'d8402c',.022,.05,.010,.06,c1='9a2418',ring=(.045,.0035))
    for x,y,l,c in((.44,.955,.26,'8fa9b5'),(.565,.95,.30,'a9bcc0'),(.455,.905,.20,'c8cfc8'),(.560,.895,.22,'8fa9b5'),(.505,.855,.30,'dcd6c4')):
        q=U(limb([(X(x)-l/2,Y(y)),(X(x)+l/2,Y(y))],.017),ell(X(x)-l*.30,Y(y)+.004,.030,.024),ell(X(x)+l*.26,Y(y)+.003,.034,.026),k=.02);b.put(q,c,.012,.012,c1=mix(c,'4f6472',.4),lv=.020 if y<.90 or abs(x-.505)<.03 else .010);b.line(spiral(X(x)-l*.30,Y(y)+.004,.018,-1,1.0,14),.0026,.003,'4f6472',q,.6);b.line(spiral(X(x)+l*.26,Y(y)+.003,.020,-1,1.0,14),.0026,.003,'4f6472',q,.6)
    for x,y,s,c,c1,e in((.30,.90,.24,'f0d9cf','c98a80',1),(.385,.925,.17,'cfdde0','7f9fae',-1),(.365,.70,.20,'cfdde0','7f9fae',1),(.485,.655,.20,'f0d9cf','c98a80',-1),(.045,.93,.16,'cfdde0','7f9fae',1),(.425,.615,.17,'dfe4d6','8f9f8a',-1),(.60,.66,.15,'cfdde0','7f9fae',1),(.265,.90,.13,'cfdde0','7f9fae',1)):cloud(b,X(x),Y(y),s,c,c1,e)
    # 바닥: 물결과 바위
    for a,d,h_,c in((.0,.44,.085,'b9a878'),(.02,.30,.060,'8f9f62'),(.24,.42,.050,'a3a868')):   # 왼쪽 땅
        t=np.linspace(0,1,15);b.put(poly(np.r_[np.c_[X(a)+(X(d)-X(a))*t,Y(-.02)+h_*np.sin(pi*t)**.5*(1+.12*np.sin(t*17+a*40))],[[X(d),Y(-.05)],[X(a),Y(-.05)]]]),c,.012,.016,c1=mix(c,'5c5a34',.35))
    waves(b,X(.375),X(.655),Y(-.01),.046,3)
    for i in range(26):x=b.g.uniform(.05,.40);leaf(b,X(x),Y(.0)+b.g.uniform(.01,.05),pi/2+b.g.normal(0,.35),b.g.uniform(.04,.085),.006,mix('6f8f4a','b2b060',b.g.random()),bend=b.g.normal(0,.4),lv=.008,h=.008,vein=False)
    rock(b,X(.035),Y(-.01),.30,.27,'8b97a6','c2ab8e',.004,3,1);rock(b,X(.495),Y(-.01),.24,.19,'8fa3ac','c2ab8e',.010,3,4);rock(b,X(.625),Y(-.01),.26,.24,'8b97a6','b79f86',.008,3,7)
    # 국화와 큰 소나무
    pine(b,X(.172),Y(.02),.93*k,1);yeongji(b,X(.098),Y(.03),.20,1,.012);yeongji(b,X(.222),Y(.0),.16,-1,.012)
    for P in([(X(.035),Y(.20)),(X(.030),Y(.42)),(X(.036),Y(.58))],[(X(.030),Y(.30)),(X(.012),Y(.42)),(X(.008),Y(.42))]):b.put(limb(sp(P,False,6),[.010,.008,.006]),'5b8a4a',.012,.008)
    for x,y,a in((.050,.33,.3),(.014,.30,2.8),(.052,.45,.5)):lobeleaf(b,X(x),Y(y),a,.045,'5f9550',5,.42)
    mum(b,X(.036),Y(.60),.078,'e6a93a',lv=.012);mum(b,X(.008),Y(.44),.046,'e9c05a',lv=.012)
    # 사슴·학·거북
    deer(b,X(.355),Y(.075),.45,1,True,.012);deer(b,X(.272),Y(.060),.33,1,False,.016,'d29a62')
    crane_fly(b,X(.318),Y(.775),.29,1,.002,.10);crane_fly(b,X(.612),Y(.795),.28,-1,.002,.05,True)
    crane_stand(b,X(.488),Y(.160),.46,1,.014);crane_stand(b,X(.562),Y(.140),.40,-1,.016,True)
    turtle(b,X(.432),Y(.030),.27,1,.018);turtle(b,X(.545),Y(.0),.22,-1,.020,False)
    yeongji(b,X(.405),Y(.11),.19,1,.006);yeongji(b,X(.608),Y(.16),.18,1,.008)
    # 대나무
    bamboo(b,X(.678),Y(.04),.86*k,.002,((-.045,.92,.02),(.045,1.0,-.03)),n=4,sz=.80)
    # 연못
    waves(b,X(.715),X(.865),Y(-.01),.042,2)
    for P,r in(([(X(.760),Y(.03)),(X(.752),Y(.35)),(X(.768),Y(.66))],.010),([(X(.785),Y(.03)),(X(.800),Y(.40)),(X(.788),Y(.82))],.010),([(X(.825),Y(.03)),(X(.838),Y(.36)),(X(.845),Y(.78))],.010),([(X(.742),Y(.03)),(X(.732),Y(.25)),(X(.735),Y(.44))],.008),([(X(.848),Y(.03)),(X(.862),Y(.22)),(X(.866),Y(.44))],.008)):stemdots(b,P,r,'5f9468',.002)
    lotusleaf(b,X(.768),Y(.64),.150,.108,-.18,.008);lotusleaf(b,X(.848),Y(.315),.105,.062,.12,.012,'5f9a64');lotusleaf(b,X(.735),Y(.27),.085,.052,-.15,.012,'6aa06c')
    lotus(b,X(.788),Y(.86),.110,lv=.010);lotus(b,X(.846),Y(.78),.125,'f0b7ae','cf5f62',.012);lotus(b,X(.735),Y(.47),.072,'e58fa0','c04a68',.010)
    b.put(poly(leafp(X(.866),Y(.44),pi/2,.10,.030,0,fat=.45)[0]),'e58fa0',.018,.02,c1='b8405f',lv=.006);duck(b,X(.795),Y(.085),.26,1,.012);duck(b,X(.838),Y(.03),.19,-1,.016,'c97a4a')
    # 포도
    vn=[(X(.925),Y(.0)),(X(.915),Y(.18)),(X(.945),Y(.36)),(X(.925),Y(.54)),(X(.950),Y(.72)),(X(.925),Y(.90)),(X(.895),Y(.96))];bark(b,sp(vn,False,8),A([.026,.022,.020,.018,.015,.012,.009]),'9a6242','5e3626',.002,.024,12)
    for P in([(X(.945),Y(.36)),(X(.975),Y(.44)),(X(.985),Y(.55))],[(X(.925),Y(.54)),(X(.900),Y(.60)),(X(.890),Y(.68))],[(X(.950),Y(.72)),(X(.975),Y(.80)),(X(.980),Y(.90))]):bark(b,sp(P,False,6),A([.012,.009,.006]),'9a6242','5e3626',.002,.018)
    for x,y,a,r in((.905,.90,2.6,.068),(.945,.93,.9,.062),(.982,.90,.4,.058),(.890,.72,2.9,.064),(.965,.72,.2,.066),(.905,.50,3.0,.062),(.985,.56,.3,.056),(.960,.45,-.4,.058),(.930,.28,3.4,.052)):lobeleaf(b,X(x),Y(y),a,r,mix('568f50','8aa850',b.g.uniform(0,.7)),5,.34,.010)
    grape(b,X(.912),Y(.795),.20,lv=.012);grape(b,X(.972),Y(.66),.21,'7a4f8f','3a2450',.012);grape(b,X(.897),Y(.42),.18,'5d4a94','2b2450',.012)
    tendril(b,[(X(.945),Y(.60)),(X(.960),Y(.58))],X(.968),Y(.56),.022,-1);tendril(b,[(X(.925),Y(.88)),(X(.915),Y(.84))],X(.880),Y(.84),.022)
    for i in range(9):leaf(b,X(.945+.006*i),Y(-.01),pi/2+.55-.14*i,b.g.uniform(.16,.27),.013,mix('6a9a52','a8b45c',b.g.uniform(0,.8)),bend=.35-.09*i,lv=.004+.001*i,h=.010)
    # 빈틈의 작은 꽃과 잎
    for x,y in((.455,.76),(.545,.590),(.655,.50),(.415,.82)):
        for i in range(3):a=pi/2+(i-1)*1.0;leaf(b,X(x),Y(y)-.010,a,.050,.013,'7f9f62',lv=.0,h=.009)
        plum(b,X(x),Y(y)-.018,.020,'e8b0a0','b85a4a',.004,st=False)
    frame(b,.052);return b
# ---------- 굴뚝의 돌판 ----------
ST=('5f6466','c3bfb2')
def plate(b,w=.024):b.put(minus(b.bx(0),b.bx(w)),'b8b4a8',.026,.008,gap=.004,var=0)
def nati(px=.0024):
    """나티: 벽사의 얼굴. 곱슬 갈기, 부리부리한 눈, 송곳니"""
    b=R(.66,.45,px,'8a8c88',5,.05);x,y=.33,.215;k=.40;t=T(x,y,k)
    for e in(-1,1):
        m=T(x,y,k,e)
        for i,(a,d,r) in enumerate(((.62,-.30,.095),(.70,-.10,.10),(.70,.12,.10),(.60,.32,.10),(.42,.44,.095),(.20,.50,.09))):   # 갈기
            p=m([(a,d)])[0];q=U(ell(*p,r*k*1.12,r*k*1.12),limb(m([(a*.72,d*.72),(a,d)]),A([.08,.09])*k),k=.03*k);b.put(q,'b0aca0',.020,.030*k,.004,.05*k,lv=.002+.002*(i%2));b.line(spiral(*p,r*k*.84,pi*.9 if e>0 else .1*pi,1.3,24,-e),.0100*k,.0065,None,q)
        ar=limb(m(sp([(.44,-.30),(.60,-.44),(.76,-.40)],False,6)),A([.10,.085,.07])*k);b.put(ar,'b4b0a4',.026,.05*k,lv=.006)   # 앞발
        for j in range(3):b.put(limb(m([(.74+.045*j,-.36-.03*j),(.80+.045*j,-.43-.025*j)]),A([.036,.008])*k),'d8d4c6',.024,.02*k,lv=.010)
        b.put(poly(m(sp([(.16,.40,1),(.20,.56),(.34,.62,1),(.31,.50),(.28,.38,1)],True,6))),'c0bcae',.026,.03*k,lv=.012)   # 뿔
    fc=poly(t(sp([(-.40,.30),(-.18,.42),(.18,.42),(.40,.30),(.49,.02),(.43,-.26),(.20,-.45),(-.20,-.45),(-.43,-.26),(-.49,.02)],True,7)));b.put(fc,'aaa699',.034,.09*k,.012,.12*k,lv=.006)
    for e in(-1,1):
        m=T(x,y,k,e)
        b.put(poly(m(sp([(.05,.16,1),(.12,.25),(.28,.31),(.43,.38,1),(.42,.24),(.30,.17),(.15,.13)],True,6))),'c6c2b4',.018,.03*k,over=True)   # 눈썹
        for j in range(4):b.line(m([(.13+.075*j,.165+.014*j),(.17+.075*j,.265+.022*j)]),.008*k,.005)
        b.put(ell(*m([(.205,.055)])[0],.125*k,.108*k),'d9d5c6',.020,.05*k,over=True);b.line(np.r_[[m([(.205+.095*cos(a),.055+.082*sin(a))])[0] for a in np.linspace(0,tau,24)]],.0095*k,.005);b.put(ell(*m([(.195,.050)])[0],.048*k,.048*k),'3a3c3e',.008,.03*k,over=True)
        b.put(ell(*m([(.355,-.115)])[0],.095*k,.085*k),'bdb9ab',.016,.06*k,over=True);b.line(spiral(*m([(.355,-.115)])[0],.072*k,2.2 if e>0 else pi-2.2,1.1,20,e),.0085*k,.005)   # 볼
        b.put(ell(*m([(.092,-.060)])[0],.068*k,.055*k),'c4c0b1',.018,.04*k,over=True)
    b.put(poly(t(sp([(-.055,.20),(.055,.20),(.075,.02),(.105,-.07),(0,-.115),(-.105,-.07),(-.075,.02)],True,6))),'c8c4b5',.024,.05*k,over=True);[b.dot(*t([(e*.050,-.078)])[0],.020*k,'4a4c4c',-.008) for e in(-1,1)]
    mo=poly(t(sp([(-.33,-.18),(0,-.150),(.33,-.18),(.27,-.33),(0,-.385),(-.27,-.33)],True,7)));b.put(mo,'4b4c4c',.004,.02*k,lv=.024,c1='3a3b3b')
    for i in range(7):a=(i-3)*.074;P=t([(a-.031,-.168-.004*abs(i-3)),(a+.031,-.168-.004*abs(i-3)),(a+.027,-.232),(a-.027,-.232)]);b.put(poly(P),'e6e2d2',.018,.012*k,lv=.024)
    for e in(-1,1):b.put(poly(T(x,y,k,e)(sp([(.215,-.165,1),(.285,-.165,1),(.262,-.27),(.235,-.325,1)],True,5))),'efebdc',.026,.02*k,lv=.024)
    b.put(poly(t(sp([(-.13,-.30),(0,-.262),(.13,-.30),(.10,-.355),(0,-.37),(-.10,-.355)],True,6))),'9a968a',.012,.04*k,lv=.024)
    for e in(-1,1):
        for j in range(3):p=T(x,y,k,e)([(.09+.11*j,-.445+.045*j)])[0];q=ell(*p,.060*k,.060*k);b.put(q,'b8b4a7',.022,.03*k,lv=.020);b.line(spiral(*p,.046*k,pi/2,1.2,18,e),.0080*k,.0055,None,q)
    b.stone(*ST,0,.070);plate(b);return b
def hakpan(e=1,px=.0024):
    b=R(.54,.38,px,'8a8c88',8,.05);crane_fly(b,.27-e*.012,.128,.37,e,.004,.12*e,False)
    for x,y in((.43,.305),(.40,.065),(.105,.070)):cloud(b,x if e>0 else .54-x,y,.105,'b0aca0','8a867c',e)
    b.stone(*ST,0,.058);plate(b,.022);return b
def bulgasari(e=1,px=.0024):
    """불가사리: 웅크린 몸, 말린 코, 곱슬 털"""
    b=R(.70,.40,px,'8a8c88',11,.05);t=T(.335 if e>0 else .365,.055,.47,e);k=.47;L=lambda P,r,n=6:limb(t(sp(P,False,n)),A(r)*k)
    for a,d in((-.16,.0),(.22,.02)):b.put(L([(a,.25),(a+.02,.12),(a+.035,.03)],[.085,.066,.060]),'8f8c81',.018,.04*k,lv=.002)
    b.put(U(L([(-.36,.33),(-.47,.40),(-.50,.50),(-.44,.57)],[.030,.026,.030,.045]),ell(*t([(-.43,.57)])[0],.062*k,.075*k),k=.03*k),'b4b0a4',.022,.03*k,lv=.004);b.line(spiral(*t([(-.43,.57)])[0],.045*k,0,1.2,18,e),.009*k,.005)
    bd=U(L([(-.26,.30),(-.04,.36),(.17,.33)],[.175,.205,.185]),L([(-.28,.27),(-.29,.14),(-.26,.045)],[.13,.085,.066]),L([(.10,.24),(.095,.13),(.12,.045)],[.10,.078,.064]),k=.06*k);b.put(bd,'b0aca0',.036,.10*k,.010,.10*k,lv=.008)
    for i in range(3):
        for j in range(5-i):   # 등의 곱슬 털
            p=t([(-.30+.115*j+.05*i,.44-.095*i+.035*sin(j*.9))])[0];b.line(spiral(*p,.046*k,pi*.2 if e>0 else pi*.8,1.15,20,e),.0088*k,.0070,None,bd)
    b.line(t(sp([(-.13,.36),(-.12,.23),(-.19,.13)],False,6)),.012*k,.009,None,bd,taper=True);b.line(t(sp([(.03,.33),(.02,.22),(.05,.15)],False,6)),.011*k,.008,None,bd,taper=True)
    for a in(-.29,-.245,-.20,.085,.13,.175,-.105,-.06,.275):
        if a in(-.105,-.06,.275):b.put(ell(*t([(a,.030)])[0],.026*k,.024*k),'a5a195',.018,.02*k,lv=.004)
        else:b.put(ell(*t([(a,.030)])[0],.029*k,.028*k),'cac6b8',.024,.02*k,lv=.020)
    for j,(a,d,r) in enumerate(((.22,.50,.070),(.31,.535,.066),(.18,.40,.066),(.40,.50,.058),(.19,.30,.060))):p=t([(a,d)])[0];q=ell(*p,r*k,r*k);b.put(q,'bab6a9',.026,.03*k,lv=.022);b.line(spiral(*p,r*k*.76,pi*.6 if e>0 else pi*.4,1.25,20,e),.0088*k,.0065,None,q)
    hd=U(ell(*t([(.33,.345)])[0],.150*k,.135*k),L([(.41,.31),(.505,.235),(.505,.135),(.435,.105),(.400,.145)],[.095,.062,.050,.040,.028]),k=.05*k);b.put(hd,'bcb8ab',.036,.075*k,.008,.08*k,lv=.024)
    for j in range(5):a=[(.475,.262),(.500,.222),(.510,.182),(.503,.145),(.470,.115)][j];b.line(t([(a[0]-.045,a[1]-.012 if j<3 else a[1]+.03),(a[0]+.045,a[1]+.012 if j<3 else a[1]-.03)]),.0065*k,.004,None,hd)
    b.put(L([(.385,.225),(.430,.175),(.475,.185)],[.022,.018,.006]),'e6e2d3',.022,.015*k,lv=.050);b.put(ell(*t([(.375,.375)])[0],.040*k,.036*k),'dcd8ca',.010,.025*k,over=True);b.dot(*t([(.382,.372)])[0],.020*k,'333536',.004);b.put(poly(t(sp([(.32,.415,1),(.38,.440),(.445,.405,1),(.385,.412)],True,5))),'ccc8ba',.012,.015*k,over=True)
    b.put(poly(t(sp([(.225,.385,1),(.165,.455),(.150,.385),(.195,.310),(.245,.315,1)],True,6))),'c2beb0',.020,.035*k,lv=.050);b.line(t([(.215,.365),(.180,.385)]),.012*k,.006)
    b.stone(*ST,0,.092);plate(b,.034);return b
# ---------- 꽃담 그림판 ----------
PW,PH=.88,.965
PM=.055
def base(seed):return R(PW,PH,.0028,'efe5d0',seed,.05,PM)
def p_maehwa():
    b=base(1);b.put(ell(.62,.74,.135,.135),'fbf3da',.010,.03,c1='e8d3a2')
    bk=dict(c='7a4a38',c1='46281f');tr=sp([(.20,.04),(.27,.17),(.22,.31),(.34,.45),(.31,.60),(.42,.71),(.47,.86)],False,8)
    for P,w in(([(.24,.27),(.13,.36),(.12,.50),(.20,.60)],(.020,.015,.011,.006)),([(.34,.45),(.48,.44),(.60,.52),(.73,.50),(.79,.57)],(.024,.018,.014,.010,.005)),([(.32,.60),(.24,.70),(.25,.84)],(.015,.011,.005)),([(.42,.71),(.55,.72),(.66,.81),(.76,.80)],(.016,.012,.009,.005)),([(.60,.52),(.66,.63),(.76,.67)],(.011,.008,.004)),([(.48,.44),(.56,.34),(.68,.31)],(.013,.010,.005))):bark(b,sp(P,False,7),A(w),bk['c'],bk['c1'],.0,.018)
    bark(b,tr,A([.050,.044,.036,.034,.028,.020,.010]),bk['c'],bk['c1'],.002,.030,15)
    for P,w in(([(.130,.050),(.165,.062),(.198,.10)],(.007,.020,.030)),([(.285,.048),(.255,.060),(.224,.10)],(.006,.018,.028))):bark(b,sp(P,False,5),A(w),bk['c'],bk['c1'],.0,.018)
    b.put(ell(.205,.040,.150,.026),'8a9a5c',.012,.014,c1='6b7c46')
    F=[(.20,.62,.052),(.12,.50,.046),(.25,.85,.050),(.33,.77,.044),(.47,.88,.054),(.56,.72,.050),(.66,.82,.056),(.77,.79,.046),(.79,.58,.052),(.70,.50,.048),(.76,.68,.044),(.60,.53,.046),(.68,.31,.050),(.56,.34,.044),(.31,.61,.046),(.40,.66,.040),(.45,.45,.044)]
    for x,y,r in F:plum(b,x,y,r,'f7c3cc','d6577a',.016)
    for x,y in((.16,.42),(.22,.75),(.52,.80),(.72,.88),(.84,.62),(.63,.41),(.76,.35),(.31,.90),(.06,.56),(.52,.375)):b.stalk(x,y,'7a4a38',.0045);b.put(ell(x,y,.016,.018),'d6577a',.016,.014,c1='9c2f4e',lv=.004)
    bird(b,.50,.500,.19,1,lv=.012);rock(b,.62,.0,.40,.20,'9aa3a8','c2ab8e',0,3,3);[leaf(b,.80+.012*i,.0,pi/2+.5-.2*i,.15+.02*(i%3),.010,'7fa05a',bend=.2-.1*i,h=.009) for i in range(5)];frame(b,.042);return b
def peach(b,x,y,r,rot=0.,lv=0.):
    t=T(x,y,r,1,rot);q=poly(t(sp([(0,-.92,1),(-.52,-.66),(-.94,-.05),(-.72,.62),(-.24,.86),(0,.72),(.24,.86),(.72,.62),(.94,-.05),(.52,-.66)],True,7)));b.put(q,'f3b06a',.032,r*.5,.012,r*.6,c1='e07a52',lv=lv);b.paint(ell(*t([(.0,-.55)])[0],r*.62,r*.55),'dc4a4a',.75,r*.6,q);b.line(t(sp([(0,.70),(.13,.25),(.05,-.35),(0,-.86)],False,7)),r*.035,.006,'a83a36',q,.7,taper=True)
def p_boksunga():
    b=base(2);tr=sp([(.76,.03),(.70,.18),(.76,.34),(.64,.47),(.66,.63),(.52,.74),(.40,.88)],False,8)
    for P,w in(([(.75,.32),(.58,.31),(.44,.24),(.31,.27)],(.020,.015,.011,.007)),([(.64,.47),(.48,.50),(.34,.47),(.20,.54)],(.020,.015,.011,.006)),([(.66,.63),(.76,.71),(.79,.84)],(.015,.011,.006)),([(.52,.74),(.36,.72),(.22,.79)],(.014,.010,.006))):bark(b,sp(P,False,7),A(w),'8a5a40','503024',0,.018)
    bark(b,tr,A([.048,.040,.034,.030,.024,.018,.010]),'8a5a40','503024',.002,.030,14)
    G=lambda x,y,a,l=.13:leaf(b,x,y,a,l*b.g.uniform(.85,1.15),.023,mix('4f8f58','9bb75c',b.g.uniform(0,.7)),bend=b.g.uniform(-.4,.4),lv=.008,side=3)
    for x,y,n in((.31,.27,5),(.46,.25,4),(.20,.54,5),(.36,.48,4),(.79,.84,5),(.40,.88,6),(.22,.79,5),(.54,.73,4),(.60,.48,3),(.72,.70,3),(.58,.31,3)):
        a0=b.g.uniform(0,tau);[G(x,y,a0+tau*i/n+b.g.normal(0,.25)) for i in range(n)]
    for x,y,r,q in((.29,.185,.082,.2),(.45,.170,.074,-.15),(.19,.44,.080,.1),(.36,.385,.076,-.1),(.69,.90,.0,.0),(.52,.635,.078,.05),(.245,.690,.074,.15),(.74,.60,.0,0)):
        if r:peach(b,x,y,r,q,.018)
    for x,y,r in((.79,.86,.045),(.66,.80,.040),(.42,.90,.046),(.60,.50,.038),(.30,.83,.036),(.70,.44,.034)):b.stalk(x,y,'8a5a40',.005,.004);plum(b,x,y,r,'fbd3cf','e0708a',.020)
    rock(b,.36,.0,.40,.13,'9aa3a8','c2ab8e',0,3,6);frame(b,.042);return b
def p_moran():
    b=base(3);rock(b,.22,.0,.42,.36,'8d9bb0','c2ab8e',0,3,9,True)
    for P in([(.42,.04),(.45,.24),(.36,.42),(.30,.58)],[(.46,.04),(.52,.30),(.60,.52),(.62,.70)],[(.50,.04),(.60,.18),(.70,.30)]):bark(b,sp(P,False,7),A([.020,.016,.013,.010]),'7d6a48','4a3a28',.004,.020)
    for x,y,a,r in((.17,.46,2.6,.085),(.44,.50,.5,.085),(.22,.72,2.2,.075),(.42,.70,1.2,.070),(.52,.40,2.8,.080),(.78,.52,.4,.085),(.77,.80,.9,.080),(.50,.86,2.0,.075),(.72,.16,-.4,.080),(.83,.33,.3,.070),(.58,.17,3.5,.070),(.38,.27,2.7,.070),(.33,.13,3.5,.055),(.68,.42,1.6,.060)):lobeleaf(b,x,y,a,r,mix('3f8055','8fae56',b.g.uniform(0,.65)),3 if b.g.random()<.5 else 5,.46,.006)
    peony(b,.29,.61,.150,lv=.014);peony(b,.63,.725,.165,'e77f92','a83a5a',.016);peony(b,.705,.30,.120,'f3d3cc','c96a78',.016)
    b.put(poly(leafp(.47,.80,pi/2+.2,.095,.036,0,fat=.42)[0]),'d9597a',.022,.03,c1='8f2648',lv=.010);butterfly(b,.15,.86,.110,-.5,lv=.004);butterfly(b,.40,.925,.060,.6,'f3e0a0','7a5a2c',.004);frame(b,.042);return b
def pome(b,x,y,r,rot=0.,lv=0.,open_=True):
    t=T(x,y,r,1,rot)
    for i in range(5):a=pi/2+(i-2)*.36;b.put(poly(leafp(*t([(cos(a)*.75,sin(a)*.80)])[0],a+rot,r*.48,r*.13,0,fat=.35)[0]),'d8603a',.016,r*.1,c1='8f2c1c',lv=lv)
    q=ell(x,y,r,r*.94,rot);b.put(q,'d9502f',.034,r*.6,.012,r*.6,c1='8f2a1c',lv=lv+.004);b.paint(ell(x-.35*r,y+.35*r,r*.4,r*.3),'f3a55c',.6,r*.5,q)
    if open_:
        o=poly(t(sp([(.10,.62,1),(-.16,.25),(-.10,-.22),(.16,-.56,1),(.42,-.15),(.36,.30)],True,6)));b.put(o,'f6d9a6',.006,r*.1,over=True,c1='c9803c')
        for i in range(4):
            for j in range(2+(i in(1,2))):b.dot(*t([(.0+.17*j+(.04 if i in(0,3) else -.03),.36-.23*i)])[0],r*.095,'c41f38',.008,c1='7c0f24')
def p_seokryu():
    b=base(4);tr=sp([(.22,.03),(.28,.18),(.23,.34),(.33,.48),(.32,.64),(.44,.76),(.50,.89)],False,8)
    for P,w in(([(.24,.32),(.14,.44),(.15,.58)],(.017,.012,.007)),([(.33,.47),(.48,.49),(.60,.44),(.70,.47)],(.021,.016,.011,.007)),([(.27,.20),(.42,.25),(.56,.21)],(.019,.014,.008)),([(.44,.76),(.58,.73),(.72,.78)],(.015,.011,.006)),([(.32,.64),(.22,.72),(.18,.84)],(.014,.010,.006))):bark(b,sp(P,False,7),A(w),'86583e','4c2e22',0,.018)
    bark(b,tr,A([.046,.040,.034,.030,.024,.017,.009]),'86583e','4c2e22',.002,.030,14)
    for x,y,n in((.15,.58,6),(.70,.47,6),(.56,.21,6),(.72,.78,6),(.18,.84,6),(.50,.89,7),(.48,.49,4),(.42,.25,4),(.58,.73,5),(.34,.60,4),(.24,.40,3)):
        a0=b.g.uniform(0,tau);[leaf(b,x,y,a0+tau*i/n+b.g.normal(0,.2),b.g.uniform(.075,.115),.017,mix('4a8a55','a3bb5e',b.g.uniform(0,.7)),lv=.006,side=2) for i in range(n)]
    for x,y,r,q,o in((.17,.455,.092,.25,1),(.665,.330,.108,-.12,1),(.71,.650,.090,.15,0),(.335,.880,.066,.5,0),(.47,.115,.078,-.3,1)):b.stalk(x,y+r*.85,'86583e',.007,.006);pome(b,x,y,r,pi+q,.014,bool(o))
    for x,y,a in((.24,.76,2.0),(.79,.86,.6),(.62,.885,1.2),(.82,.53,.2)):
        b.stalk(x,y,'86583e',.005,.006)
        for i in range(5):b.put(poly(leafp(x,y,a+(i-2)*.42,.062,.020,0,fat=.6)[0]),'ee7a3c',.014,.016,c1='c0321e',lv=.012)
        b.put(ell(x,y,.022,.020),'c8402a',.018,.018,lv=.014)
    bird(b,.43,.545,.17,-1,'6aa06a','2c5a48','f1cf6a',.012);frame(b,.042);return b
def p_gukhwa(seed,c,c1,cen,flip):
    b=base(seed);X=(lambda x:PW-x) if flip else (lambda x:x);rock(b,X(.68),.0,.40,.30,'8d9bb0','c2ab8e',0,3,seed)
    H=[(.23,.80,.120),(.53,.835,.105),(.42,.590,.125),(.70,.620,.115),(.17,.530,.095),(.31,.350,.085)]
    for i,(x,y,r) in enumerate(H):b.put(limb(sp([(X(.42+.02*(i-2)),.03),(X(.42+(x-.42)*.35),y*.45),(X(x),y)],False,8),[.014,.011,.008]),'5e8648',.014,.010,c1='34552f')
    for x,y,a in((.33,.70,.6),(.12,.67,2.6),(.60,.73,1.0),(.30,.47,3.4),(.56,.45,-.4),(.62,.50,3.8),(.80,.47,.3),(.42,.42,1.4),(.20,.24,2.9),(.43,.22,.2),(.55,.32,.4),(.38,.13,2.6),(.24,.10,3.2),(.08,.40,2.8),(.82,.78,.7),(.38,.93,1.5)):lobeleaf(b,X(x),y,a if not flip else pi-a,b.g.uniform(.055,.075),mix('477f4c','97ad58',b.g.uniform(0,.6)),5,.46,.006)
    for i,(x,y,r) in enumerate(H):mum(b,X(x),y,r,mix(c,'ffffff',.35*(i%3==1)),c1,.014+.002*(i%2),cen)
    for x,y in((.74,.36),(.12,.33)):b.put(ell(X(x),y,.026,.028),mix(c,c1,.25),.018,.02,c1=c1,lv=.008);b.put(limb(sp([(X(.42+(x-.42)*.05),.03),(X(.42+(x-.42)*.62),y*.55),(X(x),y-.01)],False,8),[.009,.007,.005]),'5e8648',.012,.007,c1='34552f')
    butterfly(b,X(.80),.880,.085,.5 if not flip else -.5,'f0a03c' if flip else '6f9fc8','5a2c22' if flip else '2c3f63',.004);frame(b,.042);return b
def azalea(b,x,y,r,c,c1,lv=0.,a0=0.):
    for i in range(5):
        a=a0+tau*i/5;P,M=leafp(x,y,a,r,r*.36,0,fat=.60);q=poly(P);b.put(q,c,.014,r*.28,c1=c1,lv=lv+.0008*i,gap=.003);b.line(M[1:-1],max(.0013,r*.025),.003,c1,q,.5)
    b.put(ell(x,y,r*.16,r*.16),c1,.005,r*.1,lv=lv+.012,gap=.001)
    for i in range(5):a=a0+.5*pi+(i-2)*.28;e=(x+r*.86*cos(a),y+r*.86*sin(a));b.line([(x,y),e],max(.0014,r*.022),.003,'fbe3e6',None,.9,True);b.dot(*e,max(.003,r*.055),'7c2f4a',.004)
def p_jindallae():
    b=base(7);rock(b,.66,.0,.44,.26,'9aa3a8','c2ab8e',0,3,12)
    for P,w in(([(.36,.03),(.30,.25),(.20,.42),(.17,.62),(.22,.80)],(.018,.015,.012,.009,.005)),([(.40,.03),(.42,.30),(.38,.52),(.46,.72),(.44,.88)],(.020,.017,.013,.010,.005)),([(.44,.03),(.54,.24),(.66,.42),(.70,.62),(.66,.82)],(.018,.015,.012,.009,.005)),([(.42,.30),(.52,.45),(.55,.60)],(.012,.009,.005)),([(.66,.42),(.78,.52),(.80,.64)],(.010,.008,.005)),([(.20,.42),(.10,.48),(.09,.58)],(.009,.007,.004))):bark(b,sp(P,False,7),A(w),'8a5c44','4e3026',.0,.018)
    F=[(.22,.82,.085),(.13,.66,.072),(.26,.63,.080),(.10,.50,.056),(.44,.88,.080),(.52,.74,.084),(.38,.72,.074),(.55,.57,.080),(.40,.47,.070),(.66,.84,.082),(.76,.70,.080),(.64,.67,.066),(.79,.54,.068),(.67,.42,.072),(.25,.38,.062),(.50,.33,.058)]
    for x,y,r in F:
        for i in range(3):a=b.g.uniform(0,tau);leaf(b,x+.6*r*cos(a),y+.6*r*sin(a),a,.075,.018,mix('5a9455','a8bb62',b.g.uniform(0,.7)),lv=.004,side=2)
    for x,y,r in F:azalea(b,x,y,r,mix('ee86b0','f7b6c8',b.g.uniform(0,.7)),'b83a74',.014,b.g.uniform(0,tau))
    for x,y in((.30,.90),(.58,.92),(.80,.82),(.04,.60),(.85,.62)):b.stalk(x,y,'8a5c44',.004);b.put(ell(x,y,.014,.020),'c8487e',.016,.012,c1='8a2450',lv=.006)
    bird(b,.265,.235,.17,1,'c98a4a','6e4424','f3e2c0',.006);frame(b,.042);return b
def p_daenamu():
    b=base(8);bamboo(b,.42,.0,.96,0,((-.27,.90,.05),(-.03,1.0,.02),(.21,.94,-.05)),('6fae5e','4a9078','94c066'),4,.98,3,5);rock(b,.62,.0,.48,.30,'8d9bb0','c2ab8e',.010,3,14)
    for x,h,w in((.25,.20,.028),(.33,.13,.022),(.05,.14,.022)):   # 죽순
        for j in range(4):y=h*j/5;P=leafp(x,y,pi/2+(-1)**j*.10,h*(1-j/5)*1.02,w*(1-j*.17),0,fat=.34)[0];b.put(poly(P),mix('b98a54','7f9a50',j/4),.016,w*.7,c1='6a4a2c',lv=.012+.003*j)
    frame(b,.042);return b
PIC=dict(매화=p_maehwa,복숭아=p_boksunga,모란=p_moran,석류=p_seokryu,국화1=lambda:p_gukhwa(5,'f0b83e','a8641e','c98a2a',False),국화2=lambda:p_gukhwa(6,'b48ad0','5c3a86','f0c65a',True),진달래=p_jindallae,대나무=p_daenamu)
# ---------- 벽돌 무늬 ----------
OR=['b9694c','c1765a','ab5d45','c58668','b56a50']
def tiles(w,h,G,lw,px=.0045,seed=0,sq=True,bh=.0945,bw=.27,edge=True,ln='ece0c8'):
    """벽돌 바탕에 납작한 흰 줄눈으로 무늬를 넣는다. G=(n,4) 선분, lw=줄 반폭. 벽돌이 줄보다 도드라진다"""
    b=R(w,h,px,'c06f4c',seed,.0);X,Y=b.X,b.Y;G=A(G,float).reshape(-1,4);d=np.full(X.shape,9.)
    for x0,y0,x1,y1 in G:   # 줄까지의 거리: 끝을 네모나게
        m=lw*4;i0,i1=max(0,int((min(x0,x1)-m)/b.px)),int((max(x0,x1)+m)/b.px)+2;j0,j1=max(0,int((min(y0,y1)-m)/b.px)),int((max(y0,y1)+m)/b.px)+2;s=(slice(i0,i1),slice(j0,j1));x,y=X[s]-(x0+x1)/2,Y[s]-(y0+y1)/2;L=math.hypot(x1-x0,y1-y0)+1e-9;u,v=(x1-x0)/L,(y1-y0)/L;a=np.abs(x*u+y*v)-L/2-(lw if sq else 0);c=np.abs(-x*v+y*u)-lw
        q=np.maximum(a,c) if sq else np.where(a>0,np.hypot(np.maximum(a,0),c+lw)-lw,c);d[s]=np.minimum(d[s],np.where((a>0)&(c>0)&sq,np.hypot(a,c),q))
    n=max(1,round(h/bh));H=h/n;r=np.clip((Y/H).astype(int),0,n-1);u=X/bw+(r%2)*.5+(r*7%5)*.07;i=np.floor(u).astype(int);jx=np.minimum(u-i,1+i-u)*bw;jy=np.minimum(Y-r*H,(r+1)*H-Y);j=np.minimum(jx,jy)-.0022;g=b.g;pal=A([rgb(c) for c in OR]);k=g.integers(0,5,(n,int(w/bw)+4));t=g.uniform(.88,1.10,k.shape);C=pal[k[r,i]]*t[r,i][...,None];jn=np.clip(j/.004,0,1)
    p=np.clip(np.minimum(d,j+.010)/.010,0,1);br=.004+.013*(1-(1-p)**2);br=np.where(j<.004,br-.006*(1-jn),br);on=np.clip(-d/b.px+.5,0,1);z=.006+.0095*np.clip(-d/.0075,0,1)**.6+.0010*(b.wob(.03)+b.wob(.009)*.5);b.H=br*(1-on)+z*on+b.wob(.016)*.0008
    C=C*(.70+.30*np.clip(d/.012,0,1))[...,None]*(1+.05*(b.wob(.05)+b.wob(.012)))[...,None];C=C*(.55+.45*jn)[...,None]+rgb('d9c6a6')*(.0*(1-jn))[...,None];W_=rgb(ln)*(1+.045*(b.wob(.06)+b.wob(.014)))[...,None];b.C=C*(1-on[...,None])+W_*on[...,None];return b
# ---------- 미리 보기 ----------
def preview(b,path,k=1):
    from PIL import Image
    gx,gy=np.gradient(b.H,b.px);n=np.stack([-gx,-gy,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);l=A([-.45,.62,.64]);l=l/np.linalg.norm(l);s=np.clip((n*l).sum(-1),0,1);h=b.H
    def blur(a,r):
        for ax in(0,1):c=np.cumsum(np.pad(a,[(r+1,r) if i==ax else (0,0) for i in(0,1)],'edge'),ax);a=(np.take(c,range(2*r+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*r-1),ax))/(2*r+1)
        return a
    ao=np.clip(1-np.clip(blur(h,8)-h,0,.02)*38,.35,1);C=b.C*(.30+.95*s[...,None])*ao[...,None];C=np.clip(C,0,1);C=np.where(C<=.0031308,C*12.92,1.055*C**(1/2.4)-.055);I=Image.fromarray((C.transpose(1,0,2)[::-1]*255).astype('uint8'));I=I.resize((int(I.width*k),int(I.height*k)),Image.LANCZOS) if k!=1 else I;I.save(path);return I.size
if __name__=='__main__':
    import sys,time
    O=sys.argv[1];W=sys.argv[2:];AL=dict(PIC,십장생=sipjang,나티=nati,학=hakpan,불가사리=bulgasari)
    for n in W or AL:t=time.time();b=AL[n]();print(n,b.H.shape,round(b.H.max(),3),preview(b,f'{O}/{n}.png'),round(time.time()-t,1))
