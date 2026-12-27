"""v19 집옥재 일곽: 벽돌 옆벽을 세운 맞배집 집옥재, 팔각 이층 팔우정, 둘을 잇는 복도, 앞뜰.
자리와 크기는 OSM 외곽선(224707447, 791760601)을 따랐다. 자료로 확인한 것: 정면 5칸·측면 4칸 단층 맞배, 처마를 내지 않은 벽돌 옆벽과 뒷벽, 뒷벽의 둥근 창(만월창), 세로 현판, 용마루의 마주 보는 용 두 마리, 팔각 평면의 이층 팔우정과 팔각 초석, 세 건물을 잇는 복도.
벽돌 색과 띠, 합각의 꽃판, 용의 생김새, 앞뜰의 나무·괴석·등은 연출이다. 협길당은 앞서 지은 것을 그대로 둔다."""
import bpy,math,random,types,pathlib
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import lib
from lib import B,mul
import palace as P,palace_real as PR,hyang as HY,gates as GT,nature as N,kkotdam as K,apmadang as AP,jogak as J,madang as M,kkot,seosu
from jogak import V,el,cp,bx,sy,mix,spir
A=np.asarray;RG=np.random.default_rng(1919);CN='23   집옥재와 팔우정  /  Jibokjae';G=.06
CX,CY=-103.9,829.8;WX,DY,HW,RISE=9.1,7.1,9.2,4.7;PZ,H=1.50,4.7;BASE=PZ+H+.42;XW=9.72   # 지붕 밑면과 벽돌벽 바깥면
BR=['8f918e','9b9c97','7f8486','a6a39b','898b89','94908a'];RB=['a8604a','b56b52','9a5543'];TILE='46566a'
top=lambda y:BASE+RISE*np.interp(np.abs(y)/HW,[0,.3,.62,1],[1,.58,.24,0])
# ---------- 벽돌 ----------
def bricks(q,f,u0,u1,z0,tp,skip=None,bw=.42,bh=.142,pal=BR,o0=0.):
    """어긋쌓기 벽돌. tp(u)=벽 위쪽 선, skip(u,z)=비울 자리"""
    U,Z,W,C=[],[],[],[];zm=float(np.max(tp(np.linspace(u0,u1,60))))
    for j in range(int((zm-z0)/bh)+1):
        z=z0+(j+.5)*bh;e=np.arange(u0-(j%2)*bw/2,u1,bw);a=np.maximum(e,u0);b=np.minimum(e+bw,u1);k=(b-a>.08)&(np.minimum(tp(a),tp(b))>z+bh*.2)
        if skip is not None:k&=~skip((a+b)/2,np.full(len(a),z))
        band=j%14==9;n=int(k.sum());U.append(((a+b)/2)[k]);W.append((b-a)[k]-.020);Z.append(np.full(n,z));C.append(K.col(RB if band else pal,n,.86,1.10))
    U,Z,W,C=(np.concatenate(v) for v in(U,Z,W,C));q.pillow(f,U,Z,W,bh-.018,o0-.01,.045,C,.05,4,.18)
    x=np.linspace(u0,u1,49);g=np.stack([np.stack([f(x[:-1],o0-.004,z0),f(x[:-1],o0-.004,tp(x[:-1]))],1),np.stack([f(x[1:],o0-.004,z0),f(x[1:],o0-.004,tp(x[1:]))],1)],1);q.grid(g,rgb_('6f6a62'))
rgb_=AP.rgb
def rose(q,f,u,z,r):
    """합각의 꽃판: 겹꽃과 넝쿨 테"""
    q.rings(f,u,z,[(0,.03,'7d3f31'),(r*.80,.03,'7d3f31'),(r*.82,.10,'c9b89e'),(r*.94,.12,'e2d3b8'),(r*1.0,.06,'b8a68a')],36)
    for n,rr,a,b,c,c1,o in((14,.60,.21,.12,'c2604a','8f3f30',.035),(10,.40,.20,.13,'dc8a6c','b4573f',.075),(7,.20,.15,.11,'efc3a0','cf7c5c',.115)):
        t=tau*np.arange(n)/n+o*9;q.relief(f,u+rr*r*np.cos(t),z+rr*r*np.sin(t),a*r,b*r,t,o,.05,c,c1,'petal')
    q.relief(f,u,z,.13*r,.13*r,0,.15,.05,'f0cf7a','c99a45')
