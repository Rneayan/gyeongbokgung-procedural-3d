"""사진 지도(부위·깊이·노멀)에서 잡상 비율을 재고 SDF 부품 수치를 자동으로 맞춘다. 블렌더 없이 python3 + numpy + Pillow로 돈다.
  python3 japsang_fit.py check japsang_sdf2 대조.jpg   지금 조각과 지도를 비교(왼쪽부터 사진, 윤곽 차이, 지도 노멀, 조각 노멀, 깊이 차이)
  python3 japsang_fit.py tune 4                        japsang_sdf2.PR에서 시작해 맞춘 수치를 출력(약 25초)
순서: 지도를 사진 윤곽에 겹치기 → 받침 윗면 노멀로 카메라 각도 → 폭 27cm로 크기 → 3차원 좌표 → 수치 맞추기"""
import os,sys,json,time
import numpy as np
from unittest.mock import MagicMock
from PIL import Image,ImageFilter
sys.dont_write_bytecode=True;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
for q in('bpy','bmesh','mathutils','mathutils.noise','mathutils.bvhtree','mathutils.kdtree'):sys.modules.setdefault(q,MagicMock())   # 조각 수식에는 블렌더가 필요 없다
D=os.environ.get('JIDO',os.path.join(HERE,'..','참고','잡상 지도'));W,H=440,512
COL={'모자':(255,0,0),'얼굴':(255,255,0),'귀덮개':(255,128,0),'몸통':(0,255,0),'치마':(0,128,0),'왼팔':(0,255,255),'오른팔':(0,0,255),'왼손':(255,0,255),'오른손':(128,0,255),'왼다리':(255,128,192),'오른다리':(128,64,0),'받침':(128,128,128),'배경':(0,0,0)};K=list(COL)
# 지도 → 사진 맞춤값(가로·세로 배율, 이동): 윤곽 겹침이 가장 큰 자리를 찾아 얻었다
WARP={"부위": [2.26, 2.2594, -73.3875, -3.4], "깊이": [2.1878, 2.2606, -61.0687, -3.47], "노멀": [2.2567, 2.2572, -77.3531, -2.34]}
T=np.radians(18.7)      # 받침 윗면 노멀에서 잰 내려다보는 각도
s=27/276;g=.1525        # 1픽셀, 깊이 1단계의 cm
X0,Y0,VS=225.5,478.,37/38.3;CF,W0=-7.2361,-33.1293;U=.02
def warp(n,rs):a,b,c,d=WARP[n];return np.asarray(Image.open(os.path.join(D,n+'.png')).convert('RGB').transform((W,H),Image.AFFINE,(a,0,c,0,b,d),rs)).astype(float)
N_=warp('노멀',Image.BILINEAR)/255*2-1;Nt=np.stack([-N_[...,0],N_[...,1],N_[...,2]],-1);Nt/=np.linalg.norm(Nt,axis=2,keepdims=True)+1e-6
L=np.argmin(((warp('부위',Image.NEAREST)[:,:,None]-np.array(list(COL.values())))**2).sum(-1),-1);Zt=warp('깊이',Image.BILINEAR).mean(2);SIL=L!=12
def rays(b,step,n=170,top=.46,bot=-.24):
    """사진과 같은 각도에서 본 겉면: 닿았는지, 깊이(cm), 가장 가까이 지나간 거리(cm)"""
    yy,xx=np.mgrid[60:492:step,80:376:step].astype(int);u=(xx-X0)*s*U;v=((Y0-yy)*s*VS+CF*np.sin(T))*U;ws=np.linspace(top,bot,n);F=-v[...,None]*np.sin(T)+ws*np.cos(T);Z=v[...,None]*np.cos(T)+ws*np.sin(T);P=np.stack([np.repeat(u[...,None],n,-1),-F,Z],-1);lo,hi=b.lo,b.lo+b.h*(b.n-1)
    d=np.stack([np.where(((p>=lo)&(p<=hi)).all(-1),b.at(b.D,np.clip(p,lo,hi)),.2) for p in P]);m=d.min(-1);h=m<0;k=np.maximum((d<0).argmax(-1),1);i=np.indices(k.shape);a,c=d[i[0],i[1],k-1],d[i[0],i[1],k];w=ws[k-1]+(ws[k]-ws[k-1])*np.clip(a/(a-c+1e-9),0,1);return yy,xx,h,w/U,m/U,(u,v,w)
