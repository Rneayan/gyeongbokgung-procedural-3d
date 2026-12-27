"""실제 고도 자료로 만든 산, 숲, 궁 안 나무와 잔디. 좌표는 plan_real의 궁 축 좌표."""
import bpy,math,random,numpy as np
from lib import *
import plan_real as R
CN='13   북악산과 숲  /  Terrain'
RG=np.random.default_rng(20261223)
BASE=38.0     # 광화문 앞 고도(타일 값). 이 높이를 z=0으로 둔다
def coll(n):
    c=bpy.data.collections.get(n)
    if not c:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
    return c
def fast(name,V,F,C,mat,cn,smooth=False,at=None):
    """numpy 메시. F는 (n,k) 배열, C는 꼭짓점별 색 (n,3)"""
    V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);n,k=F.shape
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(n*k);me.loops.foreach_set('vertex_index',F.ravel())
    me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*k,k,dtype=np.int32));me.update(calc_edges=True)
    a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel());me.color_attributes.active_color=a
    if smooth:me.polygons.foreach_set('use_smooth',[True]*n)
    if mat:me.materials.append(bpy.data.materials[mat])
    ob=bpy.data.objects.new(name,me);coll(cn).objects.link(ob);return ob
# ---------- 고도 ----------
def dem():
    f=R.load.__globals__['D']/'지형'/'고도_z14.npy'
    if not f.exists():
        from real_data import png,D
        np.save(f,np.block([[np.array(png(D/'지형'/f'14_{x}_{y}.png'),np.float32) for x in range(13968,13973)] for y in range(6339,6345)]))
    return np.load(f)
_D=None
def height(x,y):
    """궁 축 좌표 배열 -> 고도(m, BASE 기준)"""
    global _D
    if _D is None:
        _D=dem();k=np.ones(5)/5   # 표고 격자의 계단을 없앤다
        for ax in (0,1):_D=np.apply_along_axis(lambda v:np.convolve(np.pad(v,2,'edge'),k,'valid'),ax,_D)
    p0,px,py=[np.array(R.inv(*q)) for q in ((0,0),(1000,0),(0,1000))]
    lo=p0[0]+x*(px-p0)[0]/1000+y*(py-p0)[0]/1000;la=p0[1]+x*(px-p0)[1]/1000+y*(py-p0)[1]/1000
    n=2**14*256;X=(lo+180)/360*n-.5-13968*256;Y=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-.5-6339*256
    X=np.clip(X,0,_D.shape[1]-2.01);Y=np.clip(Y,0,_D.shape[0]-2.01);i=X.astype(int);j=Y.astype(int);u=X-i;v=Y-j
    return (_D[j,i]*(1-u)+_D[j,i+1]*u)*(1-v)+(_D[j+1,i]*(1-u)+_D[j+1,i+1]*u)*v-BASE
def noise(x,y,s,o=5,seed=0):
    """값 노이즈 fbm, 대략 -1~1"""
    g=np.random.default_rng(seed).random((256,256));r=0;a=1;t=0
    for k in range(o):
        X=x/s*2**k+17.3*k;Y=y/s*2**k+9.1*k;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);u=X-i;v=Y-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
        r=r+a*((g[i%256,j%256]*(1-u)+g[(i+1)%256,j%256]*u)*(1-v)+(g[i%256,(j+1)%256]*(1-u)+g[(i+1)%256,(j+1)%256]*u)*v);t+=a;a*=.5
    return (r/t-.5)*2
def pdist(x,y):
    """궁장 다각형 바깥까지의 거리(안쪽 0)"""
    P=np.array(R.PAL);Q=np.roll(P,-1,0);d=np.full(x.shape,1e9);ins=np.zeros(x.shape,bool)
    for (ax,ay),(bx,by) in zip(P,Q):
        t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1);d=np.minimum(d,np.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay)))
        ins^=((ay>y)!=(by>y))&(x<(bx-ax)*(y-ay)/((by-ay) or 1e-9)+ax)
    return np.where(ins,0,d)
