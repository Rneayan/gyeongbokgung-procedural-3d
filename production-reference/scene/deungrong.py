"""v08 등과 강녕전 앞마당.
청사초롱: 한국민족문화대백과 '청사초롱' 유물 사진(길쭉한 비단 통, 위 붉은 깁 약 3할, 아래 푸른 깁, 휜 쇠고리에 걸기)
사각유리등: 국립고궁박물관 소장품(폭·깊이 45cm, 높이 37cm, 옻칠 나무틀, 꽃 그림 유리, 처마에 걸기)
강녕전 앞: 한국민족문화대백과 '경복궁 강녕전' 사진(월대, 소맷돌 계단, 넓은 돌 어도, 양옆 풀). 월대 폭·깊이는 사진 비례로 어림함"""
import bpy,math,random
import numpy as np
from lib import rgb,B
from mathutils import Vector
S3=['d3cabb','cbbfae','dcd4c6']
def mix(a,b,t):return '%02x%02x%02x'%tuple(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(0,2,4))
def silk():
    """비단: 면 색 그대로 은은하게 비친다"""
    m=bpy.data.materials.get('등 비단')
    if m:return m
    m=bpy.data.materials.new('등 비단');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];v=N.new('ShaderNodeVertexColor');v.layer_name='Pigment'
    w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=75;w.inputs['Distortion'].default_value=1.2;w.inputs['Detail'].default_value=2;w.bands_direction='Z';g=N.new('ShaderNodeNewGeometry');L.new(g.outputs['Position'],w.inputs[0]);r=N.new('ShaderNodeMapRange');L.new(w.outputs[1],r.inputs[0]);r.inputs[3].default_value=.9;r.inputs[4].default_value=1.05;x=N.new('ShaderNodeVectorMath');x.operation='SCALE';L.new(v.outputs[0],x.inputs[0]);L.new(r.outputs[0],x.inputs['Scale'])
    L.new(x.outputs[0],p.inputs['Base Color']);sp=N.new('ShaderNodeSeparateColor');L.new(v.outputs[0],sp.inputs[0])
    def mr(s,a,b,c=0.,d=1.):r=N.new('ShaderNodeMapRange');L.new(s,r.inputs[0]);[setattr(r.inputs[i],'default_value',q) for i,q in((1,a),(2,b),(3,c),(4,d))];return r.outputs[0]
    def mt(op,a,b):q=N.new('ShaderNodeMath');q.operation=op;[L.new(z,q.inputs[i]) if hasattr(z,'links') else setattr(q.inputs[i],'default_value',z) for i,z in((0,a),(1,b))];return q.outputs[0]
    t=mt('MAXIMUM',mr(sp.outputs[0],.37,.64),mr(sp.outputs[2],.12,.36));hot=mt('POWER',t,2.2)   # 0=천 가장자리, 1=불꽃 옆
    m1=N.new('ShaderNodeMix');m1.data_type='RGBA';L.new(mt('MULTIPLY',hot,.10),m1.inputs[0]);hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.45;L.new(x.outputs[0],hs.inputs['Color']);L.new(hs.outputs[0],m1.inputs[6]);m1.inputs[7].default_value=(1,.50,.22,1);x2=N.new('ShaderNodeVectorMath');x2.operation='SCALE';L.new(m1.outputs[2],x2.inputs[0]);L.new(mr(hot,0,1,.95,2.1),x2.inputs['Scale']);L.new(x2.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.36;p.inputs['Roughness'].default_value=.7;p.inputs['Sheen Weight'].default_value=.4;return m
def cloth(b,x,y,top,h=.95,r=.135,seed=0):
    """청사초롱 천. top=윗면 높이"""
    R=random.Random(seed);ph=R.uniform(0,6.28);n=56;z=[0,.012,.03]+[.03+.269*i/12 for i in range(1,13)]+[.301]+[.301+.699*i/34 for i in range(1,35)];rr=[.80,.92,.99]+[1+.02*math.sin(9*u) for u in z[3:15]]+[1.012+.11*(u-.3) for u in z[15:]];V=[(x,y,top+.012)];F=[];C=[]
    for k,(u,q) in enumerate(zip(z,rr)):
        for i in range(n):
            a=math.tau*i/n;f=1+(.03+.10*u)*math.sin(5*a+ph+.5*u)+(.025+.05*u)*math.sin(11*a+2*ph+.4*u);V.append((x+r*q*f*math.cos(a),y+r*q*f*math.sin(a),top-h*u-.012*u*math.sin(3*a+ph)))
    for i in range(n):b.mesh([V[0],V[1+i],V[1+(i+1)%n]],[(0,1,2)],'a8261c')
    for k in range(len(z)-1):
        u=(z[k]+z[k+1])/2;glow=math.exp(-((u-.42)/.26)**2);c=mix('a3281d','e2583a',glow*.8) if u<.3 else mix('262f5e','5f72a8',glow*.9)
        b.mesh(V[1+k*n:1+(k+2)*n],[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],c)
def stand(w,s,b,x,y,z,e,seed):
    """걸이대: 유물의 휜 쇠고리 지팡이를 세운 모양. 받침돌은 연출"""
    s.box(x,y,z+.11,.42,.42,.22,'c9bfae');s.box(x,y,z+.26,.28,.28,.08,'d6cdbd');w.beam((x,y,z+.28),(x,y,z+2.28),.036,'3a231a',12,.028)
    q=[(x-e*.27*(1-math.cos(t)),y,z+2.28+.25*math.sin(t)) for t in np.linspace(0,math.pi*.86,9)];w.line(q,.017,'241a18',8);h=q[-1];top=h[2]-.10;w.beam(h,(h[0],y,top),.009,'241a18',6);cloth(b,h[0],y,top,seed=seed)
def glassbox(w,g,b,x,y,top,hang,k=1.,rot=0.,seed=0):
    """사각유리등. top=윗틀 높이, hang=고리가 걸리는 높이"""
    R=random.Random(seed);a=.225*k;h=.37*k;D='2c1812';ca,sa=math.cos(rot),math.sin(rot)
    def P(u,v,z):return(x+ca*u-sa*v,y+sa*u+ca*v,z)
    for e in(-1,1):
        for f in(-1,1):w.beam(P(e*a,f*a,top+.025*k),P(e*a,f*a,top-h-.035*k),.017*k,D,4);w.beam(P(e*a,f*a,top),(x,y,top+.24*k),.004,'6b5a3a',4)
    for i in range(4):
        t=i*math.pi/2;ct,st=math.cos(t),math.sin(t);Q=lambda u,v,z:P(ct*u-st*v,st*u+ct*v,z)
        for z,sg in((top,-1),(top-h,1)):   # 물결 모양 가로틀
            m=10;V=[]
            for j in range(m+1):
                u=-a+2*a*j/m;d=.022*k+.022*k*abs(math.cos(math.pi*1.5*(u/a)))**.7;V+=[Q(u,a+.008*k,z-sg*.016*k),Q(u,a+.008*k,z+sg*d)]
            w.mesh(V,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(m)],D);w.beam(Q(-a,a,z),Q(a,a,z),.014*k,D,4)
        q=a-.012*k;m=8;g.mesh([Q(-q+2*q*i/m,q,top-h+h*j/m) for j in range(m+1) for i in range(m+1)],[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(m) for i in range(m)],'ffe0a8')
        o=a+.001*k;bx=R.uniform(-.05,.05)*k   # 유리에 그린 난초와 매화
        for j in range(6):
            s=R.uniform(-1,1);l=[Q(bx+s*.15*k*u**1.6,o,top-h+.045*k+(.20*u-.10*abs(s)*u*u)*k) for u in(0,.35,.7,1)];b.line(l,.0035*k,'5f8a4e',4)
        for j in range(5):
            u,z=bx+R.uniform(-.12,.12)*k,top-h+R.uniform(.15,.29)*k;[b.beam(Q(u+.013*k*math.cos(q),o,z+.013*k*math.sin(q)),Q(u+.013*k*math.cos(q),o+.003,z+.013*k*math.sin(q)),.0095*k,['d4424c','e08a3c','c0507c'][j%3],7) for q in np.arange(5)*math.tau/5]
    w.beam((x,y,top+.24*k),(x,y,hang),.006,'4a3a26',5)
    w.beam((x,y,top-h+.01),(x,y,top-h+.05*k),.05*k,D,8)
