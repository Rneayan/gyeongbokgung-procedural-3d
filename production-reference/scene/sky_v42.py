"""네 시간대 하늘을 한 장씩 굽는다(4096×2048). 바탕은 블렌더의 대기 산란 하늘, 구름은 이미 있는 Poly Haven CC0 HDR에서 모양만 가져와 해 자리에 맞춰 다시 비춘다. 지평선 아래는 볕 받은 마당의 되비침.
실행: blender -b --factory-startup -P sky_v38.py -- 출력폴더"""
import bpy,sys,math,pathlib,time
import numpy as np
D=pathlib.Path(__file__).resolve().parent;OUT=pathlib.Path(sys.argv[-1]);sys.path.insert(0,str(D));HDR=D.parent/'텍스처/하늘/구름_4k.hdr';W,H=4096,2048;S=bpy.context.scene;w=S.world or bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N,L=w.node_tree.nodes,w.node_tree.links;N.clear();o=N.new('ShaderNodeOutputWorld');b=N.new('ShaderNodeBackground');L.new(b.outputs[0],o.inputs[0]);k=N.new('ShaderNodeTexSky');k.sky_type='MULTIPLE_SCATTERING';k.sun_disc=False;L.new(k.outputs[0],b.inputs[0])
for x in list(bpy.data.objects):bpy.data.objects.remove(x)
c=bpy.data.cameras.new('c');c.type='PANO';c.panorama_type='EQUIRECTANGULAR';q=bpy.data.objects.new('c',c);S.collection.objects.link(q);q.rotation_euler=(math.pi/2,0,-math.pi/2);S.camera=q
S.render.engine='CYCLES';S.cycles.samples=1;S.cycles.use_denoising=False;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1024,512,100;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_depth='32';S.view_settings.view_transform='Raw'
def load(p,ww,hh):
    i=bpy.data.images.load(str(p));i.colorspace_settings.name='Non-Color' if str(p).endswith('exr') else i.colorspace_settings.name;a=np.empty(i.size[0]*i.size[1]*4,'f');i.pixels.foreach_get(a);a=a.reshape(i.size[1],i.size[0],4)[...,:3];bpy.data.images.remove(i);return a
def up(a,s):   # 부드러운 확대(두 방향 선형)
    h,ww=a.shape[:2];y=np.clip((np.arange(H)+.5)/H*h-.5,0,h-1.001);x=((np.arange(W)+.5)/W*ww-.5)%ww;y0=y.astype(int);x0=x.astype(int);fy=(y-y0)[:,None,None].astype('f');fx=(x-x0)[None,:,None].astype('f');x1=(x0+1)%ww;t=a[y0][:,x0]*(1-fx)+a[y0][:,x1]*fx;u=a[y0+1][:,x0]*(1-fx)+a[y0+1][:,x1]*fx;return t*(1-fy)+u*fy
