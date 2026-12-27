"""사진 텍스처를 밑그림 삼아 붓질로 다시 그린다. 결과: ../텍스처/붓/{이름}_{색|노말}.jpg (이어 붙여도 이음매 없음)
실행: python3 paint_tex.py [이름…]"""
import numpy as np,pathlib,sys
from PIL import Image
D=pathlib.Path(__file__).resolve().parent.parent/'텍스처';O=D/'붓';O.mkdir(exist_ok=True);N=1024
# 층: (붓질 수, 길이px, 폭px, 진하기) / ang: 붓 방향(라디안, None=제멋대로 흐름) / amp: 밝기 폭 / hue: 온도 폭 / src: 밑그림 비율
SPEC={'돌':dict(L=[(900,150,70,.9),(1500,80,34,.7),(900,34,12,.6)],ang=None,amp=.20,hue=.10,src=.5,chip=26,h=1.0),
 '거친돌':dict(L=[(700,130,75,.9),(1700,64,34,.85),(1500,30,14,.8)],ang=None,amp=.34,hue=.13,src=.8,chip=60,h=1.6),
 '전돌':dict(L=[(2600,46,22,.9),(5200,24,10,.85)],ang=0.,amp=.30,hue=.10,src=1.6,chip=0,h=1.2),
 '마사토':dict(L=[(700,190,80,.8),(1300,90,34,.6),(900,36,12,.5)],ang=0.,amp=.17,hue=.09,src=.5,chip=0,h=.6,peb=230),
 '나무벗김':dict(L=[(700,330,40,.9),(1500,220,15,.8),(1100,130,6,.8)],ang=0.,amp=.30,hue=.10,src=.35,chip=0,h=1.2,grain=1),
 '회벽':dict(L=[(700,170,80,.8),(1000,90,36,.6)],ang=None,amp=.13,hue=.08,src=.4,chip=14,h=.8),
 '기와':dict(L=[(800,150,60,.9),(1400,80,24,.8),(800,30,10,.7)],ang=1.57,amp=.34,hue=.16,src=.4,chip=24,h=1.0)}
def blur(a,r):
    f=np.fft.rfft2(a,axes=(0,1));y=np.fft.fftfreq(N)[:,None];x=np.fft.rfftfreq(N)[None];g=np.exp(-2*(np.pi*r)**2*(x*x+y*y));return np.fft.irfft2(f*(g if a.ndim==2 else g[...,None]),s=(N,N),axes=(0,1))
def field(R,r):
    a=blur(R.normal(size=(N,N)),r);return a/a.std()
def stamp(R,l,w,ang):
    """붓 자국: 끝이 풀리고 털 자국이 남는 타원"""
    s=int(max(l,w)*.75)+3;y,x=np.mgrid[-s:s+1,-s:s+1];u=(x*np.cos(ang)+y*np.sin(ang))/(l/2);v=(-x*np.sin(ang)+y*np.cos(ang))/(w/2);v=v+.18*np.sin(u*1.6+R.uniform(0,6))
    b=R.normal(size=64);br=np.interp(v*20,np.arange(-32,32),b);e=np.clip((1-(np.abs(u)**3+np.abs(v)**4))*3,0,1);return e*np.clip(.86+.2*br-.28*np.clip(u,0,1)*np.abs(br),0,1)