def walls():
    """벽돌 옆벽과 뒷벽, 둥근 창, 합각 꽃판, 앞쪽으로 내민 벽 머리"""
    q=K.Q();r=K.Q();s=B('집옥재 벽 돌테','화강암 v06',CN);y0,y1=-(DY+1.15),DY+.45
    for e in(-1,1):
        f=K.Face(CX+e*XW,CY,0 if e>0 else pi);S=1 if e>0 else -1;tp=lambda u,S=S:top(u*S)+.02;ub,ue=(y0,y1) if e>0 else(-y1,-y0)
        fr=lambda u,z:((np.abs(u)<3.9)&(z>PZ+.75)&(z<PZ+3.0))|(np.hypot(u,z-(BASE+1.55))<1.05);bricks(q,f,ub,ue,PZ+.40,tp,fr)
        s.box(CX+e*(XW-.24),CY+(y0+y1)/2,PZ+.20,.56,y1-y0+.06,.40,'c3b8a4',0)   # 벽 밑 장대석
        for u0 in(-3.9,-1.3,1.3):   # 붉은 벽돌 테를 두른 세 칸, 안은 옅은 회벽과 빗살 벽돌
            u1=u0+2.6;a,b=PZ+.75,PZ+3.0;q.box(f,u0,u1,-.05,-.035,a,b,'d9cdb6');n=20
            for zz in(a+.07,b-.07):q.pillow(f,np.linspace(u0+.13,u1-.13,10),zz,.25,.125,-.02,.085,K.col(RB,10),.05,4)
            for uu in(u0+.07,u1-.07):q.pillow(f,uu*np.ones(13),np.linspace(a+.22,b-.22,13),.125,.145,-.02,.085,K.col(RB,13),.05,4)
            g=[];w,h=2.6-.36,2.25-.36;cu,cz=(u0+u1)/2,(a+b)/2
            for k in np.arange(-w-h,w+h,.44):
                for d in(1,-1):
                    p=[];
                    for x in(-w/2,w/2):
                        zz=(x-k)*d
                        if abs(zz)<=h/2:p.append((x,zz))
                    for zz in(-h/2,h/2):
                        x=zz*d+k
                        if abs(x)<w/2:p.append((x,zz))
                    if len(p)>=2:g.append((cu+p[0][0],cz+p[0][1],cu+p[1][0],cz+p[1][1]))
            q.stroke(f,g,.075,-.035,.045,'8a8f90');X=[(cu+i*.22,cz+j*.22) for i in range(-4,5) for j in range(-4,5) if (i+j)%2==1 and abs(i*.22)<w/2-.1 and abs(j*.22)<h/2-.1];X=A(X);t=tau*np.arange(4)/4
            for c in t:q.relief(f,X[:,0]+.045*cos(c),X[:,1]+.045*sin(c),.05,.032,c,-.02,.03,'cf8a6c','a65a45','petal',8)
        rose(q,f,0.,BASE+1.55,1.05)
        # 지붕 경사를 따라 두 줄로 내민 벽돌 띠와 흰 양성
        yy=np.linspace(y0-.55,y1+.35,46);G_=lambda dz:np.c_[yy[:-1]*S,top(yy[:-1])+dz,yy[1:]*S,top(yy[1:])+dz];q.stroke(f,G_(-.10),.15,-.02,.15,rgb_('a8604a'));q.stroke(f,G_(-.27),.12,-.02,.09,rgb_('8f918e'))
        # 앞으로 내민 벽 머리(층층이 나온 벽돌)
        g=K.Face(CX+e*(XW-.26),CY+y0,-pi/2);bricks(q,g,-.27,.27,PZ+.40,lambda u:np.full(np.shape(u),BASE-1.25),None,.27);h=K.Face(CX+e*(XW-.26),CY+y1,pi/2);bricks(q,h,-.27,.27,PZ+.40,lambda u:np.full(np.shape(u),float(top(y1))-.1),None,.27)
        for j in range(8):
            zz=BASE-1.18+.142*j;o=.03+.085*j;q.box(g,-.30,.30,-.3,o,zz,zz+.128,mul(('8f918e','a8604a')[j%3==2],RG.uniform(.92,1.08)))
        rose(q,g,0.,BASE-1.62,.24)
    b=K.Face(CX,CY+DY+.45,pi/2);R0=1.45;zc=PZ+2.35;ht=float(top(DY+.45))
    wn=lambda u,z:(np.hypot(u,z-zc)<R0+.10)|((np.abs(np.abs(u)-5.4)<1.05)&(z>PZ+1.15)&(z<PZ+3.4));bricks(q,b,-XW,XW,PZ+.40,lambda u:np.full(np.shape(u),ht-.15),wn);s.box(CX,CY+DY+.22,PZ+.20,2*XW,.56,.40,'c3b8a4',0)
    w=B('집옥재 뒤창','단청 나무',CN);k=B('집옥재 뒤창 종이','한지',CN);T=tau*np.arange(30)/30
    q.pillow(K.Face(CX,CY+DY+.45,pi/2),[0],[zc],.01,.01,-.3,.0,rgb_('c3b8a4')[None],.1,4)
    for t0,t1 in zip(T,np.r_[T[1:],tau]):   # 둥근 돌테
        V_=[];t0+=.006;t1-=.006
        for yy in(DY+.30,DY+.55):
            for rr,t in((R0-.02,t0),(R0+.26,t0),(R0+.26,t1),(R0-.02,t1)):V_.append((CX+rr*cos(t),CY+yy,zc+rr*sin(t)))
        s.mesh(V_,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mul('d6cab4',RG.uniform(.92,1.06)))
    k.face([(CX+R0*cos(t),CY+DY+.36,zc+R0*sin(t)) for t in T[::-1]],'f3e6c8');Y=CY+DY+.42
    for i in range(-5,6):
        c=i*.25;h=math.sqrt(max(0,R0**2-c*c))
        if h>.1:w.box(CX+c,Y+.03,zc,.055,.05,2*h,'2f9a76',0);w.box(CX,Y+.012,zc+c,2*h,.05,.045,'2a8a6b',0)
    for rr in(R0-.03,.62):[w.beam((CX+rr*cos(a),Y+.02,zc+rr*sin(a)),(CX+rr*cos(a+tau/36),Y+.02,zc+rr*sin(a+tau/36)),.045,'a5301f',6) for a in np.arange(36)*tau/36]
    for e in(-1,1):   # 네모난 뒤창 둘
        x=CX+e*5.4;k.face([(x+.95,CY+DY+.36,PZ+1.25),(x-.95,CY+DY+.36,PZ+1.25),(x-.95,CY+DY+.36,PZ+3.3),(x+.95,CY+DY+.36,PZ+3.3)],'f3e6c8');s.box(x,CY+DY+.42,PZ+1.17,2.3,.4,.16,'d6cab4',0);s.box(x,CY+DY+.42,PZ+3.40,2.3,.4,.18,'d6cab4',0)
        for i in range(7):w.box(x-.95+i*1.9/6,Y,PZ+2.27,.05,.06,2.05,'2a8a6b' if 0<i<6 else 'a5301f',0)
        for i in range(8):w.box(x,Y+.01,PZ+1.27+i*2.0/7,1.9,.05,.04,'2a8a6b',0)
    for o in(s,w,k):o.done()
    K.make('집옥재 벽돌',[(q,'회벽' if '회벽' in bpy.data.materials else '화강암 v06')],CN)