T={'아침':(1.12,19,2.6,1.5,(1.0,.76,.50),.60,.46,1.0),'점심':(-.62,50,1.4,1.,(1,.97,.93),.0,.40,.75),'노을':(-1.0,12,3.0,2.4,(1.0,.42,.17),2.0,.55,1.1),'저녁':(-1.16,-4.2,2.0,2.0,(.40,.33,.36),1.2,.55,.9)}
#  해 방위·높이, 에어로졸, 오존, 구름에 드는 해 색, 구름 돌리기(rad), 구름 양, 구름 밝기
hd=load(HDR,W,H);mxv=hd.max(2);mn=hd.min(2);sat=1-mn/np.maximum(mxv,1e-5);cloud=np.clip((.62-sat)/.36,0,1);cloud=cloud*cloud*(3-2*cloud);lum=np.clip(mxv,0,3.);v=(np.arange(H)+.5)/H*math.pi-math.pi/2;u=(np.arange(W)+.5)/W*2*math.pi-math.pi;cv,sv=np.cos(v)[:,None],np.sin(v)[:,None]
# 블렌더 환경 그림: u=0.5가 -Y... atan2(y,-x)
dirx=np.cos(v)[:,None]*np.cos(u)[None]*1.;diry=-np.cos(v)[:,None]*np.sin(u)[None];dirz=np.repeat(sv,W,1)
for n,(az,el,ae,oz,sc,rot,am,br) in T.items():
    e=math.radians(el);k.sun_elevation=e;sd=np.array((math.sin(az)*math.cos(e),-math.cos(az)*math.cos(e),math.sin(e)));k.sun_rotation=math.atan2(sd[0],sd[1]);k.aerosol_density=ae;k.ozone_density=oz;k.air_density=1.;f=OUT/f'_{n}.exr';S.render.filepath=str(f);bpy.ops.render.render(write_still=True);a=up(load(f,W,H),1);f.unlink()
    # 파노라마 렌더가 환경 그림과 같은 자리인지 해 쪽 밝기로 맞춰 본다
    d=dirx*sd[0]+diry*sd[1]+dirz*sd[2];g=np.where(d[H//2:H//2+500]>.93,a[H//2:H//2+500].mean(2),np.nan);bst=np.nanmean(g);print(n,'해 쪽/반대쪽 밝기',round(float(bst),4),round(float(np.nanmean(np.where(d[H//2:H//2+500]<-.6,a[H//2:H//2+500].mean(2),np.nan))),4),'평균',a[H//2:].mean((0,1)).round(4),flush=True)
    a=a/max(1e-6,a[H//2+200:].mean())*{'아침':.34,'점심':.42,'노을':.22,'저녁':.024}[n]
    if n=='저녁':m_=a.mean(2,keepdims=True);a=(m_+(a-m_)*.62)*np.array((.86,.95,1.12))+np.array((.0010,.0015,.0042));t=np.clip(1-np.clip(dirz,0,1)/.34,0,1)[...,None]**1.7*(.30+.70*np.clip(d*.5+.5,0,1)[...,None]);a=a*(1-t*.6)+np.array((.050,.022,.021))*t;t=np.clip(1-np.abs(dirz-.24)/.24,0,1)[...,None]*.6;a=a*(1-t)+a.mean(2,keepdims=True)*np.array((1.12,.78,1.55))*t
    if n=='노을':
        t=np.clip(1-np.clip(dirz,0,1)/.42,0,1)[...,None]**1.5*(.35+.65*np.clip(d*.5+.5,0,1)[...,None]);a=a*(1-t)+a.mean(2,keepdims=True)*np.array((1.95,.80,.26))*t;t=np.clip((dirz-.12)/.6,0,1)[...,None];a=a*(1-t*.30)*np.array((1.,1.,1.))+a*t*np.array((-.12,-.05,.10))
    k_={'노을':1.6,'아침':3.2}.get(n)
    if k_:m_=a.max(2,keepdims=True);a=a*np.where(m_>k_*.4,(k_*.4+(m_-k_*.4)/(1+(m_-k_*.4)/(k_*.6)))/np.maximum(m_,1e-6),1)
    s=int(rot/(2*math.pi)*W);C=np.roll(cloud,s,1)*am/.62;C=np.clip(C,0,1);l=np.roll(lum,s,1);l=l/np.percentile(l[C>.3],90);z=np.clip(dirz,0,1);C=C*np.clip(z/.05,0,1)
    fw=np.clip(d,0,1);lit={'아침':1.25,'점심':1.15,'노을':.62,'저녁':.050}[n]*br;amb=a[H//2+300:].mean((0,1));edge=C*(1-C)*4
    col=(np.array(sc)*(lit*(.34+.62*l[...,None]**1.6)*(.62+.55*np.clip(-d,0,1)[...,None]+.45*fw[...,None]**3+{'노을':.35,'아침':.6}.get(n,1.)*fw[...,None]**10))+amb*(.55+.55*l[...,None])+np.array(sc)*lit*edge[...,None]*fw[...,None]**4*1.4)
    if n=='노을':m_=col.mean(2,keepdims=True);col=(col*.35+m_*np.array((1.55,.80,.52))*.65)*1.25;C=C*.85
    if n in('노을','저녁'):   # 낮게 드는 빛: 구름 아랫면은 붉게, 높은 쪽은 식는다
        t=np.clip(z*2.2,0,1)[...,None];col=col*(1-t*.45)*(np.array((1.,.86,.72) if n=='노을' else (1.,.86,.92))*(1-t)+np.array((.95,.84,.98) if n=='노을' else (.92,.86,1.15))*t)
    a=a*(1-C[...,None])+col*C[...,None]
    if n=='저녁':   # 별
        r=np.random.default_rng(3);m=1500;vz=r.uniform(.12,1,m);uu=r.uniform(0,W,m).astype(int);yy=((np.arcsin(vz)/math.pi+.5)*H).astype(int);b_=r.pareto(2.2,m)*.05+.02
        for x,y,q_ in zip(uu,yy,b_):a[y,x]+=min(q_,.6)*(1-C[y,x])**2*np.array((.9,.95,1.1));a[y,(x+1)%W]+=min(q_,.6)*.4*(1-C[y,x])**2
    gr={'아침':(.200,.150,.102),'점심':(.34,.30,.235),'노을':(.125,.070,.040),'저녁':(.012,.012,.017)}[n];b0=np.clip(-dirz/.10,0,1)[...,None];hor=a[H//2+4:H//2+16].mean(0)[None];a=np.where(dirz[...,None]<0,hor*(1-b0)+np.array(gr)*b0,a)
    im=bpy.data.images.new('o',W,H,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([a,np.ones((H,W,1))],2).astype('f').ravel());p=OUT/f'하늘42_{n}.exr';st=S.render.image_settings;st.color_depth='16';st.exr_codec='DWAA';im.save_render(str(p),scene=S);st.color_depth='32';bpy.data.images.remove(im)
    pv=np.clip(a[::4,::4]*{'아침':1.6,'점심':1.3,'노을':2.,'저녁':9}[n],0,None);pv=pv/(1+pv*.6);ip=bpy.data.images.new('p',W//4,H//4);ip.pixels.foreach_set(np.concatenate([np.clip(pv,0,1)**(1/2.2),np.ones((H//4,W//4,1))],2).astype('f').ravel());ip.filepath_raw=str(OUT/f'_보기42_{n}.png');ip.file_format='PNG';ip.save();print('구움',p.name,p.stat().st_size//1000000,'MB',flush=True)
