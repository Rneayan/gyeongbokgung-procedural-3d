"""v49 세트를 열어 경회루 돌기둥과 나무 계단, 물에 띄운 연등, 놀잇배 차일, 바느질 평상의 저고리와 개켜 둔 천, 근정전 합각 밑의 빈 곳을 고치고 v50으로 저장한다. v49는 건드리지 않는다.
실행: blender -b 경복궁_세트_v49.blend -P make_v50.py -- 저장할.blend
저장 없이 이어서 촬영 시험만 할 때: V50_TEST=1. PART=기둥,계단,연등,차일,저고리,합각 가운데 골라 일부만 돌릴 수 있다"""
import bpy,bmesh,sys,os,pathlib,time,types,math,inspect
import numpy as np
from mathutils import Matrix
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import cheon_v49 as T,sopum_mat_v46 as S,real_v38 as V38
TEST=bool(os.environ.get('V50_TEST'));out=None if TEST else sys.argv[sys.argv.index('--')+1];assert TEST or (out.endswith('.blend') and not pathlib.Path(out).exists()),'저장할 이름이 없거나 이미 있는 파일'
t0=time.time();M,MT,O,A=bpy.data.meshes,bpy.data.materials,bpy.data.objects,np.asarray;tau=math.tau;PART=os.environ.get('PART','기둥,계단,연등,차일,저고리,합각').split(',');say=lambda *a:print('v50',*a,round(time.time()-t0,1),'초',flush=True)
H={};src=(D/'make_v48.py').read_text();a,b=src.index('def comps(me)'),src.index('# ── 잡상 ──');exec(src[a:b],dict(np=np,bpy=bpy,bmesh=bmesh,M=M,O=O,MT=MT,A=A),H)
for f in H.values():
    if isinstance(f,types.FunctionType):f.__globals__.update(H)
globals().update(H)
def swap(old,new):   # 같은 메시를 쓰는 물건을 모두 새 메시로
    k=[o for o in O if o.type=='MESH' and o.data==old]
    for o in k:o.data=new
    return len(k)
if '기둥' in PART:   # 다듬은 화강석: 면은 고르게, 모서리는 곧게, 이 빠진 자리만 드문드문
    import mulga as MU
    s=inspect.getsource(MU.pillar);z='b.wob(.03,.0022).wob(.22,.0075).floor(0)';assert s.count(z)==1;s=s.replace(z,'b.wob(.03,.0011).wob(.30,.0016).floor(0)').replace('def pillar(sq,h=.0225)','def pillar(sq,h=.0165)');ns=dict(MU.__dict__);exec(s,ns)
    for sq,n in((1,'네모 돌기둥'),(0,'둥근 돌기둥')):
        old=M['원형 '+n];v,f,c=ns['pillar'](sq).mesh();me=T.mesh(n+' v50',v,f,c,np.zeros_like(v),old.materials[0],'자리50');q=me.attributes.new('모','FLOAT','POINT') if '모' in old.attributes and old.attributes['모'].data_type=='FLOAT' else None;lod(me,.22,.04);say('기둥',n,swap(old,me),len(me.polygons),old.attributes['모'].data_type if '모' in old.attributes else '')