def catm(P_,n=6):
    """점 사이를 부드럽게 잇는다"""
    P_=A(P_,float);Q=np.r_[P_[:1]*2-P_[1:2],P_,P_[-1:]*2-P_[-2:-1]];o=[]
    for a,b,c,d in zip(Q[:-3],Q[1:-2],Q[2:-1],Q[3:]):
        for t in np.arange(n)/n:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.r_[o,P_[-1:]]
def pathscales(b,Q,d,amp,D,lim=2.25,y0=.0,y1=1.,k0=.24):
    """몸통 곡선을 따라 비늘을 겹쳐 새기고 배에는 가로 마디를 판다. Q는 머리에서 꼬리로 가는 곡선(yz 평면)"""
    X,Y,Z=np.meshgrid(*b.ax,indexing='ij');k=(np.abs(b.D)<4*b.h);p=np.c_[X[k],Y[k],Z[k]];a,c=Q[:-1],Q[1:];v=c-a;L=np.linalg.norm(v,axis=1);S=np.r_[0,np.cumsum(L)];best=np.full(len(p),9.);s=np.zeros(len(p));ph=np.zeros(len(p))
    for i in range(len(v)):
        w=p-a[i];t=np.clip(w@v[i]/L[i]**2,0,1);r=w-t[:,None]*v[i];e=np.linalg.norm(r,axis=1);m=e<best;tn=v[i]/L[i];n=np.array([0,-tn[2],tn[1]]);n=n if n[2]>0 or abs(n[2])<.3 and n[1]>0 else -n;best[m]=e[m];s[m]=S[i]+t[m]*L[i];ph[m]=np.arctan2(r[m,0],r[m]@n)
    T=S[-1];f=np.clip((s/T-y0)/.03,0,1)*np.clip((y1-s/T)/.06,0,1)*(best<k0+.06);u=ph*.20;H=np.zeros(len(p));got=np.zeros(len(p),bool)
    for r in range(int(T/d)+2):
        off=(r%2)*.5;c_=(np.round(u/d-off)+off)*d;e=np.sqrt(((u-c_)/(d*.60))**2+((s-r*d)/(d*1.05))**2);m=(e<1)&~got&(s>r*d-d*.4);H[m]=.15+.85*e[m]**2;got|=m
    top_=np.clip((lim-np.abs(ph))/.15,0,1);bel=np.clip((np.abs(ph)-lim)/.15,0,1);b.D[k]-=(amp*H*f*top_-amp*.8*np.clip(np.cos(s/d*tau*.8)-.2,0,1)*f*bel).astype('f');q=((1-H)*.6*f*top_+np.clip(np.cos(s/d*tau*.8),0,1)*.5*f*bel)[:,None];C=b.C[k];g=(bel*f)[:,None]*.75;C=C*(1-g)+rgb_('d8d2bd')*g;b.C[k]=C*(1-q)+rgb_(D)*q
