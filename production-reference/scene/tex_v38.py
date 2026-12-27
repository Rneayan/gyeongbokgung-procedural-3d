"""v38 실사 재질용 텍스처. 외부 이미지를 새로 받지 않고 계산으로 만든다(화강암·기와·껍질·얼룩), 나머지는 이미 있는 Poly Haven CC0 사진(텍스처/출처.json)을 다시 짠다.
실행: 블렌더 파이썬으로 `python3.13 tex_v38.py 출력폴더 [이름…]`. 사방이 이어진다. 한 재질에 두 장만 읽도록 채널을 묶는다.
  <이름>_색.png  RGB = 색(sRGB)          <이름>_결.png  RG = 노멀, B = 거칠기, A = 높이(모두 선형)
  얼룩.png       R 큰 얼룩, G 중간 얼룩, B 세로로 흐른 물때, A 잔 얼룩(선형)"""
import numpy as np,pathlib,sys
from PIL import Image
D=pathlib.Path(__file__).resolve().parent.parent/'텍스처';O=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else D/'실사';O.mkdir(exist_ok=True,parents=True);N=2048
fy=np.fft.fftfreq(N)[:,None]*N;fx=np.fft.rfftfreq(N)[None]*N
def fft(a,g):return np.fft.irfft2(np.fft.rfft2(a)*g,s=(N,N))
def nz(seed,lo,hi,sx=1.,sy=1.,p=0.):
    k=np.hypot(fx*sx,fy*sy)+1e-6;a=fft(np.random.default_rng(seed).normal(size=(N,N)),np.exp(-(lo/k)**4)*np.exp(-(k/hi)**4)*k**-p);return (a-a.mean())/a.std()
def blur(a,s):return fft(a,np.exp(-2*(np.pi*s/N)**2*(fx*fx+fy*fy)))
def S(a,lo,hi):t=np.clip((a-lo)/(hi-lo),0,1);return t*t*(3-2*t)
def lin(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c):c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def mix(a,b,f):f=f[...,None] if np.ndim(f)==2 else f;return a*(1-f)+np.asarray(b)*f
def cells(seed,n,jit=.95,wx=0,wy=0,ay=1.):
    """이어지는 보로노이: 가장 가까운 칸 번호, 첫째·둘째 거리(칸 단위)"""
    g=np.random.default_rng(seed);m=max(1,round(n/ay));px=g.uniform(.5-jit/2,.5+jit/2,(m,n));py=g.uniform(.5-jit/2,.5+jit/2,(m,n));y,x=np.mgrid[0:N,0:N]/N;x=x+wx;y=y+wy;X=x*n;Y=y*m;ix=np.floor(X).astype(int);iy=np.floor(Y).astype(int);d1=np.full((N,N),9.,'f');d2=d1.copy();c=np.zeros((N,N),'i')
    for b in(-1,0,1):
        for a in(-1,0,1):
            jx=(ix+a)%n;jy=(iy+b)%m;d=np.hypot(ix+a+px[jy,jx]-X,iy+b+py[jy,jx]-Y).astype('f');q=d<d1;d2=np.where(q,d1,np.minimum(d2,d));c=np.where(q,jy*n+jx,c);d1=np.where(q,d,d1)
    return c,d1,d2