if '계단' in PART:   # 디딤판마다 코를 둥글리고, 많이 밟는 가운데와 코는 칠이 닳아 나무가 비친다
    o=O['경회루 계단'];me=o.data;lo,hi,cn,inv=comps(me);d=hi-lo;k=np.flatnonzero((d[:,2]<.1)&(d[:,1]>.28)&(d[:,1]<.36)&(d[:,0]>1.5)&(cn==8));c=tint(me,inv,len(cn));bags=S.Bag();g=np.linspace(0,tau,41)
    for i in k:
        L=np.linspace(lo[i,0],hi[i,0],72)[:,None];cx,cy,cz=(lo[i]+hi[i])/2;hy,hz=d[i,1]/2,d[i,2]/2;r=.014;py=cy+np.sign(np.cos(g))*np.abs(np.cos(g))**.22*hy;pz=cz+np.sign(np.sin(g))*np.abs(np.sin(g))**.42*hz;u=(L-cx)/(d[i,0]/2);X=np.stack(np.broadcast_arrays(L,py[None],pz[None]),-1).astype(float);up=(pz>cz)[None]*1.
        n1=S.wn(X*(1.,2.,1.),i*3,2.2);n2=S.wn(X*(1.,3.,1.),i*3+1,11.);nose=np.exp(-(np.minimum(np.abs(py-(cy-hy)),np.abs(py-(cy+hy)))/.035)**2)[None];w=np.exp(-(np.abs(np.abs(u)-.42)/.22)**2)+.5*np.exp(-(u/.30)**2);w=np.clip((w*(.62+.75*nose)+.22*n1+.16*n2-.42)*1.5,0,1)*up;X[...,2]-=.0035*w;a_=c[i];C=a_*(1+.05*n2)[...,None]*(1-w[...,None])+S.lin('8a6246')*(1+.12*n2)[...,None]*w[...,None]
        bags.grid(X,C,(.3,.5,0,0),u=X)
    print('계단',len(k),'장');b=np.zeros(len(cn),bool);b[k]=True;drop(me,b,inv);v,f,c,at,uv=bags.arr();n=T.mesh('경회루 계단 디딤판 v50',v,f,c,uv,MT['단청 나무'],'자리46');put('경회루 디딤판',n,o.matrix_world,o.users_collection);say('계단')
if '연등' in PART:   # 종이 연꽃등: 뾰족한 꽃잎, 손으로 잡은 잔주름, 안쪽이 밝은 빛
    o=O['연등'];me=o.data;lo,hi,cn,inv=comps(me);k=np.flatnonzero(cn==39);B=S.Bag();rgb=S.lin;R=np.random.default_rng(50)
    for n,i in enumerate(k):
        x,y=(lo[i,:2]+hi[i,:2])/2;z=hi[i,2]-.035;s=(hi[i,0]-lo[i,0])/.52;a=R.uniform(0,6);o_=A([x,y,z+.03])
        for j,(c,L,e,w,h) in enumerate(((9,.30,.30,.108,'f0a2a8'),(8,.27,.74,.102,'f8c4b8'),(7,.22,1.08,.088,'fcdcc0'),(5,.15,1.32,.066,'fff0c8'))):
            for q in range(c):
                t=tau*(q+.5*j)/c+a+R.uniform(-.05,.05);dr,sd,up=A([math.cos(t),math.sin(t),0]),A([-math.sin(t),math.cos(t),0]),A([0,0,1.]);e_=e+R.uniform(-.05,.05);p=np.linspace(0,1,18)[:,None];g=np.linspace(-1,1,15)[None];wd=np.where(p<.55,.38+.62*np.sin(np.pi/2*p/.55)**.9,np.cos(np.pi/2*(p-.55)/.45)**.72)*(1+0*g);wd=np.maximum(wd,.012);cp_=up*0
                X=o_+s*(dr*(.05+L*math.cos(e_)*p)[...,None]+up*(L*(math.sin(e_)*p+.18*p*p+.10*p**6)+.030*np.abs(g)**1.7*wd+.0022*np.sin(9*np.pi*g+j)*wd*np.clip(p*3,0,1))[...,None]+sd*(w*wd*g)[...,None]);col=rgb(h)[None,None]*(1.12-.30*p+.05*np.sin(9*np.pi*g+j))[...,None];tip=np.clip((p-.80)/.20,0,1)[...,None];col=col*(1-.35*tip)+rgb('e0707e')*(.35*tip);B.grid(X,col,(.2,.5,0,0),u=np.stack([(w*wd*g),L*p*np.ones_like(g),0*g*p],-1))
        g=np.linspace(0,tau,73)[None];r=np.linspace(.01,1,14)[:,None];rr=.262*(1+.035*np.sin(7*g+n)+.012*np.sin(19*g));X=np.stack([x+s*r*rr*np.cos(g),y+s*r*rr*np.sin(g),z+.030-.022*r**2+.010*r*np.abs(np.sin(9*g/2+n))+0*g],-1);B.grid(X,rgb('4f8a4a')*(.80+.22*np.abs(np.sin(9*g/2+n))**.4*np.ones_like(r))[...,None],(.2,.5,0,0),u=np.stack([r*np.cos(g)*.26,r*np.sin(g)*.26,0*r*g],-1))
    v,f,c,at,uv=B.arr();o.data=T.mesh('연등 v50',v,f,c,uv,MT['등 깁 v49'],'자리49');say('연등',len(k),len(f))
