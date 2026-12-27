"""경복궁 산책 PV v03(아리랑, 96컷) 촬영. 세트는 읽기만 하고 저장하지 않는다. 설정은 pv_설정_v03.py.
실행: blender -b 경복궁_세트_v50.blend -P pv_촬영_v03.py -- 결과폴더 방식(still|check|flow|prev|anim) 크기% 샘플(0=컷별 설정) 0 1 [컷 이름…]
prev는 움직임만 보는 저화질, anim은 본 촬영(EXR). 이미 있는 프레임은 건너뛴다. 끊기면 같은 명령을 다시 친다. BLUR=0이면 움직임 잔상 없이 찍는다"""
import bpy,sys,math,json,time,pathlib,re,os
import numpy as np
from mathutils import Vector,Matrix,Euler
D=pathlib.Path(__file__).resolve().parent;SET=D.parent/'scene';sys.path[:0]=[str(D),str(SET)]
import real_v38 as V,silsigan_v38 as R,pv_설정_v03 as C
a=sys.argv[sys.argv.index('--')+1:];O=pathlib.Path(a[0]);MODE=a[1];PCT,SMP,I,NN=map(int,a[2:6]);ONLY=a[6:]
TL={c['id']:c for c in C.CUTS if c['id']!='-'};O.mkdir(parents=True,exist_ok=True);json.dump(dict(shots=[c for c in C.CUTS],frames=C.END),open(O/'timeline.json','w'),ensure_ascii=False);[(O/k).mkdir(exist_ok=True) for k in('still','fr')];sc=bpy.context.scene;MS=bpy.data.materials;TAU=math.tau
# 그림 파일이 하나라도 안 보이면 멈춘다(세트 파일을 다른 폴더로 옮기면 텍스처가 끊겨 분홍색으로 나온다)
NOIMG=sorted({i.name for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file and i.filepath and not os.path.exists(bpy.path.abspath(i.filepath,library=i.library))})
if NOIMG:print('그림 파일 없음',len(NOIMG),NOIMG[:5],flush=True);os._exit(3)
def setup():
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    r=sc.render;r.engine='CYCLES';c=sc.cycles;c.device='GPU';c.samples=SMP or 128;c.use_adaptive_sampling=True;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.transparent_max_bounces=8;c.sample_clamp_indirect=4;c.sample_clamp_direct=12;c.use_animated_seed=True
    r.resolution_x,r.resolution_y,r.resolution_percentage=C.W,C.H,PCT;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=15;r.use_persistent_data=True
    c.denoising_use_gpu=True;c.denoising_prefilter='ACCURATE'
    cd=bpy.data.cameras.new('PV');cd.clip_start=.03;cd.clip_end=20000;cd.sensor_fit='HORIZONTAL';o=bpy.data.objects.new('PV',cd);sc.collection.objects.link(o);sc.camera=o;return o
# ── 바람과 물결 ──────────────────────────────────────────
def gust(t,x=0.,y=0.):return .55+.45*np.sin(.43*t+.021*x+.017*y)*np.sin(.19*t+.8+.011*y)
def water():return [(MS[n].node_tree.nodes['물결'].outputs[0],1.) for n in('Water','연못 반사')]
class Leafy:   # 여러 그루가 함께 쓰는 나무·꽃 메시: 잎과 가지 끝만 떨린다
    def __init__(s,me,amp):
        s.me=me;n=len(me.vertices);c=np.empty(n*3,'f');me.vertices.foreach_get('co',c);s.c=c.reshape(-1,3);r=np.hypot(s.c[:,0],s.c[:,1]);h=np.ptp(s.c[:,2])+1e-6;s.w=(amp*np.clip(r/max(r.max(),1e-6)*1.6,0,1)*np.clip((s.c[:,2]-s.c[:,2].min())/h*1.5,0,1))[:,None];k=5.5/max(1.,h/6);s.p=[s.c@np.array(v,'f')*k for v in((1,.6,.3),(-.5,1,.7),(.4,-.7,1))]
    def at(s,t):
        g=gust(t);o=np.stack([np.sin(5.1*t+s.p[0])+.5*np.sin(8.3*t+s.p[1]),np.sin(4.3*t+s.p[1]),.7*np.sin(6.2*t+s.p[2])],1)*s.w*(.35+.75*g);s.me.vertices.foreach_set('co',(s.c+o).astype('f').ravel());s.me.update()
class Hang:   # 한 덩어리로 합친 등: 등마다 걸린 자리를 축으로 흔들린다
    def __init__(s,o,cam,R=32):
        s.me=o.data;n=len(s.me.vertices);c=np.empty(n*3,'f');s.me.vertices.foreach_get('co',c);s.c=c.reshape(-1,3);M=np.array(o.matrix_world);w=s.c@M[:3,:3].T+M[:3,3];left=np.hypot(w[:,0]-cam[0],w[:,1]-cam[1])<R;s.G=[]
        while left.any() and len(s.G)<60:
            i=np.flatnonzero(left)[0];q=w[i,:2]
            for _ in range(3):k=left&(np.hypot(w[:,0]-q[0],w[:,1]-q[1])<.62);q=(w[k,:2].min(0)+w[k,:2].max(0))/2
            j=np.flatnonzero(k);left[j]=False
            if len(j)>30:p=s.c[j];s.G.append((j,np.array([(p[:,0].min()+p[:,0].max())/2,(p[:,1].min()+p[:,1].max())/2,p[:,2].max()]),q))
    def at(s,t):
        c=s.c.copy()
        for j,p,q in s.G:
            f=q[0]*1.7+q[1]*2.3;g=gust(t,*q);x=.095*g*(math.sin(2.1*t+f)+.35*math.sin(3.7*t+f*2))+.035*g;y=.055*g*math.sin(1.8*t+f*1.3);d=c[j]-p;c[j]=p+np.stack([d[:,0]-x*d[:,2],d[:,1]-y*d[:,2],d[:,2]+x*d[:,0]+y*d[:,1]],1)
        s.me.vertices.foreach_set('co',c.astype('f').ravel());s.me.update()