def save(name,c,h,r,k,nrm=None):
    """c 선형색, h 높이(픽셀), r 거칠기, k 기울기 배율"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*k
    if nrm is not None:gx,gy=gx+nrm[0],gy+nrm[1]
    l=np.sqrt(gx*gx+gy*gy+1);lo,hi=np.percentile(h,(.5,99.5));A=np.clip((h-lo)/(hi-lo),0,1);o=np.stack([.5-.5*gx/l,.5+.5*gy/l,np.clip(r,0,1),A],2)
    Image.fromarray((srgb(c)*255+.5).astype('u1')).save(O/f'{name}_색.png');Image.fromarray((o*255+.5).astype('u1'),'RGBA').save(O/f'{name}_결.png');print(name,'색',np.round(c.mean((0,1)),3),'기울기',round(float(np.hypot(gx,gy).mean()),3),'거칠기',round(float(r.mean()),2),flush=True)
def photo(n,k):return np.asarray(Image.open(D/f'{n}_{k}.jpg').convert('RGB').resize((N,N),Image.LANCZOS),float)/255
def flat(c,s=260):
    """사진의 큰 밝기 얼룩을 걷어 반복이 눈에 띄지 않게 한다"""
    g=c.mean(2);return c*(g.mean()/np.clip(blur(g,s),.02,9))[...,None]
def pn(n,k):q=photo(n,'노말');z=np.clip(q[...,2]*2-1,.2,1);return (-(q[...,0]*2-1)/z*k,(q[...,1]*2-1)/z*k)
def granite():   # 한 장 1.2m. 장석·석영·흑운모 알갱이가 섞인 서울 화강암에 정 자국
    w=nz(1,8,60)*.002;c,d1,d2=cells(2,230,wx=w,wy=nz(3,8,60)*.002);g=np.random.default_rng(4);n=c.max()+1;t=g.random(n)[c];v=g.normal(0,1,n)[c]
    C=np.empty((N,N,3));C[:]=(.47,.445,.40);C=np.where((t<.34)[...,None],(.40,.395,.38),C);C=np.where((t>.80)[...,None],(.53,.465,.39),C);C=C*(1+.09*v[...,None])
    c2,e1,e2=cells(5,330,wx=w);t2=g.random(c2.max()+1)[c2];cl=S(nz(6,6,40),-1.2,1.6);bio=((t2<.055+.085*cl)*S(.52-e1,0,.12));C=mix(C,(.055,.052,.050),bio*.86)
    rust=S(nz(7,3,22,p=.6),1.0,2.4)*S(nz(8,30,200),-.6,1.4);C=mix(C,C*np.array((1.02,.80,.56)),rust*.55)
    def pit(seed,num,rad,ang):
        q=np.random.default_rng(seed);h=np.zeros((N,N));r=np.arange(-rad,rad+1);X,Y=np.meshgrid(r,r)
        for _ in range(num):
            a=q.normal(ang,.4);u=X*np.cos(a)+Y*np.sin(a);z=-X*np.sin(a)+Y*np.cos(a);L=q.uniform(10,30);wd=q.uniform(4,10);k=np.clip(1-(u/L)**2-(z/wd)**2,0,1)**.8*q.uniform(.4,1.3);y,x=q.integers(0,N,2);I=np.ix_((y+r)%N,(x+r)%N);h[I]=np.maximum(h[I],k)
        return h
    p=pit(9,5200,32,.8);h=-blur(p,1.2)*5.5+nz(10,10,70)*1.1+nz(11,150,600)*.42-bio*.7+nz(12,3,10)*1.5;C=C*(1-.17*p+.05*nz(13,3,12,p=.3))[...,None]
    r=.80-.12*(t<.34)-.16*bio+.05*nz(14,8,60);save('화강암',C,h,r,.42)
def giwa():      # 한 장 0.8m. 구운 흙기와: 잿빛 얼룩, 삼베 자국, 이끼 앉을 거친 살
    y,x=np.mgrid[0:N,0:N]/N*2*np.pi;C=np.empty((N,N,3));C[:]=(.108,.112,.122);b=nz(21,2,16,p=.7);C=C*(1+.24*b)[...,None];C=mix(C,(.20,.195,.19),S(nz(22,4,40,p=.5),.7,2.2)*.5);C=mix(C,(.055,.057,.064),S(nz(23,3,30,p=.6),.8,2.2)*.55);li=S(nz(24,40,160)+.7*nz(25,3,10),1.6,2.3);C=mix(C,(.30,.31,.27),li*.55)
    wv=np.sin(x*150+nz(26,3,12))*np.sin(y*150+nz(27,3,12))*S(nz(28,2,7),-.4,.9);po=S(nz(29,90,330),1.8,2.4);h=wv*.5+nz(30,6,40)*1.6-po*3+li*1.4+nz(31,200,600)*.35+nz(32,4,160,sx=8.)*.6;r=.62+.10*b+.18*li+.14*po;save('기와',C*(1-.3*po[...,None]),h,r,.5)
def bark():      # 한 장 1.1m. 느티나무: 회갈색 매끈한 살에 가로 껍질눈과 얇게 벗겨진 비늘 조각
    a=nz(41,3,24,sy=1.6);C=np.empty((N,N,3));C[:]=(.215,.185,.150);C=C*(1+.13*nz(42,2,14,p=.6))[...,None]
    sc=nz(43,5,26,sx=.9,sy=1.25)+.35*nz(44,26,120);e=S(sc,.75,.95);rim=np.clip(blur(e,5)-e,0,1)*2.2;C=mix(C,(.30,.225,.150),e*.62);C=mix(C,(.085,.072,.060),np.clip(rim,0,1)*.7)
    q=np.random.default_rng(45);L=np.zeros((N,N));r=np.arange(-44,45);X,Y=np.meshgrid(r,r)
    for _ in range(1500):   # 껍질눈: 가로로 짧게 튀어나온 줄
        l=q.uniform(8,34);w=q.uniform(1.6,3.6);k=np.clip(1-(X/l)**2-((Y+3*np.sin(X/17+q.uniform(0,6)))/w)**2,0,1)**.6*q.uniform(.4,1);y,x=q.integers(0,N,2);I=np.ix_((y+r)%N,(x+r)%N);L[I]=np.maximum(L[I],k)
    f=nz(46,5,90,sx=1.,sy=5.);cr=(1-S(np.abs(nz(47,4,26,sx=1.,sy=4.)),0,.07))*S(nz(48,2,8),.0,1.2);C=mix(C,(.33,.29,.235),L*.5);C=mix(C,(.05,.042,.035),cr*.75);C=mix(C,(.27,.29,.235),S(nz(49,4,50,p=.5),1.1,2.1)*.5)
    h=a*1.6-e*4.5+L*3.2+f*1.1-cr*8+nz(50,120,500)*.55;save('껍질',C,h,.86-.08*e+.04*f*.5,.46)
def pinebark(): # 한 장 0.9m. 소나무: 붉은 갈색 거북등 조각
    w=nz(61,3,30,sy=1.6)*.010;v=nz(62,3,30)*.014;c,d1,d2=cells(63,11,wx=w,wy=v,ay=1.9);g=np.random.default_rng(64);t=g.normal(0,1,c.max()+1)[c];e=d2-d1+.05*nz(65,20,120);cr=1-S(e,.03,.24);C=np.empty((N,N,3));C[:]=(.215,.120,.078);C=C*(1+.16*t+.10*nz(66,6,60))[...,None];C=mix(C,(.27,.20,.155),S(nz(67,8,60,sy=2.),.3,1.8)*.5);C=mix(C,(.045,.032,.026),cr*.85);ly=nz(68,6,70,sx=1.,sy=3.)
    save('솔껍질',C,S(e,0,.55)*12-cr*7+ly*1.3+nz(69,120,500)*.5+t*1.2,.88-.05*S(e,.2,.7),.42)
def soil():      # 한 장 2.6m. 다진 마사토: 사진 모래결 + 굵은 모래알
    p=flat(lin(photo('마사토','색')));g=p.mean(2);p=p/p.mean((0,1));C=np.array((.43,.345,.25))*(.45+.55*p)
    q=np.random.default_rng(71);H=np.zeros((N,N));T=np.zeros((N,N));r=np.arange(-9,10);X,Y=np.meshgrid(r,r)
    for _ in range(9000):
        R=q.uniform(1.6,3.8)*(2.1 if q.random()<.05 else 1);k=np.sqrt(np.clip(1-(X*X+(Y*q.uniform(1,1.4))**2)/R**2,0,1));y,x=q.integers(0,N,2);I=np.ix_((y+r)%N,(x+r)%N);u=k>H[I]/3.8*1.;H[I]=np.where(k*R>H[I],k*R,H[I]);T[I]=np.where(k>0,q.uniform(-1,1),T[I])
    m=S(H,.2,1.2);C=mix(C,C*(1.05+.34*T[...,None])+.02*(T>.5)[...,None],m*.8);sh=S(np.roll(blur(m,2),2,0)-m,.05,.5);C=C*(1-.35*sh)[...,None]*(1+.05*nz(72,2,9,p=.4))[...,None];n=pn('마사토',.55);save('마사토',C,H*1.0+nz(73,5,30)*1.0,.93-.10*m*(T>0),.5,n)
def plaster():   # 한 장 2.2m. 회벽: 흙손 자국, 실금, 빗물 얼룩
    p=flat(lin(photo('회벽','색')));p=p/p.mean((0,1));t=nz(81,2,40,sx=2.6,p=.7);cr=(1-S(np.abs(nz(82,3,12)),0,.012))*S(nz(83,2,6),.7,1.5);C=np.array((.66,.63,.57))*(.6+.4*p)*(1+.035*t+.04*nz(84,2,10,p=.5))[...,None];C=mix(C,(.40,.35,.28),S(nz(85,3,30,p=.6),1.1,2.6)*.35);C=C*(1-.45*cr[...,None]);save('회벽',C,t*1.5-cr*4+nz(86,90,420)*.32,.86+.04*t*.5,.42,pn('회벽',.6))
def wood():      # 한 장 1.6m. 석간주·뇌록 칠한 나무(색은 물감이 정한다): 붓자국, 가는 갈라짐, 닳은 칠
    p=flat(lin(photo('나무벗김','색')));g=p.mean(2);g=g/g.mean();br=nz(91,2,130,sx=9.,p=.3);cr=(1-S(np.abs(nz(92,3,50,sx=11.)),0,.035))*S(nz(93,2,8,sx=1.8),.5,1.4);fl=S(nz(94,14,60,sx=2.)+.6*nz(95,3,9),1.9,2.15);v=np.clip(1+.07*br+.10*nz(96,2,12,sx=1.6,p=.5)+.10*(np.clip(g,.5,1.6)-1),.4,1.6)*(1-.62*cr);C=np.repeat((.5*v)[...,None],3,2);C=mix(C,(.62,.56,.47),fl*.6);save('칠나무',C,br*1.0-cr*7-fl*2.2+nz(97,60,300,sx=12.)*.4,.50+.06*br*.5+.25*fl+.2*cr,.4,pn('나무벗김',.25))
def roughstone(): # 한 장 1.4m. 사고석: 거칠게 쪼갠 분홍빛 화강암
    c,d1,d2=cells(101,170,wx=nz(102,8,60)*.003);g=np.random.default_rng(103);n=c.max()+1;t=g.random(n)[c];C=np.empty((N,N,3));C[:]=(.43,.385,.335);C=np.where((t<.3)[...,None],(.36,.35,.33),C)*(1+.10*g.normal(0,1,n)[c])[...,None];C=mix(C,(.06,.056,.052),(t>.90)*S(.5-d1,0,.12)*.8);b=nz(104,3,40,p=.8);f=nz(105,4,22);h=np.sign(f)*np.abs(f)**.7*5+b*7+nz(106,60,400)*.7;C=C*(1+.10*np.tanh(b)+.05*nz(107,2,10,p=.4))[...,None];save('사고석',C,h,.86+.03*b*.5,.42)
def brick():     # 한 장 1.0m. 전돌: 잿빛 구운 벽돌 살
    b=nz(111,3,40,p=.6);po=S(nz(112,50,260),1.7,2.3);C=np.empty((N,N,3));C[:]=(.23,.225,.215);C=C*(1+.14*b)[...,None]*(1-.5*po[...,None]);C=mix(C,(.36,.34,.30),S(nz(113,6,60),1.4,2.4)*.4);save('전돌',C,b*2.2-po*4+nz(114,120,500)*.5,.84+.04*b*.5,.42)
def blots():     # 한 장을 크기만 바꿔 여러 번 읽는다(계산 잡음 대신). 큰 무늬 반복을 깨는 자리
    e=lambda a:np.clip(.5+a*.17,0,1);st=nz(123,3,120,sx=1.,sy=9.,p=.35)+.5*nz(124,2,12);o=np.stack([e(nz(121,1.2,60,p=1.1)),e(nz(122,3,160,p=.8)),e((st-st.mean())/st.std()),e(nz(125,10,500,p=.5))],2);Image.fromarray((o*255+.5).astype('u1'),'RGBA').resize((1024,1024),Image.LANCZOS).save(O/'얼룩.png');print('얼룩')
F=dict(화강암=granite,기와=giwa,껍질=bark,솔껍질=pinebark,마사토=soil,회벽=plaster,칠나무=wood,사고석=roughstone,전돌=brick,얼룩=blots)
if __name__=='__main__':
    for k in(sys.argv[2:] or F):F[k]()