def ridgedragon(h=.0165):
    """용마루 끝에서 몸을 튼 채 가운데를 보는 용. 머리가 -y"""
    c0,L,D='4f6c86','dfe3d6','26323e';b=V((-.58,-1.70,-.12),(.58,1.86,2.10),h,c0,60);S=lambda c,r,**k:sy(el(c,r,**k));Q=catm([(0,-.90,1.20),(0,-.88,.84),(0,-.60,.50),(0,-.24,.52),(0,.12,.86),(0,.48,.84),(0,.80,.50),(0,1.16,.46),(0,1.52,.80),(0,1.66,1.24),(0,1.50,1.66)],6);n=len(Q)
    b.add(cp(Q,[.19,.22,.25,.25,.25,.25,.24,.22,.18,.12,.05]),None,.03);b.add(cp([(.0,1.50,1.66),(0,1.34,1.84),(0,1.16,1.80)],[.055,.045,.012]),L,.02);[b.add(cp([(0,1.62,1.40),(x*.6,1.74,1.66),(x,1.66,1.92)],[.075,.055,.012]),L,.02) for x in(-.22,0,.22)]
    pathscales(b,Q,.150,.040,D)
    b.add(el((0,-1.04,1.30),(.250,.28,.225)),None,.05).add(el((0,-1.32,1.27),(.175,.21,.110),rx=-.10),None,.04).add(el((0,-1.24,1.045),(.150,.21,.062),rx=.24),None,.02);b.cut(bx((0,-1.40,1.150),(.22,.22,.042),.01,rx=.08),.008,'8a2f24');b.add(cp([(0,-1.16,1.10),(0,-1.42,1.10),(0,-1.56,1.17)],[.05,.045,.012],(1.3,1,.5)),'c8503c',.004)
    b.add(S((.066,-1.48,1.345),(.060,.055,.050)),L,.012).add(S((.135,-1.17,1.44),(.085,.080,.085)),'f4eedc',.006).add(S((.150,-1.235,1.445),(.036,.026,.045)),'14181d',.002).add(sy(el((.143,-1.17,1.44),(.093,.05,.093))),c0,.004)
    b.add(sy(cp([(.06,-1.26,1.52),(.18,-1.16,1.585),(.32,-1.00,1.55)],[.034,.056,.018])),L,.012).add(sy(cp(catm([(.10,-.96,1.48),(.19,-.76,1.72),(.14,-.58,1.90),(.24,-.44,2.04)],4),[.062,.052,.040,.010])),'e9dcb6',.010).add(sy(cp([(.17,-.73,1.75),(.31,-.72,1.90)],[.036,.010])),'e9dcb6',.008)
    b.add(sy(cp(catm([(.14,-1.44,1.22),(.34,-1.44,1.12),(.48,-1.26,1.22),(.52,-1.06,1.42)],4),[.028,.026,.020,.006])),L,.004);[b.add(sy(cp([(x,-1.45-.03*k,1.19),(x,-1.47-.03*k,1.10)],[.024,.006])),'f4eedc',.002) for k,x in enumerate((.125,.050))]
    for (y,z),(dy,dz),r in(((-.98,1.46),(.46,.26),.085),((-.96,1.34),(.52,.10),.090),((-.98,1.20),(.50,-.06),.088),((-1.02,1.08),(.44,-.22),.078),((-1.10,.99),(.30,-.34),.062)):   # 뒤로 날리는 갈기
        b.add(sy(cp(catm([(.19,y,z),(.30,y+dy*.40,z+dz*.55),(.30,y+dy*.75,z+dz*.75),(.38,y+dy,z+dz*1.5)],4),[r,r*.85,r*.55,r*.12])),L,.008)
    b.add(cp([(0,-1.24,1.00),(0,-1.20,.86),(0,-1.28,.70)],[.055,.042,.010]),L,.01)
    for y,z,zz in((-.34,.50,-1),(.98,.44,1)):   # 다리와 발톱
        b.add(sy(el((.22,y,z),(.13,.20,.17))),None,.03).add(sy(cp([(.26,y,z),(.42,y+.10*zz,z-.10),(.36,y-.14,z-.34)],[.115,.085,.062])),None,.02);[b.add(sy(cp([(.36+d,y-.16,z-.36),(.37+d*1.5,y-.31,z-.35),(.36+d*1.6,y-.37,z-.45)],[.040,.030,.008])),L,.006) for d in(-.075,0,.075)];b.add(sy(cp([(.42,y+.10*zz,z-.08),(.50,y+.30,z+.10)],[.05,.008])),L,.008)
    for i in range(3,n-4,2):   # 등지느러미
        t=Q[i+1]-Q[i-1];t/=np.linalg.norm(t);m=A([0,-t[2],t[1]]);m=m if m[2]>0 or abs(m[2])<.3 and m[1]>0 else -m;r=float(np.interp(i/(n-1),np.linspace(0,1,11),[.19,.22,.25,.25,.25,.25,.24,.22,.18,.12,.05]));p=Q[i]+m*(r-.05);b.add(cp([p,p+m*.13+t*.03,p+m*.25+t*.12],[.085,.055,.010],(.42,1,1)),L,.012)
    return b.wob(.12,.0015)