class Round:   # 가까이 찍는 잡상: 각진 조각들을 한 덩어리로 녹여 손으로 빚은 듯 둥글게 다듬는다. 컷이 끝나면 되돌린다
    def __init__(s,name,p0,R,vox=.014,it=7):
        o=bpy.data.objects[name];s.me=me=o.data;n=len(me.vertices);c=np.empty(n*3,'f');me.vertices.foreach_get('co',c);s.c=c.reshape(-1,3);M=np.array(o.matrix_world);w=s.c@M[:3,:3].T+M[:3,3];e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);on=np.linalg.norm(w-np.array(p0),axis=1)<R;e=e[on[e].any(1)];lab=np.arange(n)
        for _ in range(300):
            m=np.minimum(lab[e[:,0]],lab[e[:,1]]);q=lab.copy();np.minimum.at(q,e[:,0],m);np.minimum.at(q,e[:,1],m)
            if (q==lab).all():break
            lab=q
        keep=np.zeros(n,bool)
        for l in np.unique(lab[on]):
            j=np.flatnonzero(lab==l);d=np.ptp(w[j],axis=0)
            if len(j)>7 and d.max()<.75 and d.min()>.02 and on[j].all():keep[j]=True
        s.keep=keep;ix=np.cumsum(keep)-1;F=[p for p in me.polygons if keep[p.vertices[0]]];nm=bpy.data.meshes.new('PV 잡상');nm.from_pydata(s.c[keep].tolist(),[],[tuple(int(ix[v]) for v in p.vertices) for p in F]);ob=bpy.data.objects.new('PV 잡상',nm);sc.collection.objects.link(ob);ob.matrix_world=o.matrix_world.copy();a=ob.modifiers.new('녹임','REMESH');a.mode='VOXEL';a.voxel_size=vox;a.use_smooth_shade=True;b=ob.modifiers.new('다듬기','SMOOTH');b.factor=.5;b.iterations=it
        bpy.context.view_layer.update();fm=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear();ob.data=fm;fm.materials.clear();fm.materials.append(s.clay())
        z=s.c.copy();z[keep]=z[keep].mean(0)-(0,0,60);me.vertices.foreach_set('co',z.ravel());me.update();s.o=ob;print('   잡상',int(keep.sum()),'점 →',len(fm.vertices),flush=True)
    def clay(s):   # 구운 흙빛 기와 재질. 얼룩은 옅게, 표면은 손자국만큼만 울퉁불퉁하게
        m=MS.get('PV 잡상 기와')
        if m:return m
        m=MS.new('PV 잡상 기와');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;p=N['Principled BSDF'];p.inputs['Roughness'].default_value=.78;p.inputs['Specular IOR Level'].default_value=.3;g=N.new('ShaderNodeNewGeometry');z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=7;z.inputs['Detail'].default_value=5;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[0].color=(.150,.150,.160,1);r.color_ramp.elements[1].position=.70;r.color_ramp.elements[1].color=(.330,.305,.275,1);q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=26;q.inputs['Detail'].default_value=3;b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.012
        for a,c in((g.outputs['Position'],z.inputs['Vector']),(g.outputs['Position'],q.inputs['Vector']),(z.outputs[0],r.inputs[0]),(r.outputs[0],p.inputs['Base Color']),(q.outputs[0],b.inputs['Height']),(b.outputs[0],p.inputs['Normal'])):K.new(a,c)
        return m
    def undo(s):s.me.vertices.foreach_set('co',s.c.ravel());s.me.update();bpy.data.objects.remove(s.o)