if '차일' in PART:   # v49의 날 선 주름을 풀어, 팽팽한 베가 살짝 우는 정도로
    s=inspect.getsource(T.awning);z="ma('ADD',ma('MULTIPLY',rid,.5),ma('MULTIPLY',b,.8)),.75,.020";assert s.count(z)==1;s=s.replace(z,"ma('MULTIPLY',b,1.),.55,.018").replace("'차일 베 v49'","'차일 베 v50'").replace('(520.,60.,520.)','(420.,50.,420.)');ns=dict(T.__dict__);exec(s,ns);m=ns['awning']();me=O['놀잇배 차일'].data;[me.materials.__setitem__(i,m) for i,x in enumerate(me.materials) if x and x.name=='차일 베 v49'];say('차일',[x.name for x in me.materials])
if '저고리' in PART:   # v49의 곧은 결이 나뭇결로 보여, 결을 지우고 눌린 천의 굵고 부드러운 주름만 남긴다. 진동선은 박은 솔기로 정리
    def cloth(name='명주 옷 v50'):
        k=S.start(name);ma,rg,ns,vm,L,nd=(k[i] for i in('ma','rg','ns','vm','L','nd'));u=k['uv']();R,G,B,Al=k['at']();h,s1,s2=T.weave(k,u,620.,620.);dy=ns(u,3.2,3,.3);soft=ns(u,17.,3,.6);fz=ns(u,(420.,420.,1.),2)
        col=vm('SCALE',k['pg'](),ma('MULTIPLY',ma('MULTIPLY',rg(dy,.3,.7,.90,1.07),rg(h,0,1,.80,1.08)),ma('MULTIPLY',rg(s1,.3,.7,.975,1.02),rg(s2,.3,.7,.975,1.02))));k['set']('Base Color',col);k['set']('Roughness',ma('SUBTRACT',.80,ma('MULTIPLY',R,.24)));k['set']('Specular IOR Level',.28);k['set']('Sheen Weight',.45);k['set']('Sheen Roughness',.38)
        n=k['bump'](soft,.75,.0065);n=k['bump'](ma('ADD',h,ma('MULTIPLY',fz,.6)),.60,.0007,n);k['set']('Normal',n);V38.finish(k['m'],k['p'].outputs[0]);return k['m']
    ss=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
    def folds(p,seed,wn):
        x,y=p[...,0],p[...,1];sl=seed in(10,12);e=-1 if seed==10 else 1;X=x*e if sl else x;j=.012 if seed==10 else 0.
        K=((.205,-.045,.43,.055+j,.013,1.5,.012),(.205,-.050,.37-j,-.030,.011,1.0,-.008),(.210,-.035,.36,.125,.015,1.0,.016),(.455+j,-.070,.505,.085,.014,1.1,.010),(.520,.165,.470-j,.045,.012,.8,-.010)) if sl else ((.175,-.075,.045,-.150,.013,1.5,.010),(.095,.010,.020,-.085,.012,.9,-.008),(.150,-.200,.120,-.125,.011,.8,.004)) if seed==23 else ((-.170,-.050,-.050,.030,.014,1.2,.012),(-.120,-.205,-.100,-.080,.013,1.0,-.008),(-.165,.110,-.070,.060,.012,.8,.006))
        o=.95*wn(p,seed,2.0)+.38*wn(p,seed+1,5.)
        for x0,y0,x1,y1,w,h,c in K:
            dx,dy=x1-x0,y1-y0;l=math.hypot(dx,dy);u=((X-x0)*dx+(y-y0)*dy)/l/l;v=((y-y0)*dx-(X-x0)*dy)/l-c*np.sin(np.pi*np.clip(u,0,1))-.0025*wn(p,seed+7,9.);tp=ss(u/.22)*ss((1-u)/.55);ww=w*(1.15-.45*np.clip(u,0,1));o=o+1.75*h*tp*(np.exp(-(v/ww)**2)-.55*np.exp(-((v-1.8*ww)/ww)**2))
        return o*(ss((X-.200)/.035)*ss((.590-X)/.05) if sl else ss((.198-np.abs(x))/.035))
    s=(D/'sopum_v46.py').read_text()
    for a_,b_ in(('w=w*.75-.9*np.exp(-(cr/.055)**2)','w=F50(p,seed,wn)'),('C*(1+.05*w)[...,None],(.58,.62,.03,0)','C*(1+.010*w)[...,None],(.58,.62,.03,0)'),('e=np.clip(np.minimum(ex,ey)/5.5,0,1)','e=np.clip(np.minimum(ex,ey)/5.5,0,1);e=np.minimum(e,.35+.65*np.clip(s*nx*.9/2.2,0,1)) if join else e'),('panel(slv,96,46,.0005,.0128','panel(slv,96,46,.0016,.0128'),('X[...,2]+=.0016*N*(P[:,1:]/(n*tk))','X[...,2]+=.0052*N*(P[:,1:]/(n*tk))'),('lin(c)*(1+.05*N)','lin(c)*(1+.015*N)')):
        assert s.count(a_)==1,(a_,s.count(a_));s=s.replace(a_,b_)
    Q=types.ModuleType('sopum50');Q.__file__=str(D/'sopum_v46.py');Q.F50=folds;exec(compile(s,'sopum50','exec'),Q.__dict__);o=O['바느질 천'];old=o.data;bags=[S.Bag() for _ in range(6)];Q.sewing(*bags);me=bags[0].make('바느질 천 v50',cloth(),None,link=False);me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));o.data=me;say('저고리',len(old.polygons),len(me.polygons))