def trim(o):
    """벽돌 옆벽 밖으로 나온 공포를 뺀다"""
    import bmesh
    for q in(o,bpy.data.objects.get(o.name+' 머리초')):
        if not q:continue
        bm=bmesh.new();bm.from_mesh(q.data);D=[f for f in bm.faces if max(abs(v.co.x) for v in f.verts)>WX+.42 and f.calc_center_median().y>-(DY+.35)];bmesh.ops.delete(bm,geom=D,context='FACES');bm.to_mesh(q.data);bm.free();print('다듬음',q.name,len(D))
def hall():
    """집옥재 몸채"""
    st=random.getstate();random.seed(1919);s=B('집옥재 기단','Granite',CN,(CX,CY,G));ks=B('집옥재 돌조각',GT.KM,CN,(CX,CY,G));b=B('집옥재 목조','Dancheong',CN,(CX,CY,0));t=B('집옥재 지붕','Blue tile',CN,(CX,CY,0));f=HY.Fc(0);z=PZ-G;yf=DY+2.9
    PR.plinth(s,0,(1.35-yf+DY)/2,2*XW+1.5,DY+yf+1.35,z);PR.plinth(s,0,-yf-.02,12.4,1.3,z);GT.stairs(s,ks,f,yf+.62,z,3.6,n=5,dp=.40)
    for e in(-1,1):s.box(e*2.14,-(yf+.62+.30),.235,.74,1.75,.50,'c3b7a3',0);s.box(e*2.14,-(yf+.62+.30),.03,.90,1.95,.12,'b3a792',0)   # 해태 받침돌
    lib.hall(b,PZ,WX,DY,H,5,4,'lattice',.25);lib.longroof(t,-XW-.02,0,XW+.02,0,HW,BASE,RISE,.40)
    for e in(-1,1):   # 지붕 양 끝의 흰 양성과 수키와
        for S in(-1,1):lib.lime(t,[Vector((e*(XW-.20),S*HW*k,float(top(HW*k))+.02)) for k in(0.,.15,.3,.46,.62,.80,.97)],.42,.24)
    # 세로 현판
    y=-(DY+1.02);zc=PZ+H-1.02;w,h=.66,1.62;b.box(0,y,zc,w,.07,h,'14202e',0)
    for e in(-1,1):b.box(e*(w/2+.07),y-.03,zc,.16,.12,h+.30,'a5301f',0);b.box(0,y-.03,zc+e*(h/2+.07),w+.30,.12,.16,'a5301f',0);b.box(e*(w/2-.03),y-.045,zc,.02,.03,h-.04,'e6b45c',0);b.box(0,y-.045,zc+e*(h/2-.03),w-.04,.03,.02,'e6b45c',0)
    for e in(-1,1):   # 구름 귀장식
        for j in(-1,1):b.orb(e*(w/2+.15),y-.04,zc+j*(h/2+.15),.17,.08,.17,'2a8a6b',12,8);b.orb(e*(w/2+.15),y-.09,zc+j*(h/2+.15),.08,.05,.08,'e6b45c',10,6)
    for i,c in enumerate('集玉齋'):
        cu=bpy.data.curves.new('tmp','FONT');cu.body=c;cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.size=.46;cu.extrude=.010;cu.offset=.006;ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update();me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=A([x.co[:] for x in me.vertices]);m=(v.max(0)+v.min(0))/2
        b.mesh([(p[0]-m[0],y-.05-p[2],zc+.49-.49*i+p[1]-m[1]) for p in v],[tuple(q.vertices) for q in me.polygons],'f2c766');bpy.data.objects.remove(ob,do_unlink=True)
    names=[x.done().name for x in(s,ks,b,t)];trim(bpy.data.objects['집옥재 목조']);HY.finish([n for n in names if '돌조각' not in n]);random.setstate(st)
    me=AP.proto('용마루 용',ridgedragon,'화강암 v06')
    for e in(-1,1):o=bpy.data.objects.new('용마루 용',me);N.coll(CN).objects.link(o);o.location=(CX+e*7.55,CY,BASE+RISE+.30);o.rotation_euler[2]=-e*pi/2;o.scale=(1.36,)*3
