"""v15 마당: 불규칙한 판석과 돌 틈의 풀, 잔돌, 떨어진 꽃잎, 강녕전 앞 꽃밭과 화분, 담장길 물길.
판석·꽃밭·화분·괴석의 자리는 연출이다. 강녕전 어도와 월대는 deungrong.court가 이미 만들었다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import nature as N,kkot,seosu,kkotdam as K,plan_real as R
from lib import rgb
CN='19   마당  /  Yards';A=np.asarray;RG=np.random.default_rng(1919);G=.05
FLG=['cfc2ae','c0b29d','d8ccba','b7a996','c9b8a0','b9b0a4']
def clip(P,n,d):
    """볼록 다각형에서 p·n<=d 쪽만 남긴다"""
    o=[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];s,t=a@n-d,b@n-d
        if s<=0:o.append(a)
        if s*t<0:o.append(a+(b-a)*s/(s-t))
    return A(o).reshape(-1,2)
def flags(name,box,keep,sp=.62,gap=.055,h=.075,jit=.34,q=None,und=None):
    """박석: 크기가 제각각인 돌을 깔고, 틈 자리를 돌려준다. keep(x,y)=놓을 확률"""
    x0,x1,y0,y1=box;g=np.stack(np.meshgrid(np.arange(x0-sp,x1+2*sp,sp),np.arange(y0-sp,y1+2*sp,sp*.92),indexing='ij'),-1);g[:,1::2,0]+=sp/2;S=g.reshape(-1,2);S=S+RG.uniform(-jit,jit,S.shape)*sp;S=S[RG.random(len(S))>.16]   # 몇 개를 빼서 큰 돌을 만든다
    k=keep(S[:,0],S[:,1]);on=RG.random(len(S))<k;M=26;P=[];C=[];cr=[]
    for i in np.where(on)[0]:
        c=S[i];d=S-c;r=np.hypot(d[:,0],d[:,1]);nb=np.where((r>1e-6)&(r<sp*2.6))[0];nb=nb[np.argsort(r[nb])];p=c+A([[-1,-1],[1,-1],[1,1],[-1,1]])*sp*.95
        for j in nb:
            n=d[j]/r[j];p=clip(p,n,c@n+r[j]/2)
            if len(p)<3:break
        if len(p)<3:continue
        cr.append(p[RG.integers(len(p))]);a=RG.integers(len(p));cr.append((p[a]+p[(a+1)%len(p)])/2)
        if und is not None:   # 틈에 낀 이끼와 젖은 흙
            w=p-c;L=np.hypot(w[:,0],w[:,1])[:,None];a_=np.concatenate([c+w*(1+.05/np.maximum(L,.12)),c+w*(1+.17/np.maximum(L,.12))*RG.uniform(.97,1.03,(len(p),1))]).reshape(2,-1,2);a_=np.concatenate([a_,a_[:,:1]],1);o_=np.broadcast_to(c,(1,a_.shape[1],2));a_=np.concatenate([o_,a_]);zz=np.full(a_.shape[:2]+(1,),G+.004+.0007*(i%9));zz[2]=G-.004;und.grid(np.concatenate([a_,zz],-1)[None],np.broadcast_to(A([rgb('6f6a44') if i%3 else rgb('7a624a'),rgb('75714a') if i%3 else rgb('7d6650'),rgb('b9a27c')])[None,:,None],(1,)+a_.shape[:2]+(3,)))
        u=p-c;L=np.hypot(u[:,0],u[:,1])[:,None];p=c+u*(1-gap*RG.uniform(.55,1.5)/np.maximum(L,.12))
        for _ in range(2):q_=np.roll(p,-1,0);p=np.stack([p*.78+q_*.22,p*.22+q_*.78],1).reshape(-1,2)
        t=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))];z=np.linspace(0,t[-1],M+1);w=np.c_[np.interp(z,t,np.r_[p[:,0],p[0,0]]),np.interp(z,t,np.r_[p[:,1],p[0,1]])]
        rr=A([.02,.45,.86,.965,1.]);hh=A([1.04,1.03,1.,.72,-.4]);tilt=RG.normal(0,.010,2);X=c+(w-c)[None]*rr[:,None,None];Z=G+h*hh[:,None]*RG.uniform(.85,1.2)+((X-c)@tilt)+RG.normal(0,.0022,X.shape[:2])*(rr<.9)[:,None];Z[:,-1]=Z[:,0];P.append(np.concatenate([X,Z[...,None]],-1));C.append(A(rgb(FLG[RG.integers(len(FLG))]))*RG.uniform(.82,1.08))
    if not P:return np.zeros((0,2))
    s=q or K.Q();s.grid(A(P),A(C))
    if q is None:K.make(name,[(s,'화강암 v06')],CN)
    print(name,len(P));return A(cr)
def pebbles():
    """잔돌 원형 다섯"""
    if '원형 잔돌' in bpy.data.collections:return
    for i in range(5):
        t=np.linspace(0,tau,11);ph=np.linspace(pi/2,-.5,6);r=1+.16*np.sin(t[None]*2+i*1.7)*np.cos(ph)[:,None]+.10*np.sin(t[None]*3+i*2.9);r[:,-1]=r[:,0];q=K.Q();a,b,c=.05,.036+.006*(i%3),.028+.004*(i%2);X=np.stack([a*r*np.cos(ph)[:,None]*np.cos(t),b*r*np.cos(ph)[:,None]*np.sin(t),np.broadcast_to(c*np.sin(ph)[:,None]+.004,(6,11))],-1);q.grid(X[None],A(rgb(['a89c8c','8f8781','c8b9a2','b4a08a','99938f'][i])));K.make(f'잔돌 {i}',[(q,'화강암 v06')],'원형 잔돌')
    g=bpy.data.collections['원형 잔돌'];g.use_fake_user=True
    for p in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g.name in p.children:p.children.unlink(g)
def litter(name,P,cols,size=.035):
    """바닥에 떨어진 꽃잎과 잎"""
    n=len(P);a=RG.uniform(0,tau,n);s=size*RG.uniform(.6,1.3,n)[:,None];d=np.c_[np.cos(a),np.sin(a),RG.normal(0,.22,n)];e=np.c_[-np.sin(a),np.cos(a),RG.normal(0,.22,n)]*.55;p=np.c_[P,np.full(n,G+.016)] if P.shape[1]==2 else P;V=np.stack([p-d*s,p-e*s,p+d*s,p+e*s],1).reshape(-1,3);C=A([rgb(c) for c in cols])[RG.integers(0,len(cols),n)]*RG.uniform(.8,1.1,n)[:,None];return N.fast(name,V,np.arange(4*n).reshape(-1,4),np.repeat(C,4,0),'나뭇잎',CN)
def edges(per=1.5,Z=.17):
    """땅 위 17cm에서 기단·벽·나무 밑동을 가로로 자른 선을 따라 점을 찍는다. (자리, 바깥쪽)"""
    out=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.users_collection or not o.data.polygons or o.name.split('.')[0] in('담장','담장 끝','담장 모서리','독') or o.name.startswith(('풀','꽃','마당','담 밑','궁 안 잔디','원형')) or o.users_collection[0].name.startswith('원형'):continue
        W=A(o.matrix_world);bb=A([c[:] for c in o.bound_box])@W[:3,:3].T+W[:3,3];lo,hi=bb.min(0),bb.max(0)
        if lo[2]>Z or hi[2]<Z+.05 or hi[0]<-262 or lo[0]>262 or hi[1]<8 or lo[1]>785:continue
        me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);t=np.empty(n*3,'i');me.loop_triangles.foreach_get('vertices',t);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3];t=t.reshape(-1,3);z=v[t,2];k=(z.min(1)<Z)&(z.max(1)>Z)
        if len(me.materials)>1 or (me.materials and me.materials[0] and me.materials[0].name in('나뭇잎','물','Leaf')):
            mi=np.empty(n,'i');me.loop_triangles.foreach_get('material_index',mi);k&=~np.isin(mi,[i for i,m in enumerate(me.materials) if m and m.name in('나뭇잎','물')])
        T=v[t[k]]
        if not len(T):continue
        d=T[:,:,2]-Z;q=[];ok=np.zeros((len(T),3),bool);X=np.zeros((len(T),3,2))
        for i in range(3):
            j=(i+1)%3;c=d[:,i]*d[:,j]<0;w=np.where(c,d[:,i]/np.where(c,d[:,i]-d[:,j],1),0);X[:,i]=T[:,i,:2]+(T[:,j,:2]-T[:,i,:2])*w[:,None];ok[:,i]=c
        g=ok.sum(1)==2;X,ok,T=X[g],ok[g],T[g];i0=ok.argmax(1);i1=2-ok[:,::-1].argmax(1);r=np.arange(len(X));a,b=X[r,i0],X[r,i1];nm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,:2];L=np.hypot(*(b-a).T);nl=np.hypot(*nm.T);e=RG.poisson(L*per);e[nl<1e-9]=0;i=np.repeat(r,e)
        if len(i):u=RG.random(len(i))[:,None];out.append(np.c_[a[i]+(b[i]-a[i])*u,nm[i]/nl[i][:,None]])
    E=np.concatenate(out);x,y=E[:,0],E[:,1];k=(N.pdist(x,y)<=0)&(y>8)&(y<785)
    for a,b,c,d in((-196,-62,358,479),(-56,37,664,755),(-50,50,200,268)):k&=~((x>a)&(x<b)&(y>c)&(y<d))
    E=E[k];c=np.round(E[:,:2]/.22).astype(int);_,i=np.unique(c[:,0]*100003+c[:,1],return_index=True);return E[i]   # 겹친 면은 한 번만 센다
def field(boxes,n,s=.085,t=.12):
    """넓은 마당에 얼룩처럼 모인 풀자리. 건물·담·나무 밑동은 피하지 않아도 가려진다"""
    o=[]
    for (a,b,c,d) in boxes:
        m=int(n*(b-a)*(d-c));x,y=RG.uniform(a,b,m),RG.uniform(c,d,m);k=N.noise(x*s,y*s,1.,4,7);k=(k-k.mean())/(k.std()+1e-6);o.append(np.c_[x,y][RG.random(m)<np.clip((k-.55)/.9,0,1)**1.4])
    return np.concatenate(o)
def pot(b,x,y,s,c):
    """화분: 받침돌 위의 둥근 분"""
    P=A([(.0,.0),(.20,.0),(.23,.03),(.27,.14),(.31,.27),(.335,.36),(.365,.39),(.365,.43),(.33,.435),(.30,.40),(.0,.385)])*s;t=np.linspace(0,tau,29);X=np.stack([x+P[:,:1]*np.cos(t),y+P[:,:1]*np.sin(t),np.broadcast_to(P[:,1:]+G+.30,(len(P),29))],-1);C=np.broadcast_to(A(rgb(c)),X.shape).copy();C[-2:]=rgb('5a4434');z=P[:,1]/s;C[(z>.10)&(z<.16)]=A(rgb('3f66a8')) if c!='7a4024' else A(rgb('c98a55'));C[(z>.34)&(z<.40)]=C[(z>.10)&(z<.16)][0];b.grid(X[None].transpose(0,2,1,3),C[None].transpose(0,2,1,3))
def bed(s,x0,x1,y0,y1,rs,ks,h=.26):
    """낮은 돌테 꽃밭"""
    for (a,b,c,d),an in(((x0,y0,x1,y0),-pi/2),((x1,y0,x1,y1),0),((x0,y1,x0,y0),pi)):
        f=K.Face(a,b,an);L=math.hypot(c-a,d-b);n=max(1,round(L/.62));q=np.linspace(0,L,n+1);q[1:-1]+=RG.uniform(-.1,.1,n-1);w=np.diff(q)-.012;s.pillow(f,(q[:-1]+q[1:])/2,np.full(n,G+h/2),w,h,-.02,.05,K.col(K.STN,n),.05);s.box(f,0,L,-.18,-.0,G,G+h-.015,K.STN[1])
    k=0
    for i in range(int((x1-x0)*(y1-y0)*4.2)):
        x,y=rs.uniform(x0+.3,x1-.3),rs.uniform(y0+.28,y1-.2)
        if rs.random()<.75:kkot.bush(rs.choice(ks),x,y,G+h-.16,rs.uniform(.42,.72),CN,rs)
        else:kkot.green(x,y,G+h-.14,rs.uniform(.4,.7),CN,rs)
IVY=[(-63.23,y,0,h,n) for y,h,n in((366.5,1.9,9),(388.6,2.4,14),(400.6,1.5,7),(409.5,2.2,11),(424.5,2.0,10),(446,2.4,13),(462,1.8,9))]+[(-58.72,y,pi,h,n) for y,h,n in((361,2.2,11),(382.4,1.7,8),(391.5,2.4,14))]+[(119.29,494,pi,2.1,9),(-100.2,628.6,1.8,2.0,10)]   # 담쟁이: 벽면 x,y, 바라보는 방향, 높이, 줄기 수
def ivy(rs):
    st=K.Q();P=[];U=[]
    for x,y,a,h,n in IVY:
        f=K.Face(x,y,a);W=[(rs.gauss(0,.75),.05,rs.choice((rs.uniform(.5,1.2),rs.uniform(1.2,1.95),rs.uniform(1.95,2.65))),h*rs.uniform(.7,1.6)) for _ in range(round(n*1.7))]
        while W:
            u,z,d,L=W.pop();ps=[(u,z)]
            while L>0 and z<2.40:
                d+=rs.uniform(-.38,.38)+(pi/2-d)*.045;u+=cos(d)*.07;z=max(.05,z+sin(d)*.07);L-=.07;ps.append((u,z))
                if rs.random()<.075 and L>.3:W.append((u,z,d+rs.choice((-1,1))*rs.uniform(.6,1.2),L*.7))
                for _ in range(rs.choice((1,2,2,3))):P.append(f(u+rs.gauss(0,.055),.075+rs.random()*.07,z+rs.gauss(0,.05)));U.append((a,rs.random(),L))
            if len(ps)>2:st.path(f,ps,.018,.045,.014,'6b5240',.008)
    P=A(P).reshape(-1,3);U=A(U);n=len(P);a=U[:,0];s=RG.uniform(.055,.100,n)[:,None];r=RG.normal(-pi/2,.75,n);nx=np.c_[np.cos(a),np.sin(a),np.zeros(n)];t=np.c_[-np.sin(a),np.cos(a),np.zeros(n)];up=A([0,0,1.])
    d=t*np.cos(r)[:,None]+up*np.sin(r)[:,None]+nx*RG.uniform(.05,.55,n)[:,None];e=np.cross(nx,d);e/=np.linalg.norm(e,axis=1)[:,None];b=P-d*s*.5;V=np.stack([b,b+d*s*.45+e*s*.62+nx*s*.18,b+d*s*1.25,b+d*s*.45-e*s*.62+nx*s*.18],1).reshape(-1,3);k=RG.random(n)[:,None];C=A(rgb('2f5d34'))*(1-k)+A(rgb('8bb552'))*k;w=U[:,1]<.07;C[w]=A([rgb('d9673a'),rgb('e2a04a')])[RG.integers(0,2,int(w.sum()))]
    N.fast('담쟁이',V,np.arange(4*n).reshape(-1,4),np.repeat(C,4,0),'나뭇잎',CN);K.make('담쟁이 줄기',[(st,'단청 나무')],CN);print('담쟁이 잎',n)
def build():
    if CN in bpy.data.collections:return
    st=random.getstate();rs=random.Random(1919);N.coll(CN);pebbles();gr=[];pt=[];lf=[];s,soil,j=K.Q(),K.Q(),K.Q()
    fade=lambda v,a,b,w:np.clip((v-a)/w+.5,0,1)*np.clip((b-v)/w+.5,0,1)
    # 1 강녕전 앞뜰: 어도 옆으로 번지는 박석, 동서 온돌채로 가는 길
    o=bpy.data.objects['강녕전 기단'];v=A([o.matrix_world@q.co for q in o.data.vertices]);cx=(v[:,0].min()+v[:,0].max())/2;H=v[:,2].max();b=v[v[:,2]>H-.15];yf=b[:,1].min();xl,xr=b[:,0].min(),b[:,0].max();y0=yf-6.4;print('강녕전',[round(t,2) for t in(cx,yf,xl,xr,y0)])
    def k1(x,y):
        d=np.abs(x-cx);w=5.6+1.5*np.sin(y*.55+1)+.9*np.sin(y*1.3);m=np.clip((w-d)/1.6,0,1)*.96*fade(y,370.6,y0-.25,.5);p=np.clip((1.35-np.abs(y-(y0-3.3)-.35*np.sin(x*.5)))/.5,0,1)*(d<24.5)*.97;m=np.maximum(m,p);m[d<2.12]=0;m[(np.abs(x-cx)<9.4)&(y>y0-.3)]=0;return m
    gr.append(flags('강녕전 뜰 박석',(cx-25,cx+25,370.4,y0),k1,.66,q=s,und=soil))
    for a,b_ in((xl+.2,cx-9.3),(cx+9.3,xr-.2)):bed(s,a,b_,yf-1.55,yf-.12,rs,('모란','영산홍','철쭉','들꽃'));soil.grid(A([[[a,yf-1.5,G+.20],[a,yf,G+.20]],[[b_,yf-1.5,G+.20],[b_,yf,G+.20]]])[None],A(rgb('8a6a4e')));lf.append(np.c_[RG.uniform(a-.5,b_+.5,260),yf-1.6-np.abs(RG.normal(0,.7,260))])
    import amisan as AM;from lib import B;bs=B('마당 돌물확','화강암 v06',CN,smooth=True);wt=B('마당 돌물확 물','Water',CN)
    for e in(-1,1):
        for i in range(3):   # 월대 앞 화분
            x,y=cx+e*(4.1+1.5*i),y0-.62;s.box(K.Face(x-.33,y-.33,-pi/2),0,.66,-.66,0,G,G+.30,K.STN[i]);pot(j,x,y,1.05-.08*(i%2),('e8e4da','7a4024','dfe6ea')[i]);kkot.bush(('영산홍','철쭉','모란')[i],x,y,G+.62,.44,CN,rs)
        x,y=cx+e*13.4,y0+1.2;AM.basin(bs,wt,x,y,G+.30,1.35);s.box(K.Face(x-.62,y-.62,-pi/2),0,1.24,-1.24,0,G,G+.30,K.STN[0])   # 돌물확
    bs.done();wt.done()
    # 2 담장길: 가운데 박석과 동쪽 물길
    gr.append(flags('담장길 박석',(-62.6,-59.6,352,478),lambda x,y:np.clip((.92+.25*np.sin(y*.42)-np.abs(x+61.15+.18*np.sin(y*.23)))/.35,0,1)*.95,.60,q=s,und=soil))
    f=K.Face(-59.45,403,pi);f2=K.Face(-59.0,346,0)
    for g_,L in((f,57.),(f2,57.)):n=round(L/1.15);c=np.linspace(0,L,n+1);c[1:-1]+=RG.uniform(-.15,.15,n-1);w=np.diff(c)-.012;s.pillow(g_,(c[:-1]+c[1:])/2,np.full(n,G+.03),w,.16,.0,.02,K.col(K.STN,n),.03);[s.box(g_,a,b_,-.17,.0,G-.1,G+.10,K.STN[i%5]) for i,(a,b_) in enumerate(zip(c[:-1]+.006,c[1:]-.006))]
    soil.grid(A([[[-59.28,346,G+.012],[-59.28,403,G+.012]],[[-59.17,346,G+.012],[-59.17,403,G+.012]]])[None],A(rgb('5f5048')))
    # 3 꽃담 앞길, 십장생 굴뚝 앞
    J=K.JK;gr.append(flags('꽃담 앞길 박석',(56.6,60.6,478,511),lambda x,y:np.clip((1.15+.3*np.sin(y*.5)-np.abs(x-58.75-.2*np.sin(y*.31)))/.4,0,1)*.95,.64,q=s,und=soil));gr.append(flags('굴뚝 앞 박석',(J['cx']-6,J['cx']+6,497.4,J['yn']-.9),lambda x,y:np.clip((4.6+.6*np.sin(y*2)-np.abs(x-J['cx']))/1.2,0,1)*np.clip((y-498.1)/.8,0,1)*np.clip((J['yn']-1.45-y)/.15,0,1)*.95,.62,q=s,und=soil))
    # 4 장고: 문에서 돌단까지
    ax=Vector((-21.65,-5.45)).normalized();O=Vector((-87.6,635.1));P0=O-ax*6
    def k4(x,y):u=(x-P0.x)*ax.x+(y-P0.y)*ax.y;w=np.abs(-(x-P0.x)*ax.y+(y-P0.y)*ax.x);return np.clip((1.5+.3*np.sin(u*1.3)-w)/.4,0,1)*np.clip((8.7-u)/.2,0,1)*np.clip(u/.6,0,1)*.96
    gr.append(flags('장고 박석',(-92,-80,629,641),k4,.60,q=s,und=soil))
    WX,WY=-41.4,410.4;gr.append(flags('우물 둘레 박석',(WX-6,WX+6,WY-6,WY+6),lambda x,y:np.clip((np.hypot(x-WX,y-WY)-2.75)/.12,0,1)*np.clip((4.0+.5*np.sin(np.arctan2(y-WY,x-WX)*3)-np.hypot(x-WX,y-WY))/.7,0,1)*.95,.60,q=s,und=soil))
    ivy(rs)
    T=[o.location for o in bpy.data.objects if o.name.split(' ')[0] in('느티','회화','노송','은행','버들') and o.users_collection]   # 꽃담 서쪽 뜰과 굴뚝 뒤 빈 자리의 나무
    for nm,x,y,k in(('큰 회화 5',50.2,485.5,.80),('큰 느티 1',45.5,498.5,.86),('큰 은행 8',51.0,508.0,.80),('큰 느티 0',90.5,517.5,.92),('큰 회화 5',107.5,518.5,.98),('큰 은행 8',118.5,520.5,.9)):
        if nm in bpy.data.objects and all(math.hypot(t.x-x,t.y-y)>5 for t in T):q_=bpy.data.objects.new('마당 나무',bpy.data.objects[nm].data);q_.location=(x,y,.03);q_.scale=(k,k,k*1.02);q_.rotation_euler[2]=rs.uniform(0,6.28);bpy.data.collections[CN].objects.link(q_)
    # 5 온 궁의 기단·담 밑: 풀, 잔돌, 이끼 낀 자리
    E=edges();print('밑동 자리',len(E));m=len(E);t=np.abs(RG.normal(0,.15,m))+.02;p=E[:,:2]+E[:,2:]*t[:,None];gr_=[np.c_[p,np.full(m,G-.01)]];sz=[RG.uniform(.45,1.35,m)*np.clip(1.25-t*1.4,.5,1.2)]
    for q in gr:
        n=len(q);w=RG.random(n)<.92;q=q[w];gr_.append(np.c_[q,np.full(len(q),G-.005)]);sz.append(RG.uniform(.45,1.25,len(q)))
    W=[(-96,-9.5,24,104),(9.5,96,24,104),(-150,-86,62,128),(118,205,520,566)];q=field(W,2.4);print('풀자리',len(q));gr_.append(np.c_[q,np.full(len(q),G-.01)]);sz.append(RG.uniform(.45,1.45,len(q)));lf0=field(W,1.1,.05)
    P=np.concatenate(gr_);N.scatter('마당 풀',P,np.concatenate(sz),'풀',CN)
    t=np.abs(RG.normal(0,.55,m));a=RG.normal(0,.3,(m,2));q=[np.c_[E[:,:2]+E[:,2:]*t[:,None]+a*.4]]
    for (x0,x1,ya,yb,n) in((-28,28,370.6,390,2600),(-63.1,-59.6,352,478,2600),(54,62,478,511,2600),(84,119,497,502.4,1200),(-104,-80,611,658,2200)):q.append(np.c_[RG.uniform(x0,x1,n),RG.uniform(ya,yb,n)])
    q=np.concatenate(q);N.scatter('마당 잔돌',np.c_[q,np.full(len(q),G)],np.minimum(RG.gamma(1.6,.22,len(q))+.16,1.5),'잔돌',CN)
    y=RG.uniform(354,476,2600);lf+=[np.c_[-63.2+np.abs(RG.normal(0,.75,2600)),y]];y=RG.uniform(480,508,2000);lf+=[np.c_[60.6-np.abs(RG.normal(0,1.2,2000)),y]];lf+=[np.c_[RG.uniform(85,119,700),502.4-np.abs(RG.normal(0,.9,700))]]
    litter('떨어진 꽃잎',np.concatenate(lf),['f7a8bd','f08aa8','fbd3da','e86f8f','e9a24a','8fae55'],.040)
    q=np.concatenate([lf0]+[np.c_[RG.uniform(a,b,int((b-a)*(d-c)*.35)),RG.uniform(c,d,int((b-a)*(d-c)*.35))] for a,b,c,d in W]);litter('마당 낙엽',q,['b98a4a','8f9a4e','c9a35a','a5643c','7d8a46'],.040);N.scatter('넓은 마당 잔돌',np.c_[(z_:=np.concatenate([np.c_[RG.uniform(a,b,int((b-a)*(d-c)*.9)),RG.uniform(c,d,int((b-a)*(d-c)*.9))] for a,b,c,d in W])),np.full(len(z_),G)],np.minimum(RG.gamma(1.6,.26,len(z_))+.16,1.6),'잔돌',CN)
    k=E[RG.random(m)<.55];litter('담 밑 마른 잎',k[:,:2]+k[:,2:]*np.abs(RG.normal(0,.5,len(k)))[:,None],['b98a4a','8f9a4e','6f8a45','c9a35a','a5643c'],.034)
    K.make('마당 돌',[(s,'화강암 v06')],CN);K.make('마당 흙',[(soil,'마사토')],CN);K.make('마당 화분',[(j,'옹기')],CN);random.setstate(st);print('마당 풀',len(P),'잔돌',len(q))
def lamps():
    """저녁 등불(연출): 꽃담 앞길, 담장길, 굴뚝, 장고, 우물에 청사초롱"""
    if '마당 등대' in bpy.data.objects:return
    import deungrong as DR,toon;from lib import B
    w,s,b=B('마당 등대','단청 나무',CN),B('마당 등 받침','화강암 v06',CN),B('마당 등 비단','등 비단',CN,smooth=True);LD={};J=K.JK;n=0;ax=Vector((-21.65,-5.45)).normalized();O=Vector((-87.6,635.1));q=lambda u,v:(O.x+ax.x*u-ax.y*v,O.y+ax.y*u+ax.x*v)
    P=[(57.0,y,-1,70) for y in(481.5,487.5,493.5,499.5,505.5)]+[(-62.72,y,-1,48) for y in(362,371.5,381,390.5,404,410,421.5,429,441,450.5,460,469.5)]+[(J['cx']-3.5,500.9,-1,80),(J['cx']+3.5,500.9,1,80),(-38.2,413.4,1,55),(-44.6,413.4,-1,55)]+[(*q(1.0,1.95),1,42),(*q(1.0,-2.1),-1,42)]
    for x,y,e,en in P:
        DR.stand(w,s,b,x,y,G-.02,e,n);n+=1;d=LD.get(en)
        if not d:d=LD[en]=bpy.data.lights.new(f'마당 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=.2
        o=bpy.data.objects.new('마당 등 빛',d);o.visible_glossy=False;o.location=(x-e*.27,y,1.18);bpy.data.collections[CN].objects.link(o)
    d=bpy.data.lights.new('장고 빛','POINT');d['밤 세기']=130.;d.color=(1,.66,.36);d.shadow_soft_size=.9   # 독 위로 내리는 은은한 빛(연출)
    for u,z in((3.2,3.5),(9.5,4.6),(16.5,5.2)):o=bpy.data.objects.new('장고 빛',d);o.location=(*q(u,.3),z);bpy.data.collections[CN].objects.link(o)
    DR.nolight([w.done(),DR.soft(b.done())]);s.done();print('마당 등',n)
