"""v24 흥례문 앞길: 광화문에서 흥례문까지 가운데 길을 세 갈래 돌길로 다시 깔고, 나무 둘레를 잔디밭으로 넓히고, 문과 관청의 기단을 다시 쌓는다.
자료로 확인한 것: 궁궐의 어도는 세 갈래이고 가운데가 한 단 높다(근정전 조정과 같은 방식). 돌의 크기, 잔디밭 모양, 꽃과 걸상 자리는 연출이다."""
import bpy,bmesh,math,random
import numpy as np
from math import sin,cos,pi,tau
import deungrong as DR
import nature as N,kkotdam as K,apmadang as AP,jojeong as JJ,naejeon as NJ,jogak as J,madang as M,kkot
from lib import B
A=np.asarray;RG=np.random.default_rng(2424);CN='29   흥례문 앞길  /  Processional way';G=.05;PAL=JJ.PAL;Y0=67.4
def clear():
    """납작한 상자로 깔았던 가운데 길을 걷어낸다"""
    o=bpy.data.objects['마당 박석'];bm=bmesh.new();bm.from_mesh(o.data);mw=o.matrix_world;F=[]
    for f in bm.faces:
        c=mw@f.calc_center_median()
        if abs(c.x)<4.2 and 8.5<c.y<105.8:F.append(f)
    bmesh.ops.delete(bm,geom=F,context='FACES');bm.to_mesh(o.data);bm.free();print('걷은 길',len(F))
def drop(nm,test):
    """앞 판에서 만든 조각 가운데 새 잔디밭과 겹치는 것을 걷는다. test(중심 x, y, z) → 지울 면"""
    o=bpy.data.objects.get(nm)
    if not o:return 0
    m=o.data;n=len(m.polygons);c=np.empty(n*3,np.float32);m.polygons.foreach_get('center',c);c=c.reshape(-1,3);k=np.nonzero(test(c[:,0],c[:,1],c[:,2]))[0]
    if len(k):
        bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[int(i)] for i in k],context='FACES');bm.to_mesh(m);bm.free()
    return len(k)
def lanes(s,soil,ya,yb):
    """어도: 가운데 두 줄이 높고, 경계석을 사이에 두고 양옆 길이 낮다"""
    def row(xa,xb,z,lo,hi,h,ed=.026):y=ya+JJ.cut(yb-ya,lo,hi);n=len(y)-1;AP.stones(s,np.full(n,(xa+xb)/2),(y[1:]+y[:-1])/2,xb-xa-.016,np.diff(y)-.016,0,z-h,h+RG.uniform(-.006,.006,n),AP.col(PAL,n),ed)
    row(-1.22,-.002,.285,1.0,1.9,.20,.018);row(.002,1.22,.285,1.0,1.9,.20,.018)
    for e in(-1,1):
        for a,b,z,lo,hi,h in((1.22,1.52,.30,1.4,2.4,.26),(1.52,2.42,.205,.8,1.5,.14),(2.42,3.28,.205,.8,1.5,.14),(3.28,3.58,.225,1.4,2.4,.22)):row(*sorted((e*a,e*b)),z,lo,hi,h)
    soil.grid(A([[[-3.5,ya,.115],[-3.5,yb,.115]],[[3.5,ya,.115],[3.5,yb,.115]]])[None],AP.rgb('6b5f4c'))
    n=int((yb-ya)*9);x=RG.choice([-2.42,2.42,-1.53,1.53,0,-3.27,3.27],n)+RG.normal(0,.012,n);y=RG.uniform(ya,yb,n);w=N.noise(x*.2,y*.12,1.,3,24)>.46;return np.c_[x,y][w]
def groups(T,d=8.6):
    left=[tuple(t) for t in T];O=[]
    while left:
        g=[left.pop()];k=0
        while k<len(g):
            for t in left[:]:
                if math.dist(t,g[k])<d and (t[1]-Y0)*(g[0][1]-Y0)>0:g.append(t);left.remove(t)
            k+=1
        O.append(g)
    return O
def outline(C,r,ok):
    """나무 무리를 넉넉히 두르는 잔디밭의 외곽. 길과 건물에는 들어가지 않는다"""
    C=A(C,float);c=C.mean(0);t=np.linspace(0,tau,97)[:-1];rho=np.arange(.6,24,.1);X=c[0]+np.cos(t)[:,None]*rho;Y=c[1]+np.sin(t)[:,None]*rho;f=-np.log(sum(np.exp(-.9*(np.hypot(X-x,Y-y)-r)) for x,y in C))/.9;f=f+.9*np.sin(X*.33+1)*np.cos(Y*.29);k=(f<0)&ok(X,Y);bad=~k;i=np.where(bad.any(1),bad.argmax(1),k.shape[1])-1;R_=rho[np.maximum(i,0)]
    for _ in range(3):R_=np.minimum(R_,(np.roll(R_,1)+2*R_+np.roll(R_,-1))/4)
    for _ in range(6):R_=(np.roll(R_,1)+2*R_+np.roll(R_,-1))/4
    P=np.c_[c[0]+np.cos(t)*R_,c[1]+np.sin(t)*R_];return np.r_[P,P[:1]],c