class Script:   # 글씨 천: 획만 흉내 낸 막대를 걷어내고 진짜 글귀를 세로로 쓴다. 천의 점들에 매어 두어 천과 똑같이 움직인다
    def __init__(s,o,c,lab):
        s.ok=False;T=[];ids,cnt=np.unique(lab,return_counts=True);order=np.argsort(lab,kind='stable');cut=np.split(order,np.cumsum(cnt)[:-1]);lo=np.array([c[j].min(0) for j in cut]);hi=np.array([c[j].max(0) for j in cut]);d=np.sort(hi-lo,axis=1)
        bar=(d[:,2]<.12)&(d[:,1]<.03)&(cnt<=16);sheet=[i for i in np.flatnonzero((cnt==45)&(hi[:,2]-lo[:,2]>.9))]
        for i in sheet:
            k=np.flatnonzero(bar&((lo>=lo[i]-.04)&(hi<=hi[i]+.04)).all(1))
            if (hi[k,2]-lo[k,2]<.02).sum()>16:T.append((cut[i],np.concatenate([cut[x] for x in k])))
        if not T:return
        F=bpy.data.fonts.get('Gungsuh') or bpy.data.fonts.load(str(D/'글꼴/Gungsuh-Regular.ttf'));V=[];P=[];s.I=[];s.W=[];s.N=[]
        for n,(j,k) in enumerate(T):
            c[k]=c[j].mean(0)+(0,0,(c[j][:,2].max()-c[j][:,2].mean())+.002)   # 가로획이 많은 천만 글씨다(난초·매화는 그대로). 막대는 위쪽 가름대 속에 접어 넣는다
            g=c[j].reshape(9,5,3);du=g[0,4]-g[0,0];wd=np.linalg.norm(du);h=g[0,0,2]-g[8,0,2];nr=np.cross(du/wd,(0,0,1.))
            for e in(-1,1):   # 앞뒤 어느 쪽에서 봐도 바로 읽히게 양면에 쓴다
                for q,line in enumerate(C.SCRIPT[n%len(C.SCRIPT)]):
                    y=.09*h
                    for w in line:
                        if w==' ':y+=.030;continue
                        cu=bpy.data.curves.new('글','FONT');cu.body=w;cu.font=F;cu.size=.108;cu.resolution_u=4;cu.offset=.0016;ob=bpy.data.objects.new('글',cu);sc.collection.objects.link(ob);bpy.context.view_layer.update();me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=np.array([x.co[:2] for x in me.vertices]).reshape(-1,2);f=[tuple(x.vertices) for x in me.polygons];bpy.data.objects.remove(ob)
                        if not len(v):continue
                        x=v[:,0]-(v[:,0].min()+v[:,0].max())/2+(1-q)*.128;z=y+(v[:,1].max()-v[:,1]);y+=np.ptp(v[:,1])+.011
                        u=np.clip(.5+e*x/wd,0,1)*4;vv=np.clip(z/h,0,1)*8;a=np.minimum(u.astype(int),3);b=np.minimum(vv.astype(int),7);fu,fv=u-a,vv-b;m=sum(len(x) for x in s.I);s.I.append(j[np.stack([b*5+a,b*5+a+1,b*5+a+5,b*5+a+6],1)]);s.W.append(np.stack([(1-fu)*(1-fv),fu*(1-fv),(1-fu)*fv,fu*fv],1));s.N.append(np.repeat((nr*e*.005)[None],len(v),0));P+=[tuple(m+i for i in y_) for y_ in f]
        s.I,s.W,s.N=map(np.concatenate,(s.I,s.W,s.N));s.me=bpy.data.meshes.new('PV 글씨');s.me.from_pydata(s.of(c).tolist(),[],P);m=MS.new('PV 먹');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.018,.015,.013,1);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0;s.me.materials.append(m);w=bpy.data.objects.new('PV 글씨',s.me);sc.collection.objects.link(w);w.matrix_world=o.matrix_world.copy();s.o=w;s.ok=True;print('   글씨',o.name,len(T),'장',len(s.I))
    def of(s,c):return (c[s.I]*s.W[:,:,None]).sum(1)+s.N