def ground(x,y):
    """렌더용 지면. 궁과 광장은 평탄하게 두고 담장 밖 40~260m에서 실제 고도로 잇는다."""
    h=height(x,y);d=pdist(x,y);f=np.clip((d-40)/220,0,1);f=f*f*(3-2*f);s=np.clip((y+150)/250,0,1)  # 남쪽 광장은 평탄
    far=np.clip((np.abs(x)-330)/250,0,1);f=f*np.maximum(s,far)
    hi=np.clip((h-45)/120,0,1);rough=noise(x,y,150,6,3)*13*hi+(1-2*np.abs(noise(x,y,95,5,8)))*11*hi*hi
    return np.maximum(0,h)*f+rough*f
def bluehouse(x,y):
    """궁 북쪽 청와대·칠궁 일대의 녹지"""
    return np.clip(1.6-np.hypot((x+40)/430,(y-1200)/330)*1.25+noise(x,y,90,3,61)*.25,0,1)
def slope(x,y,e=9): return np.hypot(ground(x+e,y)-ground(x-e,y),ground(x,y+e)-ground(x,y-e))/(2*e)
def rockmask(x,y,z=None):
    z=ground(x,y) if z is None else z;s=slope(x,y)
    return np.clip((s-.62)*3+noise(x,y,48,6,21)*2.3+np.clip((z-170)/150,0,1)*.5-.62,0,1)
def terrain():
    def grid(name,x0,x1,y0,y1,st,drop=None,sink=0):
        xs=np.arange(x0,x1+st,st);ys=np.arange(y0,y1+st,st);X,Y=np.meshgrid(xs,ys);x,y=X.ravel(),Y.ravel();z=ground(x,y)-sink+np.where(pdist(x,y)>0,.02,-.12)-np.where((y<20)&(np.abs(x)<900),.5,0)
        rk=rockmask(x,y,z)[:,None];n=noise(x,y,60,5,5)[:,None]*.5+.5
        g=np.array(rgb('274a26'))*(1-n)+np.array(rgb('4d7333'))*n;n2=noise(x,y,22,5,14)[:,None]*.5+.5;rc=np.array(rgb('5d5850'))*(1-n2)+np.array(rgb('b5aa99'))*n2
        city=(np.clip(1-(z-22)/14,0,1)*(1-bluehouse(x,y)*(y>880)))[:,None];c=(g*(1-rk)+rc*.8*rk)*(.6 if sink else 1);c=c*(1-city)+np.array(rgb('6a6963'))*(.85+.3*n)*city
        w,h=len(xs),len(ys);i=np.arange((h-1)*w).reshape(h-1,w)[:,:-1].ravel();F=np.c_[i,i+1,i+1+w,i+w]
        if drop is not None:
            cx=x[F].mean(1);cy=y[F].mean(1);F=F[~drop(cx,cy)]
        return fast(name,np.c_[x,y,z],F,c,'산 지면',CN,True)
    near=lambda x,y:(np.abs(x)<2390)&(y>-90)&(y<3590)
    grid('북악산 · 실제 지형',-2400,2400,-100,3600,10)
    grid('북한산 · 원경 지형',-5400,4000,-1400,9600,50,near,2)
