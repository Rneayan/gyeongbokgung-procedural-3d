"""밤하늘과 노을 구름의 오려 붙인 듯한 가장자리를 푼다. 하늘42_○○.exr을 읽어 하늘48_○○.exr로 새로 저장한다(원본은 그대로).
실행: T=저녁 blender -b --factory-startup -P sky_v48.py   (T=노을도 같은 방법)"""
import bpy,pathlib,math,os
import numpy as np
P=pathlib.Path(__file__).resolve().parent.parent/'텍스처'/'실사';T=os.environ.get('T','저녁');out=P/f'하늘48_{T}.exr';q0=dict(저녁=1.,노을=.55)[T]   # q0: 푸는 정도
i=bpy.data.images.load(str(P/f'하늘42_{T}.exr'));W,H=i.size;a=np.empty(W*H*4,'f');i.pixels.foreach_get(a);a=a.reshape(H,W,4)[...,:3].copy()
fy=np.fft.fftfreq(H)[:,None];fx=np.fft.rfftfreq(W)[None]
def G(x,s):   # 둥근 흐림. 가로는 한 바퀴 이어진다
    k=np.exp(-2*(math.pi*s)**2*(fx*fx+fy*fy));f=lambda c:np.fft.irfft2(np.fft.rfft2(c)*k,s=(H,W)).astype('f');return f(x) if x.ndim==2 else np.stack([f(x[...,c]) for c in range(x.shape[2])],2)
def noise(seed,s):n=G(np.random.default_rng(seed).normal(size=(H,W)).astype('f'),s);return n/n.std()
b=G(a,2.);st=np.where((a.max(2)>1.6*b.max(2)+.003)[...,None],a-b,0);a0=a-st   # 별은 따로 떼어 두었다가 다시 얹는다
m=.60*G(a0,15.*q0)+.40*G(a0,6.*q0)
Y,X=np.mgrid[0:H,0:W].astype('f');dx=15*noise(1,26.)+6*noise(2,9.)+2.4*noise(5,3.5);dy=9*noise(3,26.)+4*noise(4,9.)+1.6*noise(6,3.5);x=(X+dx*q0)%W;y=np.clip(Y+dy*q0,0,H-1.001);x0=x.astype(int);y0=y.astype(int);u=(x-x0)[...,None];v=(y-y0)[...,None];x1=(x0+1)%W
w=(m[y0,x0%W]*(1-u)+m[y0,x1]*u)*(1-v)+(m[y0+1,x0%W]*(1-u)+m[y0+1,x1]*u)*v
cl=np.clip(np.abs(G(a0.sum(2),6.)-G(a0.sum(2),40.))/(G(a0.sum(2),40.)+1e-5)*5,0,1);w*=(1+cl*(.030*noise(7,5.)+.025*noise(8,14.)))[...,None]
el=(np.arange(H)+.5)/H*180-90;t=np.clip((el-1.5)/3.5,0,1)[:,None,None];o=a*(1-t)+(w+st*1.0)*t;o=np.clip(o,0,None).astype('f')
im=bpy.data.images.new('o',W,H,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([o,np.ones((H,W,1),'f')],2).ravel());S=bpy.context.scene;q=S.render.image_settings;q.file_format='OPEN_EXR';q.color_depth='16';q.exr_codec='DWAA';im.save_render(str(out),scene=S);print('구움',out.name,out.stat().st_size,'별',int((st.max(2)>0).sum()),'평균',a[H//2:].mean((0,1)),o[H//2:].mean((0,1)))
if os.environ.get('SEE'):
    z=np.concatenate([a[H//2:H//2+700,:1800],o[H//2:H//2+700,:1800]],0)*dict(저녁=14,노을=2)[T];z=np.clip(z/(1+z*.5),0,1)**(1/2.2);h_,w_=z.shape[:2];p=bpy.data.images.new('p',w_,h_);p.pixels.foreach_set(np.concatenate([z,np.ones((h_,w_,1))],2).astype('f').ravel());p.filepath_raw=os.environ['SEE'];p.file_format='PNG';p.save()