def lawn(s,gs,B_,c,skip,rs,T_,E_):
    """잔디밭 하나: 살짝 부푼 땅, 둥근 경계석, 잔디결, 가장자리 풀과 꽃"""
    gs.grid(np.stack([np.c_[c+(B_-c)*u,np.full(len(B_),G+z)] for u,z in((.02,.10),(.5,.095),(.88,.075),(1.,.03))])[None],AP.rgb('6f8a45'));AP.curb(s,B_,.20,.15,.62,['b9ad9b','a89c8a','c9bfae','9c9284'])
    lo,hi=B_.min(0),B_.max(0);gx,gy=np.meshgrid(np.arange(lo[0],hi[0],.52),np.arange(lo[1],hi[1],.52));gx=(gx+RG.uniform(-.14,.14,gx.shape)).ravel();gy=(gy+RG.uniform(-.14,.14,gy.shape)).ravel();d=AP.dseg(B_,gx,gy);k=AP.inpoly(B_[:-1],gx,gy)&(d>.30)&skip(gx,gy);T_.append(np.c_[gx,gy,np.full(len(gx),G+.075),np.where(d<.62,.55,1.05)*RG.uniform(.9,1.12,len(gx))][k])
    e=AP.res(B_,.15);e=e+RG.normal(0,.09,e.shape);E_.append(e);q=AP.res(B_,1.9)[:-1];n=0
    for x,y in q:
        if RG.random()<.45:continue
        v=c-(x,y);v=v/np.linalg.norm(v);u,w=x+v[0]*1.0,y+v[1]*1.0
        for _ in range(rs.randrange(1,4)):
            a,b,z=u+rs.gauss(0,.55),w+rs.gauss(0,.45),rs.uniform(.42,.80)
            if AP.inpoly(B_[:-1],A([a]),A([b]))[0] and AP.dseg(B_,A([a]),A([b]))[0]>.35 and skip(A([a]),A([b]))[0]:
                k_=rs.choice(('철쭉','영산홍','모란','들꽃','들꽃','풀'));(kkot.green(a,b,G+.03,z,CN,rs) if k_=='풀' else kkot.bush(k_,a,b,G+.03,z,CN,rs));n+=1
    return n