# ---------- 나무 원형 ----------
def leaves(cen,rad,n,size,lo,hi,flat=1.,aspect=.55):
    """잎 카드: cen(k,3) 덩어리마다 타원체 껍질 가까이에 잎을 뿌린다"""
    k=RG.integers(0,len(cen),n);d=RG.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];r=RG.random(n)**.38
    p=cen[k]+d*r[:,None]*rad[k][:,None]*np.array([1,1,flat]);nm=d*.8+RG.normal(size=(n,3))*.55+np.array([0,0,.45]);nm/=np.linalg.norm(nm,axis=1)[:,None]
    a=np.cross(nm,RG.normal(size=(n,3)));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(nm,a);s=(size*RG.uniform(.65,1.35,n))[:,None]
    fold=size<.3 and aspect>.3   # 가까이 보이는 넓은 잎은 가운데 잎맥에서 접고 끝을 늘어뜨린다(난수를 더 쓰지 않아 다른 배치는 그대로)
    if fold:
        w=s*aspect*.92;f=.30*w;L=lambda e,x,q:p+a*s*x+b*w*e*q+nm*f
        V=np.stack([p-a*s,L(-1,-.42,.86),L(-1,.30,.74),p+a*s*1.08-nm*s*.24,L(1,.30,.74),L(1,-.42,.86)],1).reshape(-1,3)
    else:V=np.stack([p-a*s,p+b*s*aspect,p+a*s,p-b*s*aspect],1).reshape(-1,3)
    z=cen[:,2]-rad*flat;zz=np.clip((p[:,2]-z[k])/(2*rad[k]*flat),0,1)
    t=np.clip(.12+.5*zz*r+.3*RG.random(n),0,1)[:,None];C=np.array(rgb(lo))*(1-t)+np.array(rgb(hi))*t
    if fold:g=np.arange(n)[:,None]*6;return V,np.concatenate([g+[0,1,2,3],g+[0,3,4,5]]),(C[:,None]*np.array([.86,.97,1.03,1.12,1.03,.97])[None,:,None]).reshape(-1,3)
    return V,np.arange(4*n).reshape(-1,4),np.repeat(C,4,0)
def wood(b,p,d,L,r,lev,tips,bark,spread=.62):
    q=p+d*L;m=(p+q)/2+Vector((U(-1,1),U(-1,1),0))*L*.05;b.beam(p,m,r,bark,8,r*.86);b.beam(m,q,r*.86,bark,8,r*.7)
    if lev==0:tips.append(q);return
    for k in range(3 if lev>1 else 2):
        a=tau*(k/3)+U(-.5,.5);u=d.cross(Vector((cos(a),sin(a),.1))).normalized();nd=(d+u*spread*U(.7,1.25)+Vector((0,0,.12))).normalized();wood(b,q,nd,L*U(.62,.82),r*.62,lev-1,tips,bark,spread)
    if lev>1:tips.append(q)
def finish(b,parts,name,mat):
    ob=b.done();ob.name=name;V=[v for v,_,_ in parts];n=0;F=[]
    for v,f,_ in parts:F.append(f+n);n+=len(v)
    lf=fast(name+' 잎',np.concatenate(V),np.concatenate(F),np.concatenate([c for *_,c in parts]),mat,'나무 원형');lf.parent=ob;return ob,lf
def join(ob,lf):
    bpy.ops.object.select_all(action='DESELECT');lf.parent=None;ob.select_set(True);lf.select_set(True)
    # 줄기 색은 모서리 단위, 잎 색은 점 단위라 줄기를 점 단위로 맞춘 뒤 합친다
    bpy.context.view_layer.objects.active=ob;ob.data.color_attributes.active_color_index=0;bpy.ops.geometry.color_attribute_convert(domain='POINT',data_type='FLOAT_COLOR');bpy.ops.object.join();return ob