if '합각' in PART:   # 근정전 위층: 합각 널 아래와 지붕 사이에 난 틈을 널벽과 눌림기와 한 줄로 막는다
    B=S.Bag();dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene;R=np.random.default_rng(5)
    for e in(-1,1):
        Y=np.arange(284.2,297.41,.30);x0=e*11.32
        for y in Y:
            top=bot=None;seen=False   # seen: 위쪽에 합각 널이 있는 자리에만 세운다(지붕선 밖으로 나가지 않게)
            for z in np.arange(24.7,21.5,-.1):   # 위에서 내려오며 처음 뚫린 자리와 지붕면을 찾는다
                h,p,*_=sc.ray_cast(dg,(e*25,float(y+.15),float(z)),(-e,0,0));hit=h and p.x*e>9.5;seen|=bool(h and 10.9<p.x*e<12.4)
                if top is None and seen and not hit:top=z+.25
                if top is not None and hit:bot=z-.35;break
            if abs(y+.15-290.85)>4.75 or top is None or bot is None or top-bot<.2 or top-bot>2.2:continue   # 합각 폭(가운데에서 4.75m) 안에만
            zz=np.linspace(bot,top,8)[:,None];g=np.linspace(0,tau,17)[None];X=np.stack([x0+.045*np.sign(np.cos(g))*np.abs(np.cos(g))**.3*np.ones_like(zz),y+.15+.146*np.sign(np.sin(g))*np.abs(np.sin(g))**.2*np.ones_like(zz),zz*np.ones_like(g)],-1);B.grid(X,S.lin('2f6a52')*R.uniform(.82,1.08),(.2,.5,0,0),flip=False)
    n=len(B.F)
    if n:v,f,c,at,uv=B.arr();me=T.mesh('근정전 합각 널 v50',v,f,c,uv,MT['단청 나무'],'자리46');put('근정전 합각 널',me,Matrix(),O['근정전 목조'].users_collection)
    say('합각',n,'장')
bpy.context.view_layer.update();say('준비')
if not TEST:bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True);print('저장',out,round(time.time()-t0),'초',flush=True)