def pavilion():
    """팔우정: 향원정을 지은 틀에서 면 수를 여덟으로 바꾼다. 아래층은 팔각 돌기둥만 두고 비운다"""
    src=(pathlib.Path(HY.__file__)).read_text()
    for a,c in(("T30=math.tan(pi/6)","T30=math.tan(pi/8)"),("C30=cos(pi/6)","C30=cos(pi/8)"),("s.a=k*pi/3-pi/2","s.a=k*pi/4-pi/2"),("FS=[Fc(k) for k in range(6)]","FS=[Fc(k) for k in range(8)]"),("def vert(k,r,z=0):a=k*pi/3-pi/3","def vert(k,r,z=0):a=k*pi/4-3*pi/8"),("def vdir(k):a=k*pi/3-pi/3","def vdir(k):a=k*pi/4-3*pi/8"),("n=23;g=2*(AC-EXT*.6)*T30/n","n=17;g=2*(AC-EXT*.6)*T30/n"),("CX,CY,ROT=-10.78,716.45,math.radians(2.9)","CX,CY,ROT=-122.3,829.4,0.")):
        assert src.count(a)==1,(a,src.count(a));src=src.replace(a,c)
    src=src.replace('향원정','팔우정');h=types.ModuleType('paru');h.__file__=HY.__file__;h.__dict__['__name__']='paru';exec(compile(src,'paru','exec'),h.__dict__);h.CG=CN
    ZO=-.55;OR=((-122.3,829.4,ZO),0.);st=random.getstate();random.seed(88);det=lib.DETAIL;lib.DETAIL=False;F2,AW,A2=h.F2,h.AW,h.A2;g0=G-ZO;zp=g0+.62   # 틀 좌표: 땅, 기단 윗면
    s=B('팔우정 기단','Granite',CN,*OR);oc=lambda a:[tuple(h.vert(k,a/h.C30).xy) for k in range(8)]
    for a,z0,z1 in((4.55,g0-.05,g0+.24),(4.15,g0+.24,g0+.44),(3.80,g0+.44,zp)):
        for f in h.FS:
            n=3;D=.9
            for i in range(n):c0,c1=-1+2*i/n,-1+2*(i+1)/n;q=[f.p(c0*a*h.T30+.006,a),f.p(c1*a*h.T30-.006,a),f.p(c1*(a-D)*h.T30-.006,a-D),f.p(c0*(a-D)*h.T30+.006,a-D)];h.prism(s,[(v.x,v.y) for v in q],z0,z1,mul(random.choice(h.STN),random.uniform(.90,1.08)),.008)
    h.prism(s,oc(3.0),zp-.2,zp-.02,'b3a894')
    for k in range(8):   # 팔각 초석과 긴 돌기둥
        p=h.vert(k,3.1);a=k*pi/4;s.beam((p.x,p.y,zp-.02),(p.x,p.y,zp+.24),.40,h.STN[0],8,.34);s.beam((p.x,p.y,zp+.24),(p.x,p.y,zp+1.55),.27,h.STN[2],8,.225);s.beam((p.x,p.y,zp+1.55),(p.x,p.y,zp+1.66),.27,h.STN[1],8,.27)
    b=B('팔우정 목조','Dancheong',CN,*OR);c=B('팔우정 처마','Dancheong',CN,*OR);r=B('팔우정 난간','Dancheong',CN,*OR);t=B('팔우정 지붕','Blue tile',CN,*OR);q=B('팔우정 절병통','Granite',CN,*OR)
    h.prism(b,oc(AW-.14),F2-.02,h.CB1+.9,'2a1a16');h.prism(b,oc(A2-.05),F2-.10,F2-.045,'7a3a28');h.deck(b,A2,F2,'a57c52');h.beams(b,A2,F2,.22,h.RED);h.prism(b,oc(A2-.10),F2-.30,F2-.27,'2a7f68')
    for f in h.FS:
        h.wall(b,f,F2,h.W2,0,h.CB0);h.cranerail(r,f,n=7);h.skirt(r,f);h.upper(c,f);h.eave(c,f);h.corner(c,f.k);h.tiles(t,f);h.hip(t,f.k);h.nakyang(b,f,0,AW+.02,2*AW*h.T30-.34,F2-.20,1.15)
        p=h.vert(f.k,3.1);v=h.vdir(f.k);b.beam((p.x,p.y,zp+1.66),(p.x,p.y,h.CB1+.55),.20,h.RED,14,.175);h.bracket(c,p+v*.10,v,1.12);a=math.atan2(v.y,v.x);e=h.vert(f.k,A2/h.C30+.03);h.crane(r,Vector((e.x,e.y,0)),v,F2);r.beam((e.x,e.y,F2+.36),(e.x,e.y,F2-.56),.052,h.RED,10);r.orb(e.x,e.y,F2-.62,.075,.075,.075,h.RED,10,6)
        x=p+v*.12+Vector((0,0,F2-.24));lib.plate(b,x,v,[(0,0),(.62,0),(.63,-.05),(.50,-.10),(.40,-.16),(.34,-.28),(.22,-.40),(.14,-.58),(.06,-.74),(0,-.80)],.115,h.DGRN,h.RED);[h.curl(b,x,v,.115,cx,cz,cr,h.LGRN,1.7,1,.010) for cx,cz,cr in((.13,-.16,.095),(.40,-.075,.05),(.09,-.42,.06))]
    b.box(0,0,(zp+F2)/2,.5,.5,F2-zp,'7c2418',0)
    h.finial(q);names=[x.done().name for x in(b,c,r,t,q,s)];lib.DETAIL=det;h.finish(names);random.setstate(st)
    f=h.FS[0];w=B('팔우정 현판','단청 나무',CN,*OR);w.box(0,-(AW+.50),6.28,1.10,.05,.40,'12100f',0);[w.box(e*.58,-(AW+.51),6.28,.07,.08,.50,h.RED,0) for e in(-1,1)];[w.box(0,-(AW+.51),6.28+e*.23,1.2,.08,.07,h.RED,0) for e in(-1,1)]
    cu=bpy.data.curves.new('tmp','FONT');cu.body='亭隅八';cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.30;cu.extrude=.006;ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update();me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=A([x.co[:] for x in me.vertices]);m=(v.max(0)+v.min(0))/2
    w.mesh([(p[0]-m[0],-(AW+.53)-p[2],6.28+p[1]-m[1]) for p in v],[tuple(q.vertices) for q in me.polygons],'f0c05a');bpy.data.objects.remove(ob,do_unlink=True);w.done()