def soft(ob):
    """천의 면 색을 꼭짓점에서 이어 가로 계단이 보이지 않게 한다. 홍색과 청색은 서로 섞지 않는다"""
    me=ob.data;nl=len(me.loops);li=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',li);at=me.color_attributes['Pigment'].data;c=np.empty(nl*4,np.float32);at.foreach_get('color',c);c=c.reshape(-1,4)
    k=li.astype(np.int64)*2+(c[:,0]>c[:,2]);n=len(me.vertices)*2;w=np.bincount(k,minlength=n);m=np.stack([np.bincount(k,c[:,i],n)/np.maximum(w,1) for i in range(4)],1);at.foreach_set('color',m[k].astype(np.float32).ravel());return ob
def nolight(obs):
    """등 바로 밑의 점조명이 등틀 아랫면을 하얗게 태우지 않도록 등 자체는 그 조명을 받지 않게 한다"""
    c=bpy.data.collections.get('등빛을 안 받는 등') or bpy.data.collections.new('등빛을 안 받는 등')
    for o in obs:
        if o.name not in c.objects:c.objects.link(o)
    for k in c.collection_objects:k.light_linking.link_state='EXCLUDE'
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.get('밤 세기'):o.light_linking.receiver_collection=c
def lit(ob,m=8):
    """유리면의 밝기: 안쪽 불꽃 자리가 가장 밝고 가장자리로 갈수록 어둡고 붉다(꼭짓점 색으로 부드럽게 잇는다)"""
    me=ob.data;n=(m+1)**2;i=np.arange(len(me.vertices))%n;u=(i%(m+1))/m*2-1;v=(i//(m+1))/m;d=np.exp(-(u*u/.62+((v-.42)/.46)**2));c0,c1=np.array((1.,.30,.05)),np.array((1.,.60,.20));C=(c0+(c1-c0)*d[:,None]**.8)*(.16+1.15*d[:,None])
    li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);me.color_attributes['Pigment'].data.foreach_set('color',np.c_[C[li],np.ones(len(li))].astype(np.float32).ravel());return ob