def lamps(PS,T):
    """저녁: 길가 등을 밝히고, 잔디밭 가장자리에 등대, 나무 밑동에 올려 비추는 빛"""
    w,q,b=B('앞길 등대','단청 나무',CN),B('앞길 등 받침','화강암 v06',CN),B('앞길 등 비단','등 비단',CN,smooth=True);L={}
    def dat(en,r):
        if (en,r) not in L:d=L[en,r]=bpy.data.lights.new(f'앞길 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        return L[en,r]
    def light(x,y,z,en,r=.2):o=bpy.data.objects.new('앞길 등 빛',dat(en,r));o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.startswith('앞마당 등 빛') and abs(o.location.x)<50 and 9<o.location.y<104 and o.location.z<1.5:o.data=dat(190 if abs(o.location.x)<6 else 130,.2)
    n=0
    for P in PS:
        c=P[:-1].mean(0);R_=np.linalg.norm(P[:-1]-c,axis=1);t=math.atan2(Y0-c[1],-c[0])
        for k in(-.9,.5,1.9):
            i=int(round((t+k)%tau/tau*96))%96;u=(P[i]-c)/R_[i];x,y=P[i]-u*.7
            if min(math.dist((x,y),p) for p in T)<1.6:continue
            e=1 if u[0]>0 else -1;DR.stand(w,q,b,x,y,G+.05,-e,2400+n);light(x+e*.27,y,1.2,130);n+=1
    for i,(x,y) in enumerate(T):
        a=math.atan2(-y+Y0,-x)+(.5 if i%2 else -.5);light(x+cos(a)*1.45,y+sin(a)*1.45,.55,95,.35)
    DR.nolight([w.done(),DR.soft(b.done())]);q.done();print('등대',n)
def yard(s,PS,T,rs):
    """마사토 마당: 관청으로 가는 디딤돌 길, 흩어진 자갈과 낙엽"""
    C=['b9ad9b','a89c8a','c9bfae','9c9284','b2a594'];clear_=lambda x,y,d:all(not AP.inpoly(P[:-1],A([x]),A([y]))[0] and AP.dseg(P,A([x]),A([y]))[0]>d for P in PS)
    for P in([(-6.2,24.5),(-14,25.5),(-22,25.2),(-30,24.6)],[(6.2,20.5),(13,19.2),(20.6,16.6)]):
        for x,y in AP.res(AP.smooth(P,2),.82):
            for e in(-.42,.42):
                u,v=x+rs.gauss(0,.07),y+e+rs.gauss(0,.07)
                if clear_(u,v,.35):N_=9;t=np.sort(RG.uniform(0,tau,N_));r=RG.uniform(.27,.40)*(1+.12*np.sin(2*t+rs.random()*6));slab(s,u,v,t,r,G+.055,AP.col(C,1)[0])
    n=5200;x=RG.uniform(-52,50,n);y=RG.uniform(9.5,104,n);w=N.noise(x*.11,y*.11,2.,3,5);k=(np.abs(x)>5.6)&(np.abs(y-Y0+.6)>3.2)&(w>.47)
    for P in PS:k&=~AP.inpoly(P[:-1],x,y)
    x,y=x[k],y[k];r=np.exp(RG.normal(math.log(.030),.42,len(x)));AP.stones(s,x,y,r*2,r*1.5,RG.uniform(0,pi,len(x)),G-r*.35,r*1.25,AP.col(C,len(x)),.45*r);print('자갈',len(x))
def slab(s,x,y,t,r,z,c):
    P=np.c_[x+r*np.cos(t),y+r*np.sin(t)];P=np.r_[P,P[:1]];o=A([x,y]);s.grid(np.stack([np.c_[o+(P-o)*u,np.full(len(P),h)] for u,h in((.02,z),(.86,z),(.97,z-.012),(1.,z-.075))])[None],c)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2424);rs=random.Random(2424);AP.turfproto();clear();s,soil,gs,w=(K.Q() for _ in range(4));g=lanes(s,soil,8.9,105.55);bk=B('앞길 속돌','화강암 v06',CN)
    NJ.bases(s,bk,[n for n in('수문장청 기단','수문장청 기단.001','영군직소 기단','협생문 기단','용성문 기단') if n in bpy.data.objects]);bk.done()
    T=AP.trees((-57,55,10,106))
    def ok(x,y):
        a=np.abs(x);k=(a>7.4)&(np.abs(y-Y0)>4.3)&(y>9)&(y<103.6)&(x>-51.5)&(x<49.5);k&=~((a<30)&(y>85.5));k&=~((np.abs(x+33.4)<9.6)&(y<25.5))&~((np.abs(x-27.3)<6.0)&(y<21.5));k&=~((np.abs(x-56)<5.5)&(np.abs(y-65.7)<7))
        return k
    skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v in T],0)>2.35
    T_,E_=[],[];n=m=0;PS=[]
    for q in groups(T):
        c=A(q).mean(0)
        if not ok(c[:1],c[1:])[0]:continue
        P,c=outline(q,6.6,ok)
        if np.ptp(P[:,0])<5:continue
        n+=lawn(s,gs,P,c,skip,rs,T_,E_);m+=1;PS.append(P)
        for _ in range(2):   # 가장자리에 걸상과 자연석
            i=rs.randrange(len(P)-1);x,y=P[i]+(P[i]-c)/np.linalg.norm(P[i]-c)*.85
            if ok(A([x]),A([y]))[0]:t=P[(i+1)%96]-P[i-1];AP.bench(w,s,x,y,math.atan2(t[1],t[0]))
    def over(x,y,z):
        k=np.zeros(len(x),bool)
        for P in PS:k|=AP.inpoly(P[:-1],x,y)
        return k&(np.abs(x)>6)&(y>8)&(y<106)&(z<.75)
    print('걷은 옛 테두리',[drop(nm,over) for nm in('앞마당 돌','앞마당 나무 소품','앞마당 잔디 땅')]);yard(s,PS,T,rs);lamps(PS,T)
    T_=np.concatenate(T_);N.scatter('앞길 잔디결',T_[:,:3],T_[:,3],'잔디결',CN);E_=np.concatenate(E_);q=np.r_[np.c_[E_,np.full(len(E_),G)],np.c_[g,np.full(len(g),.17)]];N.scatter('앞길 풀',q,RG.uniform(.35,1.05,len(q))*np.r_[np.ones(len(E_)),np.full(len(g),.55)],'풀',CN)
    K.make('앞길 돌',[(s,'화강암 v06')],CN);K.make('앞길 흙',[(soil,'마사토')],CN);K.make('앞길 잔디 땅',[(gs,'grass_path_2')],CN);K.make('앞길 걸상',[(w,'단청 나무')],CN);random.setstate(st);print('잔디밭',m,'잔디결',len(T_),'꽃',n)