def target(y,x):return Zt[y,x]*g+W0-CF*np.cos(T)
def check(mod,out):
    M=__import__(mod);b=M.daedang(.003);y,x,h,w,_,(u,v,q)=rays(b,1);t=SIL[y,x];m=h&t&(Zt[y,x]>100);e=np.where(m,w-target(y,x),0);f=lambda a,c,r:b.at(b.D,np.stack([a,-(-c*np.sin(T)+r*np.cos(T)),c*np.cos(T)+r*np.sin(T)],-1));k=b.h;n=np.stack([f(u+k,v,q)-f(u-k,v,q),f(u,v+k,q)-f(u,v-k,q),f(u,v,q+k)-f(u,v,q-k)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    print('윤곽 겹침 %.1f%%  깊이 차이 평균 %.2f cm  면 기울기 차이 중앙 %.1f도'%(100*(h&t).sum()/(h|t).sum(),np.abs(e[m]).mean(),np.median(np.degrees(np.arccos(np.clip((n*Nt[y,x]).sum(-1),-1,1)))[m])))
    for i,r in enumerate(K[:-1]):mm=m&(L[y,x]==i);print(' ',r,'%.2f cm'%np.abs(e[mm]).mean())
    P=lambda a:np.clip(a,0,255).astype('uint8');en=lambda a,mm:P(np.stack([(1-a[...,0])/2,(1+a[...,1])/2,(1+a[...,2])/2],-1)*255*mm[...,None]);r=np.clip(e/4,-1,1);c=np.zeros(h.shape+(3,));c[h&t]=90;c[h&~t]=(255,70,60);c[~h&t]=(60,140,255)
    Image.fromarray(np.concatenate([np.asarray(Image.open(os.path.join(D,'원본.jpg')).convert('RGB'))[60:492,80:376],P(c),en(Nt[y,x],t),en(n,h),P(np.stack([128+127*r,128-90*abs(r),128-127*r],-1)*m[...,None])],1)).save(out,quality=92)
import japsang_sdf2 as M
def flat(R):return np.concatenate([np.ravel(np.asarray(v,float)) for v in R.values()])
def back(x):
    o={};i=0
    for k,v in M.PR.items():a=np.asarray(v,float);q=x[i:i+a.size].reshape(a.shape);i+=a.size;o[k]=float(q) if a.ndim==0 else ([tuple(r) for r in q] if a.ndim==2 else tuple(q))
    return o
INN=np.asarray(Image.fromarray((SIL*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
def res(x):
    b=M.daedang(.009,R=back(x),fine=False);y,x_,h,w,m,_=rays(b,4,100);t=SIL[y,x_];e=np.where(h&INN[y,x_],np.clip(w-target(y,x_)+.16,-1.5,1.5),0);o=np.where(t&~h,np.clip(m,0,1),0)+np.where(~t&h,np.clip(m,-1,0),0);return np.r_[e.ravel()*.6,o.ravel()*3.]   # .16: 나중에 붙일 옷 주름 몫
def step(a):x,i,h=a;x=x.copy();x[i]+=h;return res(x)
def tune(it):
    from multiprocessing import Pool
    x0=flat(M.PR);x=x0.copy();n=len(x);nm=[k for k,v in M.PR.items() for _ in np.ravel(np.asarray(v,float))];h=np.array([.05 if '납작' in k else .25 for k in nm]);r=res(x);lam=6.;print('수치',n,'개, 처음 차이 %.1f'%(r@r))
    with Pool(6) as p:
        for q in range(it):
            J=(np.stack(p.map(step,[(x,i,h[i]) for i in range(n)],chunksize=4),1)-r[:,None])/h;G=J.T@J;gr=J.T@r+1.5*(x-x0);C=[x-np.linalg.solve(G+(l+1.5)*np.eye(n),gr) for l in(lam*.2,lam,lam*5,lam*25,lam*100)]
            for c in C:c[h==.05]=np.clip(c[h==.05],.6,1)
            R=p.map(res,C);k=int(np.argmin([a@a for a in R]))
            if R[k]@R[k]>=r@r:break
            x,r=C[k],R[k];lam*=(.2,1,5,25,100)[k]**.7;print('판',q+1,'차이 %.1f'%(r@r),flush=True)
    for k,v in back(np.round(x,2)).items():print(' %s=%s,'%(k,json.dumps(v).replace('[','(').replace(']',')') if np.ndim(v)<2 else '['+','.join(str(tuple(map(float,q))) for q in v)+']'))
if __name__=='__main__':
    if len(sys.argv)<3:print(__doc__)
    elif sys.argv[1]=='check':check(sys.argv[2],sys.argv[3])
    elif sys.argv[1]=='tune':tune(int(sys.argv[2]))