def paint(k,s):
    R=np.random.default_rng(len(k)*97+ord(k[0]));src=np.asarray(Image.open(D/f"{'돌' if k=='기와' else k}_색.jpg").convert('RGB').resize((N,N),Image.LANCZOS),float)/255
    g=src@[.3,.59,.11];g=(g-g.mean())/g.std();G=[blur(g,r) for r in(9,4,1.6)];flow=field(R,90)*1.1;big=field(R,120);tem=field(R,55)
    C=np.ones((N,N,3))*.5;H=np.zeros((N,N))
    for q,(n,l,w,al) in enumerate(s['L']):
        for i in range(n):
            x,y=R.integers(0,N,2);a=(flow[y,x]+R.normal(0,.35)) if s['ang'] is None else s['ang']+R.normal(0,.05 if s.get('grain') else .16)
            t=.5+s['amp']*.5*(np.tanh(s['src']*G[min(q,2)][y,x]*.8)+.35*big[y,x]+R.normal(0,.42));h=s['hue']*(.5*np.tanh(tem[y,x])+R.normal(0,.35));c=np.array([t*(1+h),t*(1+.15*h),t*(1-h)])
            m=stamp(R,l*R.uniform(.7,1.3),w*R.uniform(.7,1.3),a);S=m.shape[0];iy=(np.arange(S)+y-S//2)%N;ix=(np.arange(S)+x-S//2)%N;I=np.ix_(iy,ix);m=m*al;C[I]=C[I]*(1-m[...,None])+c*m[...,None];H[I]=H[I]*(1-m*.7)+m*.7*(m/al+R.uniform(-.3,.3)+(t-.5)*2)
    for i in range(s.get('chip',0)):   # 떨어져 나간 자리: 어두운 홈과 밝은 가장자리
        x,y=R.integers(0,N,2);r=R.uniform(5,20);S=61;yy,xx=np.mgrid[-30:31,-30:31];th=np.arctan2(yy,xx);d=np.hypot(xx,yy*R.uniform(1,1.8))/(r*(1+.25*np.sin(th*3+i)+.14*np.sin(th*5+2*i)));m=np.clip((1-d)*5,0,1);e=np.clip((1.25-d)*5,0,1)*(1-m);I=np.ix_((np.arange(S)+y)%N,(np.arange(S)+x)%N);C[I]=C[I]*(1-.26*m[...,None])+.10*e[...,None];H[I]-=m*1.4
    for i in range(s.get('peb',0)):   # 둥근 잔돌
        x,y=R.integers(0,N,2);r=R.uniform(3,10)*(1.6 if R.random()<.08 else 1);S=61;yy,xx=np.mgrid[-30:31,-30:31];d=np.hypot(xx,yy*R.uniform(1.1,1.6))/r;m=np.clip((1-d)*4,0,1);sh=np.clip((1.35-np.hypot(xx-r*.25,yy*1.3-r*.35)/r)*3,0,1)*(1-m);t=R.uniform(.5,.72);I=np.ix_((np.arange(S)+y)%N,(np.arange(S)+x)%N);C[I]=C[I]*(1-.28*sh[...,None]);C[I]=C[I]*(1-m[...,None])+m[...,None]*t*np.array([1.03,1,.96])*(1-.22*(yy/r).clip(-1,1)[...,None]);H[I]+=m*(1-d.clip(0,1)**2)*2.4
    if s.get('grain'):   # 나뭇결 홈과 옹이
        y,x=np.mgrid[0:N,0:N]/N;w=field(R,60)*.012;ln=sum(np.exp(-((((y+w+R.uniform(0,1)*0-R.random())%1)-.5)/.0022)**2)*np.clip(field(R,40)+.5,0,1) for _ in range(26));C*=(1-.34*ln.clip(0,1))[...,None];H-=ln*1.2
    if k=='전돌':H+=np.tanh(G[2]*1.2)*1.6
    C=np.clip(C/C.mean((0,1))*.5,0,1);hh=blur(H,1.3)*s['h']*3.2;dx=(np.roll(hh,-1,1)-np.roll(hh,1,1))/2;dy=(np.roll(hh,-1,0)-np.roll(hh,1,0))/2;n=np.stack([-dx,dy,np.ones_like(dx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray((C*255).astype('u1')).save(O/f'{k}_색.jpg',quality=93);Image.fromarray(((n*.5+.5)*255).astype('u1')).save(O/f'{k}_노말.jpg',quality=93);print(k)
for k in(sys.argv[1:] or SPEC):paint(k,SPEC[k])