class Cloth:   # 걸어 둔 비단: 위는 묶이고 아래로 갈수록 크게 날린다
    def __init__(s,o):
        s.me=me=o.data;n=len(me.vertices);c=np.empty(n*3,'f');me.vertices.foreach_get('co',c);s.c=c.reshape(-1,3);lab=np.arange(n);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
        for _ in range(400):
            m=np.minimum(lab[e[:,0]],lab[e[:,1]]);new=lab.copy();np.minimum.at(new,e[:,0],m);np.minimum.at(new,e[:,1],m)
            if (new==lab).all():break
            lab=new
        s.S=Script(o,s.c,lab) if '책과 서화' in o.name else None
        k=me.materials.find('깃발 비단');vs=set(range(n)) if k<0 else set()   # 깃발 재질이 없으면(널어 둔 비단, 글씨 천) 모양만 보고 천을 고른다
        for p in me.polygons:
            if p.material_index==k:vs.update(p.vertices)
        s.G=[];
        for l in np.unique(lab[list(vs)]) if vs else []:
            j=np.flatnonzero(lab==l);p=s.c[j];d=np.ptp(p,axis=0)
            if d[2]>.7 and min(d[0],d[1])<.35*max(d[0],d[1])+.1 and max(d[0],d[1])<4 and (k>=0 or max(d[0],d[1])>.25):
                if k<0:q=np.array([.04,.04,.005]);j=np.flatnonzero(((s.c>=p.min(0)-q)&(s.c<=p.max(0)+q)).all(1))   # 천에 붙은 그림과 글씨도 함께 움직인다
                ax=0 if d[0]>d[1] else 1;pole=None
                if '의장기' in o.name:   # 깃발: 깃대에 붙은 쪽은 멈추고 바깥으로 갈수록 물결친다
                    r=np.ones(n,bool);r[j]=False;q=s.c[r];q=q[q[:,2]>p[:,2].max()-.02] if r.any() else q;m=q[:,ax].mean() if len(q) else p[:,ax].min();pole=p[:,ax].min() if abs(m-p[:,ax].min())<abs(m-p[:,ax].max()) else p[:,ax].max()
                s.G.append((j,p[:,2].max(),d[2],ax,len(s.G)*1.9+float(o.matrix_world.translation.x+o.matrix_world.translation.y)*.37*(pole is not None),pole,d[ax]))
        s.L=[None]*len(s.G)   # 천 앞뒤의 나무 다리: 높이마다 부딪히기 전까지만 부풀게 한다
        if k<0 and s.G:
            Q=[]
            for b in bpy.data.objects:   # 같은 뜰의 나무 살림(걸대 다리)
                if b.type=='MESH' and '나무 살림' in b.name and b.name.split(' ')[0]==o.name.split(' ')[0]:
                    m=b.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=np.array(o.matrix_world.inverted()@b.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];q=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',q);q=q.reshape(-1,2);w=np.linspace(0,1,40)[None,:,None];Q.append((v[q[:,0]][:,None]*(1-w)+v[q[:,1]][:,None]*w).reshape(-1,3));print('   걸대',b.name,len(v))
            Q=np.concatenate(Q) if Q else np.zeros((1,3))
            for i,(j,z,h,ax,_,_,_) in enumerate(s.G):
                p=s.c[j];y0=np.median(p[:,1-ax]);u=(z-Q[:,2])/h;dy=Q[:,1-ax]-y0;ok=(Q[:,ax]>p[:,ax].min()+.03)&(Q[:,ax]<p[:,ax].max()-.03)&(u>.14)&(u<1.02)&(np.abs(dy)<1.2);hi=np.full(24,9.);lo=np.full(24,-9.);b=np.clip(u*24,0,23).astype(int)
                np.minimum.at(hi,b[ok&(dy>0)],dy[ok&(dy>0)]);np.maximum.at(lo,b[ok&(dy<0)],dy[ok&(dy<0)]);th=np.abs(p[:,1-ax]-y0).max()
                if ok.any():X=(np.arange(24)+.5)/24;f=lambda v,bad:np.interp(X,X[np.abs(v)<8],v[np.abs(v)<8]) if (np.abs(v)<8).any() else np.full(24,bad);s.L[i]=(X,np.minimum(f(lo,-9.)+th+.03,-.02),np.maximum(f(hi,9.)-th-.03,.02));print('   다리',i,round(float(th),3),[round(float(v),2) for v in s.L[i][1][[4,12,23]]],[round(float(v),2) for v in s.L[i][2][[4,12,23]]])
        print('   천',o.name,len(s.G),[(len(g[0]),round(float(g[2]),2),len(np.unique(np.round(s.c[g[0],2],2)))) for g in s.G[:6]],flush=True)
    def at(s,t):
        c=s.c.copy()
        for (j,z,h,ax,ph,pole,wd),lim in zip(s.G,s.L):
            p=s.c[j]
            if pole is not None:
                v=np.abs(p[:,ax]-pole)/wd;g=.55+.55*gust(t,ph);w=np.clip((z-p[:,2])/h,0,1);a=v**1.1*wd*g*(.17*np.sin(4.6*t-4.2*v+ph+.9*w)+.06*np.sin(8.1*t-8.5*v+1.7*ph));c[j,1-ax]+=a;c[j,2]+=-.10*wd*v**1.6*(1.15-g)+.035*wd*v*np.sin(3.9*t-3.5*v+ph);c[j,ax]+=(pole-p[:,ax])*.07*g*v;continue
            u=np.clip((z-p[:,2])/h,0,1);f=p[:,ax]*2.2+ph;g=.35+.75*gust(t,*p[0,:2]);a=u**1.3*h*(.11*g+.13*g*np.sin(2.3*t+f-1.9*u)+.045*g*np.sin(5.2*t+2.3*f-4.5*u))
            if lim:hi=np.interp(u,lim[0],lim[2]);lo=np.interp(u,lim[0],lim[1]);a=np.where(a>0,hi*np.tanh(a/hi),lo*np.tanh(a/lo))
            c[j,1-ax]+=a;c[j,2]+=.18*np.abs(a)*u
        if s.S and s.S.ok:s.S.me.vertices.foreach_set('co',s.S.of(c).astype('f').ravel());s.S.me.update()
        s.me.vertices.foreach_set('co',c.astype('f').ravel());s.me.update()