def court(CN):
    """강녕전 월대·계단·어도·드므·풀"""
    R=random.Random(12);U=R.uniform;o=bpy.data.objects['강녕전 기단'];v=np.array([o.matrix_world@Vector(p) for p in o.bound_box]);x0=(v[:,0].min()+v[:,0].max())/2;w0=np.ptp(v[:,0]);me=np.array([o.matrix_world@q.co for q in o.data.vertices]);G=.05
    H=me[:,2].max();body=me[me[:,2]>H-.15];yf=body[:,1].min();print('강녕전 기단',round(x0,2),round(w0,1),'앞면 y',round(yf,2),'윗면',round(H,2))
    s=B('강녕전 월대','화강암 v06',CN);W=w0*.5;D=6.4;T=min(H-.12,1.15);y0=yf-D;c=lambda:S3[R.randrange(3)]
    s.box(x0,y0+D/2+.2,(T+G)/2-.1,W-.5,D,T-G-.25,'a89f90')
    def course(a,b,hz,z):   # 장대석 줄쌓기
        L=math.dist(a,b);n=max(1,round(L/1.7));dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L;p=0;cut=sorted([0,L]+[L*(i+U(-.18,.18))/n for i in range(1,n)])
        for q,r in zip(cut,cut[1:]):m=(q+r)/2;s.box(a[0]+dx*m,a[1]+dy*m,z+hz/2,r-q-.014,.5,hz-.012,c(),math.atan2(dy,dx))
    xa,xb=x0-W/2,x0+W/2;hh=(T-.2-G)/2
    for k in range(2):
        z=G+k*hh;course((xa,y0+.25),(xb,y0+.25),hh,z)
        for x in(xa+.25,xb-.25):course((x,y0+.5),(x,yf),hh,z)
    for a,b in(((xa-.05,y0+.22),(xb+.05,y0+.22)),((xa+.22,y0+.5),(xa+.22,yf)),((xb-.22,y0+.5),(xb-.22,yf))):course(a,b,.2,T-.2)
    yy=y0+.5
    while yy<yf-.1:   # 바닥 박석
        d=min(U(.75,1.05),yf-yy);x=xa+.5
        while x<xb-.5:
            q=min(U(.9,1.5),xb-.5-x);s.box(x+q/2,yy+d/2,T-.06+U(0,.012),q-.02,d-.02,.12,c());x+=q
        yy+=d
    n=5;tr=.36;SW=4.6;rs=(T-G)/(n+1)
    def steps(cx,cy,dx,dy,wd):   # 바깥으로 내려가는 계단과 소맷돌
        px,py=-dy,dx;ang=math.atan2(py,px)
        for i in range(n):
            t=T-rs*(i+1);m=tr*(i+.5);s.box(cx+dx*m,cy+dy*m,(t+G)/2,wd,tr-.01,t-G,c(),ang)
        for e in(-1,1):
            ox,oy=cx+px*e*(wd/2+.17),cy+py*e*(wd/2+.17);L=n*tr+.25;pr=[(0,T+.02)]+[(L*u,G+.16+(T-.14-G)*(1-u)**.8*(1-.12*math.sin(math.pi*u))) for u in np.linspace(.12,.93,7)]+[(L,G+.2),(L+.04,G),(0,G)];k=len(pr)
            V=[(ox+dx*l+px*f*.15,oy+dy*l+py*f*.15,z) for f in(-1,1) for l,z in pr];s.mesh(V,[tuple(range(k)),tuple(reversed(range(k,2*k)))]+[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)],c())
    steps(x0,y0,0,-1,SW);steps(xa,y0+D*.55,-1,0,1.9);steps(xb,y0+D*.55,1,0,1.9)
    y=y0-n*tr-.1   # 어도: 넓은 돌 두 줄
    while y>370.2:
        d=U(1.3,1.9);q=U(-.35,.35);a,b=x0-2.05,x0+2.05;m=x0+q
        for l,r in((a,m),(m,b)):s.box((l+r)/2,y-d/2,G+.03+U(0,.02),r-l-.025,d-.025,.12,c())
        y-=d
    for e in(-1,1):   # 드므: 월대 모서리의 물 담은 쇠독
        k=B(f'강녕전 드므 {e}','단청 나무',CN,smooth=True);X,Y=x0+e*(W/2-1.1),y0+1.2;pf=[(.30,0),(.46,.12),(.56,.34),(.58,.52),(.63,.55),(.63,.59),(.54,.58),(.50,.46)];N=26;V=[(X+r*math.cos(math.tau*i/N),Y+r*math.sin(math.tau*i/N),T+.17+z) for r,z in pf for i in range(N)]
        k.mesh(V,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(pf)-1) for i in range(N)],'4a4442');k.mesh(V[-N:],[tuple(range(N))],'35506a');k.done();s.box(X,Y,T+.08,1.0,1.0,.17,c())
    s.done()
    pr=[q for q in bpy.data.collections['원형 풀'].objects];P=[]
    for i in range(520):   # 돌 틈과 어도 옆, 담장 밑의 풀
        m=i%4;e=R.choice((-1,1))
        if m<2:P.append((x0+e*(2.15+abs(R.gauss(0,.8))),U(370.5,y0-1.5),U(.5,1.)))
        elif m==2:P.append((x0+e*U(SW/2+.6,W/2),y0-abs(R.gauss(.12,.18)),U(.5,.95)))
        else:P.append((U(-28,30),370.6+abs(R.gauss(0,.35)),U(.6,1.2)))
    for i,(x,y,k) in enumerate(P):q=bpy.data.objects.new('강녕전 풀',pr[i%len(pr)].data);q.location=(x,y,G);q.scale=(k,)*3;q.rotation_euler[2]=U(0,6.28);bpy.data.collections[CN].objects.link(q)
    print('풀 원형',[(q.name,[round(t,2) for t in q.dimensions]) for q in pr][:3]);return x0,y0-n*tr,T,W,y0