def protos():
    out={};c=coll('나무 원형')
    kinds=[('느티',3,('24471f','7fa83f'),9000,.17,1.45,.8),('은행',2,('35591f','a3b84a'),7000,.15,1.15,.95),('단풍',2,('2f4a1c','96a843'),6500,.13,1.2,.7)]
    for nm,cnt,(lo,hi),n,sz,rr,fl in kinds:
        for i in range(cnt):
            random.seed(hash((len(nm),i,n))%9999);b=B(nm,'Leaf','나무 원형');t=[];wood(b,Vector((0,0,0)),Vector((U(-.08,.08),U(-.08,.08),1)).normalized(),2.7,.27,3,t,'5b4a3c',.62 if nm!='은행' else .42)
            P=np.array([tuple(q) for q in t]);r=RG.uniform(.75,1.2,len(P))*rr;out.setdefault('활엽',[]).append(join(*finish(b,[leaves(P,r,n,sz,lo,hi,fl)],f'{nm} {i}','나뭇잎')))
    for i in range(4):   # 소나무: 붉은 줄기와 층층이 납작한 솔잎
        random.seed(300+i);b=B('소나무','Leaf','나무 원형');p=Vector((0,0,0));d=Vector((U(-.25,.25),U(-.25,.25),1)).normalized();pts=[p]
        for k in range(8):p=p+d*1.15;d=(d+Vector((U(-.38,.38),U(-.38,.38),.22))).normalized();pts.append(p)
        for k,(a,e) in enumerate(zip(pts,pts[1:])):b.beam(a,e,.27-.026*k,mix('6b4636','a5623f',k/8),9,.27-.026*(k+1))
        cen=[]
        for k in range(17):
            s=pts[min(8,3+k//3)];a=k*2.4+U(-.4,.4);L=U(1.3,3.1)*(1-.035*k);e=s+Vector((cos(a)*L,sin(a)*L,U(0,.7)));b.beam(s,e,.085,'8a5238',6,.03);cen+=[tuple(e),tuple(s.lerp(e,.55)+Vector((0,0,.25)))]
        cen.append(tuple(pts[-1]+Vector((0,0,.3))));P=np.array(cen);r=RG.uniform(.7,1.15,len(P))
        out.setdefault('소나무',[]).append(join(*finish(b,[leaves(P,r,11000,.17,'173a28','557f3a',.38,.13)],f'소나무 {i}','나뭇잎')))
    for i in range(6):   # 숲 나무(원경용): 높이 약 9m
        random.seed(500+i);b=B('숲','Leaf','나무 원형');b.beam((0,0,-1.5),(0,0,5),.2,'54453a',5,.1);pine=i>3;m=13
        P=np.array([(U(-2.1,2.1)*(1-.5*j/m),U(-2.1,2.1)*(1-.5*j/m),3.2+5.6*j/m) for j in range(m)]);r=RG.uniform(1.15,1.75,m)*(.85 if pine else 1)
        lo,hi=[('1f3f1e','6d9440'),('22441f','839f45'),('1c3b1f','5a8439'),('2a4a20','93a54c'),('14301f','3f6a36'),('16341f','4a7238')][i]
        out.setdefault('숲',[]).append(join(*finish(b,[leaves(P,r,1500,.5,lo,hi,.62 if pine else .85,.6)],f'숲 {i}','나뭇잎')))
    for i in range(3):   # 떨기나무와 풀포기
        P=RG.uniform(-.45,.45,(7,3))*[1,1,.4]+[0,0,.55];r=RG.uniform(.35,.55,7);v,f,cc=leaves(P,r,1300,.075,'2c5124','8fb04c',.9);out.setdefault('떨기',[]).append(fast(f'떨기 {i}',v,f,cc,'나뭇잎','나무 원형'))
        n=46;a=RG.uniform(0,tau,n);q=RG.random(n)**.5*.28;x,y=q*np.cos(a),q*np.sin(a);h=RG.uniform(.05,.13,n);w=.006;t=RG.uniform(0,tau,n);lx,ly=RG.normal(0,.035,(2,n))
        V=np.stack([np.c_[x-w*np.cos(t),y-w*np.sin(t),0*x],np.c_[x+w*np.cos(t),y+w*np.sin(t),0*x],np.c_[x+lx,y+ly,h]],1).reshape(-1,3)
        k=RG.random(n)[:,None];cc=np.repeat(np.array(rgb('4a6b26'))*(1-k)+np.array(rgb('93a94a'))*k,3,0);out.setdefault('풀',[]).append(fast(f'풀 {i}',V,np.arange(3*n).reshape(-1,3),cc,'나뭇잎','나무 원형'))
    for k,v in out.items():
        g=coll('원형 '+k)
        for o in v:
            for x in list(o.users_collection):x.objects.unlink(o)
            g.objects.link(o)
    root=bpy.context.scene.collection
    for k in out:
        g=bpy.data.collections['원형 '+k]
        if g.name in root.children:root.children.unlink(g)   # 화면에는 인스턴스만 나온다
        g.use_fake_user=True
    root.children.unlink(c);return out
def scatter(name,P,S,kind,cn=CN):
    """점마다 원형을 무작위로 심는 지오메트리 노드"""
    n=len(P);me=bpy.data.meshes.new(name);me.vertices.add(n);me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel())
    a=me.attributes.new('크기','FLOAT','POINT');a.data.foreach_set('value',np.asarray(S,np.float32));a=me.attributes.new('회전','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.c_[RG.normal(0,.035,(n,2)),RG.uniform(0,tau,n)].astype(np.float32).ravel())
    ob=bpy.data.objects.new(name,me);coll(cn).objects.link(ob);g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes;L=g.links;i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput');m=N.new('GeometryNodeMeshToPoints');ip=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=bpy.data.collections['원형 '+kind];ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    s=N.new('GeometryNodeInputNamedAttribute');s.data_type='FLOAT';s.inputs[0].default_value='크기';r=N.new('GeometryNodeInputNamedAttribute');r.data_type='FLOAT_VECTOR';r.inputs[0].default_value='회전'
    out=lambda q:next(x for x in q.outputs if x.enabled and x.name=='Attribute')
    L.new(i.outputs[0],m.inputs[0]);L.new(m.outputs[0],ip.inputs['Points']);L.new(ci.outputs[0],ip.inputs['Instance']);ip.inputs['Pick Instance'].default_value=True;L.new(out(r),ip.inputs['Rotation']);L.new(out(s),ip.inputs['Scale']);L.new(ip.outputs[0],o.inputs[0])
    ob.modifiers.new('심기','NODES').node_group=g;return ob
def forest(n=230000):
    x=RG.uniform(-2350,2350,n*3);y=RG.uniform(-60,3500,n*3);z=ground(x,y);rk=rockmask(x,y,z);d=pdist(x,y)
    ok=(z>26+noise(x,y,120,4,31)*9)&(rk<.35+RG.random(len(x))*.75)&(d>30);x,y,z,rk=[v[ok][:n] for v in (x,y,z,rk)]
    print('숲 나무',len(x));cx=RG.uniform(-2300,2300,16000);cy=RG.uniform(-40,2600,16000);cz=ground(cx,cy);k=(cz<30)&(pdist(cx,cy)>14)&(noise(cx,cy,110,4,44)>-.05)
    bx=RG.uniform(-520,460,14000);by=RG.uniform(885,1560,14000);bz=ground(bx,by);q=(bluehouse(bx,by)>.35+RG.random(14000)*.5)&(bz<34);C=np.array([np.mean(p,0) for i,t,p in R.W if i[0]!='r' and t.get('building') and 860<p[0][1]<1600])
    q&=np.min(np.hypot(bx[:,None]-C[None,:,0],by[:,None]-C[None,:,1]),1)>17;scatter('청와대 숲',np.c_[bx,by,bz-.3][q],RG.uniform(.7,1.25,q.sum()),'숲')
    scatter('동네 나무',np.c_[cx,cy,cz-.3][k],RG.uniform(.55,1.05,k.sum()),'숲')
    return scatter('북악산 숲',np.c_[x,y,z-.4],RG.uniform(.7,1.3,len(x))*(1-.35*rk)*(1-.25*np.clip((z-150)/150,0,1)),'숲')
def polypts(poly,n):
    P=np.array(poly);a,b=P.min(0),P.max(0);k=0;out=[]
    for _ in range(40):
        q=RG.uniform(a,b,(max(64,n*2),2));m=[R.inside(poly,*v) for v in q];out+=[v for v,s in zip(q,m) if s]
        if len(out)>=n:break
    return np.array(out[:n]).reshape(-1,2)
def garden(blocks):
    """OSM의 숲·잔디 구역에만 심는다. blocks: 비워 둘 (x,y,w,d,각도)"""
    def free(p,m):
        k=np.ones(len(p),bool)
        for x,y,w,d,a in blocks:
            a=math.radians(a);u=(p[:,0]-x)*math.cos(a)+(p[:,1]-y)*math.sin(a);v=-(p[:,0]-x)*math.sin(a)+(p[:,1]-y)*math.cos(a);k&=~((abs(u)<w/2+m)&(abs(v)<d/2+m))
        return k
    tr=[];pn=[];sh=[];gr=[];F=[];V=[]
    for i,t,p in R.W:
        if i[0]=='r':continue
        wd=t.get('natural')=='wood';gs=t.get('landuse')=='grass' or t.get('leisure')=='garden'
        if not(wd or gs):continue
        cx,cy=np.mean(p,0)
        if not R.inside(R.PAL,cx,cy):continue
        A=R.area(p)
        if A<30:continue
        T=polypts(p,int(A/(34 if wd else 420)));H=RG.random(len(T))
        if len(T):(tr if True else 0).append(T[H>.42]);pn.append(T[H<=.42])
        sh.append(polypts(p,int(A/(40 if wd else 260))));gr.append(polypts(p,int(A*(.35 if wd else 1.5))))
        V.append(p)
    cat=lambda l:np.concatenate([q for q in l if len(q)])
    for nm,l,k,m,(a,b) in (('궁 안 활엽수',tr,'활엽',3,(.8,1.35)),('궁 안 소나무',pn,'소나무',3,(.75,1.25)),('궁 안 떨기나무',sh,'떨기',1,(.7,1.7)),('궁 안 잔디 풀',gr,'풀',.2,(.8,1.5))):
        p=cat(l);p=p[free(p,m)];print(nm,len(p));scatter(nm,np.c_[p,np.full(len(p),.09)],RG.uniform(a,b,len(p)),k)
    return V
# ---------- 재질 ----------
def materials():
    m=bpy.data.materials.new('나뭇잎');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];a=N.new('ShaderNodeVertexColor');a.layer_name='Pigment';oi=N.new('ShaderNodeObjectInfo');hs=N.new('ShaderNodeHueSaturation')
    r=N.new('ShaderNodeMapRange');r.inputs[3].default_value=.72;r.inputs[4].default_value=1.22;L.new(oi.outputs['Random'],r.inputs[0]);L.new(r.outputs[0],hs.inputs['Value']);r2=N.new('ShaderNodeMapRange');r2.inputs[3].default_value=.475;r2.inputs[4].default_value=.515;L.new(oi.outputs['Random'],r2.inputs[0]);L.new(r2.outputs[0],hs.inputs['Hue'])
    L.new(a.outputs[0],hs.inputs['Color']);L.new(hs.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.55;p.inputs['Specular IOR Level'].default_value=.25
    t=N.new('ShaderNodeBsdfTranslucent');L.new(hs.outputs[0],t.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.3;L.new(p.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],N['Material Output'].inputs[0])
    m=bpy.data.materials.new('산 지면');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];a=N.new('ShaderNodeVertexColor');a.layer_name='Pigment';g=N.new('ShaderNodeNewGeometry')
    def nz(sc,det,vec=(1,1,1)):
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=vec;L.new(g.outputs['Position'],mp.inputs[0]);q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=det;L.new(mp.outputs[0],q.inputs['Vector']);return q.outputs[0]
    r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.55;r.inputs[4].default_value=1.2;L.new(nz(.05,9),r.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;L.new(a.outputs[0],mx.inputs[6]);L.new(r.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],p.inputs['Base Color'])
    b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.9;b.inputs['Distance'].default_value=3;L.new(nz(.09,8,(1,1,.35)),b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.95