def links():
    """복도: 돌기둥 위에 올린 좁은 채"""
    s=B('집옥재 복도 돌','화강암 v06',CN)
    for nm,x0,x1,y0,y1,z in(('팔우정 복도',-119.1,-113.5,827.3,831.3,1.10),('협길당 복도',-94.3,-85.6,827.2,831.2,1.05)):
        q=PR.Set(nm,CN,((x0+x1)/2,(y0+y1)/2,z),0);L,D=x1-x0,y1-y0;PR.wing(q,(-L/2,-D/2,L/2,D/2));n=[o.name for o in(b.done() for b in(q.s,q.w,q.t) if b.V)];HY.finish(n)
        for i in range(max(2,round(L/2.4))+1):
            for e in(-1,1):s.box(x0+.5+(L-1.)*i/max(2,round(L/2.4)),(y0+y1)/2+e*(D/2-1.05),z/2+.05,.42,.42,z,'c0b4a0',0)
    s.done()
def yard():
    """앞뜰: 박석, 길, 나무, 괴석 분, 화단"""
    st=random.getstate();rs=random.Random(19);s=K.Q();m=K.Q();o=B('집옥재 뜰 돌','화강암 v06',CN);X0,X1,Y0,Y1=-117.6,-90.2,804.6,815.4;gp=[]
    for y in np.arange(Y0+.5,Y1,.98):
        x=X0+RG.uniform(0,.4)
        while x<X1-.3:L=min(RG.uniform(.9,1.7),X1-x);AP.stones(s,A([x+L/2]),A([y+RG.normal(0,.02)]),L-.04,.93,0,G-.02,.075+RG.normal(0,.006),AP.col(AP.PV,1),.035);gp.append((x,y,G));x+=L
    for e,x in((-1,X0-.12),(1,X1+.12)):AP.curb(s,A([(x,Y0),(x,Y1)],float),.2,.13,1.)
    pt=A([(-103.9,804.8),(-103.6,797),(-99.5,788),(-91,779.5),(-81,772),(-76.8,767.2)],float);pt=AP.smooth(pt,2) if hasattr(AP,'smooth') else pt;gp+=[(*p,G) for p in AP.pave(s,pt,3.2,und=m)[::3]]
    for i,(x,y) in enumerate(((-115.2,813.2),(-92.7,813.2),(-115.2,807.2),(-92.7,807.2))):   # 괴석 분
        o.box(x,y,.30,1.25,1.0,.46,'c6baa5',0);o.box(x,y,.56,1.42,1.16,.12,'d5cab6',0);o.box(x,y,.13,1.5,1.24,.16,'b5a993',0);seosu.stone(i%3,x,y,.60,rs.uniform(0,6.28),.62,CN,hole=1)
    for x in(-108.9,-98.9):seosu.animal(ANI,x,815.9,G+.30,0,.80,CN);o.box(x,815.9,.17,1.05,1.25,.30,'c6baa5',0)
    BL=[(-119.6,812.5),(-119.9,806.5),(-88.2,812.0),(-88.0,806.0),(-111.8,802.6),(-96.3,802.4)]
    for x,y in BL:AP.shrubs(rs,[(rs.choice(('모란','모란','영산홍','철쭉')),x+rs.gauss(0,.7),y+rs.gauss(0,.9),rs.uniform(.5,.95)) for _ in range(6)])
    T=[('큰 회화 5',-128.5,815,.62),('큰 느티 1',-84.5,811.5,.56),('큰 은행 8',-125.5,800.5,.60)]
    for nm,x,y,k in T:
        if nm in bpy.data.objects:q=bpy.data.objects.new('집옥재 나무',bpy.data.objects[nm].data);q.location=(x,y,.03);q.scale=(k,)*3;q.rotation_euler[2]=rs.uniform(0,tau);N.coll(CN).objects.link(q)
    pn=list(bpy.data.collections['원형 소나무'].objects) if '원형 소나무' in bpy.data.collections else []
    for i,(x,y,k) in enumerate(((-112.2,845.0,1.25),(-97.5,846.2,1.1),(-129.5,838.5,1.2),(-90.5,843.5,1.15),(-120.5,842.5,1.3))):
        if pn:q=bpy.data.objects.new('집옥재 소나무',pn[(i*3)%len(pn)].data);q.location=(x,y,.03);z=max(v.co.z for v in q.data.vertices);q.scale=(6.2*k/z,)*3;q.rotation_euler[2]=rs.uniform(0,tau);N.coll(CN).objects.link(q)
    g=A(gp);N.scatter('집옥재 뜰 풀',g,RG.uniform(.35,.95,len(g)),'풀',CN);o.done();K.make('집옥재 뜰 포장',[(s,'화강암 v06'),(m,'마사토')],CN);random.setstate(st)
