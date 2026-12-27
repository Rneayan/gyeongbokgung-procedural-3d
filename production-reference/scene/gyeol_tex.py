"""가까이 볼 때 쓰는 촘촘한 결 텍스처. 실행: python3 gyeol_tex.py → `텍스처/가까이/<이름>_결.png`
한 장에 세 가지를 담는다: R·G = 노말의 가로·세로, B = 색 밝기(가운데 0.5가 1배). 1024픽셀, 사방이 이어진다.
언리얼에서도 같은 이미지를 sRGB 끄고 디테일 텍스처로 쓴다."""
import numpy as np,pathlib
from PIL import Image
D=pathlib.Path(__file__).resolve().parent.parent/'텍스처'/'가까이';D.mkdir(exist_ok=True);N=1024
def fft(img,fn):
    f=np.fft.fft2(img);y=np.fft.fftfreq(N)[:,None]*N;x=np.fft.fftfreq(N)[None]*N;return np.real(np.fft.ifft2(f*fn(x,y)))
def nz(seed,lo,hi,sx=1.,sy=1.,p=0.):
    """이어지는 잡음. lo~hi = 한 장에 들어가는 물결 수, sx·sy로 한쪽으로 늘인다"""
    r=np.random.default_rng(seed).normal(size=(N,N))
    def fn(x,y):
        k=np.hypot(x*sx,y*sy)+1e-6;return np.exp(-(lo/k)**4)*np.exp(-(k/hi)**4)*k**-p
    a=fft(r,fn);return (a-a.mean())/a.std()
def blur(a,s):return fft(a,lambda x,y:np.exp(-2*(np.pi*s/N)**2*(x*x+y*y)))
S=lambda a,lo,hi:(lambda t:t*t*(3-2*t))(np.clip((a-lo)/(hi-lo),0,1))
def stamp(seed,n,fn,rad):
    """작은 자국을 n번 찍는다. fn(dx,dy,난수)→높이. 가장자리는 반대쪽으로 이어진다"""
    g=np.random.default_rng(seed);h=np.zeros((N,N));q=np.arange(-rad,rad+1);X,Y=np.meshgrid(q,q)
    for _ in range(n):
        cx,cy=g.integers(0,N,2);v=fn(X,Y,g);ix=np.ix_((cy+q)%N,(cx+q)%N);h[ix]=np.where(np.abs(v)>np.abs(h[ix]),v,h[ix])
    return h