def leaves(n=90):
    m=MS.new('PV 낙엽');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;p=N['Principled BSDF'];oi=N.new('ShaderNodeAttribute');oi.attribute_name='색';K.new(oi.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.55;p.inputs['Transmission Weight'].default_value=0;K.new(oi.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.12
    rs=np.random.default_rng(7);v=[];f=[];col=[];import ip_v45 as IP;T,TF=IP.LEAF['느티'];nv=len(T);base=np.stack([T[:,1]*.30,T[:,0]-.5,T[:,2]*.5],1)*1.15
    for i in range(n):v+=[(0,0,-50)]*nv;f+=[[nv*i+k for k in q] for q in TF];c=[(.95,.62,.10,1),(.92,.48,.09,1),(.80,.30,.09,1),(.62,.58,.16,1)][rs.integers(4)];col+=[c]*nv
    me=bpy.data.meshes.new('PV 낙엽');me.from_pydata(v,[],f);A=me.attributes.new('색','FLOAT_COLOR','POINT');A.data.foreach_set('color',np.array(col,'f').ravel());me.materials.append(m);o=bpy.data.objects.new('PV 낙엽',me);sc.collection.objects.link(o);R=rs.random((n,8))
    def at(t,cam,on):
        o.hide_render=not on
        if not on:return
        M=cam.matrix_world;x=np.array(M.col[0][:3]);y=-np.array(M.col[2][:3]);y[2]=0;y/=np.linalg.norm(y);pos=at.p0;out=np.empty((n,nv,3))
        for i in range(n):
            r=R[i];z=5.6-((r[0]*6+t*(.55+.35*r[1]))%6.);dx=(r[2]-.5)*13+.9*t%1*0+.5*math.sin(1.3*t+r[3]*9)+.35*t*(.5+r[4]);dx=(dx+7)%14-7;q=pos+x*dx+y*(1.8+r[5]*13)+np.array([0,0,z-pos[2]+at.g]);e=Euler((2.2*t*(.5+r[6])+r[3]*6,1.7*t*(.4+r[4])+r[6]*6,r[7]*6+t));out[i]=(base*(.075+.045*r[7]))@np.array(e.to_matrix()).T+q
        me.vertices.foreach_set('co',out.astype('f').ravel());me.update()
    return at
def ray(cam,uv=(0,0)):
    dg=bpy.context.evaluated_depsgraph_get();M=cam.matrix_world;L=[]
    for u,v in((uv[0]+x*k,uv[1]+y*k) for k in((.6/cam.data.lens),) for x,y in((0,0),(1,0),(-1,0),(0,1),(0,-1))):
        d=(M.to_3x3()@Vector((u,v+cam.data.shift_y*36/cam.data.lens,-1))).normalized();h,p,*_=sc.ray_cast(dg,M.translation+d*.05,d);L+=[(p-M.translation).length] if h else []
    return sorted(L)[len(L)//2] if L else 200.
CAM=setup()
EXT='exr' if MODE in('anim','mix') and getattr(C,'EXR',False) and os.environ.get('EXR')!='0' else 'png'
if EXT=='exr':   # 밝은 값이 잘리지 않은 선형 그림으로 저장한다. 번짐·노출·톤은 후반(pv_디퓨전_v02.py)에서 입힌다
    im=sc.render.image_settings;im.file_format='OPEN_EXR';im.color_mode='RGB';im.color_depth='16';im.exr_codec='ZIP';sc.render.use_compositing=False
if MODE=='prev':   # 움직임만 보는 가벼운 미리보기: EEVEE, 낮은 해상도, 한 장 걸러 한 장
    sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=SMP or 8;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88;C.Q=1.
R.T_=R.prep();WL=water();fall=leaves();B0={c.name.split('_')[0]:c for c in bpy.data.objects if c.type=='CAMERA' and '_' in c.name}
for n,(g,v,d,f) in {'230':((21.45,278,4.53),(1,-.62,.10),2.15,48),'233':((-26.9,256.1,1.85),(-.55,-1,.15),3.6,45),'230r':((21.45,278,4.53),(1,-.62,-.02),2.15,70)}.items():
    if n not in B0:v=Vector(v).normalized();c=bpy.data.objects.new(n+'_추가',bpy.data.cameras.new(n));sc.collection.objects.link(c);c.location=Vector(g)+v*d;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();B0[n]=c
bpy.context.view_layer.update()
PLANT=re.compile(r'나무|소나무|느티|떨기|꽃 |꽃창포|대숲|파초|은행|단풍|모란|버들|연꽃');OBJ=[o for o in bpy.data.objects if o.type=='MESH'];POS=np.array([o.matrix_world.translation[:] for o in OBJ])
# ── 하루의 빛: 네 기본 하늘을 시각에 맞춰 섞고, 해와 등불 값을 이어서 바꾼다 ──
SKY={};_set=V.settime
def SETTIME(h):
    w=C.비율(h);nm='하루 '+' '.join(f'{v:.2f}' for v in w);f=f'하늘42_{nm}.exr'
    if f not in bpy.data.images:
        px=0
        for v,k in zip(w,('아침','점심','노을','저녁')):
            if v>0:
                if k not in SKY:im=bpy.data.images.get(f'하늘42_{k}.exr') or bpy.data.images.load(str(V.P/f'하늘42_{k}.exr'));z=np.empty(len(im.pixels),'f');im.pixels.foreach_get(z);SKY[k]=(im.size[:],z,im.colorspace_settings.name)
                I_=SKY[k];px=px+I_[1]*v
        im=bpy.data.images.new(f,*I_[0],float_buffer=True,alpha=False);im.colorspace_settings.name=I_[2];im.pixels.foreach_set(px.astype('f'));im.update();im.pack();im.name=f
    V.TIME[nm]=C.빛(h,V.TIME0);_set(nm)
    for i in [i for i in bpy.data.images if i.name.startswith('하늘42_하루') and i.name!=f]:bpy.data.images.remove(i)   # 다 쓴 하늘은 비운다
V.TIME0={k:dict(v) for k,v in V.TIME.items()}
def VIEW(ex,pose,far):   # 화면에 드는 것과 거리에 맞는 모양을 고른다
    if 'pull' not in ex:return R.view(CAM,C.Q,cone=not far)
    B={}   # 길게 움직이는 컷: 길 위 여러 자리에서 보이는 것을 모두 모으고 가장 자세한 모양을 쓴다. 도중에 모양이 바뀌어 튀지 않는다
    for k in(0,.2,.4,.6,.8,1):
        pose(k);bpy.context.view_layer.update();R.view(CAM,1.4,cone=True)
        for o in OBJ:
            h,m=o.hide_render,o.data;q=B.get(o.name);n=len(m.vertices)
            if q is None:B[o.name]=[h,m,n if not h else -1]
            elif not h:q[0]=False;q[1:]=[m,n] if n>q[2] else q[1:]
    for o in OBJ:
        h,m,_=B[o.name]
        if o.data!=m:o.data=m
        if o.hide_render!=h:o.hide_render=o.hide_viewport=h
    pose(.5);bpy.context.view_layer.update();return dict(모음=sum(not v[0] for v in B.values()))
def shot(s,still):
    id_,cn,tm,_,(f0,f1),fs,mv,rt,cap,ex=s;j=TL[id_];n=j['n'];SETTIME(tm);sc.view_settings.exposure+=ex.get('expo',0);far=fs==0   # expo: 이 컷만 밝기를 올린다(단위 스톱). 후반이 아니라 렌더에서 올려 어두운 곳이 뭉개지지 않는다
    M0=(Matrix(ex['m']) if 'm' in ex else B0[cn].matrix_world).copy();p0=Vector(ex['pos']) if 'pos' in ex else M0.translation.copy();R0=(Vector(ex['look'])-p0).to_track_quat('-Z','Y').to_matrix() if 'look' in ex else M0.to_3x3().normalized();fw=-R0.col[2];fl=Vector((fw.x,fw.y,0));fl=fl.normalized() if fl.length>.2 else fw;rx=R0.col[0].normalized();off=ex.get('off',(0,0,0));p0+=rx*off[0]+Vector((0,0,off[1]))+fl*off[2];aim=ex.get('aim',(0,0))
    FD=[ex.get('focus') or 8.];ang=lambda y,x:Matrix.Rotation(-math.radians(y),3,'Z')@Matrix.Rotation(math.radians(90+x),3,'X')
    r0,r1=ex.get('ramp',(0,0));vm=1/(1-(r0+r1)/2)
    def ease(k):   # 기본은 등속: 컷이 열릴 때 이미 움직이고 있고, 움직이는 채로 잘린다. ramp=(출발,정지 구간)을 준 컷만 서거나 출발한다
        if r0 and k<r0:return vm*max(0.,k)**2/(2*r0)
        if r1 and k>1-r1:return 1-vm*max(0.,1-k)**2/(2*r1)
        return vm*(k-r0/2)   # 겹쳐 넘기는 여분(k<0, k>1)도 같은 빠르기로 이어 간다
    y0=math.degrees(math.atan2(fw.x,fw.y))-aim[0];x0=math.degrees(math.asin(max(-1,min(1,fw.z))))+aim[1]
    if 'yp' in ex:y0,x0=ex['yp']
    lv=ex.get('level',abs(x0)<=12)
    def pose(k,t=0):   # 손떨림도 걸음도 없다. 자리와 방향은 e 하나로만 정해진다
        E_=ease(k);e=.5 if 'go' in ex else E_;y,x=y0,x0;m=ex.get('mv',(0,0,0))
        if 'path' in ex:a_,b_=map(Vector,ex['path']);p=a_.lerp(b_,e)
        elif 'arc' in ex:cx,cy,rr,a0,a1,z=ex['arc'];q=math.radians(a0+(a1-a0)*e);p=Vector((cx+rr*math.sin(q),cy-rr*math.cos(q),z));y=-math.degrees(q)
        elif 'swing' in ex:h=ang(y0,0);c=p0-h.col[2]*FD[0];y=y0-ex['swing']*(e-ex.get('mid',.5));p=c+ang(y,0).col[2]*FD[0]
        else:h=ang(y0,0);p=p0+(h.col[0]*m[0]+Vector((0,0,m[1]))-h.col[2]*m[2])*(e-.5)
        if 'yp2' in ex:y+=(ex['yp2'][0]-y)*e;x+=(ex['yp2'][1]-x)*e
        if 'dev' in ex:   # 바탕 컷의 대상을 가운데 두고 자리를 옮긴다
            oa,oe,dl,rr,uu,ya,xa=ex['dev'];c=p-ang(y,x).col[2]*ex['piv'];y-=oa;x+=oe;p=c+ang(y,x).col[2]*ex['piv']*dl+ang(y,0).col[0]*rr+Vector((0,0,uu));y+=ya;x+=xa
        if 'go' in ex and 'gp' in ex:   # 등속 움직임: 대상까지 거리를 기준으로 다가가거나, 옆으로 가거나, 돈다
            g=ex['go'];u=E_-.5;d_=ex['gp'];c=p-ang(y,x).col[2]*d_;y-=g.get('돎',0)*u;p=c+ang(y,x).col[2]*d_*math.exp(-g.get('안',0)*u)+ang(y,0).col[0]*g.get('옆',0)*u*d_*36/f0+Vector((0,0,1))*g.get('위',0)*u*d_*36/f0
        if 'pull' in ex:   # 뒤로 빠짐: 대상까지 거리를 같은 비율로 늘린다. 화면에서 고르게 멀어진다
            q=ex['pull'];d_=q['d'][0]*(q['d'][1]/q['d'][0])**E_;L_=math.log(d_);el=math.radians(float(np.interp(L_,[math.log(v) for v,_ in q['el']],[v for _,v in q['el']])));x=float(np.interp(L_,[math.log(v) for v,_ in q['pit']],[v for _,v in q['pit']]));y=0;p=Vector(q['at'])+Vector((0,-math.cos(el)*d_,math.sin(el)*d_))
        lv=ex.get('level',abs(x)<=12) and 'pull' not in ex
        CAM.data.lens=f0;CAM.data.shift_y=math.tan(math.radians(x))*f0/36 if lv else 0;CAM.matrix_world=Matrix.Translation(p)@ang(y,0 if lv else x).to_4x4()
    if 'go' in ex:   # 대상까지 거리를 잰다. 새 구도는 바탕 컷의 대상을 먼저 재고, 고개를 돌린 컷은 다시 잰다
        dv=ex.pop('dev',None);up=lambda:(pose(.5),bpy.context.view_layer.update(),R.view(CAM,C.Q,cone=not far));up();d1=ex.get('거리') or ex.get('focus') or ray(CAM,ex.get('fuv',(0,0)))
        if dv:
            ex['piv']=ex.get('focus') or ray(CAM,ex.get('fuv',(0,0)));ex['dev']=dv
            if dv[3] or dv[5] or dv[6]:up();d1=ex.get('거리') or ray(CAM);ex.pop('focus',None)
            else:d1=ex['piv']*dv[2]
            for q in('rackuv','rack'):ex.pop(q,None)
        ex['gp']=min(d1,90.);ex['focus']=d1
    CAM.data.dof.use_dof=fs>0
    pose(.5,0);bpy.context.view_layer.update();cnt=VIEW(ex,pose,far)   # 화면에 드는 것과 거리에 맞는 모양을 컷마다 한 번만 고른다(컷 안에서 바뀌면 튄다)
    HID=[o for o in OBJ if ex.get('hide') and re.search(ex['hide'],o.name) and not o.hide_render]   # 이 컷에서만 가리는 물체(궁 밖 건물)
    for o in HID:o.hide_render=o.hide_viewport=True
    rd=Round(*ex['round']) if ex.get('round') and '지붕 잡상 001' not in bpy.data.objects else None   # v48부터는 세트의 잡상이 이미 둥글다
    FD[0]=ex.get('focus') or ray(CAM,ex.get('fuv',(0,0)));fd=[]   # 대상까지 거리: 도는 움직임이 이 자리를 가운데 둔다
    for k in(0,1):pose(k,0);bpy.context.view_layer.update();fd.append(ex['focus']*(math.exp(-ex['go'].get('안',0)*(k-.5)) if 'go' in ex else 1) if ex.get('focus') else ray(CAM,ex.get('fuv',(0,0))))
    if MODE in('check','flow'):   # 화면 속 빠르기: 초점 자리의 점이 1초에 화면 폭의 몇 배를 움직이나(오른쪽+, 위+), 커지는 정도
        def proj(P):
            M=CAM.matrix_world;v=M.to_3x3().transposed()@(P-M.translation);return np.array((v.x/-v.z*f0/36,v.y/-v.z*f0/36-CAM.data.shift_y,-v.z))
        def at(k):pose(k);return CAM.matrix_world.copy()
        M=at(.5);dd=ex.get('focus') or ray(CAM,ex.get('fuv',(0,0)));P=M.translation+M.to_3x3()@Vector((0,CAM.data.shift_y*36/f0,-1))*dd;h=1/max(1,n-1);v=[]
        for a_,b_ in((0,h),(.5-h/2,.5+h/2),(1-h,1),(0,1)):pose(a_);A_=proj(P);pose(b_);B_=proj(P);v.append((B_-A_)/((b_-a_)*(n-1)/24)/np.array((1,1,-(A_[2]+B_[2])/2)))
        sp=[float(np.linalg.norm(x[:2])+abs(x[2])*.5) for x in v];m=max(sp[1],1e-9);print('흐름',json.dumps(dict(id=id_,n=n,d=round(dd,2),f=f0,vx=round(v[1][0],4),vy=round(v[1][1],4),z=round(v[1][2],4),a=round(sp[0]/m,2),b=round(sp[2]/m,2)),ensure_ascii=False),flush=True)
        if MODE=='flow':
            for o in HID:o.hide_render=o.hide_viewport=False
            if rd:rd.undo()
            return
    if MODE=='check':   # 촬영하지 않고 카메라 길만 검사한다: 둘레 물체까지 거리, 길을 막는 것, 화면을 가리는 것, 떨림
        dg=bpy.context.evaluated_depsgraph_get();Z=[];mn=(9e9,'');blk=set();mid=[];hc=lambda o,d,l=1e4:sc.ray_cast(dg,o,d,distance=l)
        for f in range(n):pose(f/max(1,n-1));M=CAM.matrix_world;Z.append((*M.translation,*(-M.col[2].to_3d()),M.col[0].z))
        for q in range(9):
            pose(q/8);bpy.context.view_layer.update();M=CAM.matrix_world.copy();P=M.translation
            for a_ in range(16):
                for z in(-.5,0,.5):
                    h,x,_,_,o,_=hc(P,Vector((math.cos(a_*TAU/16),math.sin(a_*TAU/16),z)).normalized(),30)
                    if h and (x-P).length<mn[0]:mn=((x-P).length,o.name[:18])
            c=[]
            for u,v in((0,0),(-.3,0),(.3,0),(0,.12),(0,-.12),(-.42,0),(.42,0)):
                h,x,_,_,o,_=hc(P,(M.to_3x3()@Vector((u*36/f0,(v+CAM.data.shift_y)*36/f0,-1))).normalized());c.append(f"{(x-P).length:.1f} {o.name[:10]}" if h else '하늘')
            if q in(0,8):mid.append(c)
        Z=np.array(Z);d=np.diff(Z,axis=0);L=np.linalg.norm(d[:,:3],axis=1);J=np.abs(np.diff(Z,3,axis=0)).max() if n>4 else 0
        for q in range(0,n-1,4):
            P,T=Vector(Z[q,:3]),Vector(Z[min(n-1,q+4),:3])
            if (T-P).length>1e-4:
                h,_,_,_,o,_=hc(P,(T-P).normalized(),(T-P).length+.3)
                if h:blk.add(o.name)
        print('길',id_,f"{n}장 {L.sum():.2f}m 빠르기 {L.max()*24:.2f}m/s 세번차 {J:.5f} 기울 {np.abs(Z[:,6]).max():.5f} 가까운 것 {mn[0]:.2f} {mn[1]} 막힘 {sorted(blk)} 초점 {[round(x,1) for x in fd]}\n    처음 {mid[0]}\n    끝 {mid[1]}",flush=True)
        for o in HID:o.hide_render=o.hide_viewport=False
        if rd:rd.undo()
        return
    def keys():   # 카메라 길을 키로 적어, 셔터가 반 열린 동안의 움직임이 잔상으로 찍히게 한다
        CAM.animation_data_clear();CAM.data.animation_data_clear()
        if os.environ.get('BLUR')=='0' or MODE in('prev','still') or not C.잔상(id_):sc.render.use_motion_blur=False;return
        for g in range(-1,n+1):pose(g/max(1,n-1));CAM.keyframe_insert('location',frame=g+1);CAM.keyframe_insert('rotation_euler',frame=g+1);CAM.data.keyframe_insert('shift_y',frame=g+1)
        for o in bpy.data.objects:   # 잔상은 카메라 움직임에만 준다. 멈춰 있는 물체를 계산에서 빼면 훨씬 빠르다
            if o.type=='MESH':o.cycles.use_motion_blur=False;o.cycles.use_deform_motion=False
        sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5;sc.render.motion_blur_position='CENTER'
    pose(.5,0);bpy.context.view_layer.update()
    rk=(fd[0],ray(CAM,ex['rackuv'])) if 'rackuv' in ex else ex.get('rack')
    sc.cycles.samples,sc.cycles.adaptive_threshold=(SMP,float(os.environ.get('TH','.02'))) if SMP else C.QUAL(tm)
    CAM.data.dof.aperture_fstop=fs or 8;d=np.linalg.norm(POS-np.array(p0),axis=1);near=lambda R:[OBJ[i] for i in np.flatnonzero(d<R) if not OBJ[i].hide_render]
    ms={};tr=[]
    for o in near(70):
        if PLANT.search(o.name) and o.data.vertices:
            big=o.dimensions.z>2.5;q=(o.matrix_world.translation-p0);
            if q.dot(fw)<-6 and big:continue
            if len(o.data.vertices)<1500000 and (big or q.length<35) and max(o.dimensions)<40:ms[o.data.name]=(o.data,(.055 if big else .018)/max(.2,o.matrix_world.to_scale().x));
            if big and max(o.dimensions)<30:tr.append((o,o.rotation_euler.copy(),q.length))
    ms=[Leafy(m,w) for m,w in list(ms.values())[:14]];cl=[]
    for o in OBJ:
        if o.hide_render:continue
        if re.search(r'등 비단|놀잇배 등',o.name):
            h=Hang(o,p0);cl+=[h] if h.G else []
    for o in OBJ:
        if not o.hide_render and '안내판' not in o.name and ('깃발 비단' in o.data.materials or re.search('비단과 소품|책과 서화|널은 글씨',o.name)) and 8<len(o.data.polygons)<60000 and np.linalg.norm(np.array(o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8))-np.array(p0))<60+max(o.dimensions)/2:
            q=Cloth(o);cl+=[q] if q.G else []
    boat=[(o,o.location.z) for o in OBJ if re.match(r'놀잇배|연등$',o.name)];fall.p0=np.array(p0);fall.g=ex.get('ground',0)
    print('컷',id_,rk or '',cn,tm,n,'프레임 초점',[round(x,2) for x in fd],'식물',len(ms),len(tr),'등·천',len(cl),'흩뿌린 것',cnt,flush=True)
    ne=0;keys()
    for f in ([*range(-ex.get('mix',0),0),*range(n,n+ne)] if MODE=='mix' else [0,n-1] if os.environ.get('FR')=='ends' else [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else [n//2] if still==1 else [2,n-3] if still==2 else range(0,n,2 if MODE=='prev' else 1)):
        out=O/('mix' if MODE=='mix' else 'still' if still else 'fr')/(f'{id_}_{f}.{EXT}' if MODE=='mix' else f'{id_}_{f:03d}.png' if still else f"{j['f0']+f:05d}."+('jpg' if MODE=='prev' else EXT))
        if out.exists() and (not still or MODE=='mix'):continue
        t=(j['f0']+f)/C.FPS;k=f/max(1,n-1);s0=time.time();pose(k,t);CAM.data.dof.focus_distance=fd[0]+(fd[1]-fd[0])*k if not rk else rk[0]+(rk[1]-rk[0])*(lambda v:v*v*(3-2*v))(min(1,max(0,(k-.35)/.35)))
        for w,sp in WL:w.default_value=t*sp
        for q in ms+cl:q.at(t)
        for o,r,_ in tr:
            h=o.location;g_=float(gust(t,h.x,h.y));o.rotation_euler=(r.x+math.radians(.75)*g_*math.sin(1.25*t+h.x),r.y+math.radians(.95)*g_*(math.sin(1.05*t+h.y)+.4),r.z)
        for o,z in boat:o.location.z=z+.022*math.sin(1.2*t)
        fall(t,CAM,bool(ex.get('leaf')));sc.frame_set(f+1);tmp=out.with_name('_'+out.name);sc.render.filepath=str(tmp);bpy.ops.render.render(write_still=True);tmp.rename(out)   # 다 쓴 뒤에 이름을 바꾸므로 반쪽 파일이 남지 않는다
       
        if 1:print('  ',id_,f,round(time.time()-s0,1),'초',flush=True)
    for o,r,_ in tr:o.rotation_euler=r
    for o,z in boat:o.location.z=z
    for q in ms+cl:
        q.me.vertices.foreach_set('co',q.c.ravel());q.me.update()
        if getattr(q,'S',None) and q.S.ok:bpy.data.objects.remove(q.S.o)   # 다음 컷에서 새로 쓴다
    if rd:rd.undo()
    for o in HID:o.hide_render=o.hide_viewport=False
L=[s for s in C.SHOTS if not ONLY or s[0] in ONLY]
if MODE not in('anim','prev'):
    for k,s in enumerate(L):
        if k%NN==I:shot(s,2 if MODE=='two' else 1)
else:   # 컷을 무거운 순서로 나눠 갈래마다 프레임 수가 비슷하게 한다
    b=[0]*NN;P=[[] for _ in b]
    for s in sorted(L,key=lambda s:-TL[s[0]]['n']):
        k=b.index(min(b));P[k].append(s);b[k]+=TL[s[0]]['n']
    for s in sorted(P[I],key=lambda s:TL[s[0]]['f0']):shot(s,0)
print('끝',I,flush=True)