ANI='용'
def clear():
    """새 건물·포장 자리의 옛 나무·풀을 비운다"""
    for o in bpy.data.objects:
        if o.type!='MESH' or '크기' not in o.data.attributes or o.name.startswith('집옥재'):continue
        n=len(o.data.vertices);v=np.empty(n*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);x,y=v[:,0],v[:,1];k=((x>-128)&(x<-72.5)&(y>816)&(y<840.5))|((x>-118)&(x<-89.6)&(y>804)&(y<817))|((x>-106.5)&(x<-101)&(y>796)&(y<805))
        if '나무' in o.name or '활엽' in o.name or '소나무' in o.name:k|=(x>-124)&(x<-82)&(y>788)&(y<817)
        k&=v[:,2]<3
        if k.any():a=o.data.attributes['크기'];c=np.empty(n,'f');a.data.foreach_get('value',c);c[k]=0;a.data.foreach_set('value',c);o.data.update()
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);ob=[o for o in bpy.data.objects if o.name.startswith(('집옥재','팔우정'))]
    for o in ob:bpy.data.objects.remove(o,do_unlink=True)
    for n in('Dancheong','Granite','Blue tile'):
        if n not in bpy.data.materials:bpy.data.materials.new(n)
    print('뺀 옛 집옥재·팔우정',len(ob));hall();walls();pavilion();links()
def finish():
    """풀·나무가 다 심긴 뒤에: 앞뜰과 저녁 등불(연출)"""
    if '집옥재 등대' in bpy.data.objects:return
    clear();yard()
    import deungrong as DR
    w,s,b=B('집옥재 등대','단청 나무',CN),B('집옥재 등 받침','화강암 v06',CN),B('집옥재 등 비단','등 비단',CN,smooth=True);L={}
    def light(nm,x,y,z,en,r=.2):
        d=L.get((nm,en)) or bpy.data.lights.new(nm,'POINT');L[(nm,en)]=d;d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r;o=bpy.data.objects.new(nm,d);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    for n,(x,y,e) in enumerate(((-109.6,811.8,-1),(-98.2,811.8,1),(-109.6,806.2,-1),(-98.2,806.2,1),(-105.9,798.5,-1),(-100.2,792.5,1),(-91.9,783.5,1),(-118.0,819.6,-1),(-89.6,819.6,1))):DR.stand(w,s,b,x,y,G-.02,e,700+n);light('집옥재 등 빛',x-e*.27,y,1.18,60)
    for x in np.linspace(-7.2,7.2,5):light('집옥재 처마 빛',CX+x,CY-DY-1.25,PZ+H-1.0,75,.3)
    for e in(-1,1):light('집옥재 벽 빛',CX+e*(XW+1.3),CY-1.0,1.7,90,.3)
    light('팔우정 아래 빛',-122.3,826.9,2.0,70,.3);[light('팔우정 처마 빛',-122.3+4.0*cos(a),829.4+4.0*sin(a),5.35,34,.25) for a in np.arange(8)*pi/4+pi/8]
    DR.nolight([w.done(),DR.soft(b.done())]);s.done()