def save(name,h,alb,k):
    """h 높이(픽셀 단위), alb 색 밝기 -1~1, k 기울기 세기"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*k;l=np.sqrt(gx*gx+gy*gy+1);o=np.stack([.5-.5*gx/l,.5+.5*gy/l,np.clip(.5+.5*alb,0,1)],2);Image.fromarray((o*255+.5).astype('u1')).save(D/f'{name}_결.png',optimize=True);print(name,'기울기',round(float(np.hypot(gx,gy).mean()),3),'색',round(float(alb.std()),3))
def dol():
    # 정 자국: 비스듬히 쪼아 낸 짧은 홈과 낱알
    def chip(X,Y,g):
        a=g.normal(.7,.35);u=X*np.cos(a)+Y*np.sin(a);v=-X*np.sin(a)+Y*np.cos(a);L=g.uniform(9,24);w=g.uniform(3.5,7);r=(u/L)**2+(v/w)**2;return -g.uniform(.5,1.4)*np.clip(1-r,0,1)**.7*(1+.5*u/L)
    c=stamp(1,2600,chip,26);gr=nz(2,90,260);big=nz(3,6,26);sp=S(nz(4,120,240),1.35,1.9);dk=S(nz(5,110,220),1.3,1.9);h=blur(c,1.1)*4.2+gr*.35+big*1.3;save('돌',h,np.clip(c*.30+big*.05+sp*.42-dk*.50+gr*.05,-1,1),.55)
def geochin():
    c=nz(11,10,60);f=np.abs(nz(12,5,18));cr=1-S(f,0,.07);gr=nz(13,90,250);h=np.sign(c)*np.abs(c)**.8*3.2-cr*4+gr*.5;save('거친돌',h,np.clip(c*.12-cr*.55+S(gr,1.2,2)*.35-S(-gr,1.3,2)*.4,-1,1),.55)
def namu():
    # 나뭇결은 가로(u)로 흐른다: 칠 붓자국, 가는 갈라짐, 벗겨진 조각
    br=nz(21,2,150,sx=9.,p=.2);fi=nz(22,60,300,sx=14.);cr=1-S(np.abs(nz(23,3,60,sx=10.)),0,.035);cr*=S(nz(24,2,9,sx=1.6),.35,1.1);fl=S(nz(25,14,60,sx=1.8)+.5*nz(26,3,9),1.75,1.95);h=br*1.1+fi*.35-cr*6-fl*1.6;save('나무',h,np.clip(br*.10+fi*.06-cr*.75+fl*.34,-1,1),.5)
def giwa():
    # 삼베 자국과 잔구멍
    y,x=np.mgrid[0:N,0:N]/N*2*np.pi;wv=np.sin(x*92+nz(31,3,12)*.8)*np.sin(y*92+nz(32,3,12)*.8);m=S(nz(33,2,7),-.6,.8);po=S(nz(34,60,170),1.7,2.2);sc=nz(35,4,120,sx=7.);h=wv*m*.55-po*3+sc*.55+nz(36,6,30)*.9;save('기와',h,np.clip(wv*m*.05-po*.5+sc*.09+nz(37,3,16)*.12,-1,1),.6)
def hoebyeok():
    # 흙손 자국과 짚 여물
    def straw(X,Y,g):
        a=g.uniform(0,3.14);u=X*np.cos(a)+Y*np.sin(a);v=-X*np.sin(a)+Y*np.cos(a)+(X/22)**2*g.normal(0,2);L=g.uniform(9,24);return np.exp(-(v/1.1)**2)*(np.abs(u)<L)*g.choice([1,-1],p=[.65,.35])
    s=stamp(41,240,straw,26);t=nz(42,2,60,sx=3.2,sy=1.2,p=.6);gr=nz(43,70,240);cr=(1-S(np.abs(nz(44,3,14)),0,.022))*S(nz(45,2,6),.5,1.3);h=blur(s,.8)*1.5+t*2.2+gr*.35-cr*3.5;save('회벽',h,np.clip(t*.07-np.abs(s)*.20+gr*.03-cr*.5,-1,1),.5)
def hanji():
    def fib(X,Y,g):
        a=g.uniform(0,3.14);u=X*np.cos(a)+Y*np.sin(a);v=-X*np.sin(a)+Y*np.cos(a)+np.sin(u/g.uniform(12,30)+g.uniform(0,6))*g.uniform(2,8);return np.exp(-(v/g.uniform(.7,1.4))**2)*(np.abs(u)<g.uniform(20,58))*g.uniform(.4,1)
    s=stamp(51,900,fib,60);h=blur(s,.8)*1.4+nz(52,40,160)*.3;save('한지',h,np.clip(s*.22+nz(53,3,20)*.05-.08,-1,1),.4)
def bidan():
    # 사문직: 비스듬한 올과 군데군데 도드라진 실
    y,x=np.mgrid[0:N,0:N]/N*2*np.pi;a=np.sin(x*128)*np.sin(y*128);tw=np.sin(x*64+y*64);sl=nz(61,3,300,sx=.02,sy=1.,p=.3)*.5+nz(62,3,300,sx=1.,sy=.02,p=.3)*.5;h=a*.5+tw*.75+sl*.45;save('비단',h,np.clip(tw*.10+sl*.08+nz(63,3,10)*.03,-1,1),.6)
def onggi():
    # 물레 자국(가로 줄), 잿물이 흐른 자국, 콩알 돌
    w=nz(71,3,40,sx=12.,sy=1.);d=nz(72,2,60,sx=1.,sy=7.);po=S(nz(73,50,140),2.0,2.5);h=w*2.0+d*.6-po*2.6;save('옹기',h,np.clip(w*.06+d*.16-po*.55+S(nz(74,60,160),2,2.6)*.4,-1,1),.45)
def masato():
    # 모래알과 잔자갈
    def gr(X,Y,g):
        r=g.uniform(3,9.5);a=g.uniform(0,3.14);u=X*np.cos(a)+Y*np.sin(a);v=(-X*np.sin(a)+Y*np.cos(a))*g.uniform(1,1.5);return np.sqrt(np.clip(1-(u*u+v*v)/(r*r),0,1))*r*.42
    s=stamp(81,5200,gr,11);t=np.random.default_rng(82).uniform(-1,1,(N,N));sand=nz(83,120,330);b=nz(84,4,30);k=S(s,.3,1.);h=blur(s,.7)*1.5+sand*.55+b*1.1;save('마사토',h,np.clip(k*.16*np.sign(nz(85,20,60))+sand*.12+b*.05-S(blur(k,3)-k,.1,.5)*.35,-1,1),.55)
def jeondol():
    po=S(nz(91,50,190),1.55,2.0);b=nz(92,5,40);gr=nz(93,90,260);sc=nz(94,3,90,sx=1.,sy=6.);h=b*1.3-po*3.2+gr*.4+sc*.5;save('전돌',h,np.clip(b*.07-po*.5+gr*.06+sc*.06+S(nz(95,40,120),1.9,2.4)*.35,-1,1),.55)
def kkeopjil():
    # 나무껍질: 세로로 긴 조각이 이어 붙고 그 사이가 깊게 갈라진다
    g=np.random.default_rng(101);gx,gy=13,5;px=(np.arange(gx)[None]+g.uniform(.12,.88,(gy,gx)))/gx;py=(np.arange(gy)[:,None]+g.uniform(.05,.95,(gy,gx))+(np.arange(gx)[None]%2)*.5)/gy;Y,X=np.mgrid[0:N,0:N]/N;X=X+nz(102,2,14,sy=2.)*.0075+nz(103,18,60)*.0016;Y=Y+nz(104,2,10)*.016
    d1=np.full((N,N),9.);d2=d1.copy();ct=np.zeros((N,N));tone=g.uniform(-1,1,(gy,gx))
    for a in range(gy):
        for b in range(gx):
            u=X-px[a,b];u-=np.round(u);v=Y-py[a,b];v-=np.round(v);d=np.hypot(u*gx,v*gy*.95);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));ct=np.where(m,tone[a,b],ct);d1=np.where(m,d,d1)
    e=d2-d1;w=.17+.07*nz(105,2,9);cr=1-S(e,.02,w);dome=S(e,0,.75);fi=nz(106,30,240,sx=1.,sy=8.);fl=S(nz(107,5,20,sx=1.,sy=2.),.7,1.3)
    h=dome*15-cr*13+fi*1.0+fl*2.4+ct*1.5;save('껍질',h,np.clip(-cr*.78+ct*.17+fi*.08+dome*.12+fl*.12,-1,1),.50)
if __name__=='__main__':
    for f in(kkeopjil,dol,geochin,namu,giwa,hoebyeok,hanji,bidan,onggi,masato,jeondol):f()
