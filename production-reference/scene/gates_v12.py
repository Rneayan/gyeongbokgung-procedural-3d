"""v11 광화문·근정문·흥례문을 부재 단위로 다시 만든다. 광화문은 v10까지 맨 처음(v04) 모델이 그대로 남아 있었다.
근거: 한국민족문화대백과 '광화문'·'경복궁 근정문', 조선왕조실록사전 '광화문', 「1960년대 광화문 중건과정의 특성」(1926년 실측 척수), 위키백과 '광화문'
정면 사진(위키미디어 공용)의 비례로 정한 것: 육축 폭, 홍예 폭, 처마·창 높이, 여장 무늬판 자리. 어림: 문짝 두께, 천장 그림, 날개담 뒤쪽, 조각 세부"""
import bpy,math,random,glob
import numpy as np
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector
import lib,hyang as HY,palace as P
from lib import B,rgb,mul,seq,plate,bar,TONG,Z_,clip
from hyang import Fc,curl,flower,stones,prism,b_orb
U=random.uniform;KM='화강암 조각';GC='01   광화문  /  Gate';CP='10   경복궁 안뜰  /  Palace'
RED,DRED,GRN,DGRN,TEAL,ORG,CRM,YANG='9b2f20','6f2217','2f8f74','237a60','5fb0a0','d67a45','f0dcb8','e4d8bd'
TL,TD='3a4558','28313f';ST=['d9d3c6','e0dacd','d2cbbd','dcd5c8','cfc9bd'];OLD=['b9ad9a','a89d8c','c4b8a4'];BRK=['4a4e56','41454d','555962','3c4047']
S4=[Fc(0,-pi/2),Fc(1,0.),Fc(2,pi/2),Fc(3,pi)]
def sides(X,Y):return [(f,X,Y[-1]) if i%2==0 else (f,Y,X[-1]) for i,f in enumerate(S4)]
# ---------- 공포 ----------
def arm(b,o,t,z,w,c,k=1.,th=.11):
    """첨차: 양 끝 아래를 둥글린 배 모양"""
    h=.17*k;plate(b,o+Z_(z),t,[(-w*.26,0),(w*.26,0),(w*.41,h*.16),(w/2,h*.55),(w/2,h),(-w/2,h),(-w/2,h*.55),(-w*.41,h*.16)],th,c,[c,ORG,ORG,CRM,c,CRM,ORG,ORG])
def soro(b,q,z,a,k=1.):b.box(q.x,q.y,z+.02*k,.12*k,.12*k,.04*k,DGRN,a);b.box(q.x,q.y,z+.055*k,.17*k,.17*k,.05*k,TEAL,a)
def gongpo(b,o,d,z,k=1.,corner=False,arms=True):
    """바깥 두 출목 공포: 주두, 첨차와 소로, 위로 말린 앙서 두 겹, 아래로 휜 익공, 외목도리를 받는 운공"""
    d=d.normalized();t=Vector((-d.y,d.x,0));a=math.atan2(t.y,t.x);g=1.38 if corner else 1.;o=Vector((o.x,o.y,0));T=.25*k;z1=z+.17*k
    if arms:
        V=[(x*w,y*w) for w in(.15,.235) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];b.mesh([o+t*x*k+d*y*k+Z_(z+(0 if i<4 else .11*k)) for i,(x,y) in enumerate(V)],[(3,2,1,0)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],TEAL);b.box(o.x,o.y,z+.14*k,.47*k,.47*k,.07*k,GRN,a)
        for x,j,w in((0,0,.72),(0,1,1.0),(.30,1,.70),(.30,2,1.0),(.60,2,.70),(.60,3,.96)):
            q=o+d*x*k;arm(b,q,t,z1+T*j,w*k,[GRN,DGRN][j%2],k)
            for e in(-1,0,1):soro(b,q+t*e*(w/2-.075)*k,z1+T*j+.17*k,a,k)
    for j,L in((0,.70),(1,1.0)):   # 앙서
        ps=[(X*L*k*g,Y*.86*k) for X,Y in TONG];plate(b,o+Z_(z1+T*j+.03*k),d,ps,.12*k,GRN if j else DGRN,[ORG,'f3b89a',ORG,CRM,ORG])
        e=o+d*L*k*g*.965;b.box(e.x,e.y,z1+T*j+.03*k+.35*k,.125*k,.05*k,.11*k,TEAL,a)
    plate(b,o+Z_(z1+T*2),d,[(x*k*g*1.15,y*k) for x,y in HY.P2],.115*k,GRN,[ORG,CRM,ORG]);curl(b,o+Z_(z1+T*2),d,.115*k,.72*k*g,.09*k,.05*k,CRM,1.4,1,.009)
    plate(b,o+Z_(z1+T*3-.02*k),d,[(0,0),(.52*k*g,0),(.72*k*g,.05*k),(.84*k*g,.15*k),(.80*k*g,.27*k),(.70*k*g,.22*k),(.55*k*g,.24*k),(0,.24*k)],.11*k,DGRN,[ORG,CRM])
def ancho(b,o,d,z,k=1.):
    """안초공: 기둥머리에서 평방 앞을 타고 오르는 초각"""
    d=d.normalized();q=Vector((o.x,o.y,0))+Z_(z);plate(b,q,d,[(-.02,-.62),(.07,-.64),(.14,-.52),(.09,-.36),(.10,-.18),(.20,-.02),(.26,.14),(.38,.24),(.50,.38),(.46,.46),(.34,.40),(.20,.34),(.12,.20),(.02,.06),(-.02,-.05)],.13*k,'c98a6a',['f3b89a',ORG,CRM]);curl(b,q,d,.13*k,.20,.12,.075,TEAL,1.5,1,.012)
def pobyeok(b,f,u,o,z,w,k):
    """포벽 그림: 붉은 바탕에 주황 테를 두른 종 모양 당초"""
    s=w/1.05;S=[(.44,0),(.42,.06),(.31,.13),(.25,.25),(.17,.36),(.09,.43),(.075,.56),(0,.63)];S=[(x*s,y*k) for x,y in S];ps=S+[(-x,y) for x,y in S[:-1][::-1]]
    for g,c,oo in((1.,ORG,0),(.86,'16483c',.006),(.76,'7fb8aa',.012)):plate(b,f.p(u,o+oo,z+.02),f.t,[(x*g,y*g+(1-g)*.05) for x,y in ps],.012,c,c)
    for e in(-1,1):
        for x,y,r in((.22,.10,.075),(.12,.22,.06),(.06,.36,.04)):
            c=f.p(u+e*x*s,o+.022,z+y*k);b.line([c+f.t*e*r*(1-i/9)*cos(1.3*tau*i/8)+Z_(r*(1-i/9)*sin(1.3*tau*i/8)) for i in range(9)],.009,'9c3626',4)
    q=f.p(u,o+.02);b.orb(q.x,q.y,z+.12*k,.05,.05,.06,CRM,6,4);b.orb(q.x,q.y,z+.50*k,.03,.03,.05,'c8432b',6,4)
def storey(b,s,z,X,Y,h,r,k=1.,ch=.5,pb=.24):
    """기둥, 창방, 평방, 공포, 포벽, 외목도리까지 한 층. z 바닥, h 기둥 높이, k 공포 크기. 평방 윗면 높이를 돌려준다"""
    zp=z+h+pb;H=1.17*k
    for f,E,o in sides(X,Y):
        L=E[-1]-E[0];us=[]
        for j,(a,c) in enumerate(zip(E,E[1:])):
            u,w=(a+c)/2,c-a;f.bz(b,u,o,z+h-ch,z+h-.03,w-r,.25,'2f8a6e');f.bz(b,u,o,z+h-.03,z+h,w-r,.27,'b5452c');f.bz(b,u,o,z+h-ch-.03,z+h-ch,w-r,.27,'b5452c');lib.dan(b,f.p(a+r*.93,o+.132),f.p(c-r*.93,o+.132),z+h-ch/2-.015,ch-.05)
            lib.dan(b,f.p(a+.02,o+.247),f.p(c-.02,o+.247),z+h+pb/2+.005,pb-.05);n=max(1,round(w/1.22)-1);us+=[a]+[a+w*(i+1)/(n+1) for i in range(n)]
            for e in(-1,1):   # 창방 밑 작은 초각
                v=a if e==1 else c;plate(b,f.p(v,o,z+h-ch-.02),f.t*e,[(r*.9,-.42),(r*.9+.07,-.40),(r*.9+.09,-.27),(r*.9+.17,-.24),(r*.9+.20,-.13),(r*.9+.34,-.11),(r*.9+.40,0),(r*.9,0)],.10,'2f9474',[ORG,TEAL])
        us+=[E[-1]];f.bz(b,0,o,z+h,zp,L+.74,.48,'2a7d66');f.bz(b,0,o,z+h-.0,z+h+.03,L+.76,.50,'c4552f');f.bz(b,0,o,zp-.02,zp+.004,L+.76,.50,TEAL)
        for e in(-1,1):   # 평방 뺄목 마구리
            q=f.p(e*(L/2+.375),o);b.box(q.x,q.y,z+h+pb/2,.02,.44,pb-.05,'1c2a2e',f.r);q=f.p(e*(L/2+.387),o)
            for i in range(6):v=q+f.n*.14*cos(tau*i/6)+Z_(z+h+pb/2+.07*sin(tau*i/6));b.orb(*v,.012,.045,.03,CRM,6,3)
        f.bz(b,0,o-.10,zp,zp+H+.75,L,.10,'6e2a1e')
        for i,u in enumerate(us):gongpo(b,f.p(u,o),f.n,zp,k)
        for a,c in zip(us,us[1:]):pobyeok(b,f,(a+c)/2,o-.045,zp,c-a,k)
        for u in E:ancho(b,f.p(u,o+r*.86),f.n,z+h-.02)
        oo=o+.60*k;hl=L/2+.60*k;f.bz(b,0,oo,zp+H,zp+H+.10,2*hl+.5,.12,'2f9474');b.beam(f.p(-hl-.3,oo,zp+H+.20),f.p(hl+.3,oo,zp+H+.20),.125,GRN,14)
        for a,c in zip(us,us[1:]):   # 도리 단청
            m=(a+c)/2;[b.beam(f.p(m+e*(x-.022),oo,zp+H+.20),f.p(m+e*(x+.022),oo,zp+H+.20),.128,co,14) for e in(-1,1) for x,co in((.10,CRM),(.145,ORG),(.19,'2b6ca0'),(.235,CRM))]
        for e in(-1,1):b.beam(f.p(e*(hl+.3),oo,zp+H+.2),f.p(e*(hl+.315),oo,zp+H+.2),.10,CRM,14)
    for x in(X[0],X[-1]):
        for y in(Y[0],Y[-1]):v=Vector((math.copysign(1,x),math.copysign(1,y),0));gongpo(b,Vector((x,y,0)),v,zp,k,True,False);ancho(b,Vector((x,y,0))+v.normalized()*r*.8,v,z+h-.02)
    for x in X:
        for y in Y:
            if x not in(X[0],X[-1]) and y not in(Y[0],Y[-1]):continue
            col(b,s,x,y,z,z+h-ch if 0 else z+h,r*(1.12 if x in(X[0],X[-1]) and y in(Y[0],Y[-1]) else 1.),ch)
    return zp
def col(b,s,x,y,z,z1,r,ch=0.):
    """민흘림 기둥, 머리의 검은 띠, 둥근 주좌를 새긴 초석"""
    b.beam((x,y,z),(x,y,z1),r,RED,20,r*.88)
    if ch:a=1-.12*(z1-ch-.10-z)/(z1-z);b.beam((x,y,z1-ch-.10),(x,y,z1-ch-.02),r*a*1.03,'241f1c',20)
    if s:s.beam((x,y,z-.02),(x,y,z+.10),r*1.75,ST[2],24,r*1.5);s.beam((x,y,z+.10),(x,y,z+.14),r*1.5,ST[1],24,r*1.22)
# ---------- 지붕마루 ----------
def yang(b,t,ps,w,h,cap=TL,end=(1.,1.),rows=True):
    """양성: 회를 바른 마루. 바닥 적새, 흰 몸, 위를 덮은 수키와. h는 높이 목록"""
    n=len(ps);S=[]
    for i,p in enumerate(ps):d=ps[min(i+1,n-1)]-ps[max(i-1,0)];d.z=0;d.normalize();S.append(Vector((d.y,-d.x,0)))
    h=h if isinstance(h,list) else [h]*n
    def lay(q,z0,z1,ww,c):
        V=[];[V.extend([p+s*e*ww/2+Z_(z0(i) if e*u else 0)+Z_(0) for e,u in()]) for i,(p,s) in enumerate(zip(ps,S))]
        V=[p+s*e*ww/2+Z_(zz) for i,(p,s) in enumerate(zip(ps,S)) for e,zz in((1,z0(i)),(-1,z0(i)),(-1,z1(i)),(1,z1(i)))]
        for i in range(n-1):q.mesh(V[i*4:i*4+8],[(a,(a+1)%4,4+(a+1)%4,4+a) for a in range(4)],c() if callable(c) else c)
        q.mesh(V[:4],[(3,2,1,0)],c() if callable(c) else c);q.mesh(V[-4:],[(0,1,2,3)],c() if callable(c) else c)
    lay(t,lambda i:-.16,lambda i:.05,w*1.32,TD);lay(t,lambda i:.05,lambda i:.09,w*1.2,'5b6473');lay(b,lambda i:.09,lambda i:h[i],w,lambda:mul(YANG,U(.955,1.)));lay(t,lambda i:h[i],lambda i:h[i]+.05,w*1.14,cap)
    m=max(2,int(sum((q-p).length for p,q in zip(ps,ps[1:]))/.34));cum=[0]
    for p,q in zip(ps,ps[1:]):cum.append(cum[-1]+(q-p).length)
    def at(x):
        j=min(n-2,max(0,int(np.searchsorted(cum,x))-1));g=(x-cum[j])/max(1e-6,cum[j+1]-cum[j]);return ps[j].lerp(ps[j+1],g)+Z_(h[j]*(1-g)+h[j+1]*g+.05)
    if rows:
        for i in range(m):t.beam(at(cum[-1]*i/m),at(cum[-1]*(i+1)/m-.012),w*.34,mul(TL,U(.85,1.25)),10,w*.31)
    return at,cum[-1]
CH=[(-.40,0),(.30,0),(.34,.22),(.28,.42),(.34,.62),(.46,.80),(.45,1.0),(.32,1.14),(.12,1.13),(.02,1.0),(.08,.88),(.19,.90),(.20,.80),(.08,.70),(-.08,.68),(-.18,.78),(-.30,.72),(-.32,.60),(-.50,.58),(-.56,.44),(-.40,.37),(-.55,.27),(-.52,.14)]
def chwidu(t,p,d,k=1.):
    """취두: 용마루 끝을 문 용머리와 말린 꼬리, 위에 꽂은 쇠꽂이"""
    d=d.normalized();plate(t,p,d,[(x*k,z*k) for x,z in CH],.34*k,'333e4d','4a5668');s=Vector((d.y,-d.x,0))
    for e in(-1,1):plate(t,p+s*e*.17*k+Z_(.02),d,[(x*.86*k,(.06+z*.86)*k) for x,z in CH],.05*k,'46536a','2c3644');t.orb(*(p+s*e*.21*k-d*.26*k+Z_(.56*k)),.055*k,.055*k,.055*k,'8d97a3',8,5)
    for x,z,r in((.10,.30,.15),(.24,.98,.10),(-.38,.24,.07)):curl(t,p,d,.44*k,x*k,z*k,r*k,'76839a',1.8,1,.016*k)
    q=p+d*.02*k+Z_(1.05*k)
    for e in(-1,0,1):t.line([q,q+d*e*.10*k+Z_(.12*k),q+d*e*.09*k+Z_(.36*k)],.010*k,'1d2229',5)
YD=[(-.46,0),(.30,0),(.46,.04),(.62,.02),(.66,.09),(.52,.15),(.34,.17),(.40,.24),(.60,.26),(.74,.34),(.72,.44),(.60,.43),(.50,.50),(.34,.50),(.22,.60),(.02,.60),(-.14,.72),(-.36,.80),(-.26,.60),(-.52,.62),(-.40,.44),(-.60,.38),(-.44,.24),(-.56,.12)]
def yongdu(t,p,d,k=.8):
    d=d.normalized();plate(t,p,d,[(x*k,z*k) for x,z in YD],.28*k,'333e4d','4a5668');s=Vector((d.y,-d.x,0))
    for e in(-1,1):t.orb(*(p+s*e*.15*k+d*.30*k+Z_(.36*k)),.05*k,.05*k,.05*k,'8d97a3',7,4);curl(t,p,d,.30*k,-.12*k,.26*k,.13*k,'76839a',1.7,1,.014*k);t.beam(p+d*.02*k+s*e*.09*k+Z_(.48*k),p-d*.22*k+s*e*.15*k+Z_(.80*k),.03*k,'46536a',6,.008)
def japsang(t,p,d,i,k=1.):
    """잡상: 맨 앞은 걸터앉은 선인, 뒤는 웅크린 짐승"""
    d=d.normalized();s=Vector((d.y,-d.x,0));c=['303a48','39455a','2b3441'][i%3]
    def e(x,y,z,a,q,h,n=8,m=5):v=p+d*x*k+s*y*k+Z_(z*k);t.orb(v.x,v.y,v.z,a*k,q*k,h*k,c,n,m)
    e(-.02,0,.05,.13,.13,.06);e(-.03,0,.15,.095,.095,.12)
    if i==0:e(-.02,0,.30,.075,.085,.11);e(.0,0,.45,.055,.055,.065);e(-.01,0,.52,.075,.075,.025);e(-.01,0,.56,.03,.03,.04)
    else:e(.03,0,.27,.075,.08,.10);e(.07,0,.385,.065,.06,.06);e(.14,0,.37,.045,.032,.03);[e(.04,g*.045,.45,.02,.02,.04,6,4) for g in(-1,1)]
    for g in(-1,1):t.beam(p+d*.05*k+s*g*.07*k+Z_(.26*k),p+d*.13*k+s*g*.075*k+Z_(.04*k),.026*k,c,6)
def ptf(base,W,D,L,rise,lift,E,G=0):
    def pt(f,s,u):z=base+rise*(.32*u+.68*u*u)+lift*(1-.76*u);return Vector((s*(W+(L-W)*u),f*(D+(E-D)*u),z))
    return pt
def ridges(b,t,pt,top,L=0,zr=0,w=.36,h=.58,figs=7,rh=.74,k=1.):
    """추녀마루 네 줄과 (위층이면) 용마루"""
    for f in(-1,1):
        for s in(-1,1):
            us=seq(18,.045,top);ps=[pt(f,s,u) for u in us];hs=[h*(1.16-.30*min(1,i/6)) for i in range(19)];at,Lg=yang(b,t,ps,w,hs,'c4bcaa',rows=False);d=ps[0]-ps[4];d.z=0;d.normalize();g=.40*k;x=.20
            q=ps[0]+d*.02;a=math.atan2(d.y,d.x)
            for i in range(figs):japsang(t,at(x)-Z_(.0),d,i,1.0*k);x+=g
            yongdu(t,at(min(Lg-.4,x+.22)),d,.92*k)
    if L:
        ps=[Vector((x*(L+.05),0,zr+.30*abs(x)**3.2)) for x in seq(24,-1,1)];yang(b,t,ps,w*1.15,rh,TL)
        for s in(-1,1):chwidu(t,Vector((s*(L+.06),0,zr+.26)),Vector((s,0,0)),1.18*k)
# ---------- 창과 문 ----------
def panels(b,f,E,o,z0,z1,m,board=False):
    """위층 아랫도리: 붉은 틀 사이에 연두 빗살 창이 줄지어 선다. board=True면 광화문처럼 옅은 녹색 널(판문)로 막는다"""
    for a,c in zip(E,E[1:]):
        w=c-a-.36;u=(a+c)/2;f.bz(b,u,o-.09,z0-.1,z1+.02,c-a,.10,'5c1f16');f.bz(b,u,o,z0-.10,z0+.09,w+.36,.2,RED);f.bz(b,u,o,z1-.07,z1+.02,w+.36,.18,RED);n=max(3,round(w/m));g=w/n
        for i in range(n+1):f.bz(b,u-w/2+g*i,o,z0,z1,.17 if 0<i<n else .13,.17,'9c3322')
        for i in range(n):
            x0=u-w/2+g*i+.085;W=g-.17;lo,hi=z0+.09,z1-.07;H=hi-lo
            if board:
                k=max(2,round(W/.42));[f.bx(b,x0+W*(q+.5)/k,o-.01,(lo+hi)/2,W/k-.008,.05,H,mul('a9bf9b',U(.93,1.05))) for q in range(k)];f.bx(b,x0+W/2,o+.03,lo+H*.5,W,.03,.07,'8fa884');continue
            f.bx(b,x0+W/2,o-.03,(lo+hi)/2,W,.02,H,'f3d9a0')
            for x in(x0+.03,x0+W-.03):f.bz(b,x,o+.02,lo,hi,.06,.08,GRN)
            for z in(lo+.03,hi-.03):f.bx(b,x0+W/2,o+.02,z,W,.078,.06,GRN)
            for ex in(0,1):
                for ez in(0,1):X0=x0+.06+ex*(W-.12);Z0=lo+.06+ez*(H-.12);sx,sz=(1-2*ex)*.11,(1-2*ez)*.11;v=[f.p(X0,o+.045,Z0),f.p(X0+sx,o+.045,Z0),f.p(X0,o+.045,Z0+sz)];b.mesh(v,[(0,1,2) if ex==ez else (0,2,1)],GRN)
            p=.115
            for sg in(-1,1):
                for q in range(-int(W/p)-2,int((H+W)/p)+3):
                    c_=clip(0,q*p,1,sg,W-.12,H-.12)
                    if c_:(xa,za),(xb,zb)=c_;bar(b,f.p(x0+.06+xa,o+.012,lo+.06+za),f.p(x0+.06+xb,o+.012,lo+.06+zb),.034,.019,'9ccdb0')
def leafdoor(b,h,t,n,w,z0,z1,c='7c2a1d'):
    """판문 한 짝: 세로 널, 띠쇠, 광두정, 둔테, 문고리"""
    a=math.atan2(t.y,t.x);m=max(4,round(w/.36));H=z1-z0
    for i in range(m):q=h+t*w*(i+.5)/m;b.box(q.x,q.y,(z0+z1)/2,w/m-.012,.085,H,mul(c,U(.88,1.1)),a)
    ks=max(3,round(H/.85))
    for j in range(ks):
        z=z0+H*(j+.5)/ks
        for e in(-1,1):
            q=h+t*w*.5+n*e*.05;b.box(q.x,q.y,z,w-.04,.014,.085,'211d1b',a)
            for i in range(max(5,round(w/.24))):r=h+t*w*(i+.5)/max(5,round(w/.24))+n*e*.055;b.orb(r.x,r.y,z,.035,.035,.035,'3a332e',8,4)
    q=h+t*(w-.18);[b.orb(*(q+n*e*.07+Z_(z0+H*.40)),.05,.05,.05,'2a2522',8,5) for e in(-1,1)]
def pung(b,f,u,w,o,z0,z1,rows):
    """문 위 풍혈판: 구름 모양 구멍을 두 단으로 뚫은 붉은 판"""
    f.bz(b,u,o,z0,z1,w,.07,RED);n=max(3,round(w/.46));g=w/n;h=(z1-z0)/rows;cl=[(-.36,0),(-.27,.16),(-.15,.18),(-.09,.32),(.09,.32),(.15,.18),(.27,.16),(.36,0),(.27,-.16),(.15,-.18),(.09,-.32),(-.09,-.32),(-.15,-.18),(-.27,-.16)]
    for r in range(rows):
        for i in range(n):
            x=u-w/2+g*(i+.5);z=z0+h*(r+.5)
            for e in(-1,1):
                f.bx(b,x,o+e*.038,z,g*.74,.012,h*.62,'8f9a4c');plate(b,f.p(x,o+e*.046,z),f.t,[(p*g*.94,q*h*.88) for p,q in cl],.008,'e2c878','e2c878');plate(b,f.p(x,o+e*.052,z),f.t,[(p*g*.82,q*h*.72) for p,q in cl],.008,'120d0b','120d0b')
def fence(b,f,a,c,o,z):
    """낮은 붉은 목책"""
    w=c-a;u=(a+c)/2;n=max(4,round(w/.17))
    for zz in(.16,.74):f.bx(b,u,o,z+zz,w,.07,.08,RED)
    for i in range(n+1):p=f.p(a+w*i/n,o);b.beam((p.x,p.y,z+.05),(p.x,p.y,z+.84),.024,RED,6);b.beam((p.x,p.y,z+.84),(p.x,p.y,z+1.0),.030,RED,6,.006)
    for x in(a,c):f.bz(b,x,o,z,z+.9,.09,.09,RED)
def sidewall(b,f,E,o,z0,z1):
    """옆면 판벽: 가로 띠 세 줄 사이에 붉은 널"""
    for a,c in zip(E,E[1:]):
        w=c-a-.5;u=(a+c)/2;f.bz(b,u,o,z0,z1,w,.06,'7f281b');n=max(4,round(w/.4))
        for i in range(n):f.bz(b,u-w/2+w*(i+.5)/n,o,z0,z1,w/n-.02,.09,mul('9c3322',U(.9,1.08)))
        for z in seq(4,z0+.09,z1-.09):f.bx(b,u,o,z,w,.17,.16,RED)
        for e in(-1,1):f.bz(b,u+e*(w/2-.02),o,z0,z1,.16,.17,RED)
def sign(name,coll,txt,o,z,w,h,size,frame='8f2b20',fg='f2bd4a',bg='0b0a0a',tilt=.2,font=0,y0=0.,ends=True,x0=0.):
    """앞으로 살짝 숙인 현판. 글씨체는 컴퓨터 글꼴이라 실제 필적과 다르다"""
    b=B(name,'Dancheong',coll,(x0,y0,0));C,S=cos(tilt),sin(tilt);R=lambda u,v,k:Vector((u,-(o+k*C+v*S),z+v*C-k*S))
    def bx(u,v,ww,hh,k0,k1,c):V=[R(u+x*ww/2,v+y*hh/2,k) for k in(k0,k1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];b.mesh(V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    bx(0,0,w,h,-.06,0,bg);F=h*.12
    for e in(-1,1):
        bx(e*(w/2+F/2),0,F,h+2*F,-.07,.05,frame);bx(0,e*(h/2+F/2),w,F,-.07,.05,frame);bx(e*(w/2+.01),0,.025,h,.03,.062,'e6b45c');bx(0,e*(h/2+.01),w,.025,.03,.062,'e6b45c')
        n=round(w/.16)
        for i in range(n):bx(-w/2+w*(i+.5)/n,e*(h/2+F*.56),w/n*.55,F*.42,.05,.058,['2b6ca0','e9d9b4','2c8272','e08a4a'][i%4])
        n=round(h/.16)
        for i in range(n):bx(e*(w/2+F*.56),-h/2+h*(i+.5)/n,F*.42,h/n*.55,.05,.058,['2b6ca0','e9d9b4','2c8272','e08a4a'][i%4])
        if ends:
            for v in(-1,1):   # 구름 모양 봉
                for j,r in enumerate((.10,.075,.05)):q=R(e*(w/2+F*.6+(.10 if v>0 else .0)*(j+1)),v*(h/2+F*.6+(.0 if v>0 else .11)*(j+1)),0);b.orb(*q,r*1.1*h,r*.5*h,r*h,['2c8272','c8432b',CRM][j],8,5)
    fs=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+['Kaiti.ttc','BiauKai.ttc'][font]) or ['/System/Library/Fonts/Supplemental/AppleMyungjo.ttf']
    cu=bpy.data.curves.new('tmp','FONT');cu.body=txt;cu.font=bpy.data.fonts.load(fs[0],check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.012;cu.offset=.030*size;cu.space_character=1.14;ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update()
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=[x.co.copy() for x in me.vertices];mx,my=((max(x[i] for x in v)+min(x[i] for x in v))/2 for i in(0,1));b.mesh([R(x.x-mx,x.y-my,.012+x.z) for x in v],[tuple(q.vertices) for q in me.polygons],fg);bpy.data.objects.remove(ob,do_unlink=True);b.done();return name
# ---------- 돌 조각 ----------
_S={}
def sdf(key):
    """거리장으로 빚은 돌 조각을 정점·면으로 돌려준다. y+가 앞"""
    if key in _S:return _S[key]
    import openvdb;from sculpt import F
    if key=='해태':   # 계단 옆에 엎드린 짐승: 뒤가 높고 앞이 낮다. 큰 머리, 불거진 눈두덩, 뭉툭한 코, 이를 드러낸 입
        f=F((-.38,-.25,-.06),(.38,1.95,1.46),.0145);f.rbox((0,.72,.16),(.225,.82,.20),.02).rbox((0,.55,.42),(.205,.62,.20),.06,.06);f.path([(0,.02,.84),(0,.36,1.02),(0,.78,.98),(0,1.10,.86)],[.18,.245,.265,.24],.06);f.path([(0,.10,.55),(0,.7,.60),(0,1.12,.56)],[.20,.235,.225],.08)
        f.ell((0,1.32,.83),(.255,.25,.235),.05).ell((0,1.50,.70),(.215,.17,.135),.05).ell((0,1.47,.575),(.19,.17,.075),.03)
        for s in(-1,1):
            f.ell((s*.115,1.47,.945),(.105,.12,.07),.02).ell((s*.125,1.555,.875),(.062,.055,.052),.008).ell((s*.125,1.60,.875),(.026,.02,.024),.003).ell((s*.062,1.655,.765),(.058,.05,.05),.014).ell((s*.18,1.50,.72),(.085,.10,.075),.03)
            f.path([(s*.15,1.36,1.05),(s*.20,1.18,1.10),(s*.215,1.02,1.03)],[.045,.055,.02],.02)
            f.path([(s*.14,1.02,.50),(s*.145,1.34,.36),(s*.14,1.52,.20)],[.13,.115,.105],.04);[f.ell((s*.14+g*.058,1.62,.13),(.031,.085,.062),.008).ell((s*.14+g*.058,1.695,.105),(.016,.03,.022),.004) for g in(-1,0,1)]
            for (y,z,r) in((1.17,.80,.085),(.99,.95,.075),(1.00,.72,.075),(1.16,.60,.06)):   # 곱슬 갈기
                for i in range(15):q=i/14;a=1.8*tau*q;R_=r*(1-q);f.ell((s*(.262-.10*abs(z-.85)**1.2),y+R_*cos(a),z+R_*sin(a)),(.026,.017,.017),.006)
            for i in range(4):f.ell((s*.215,.22+i*.17,.80+.05*sin(i)),(.035,.08,.10),.03)
        f.path([(-.17,1.55,.655),(-.09,1.655,.668),(0,1.69,.675),(.09,1.655,.668),(.17,1.55,.655)],[.012]*5,.004,None) if 0 else None
        f.ell((0,1.60,.655),(.185,.13,.017),.008,None,'s');[f.ell((x,1.655-.55*x*x*4,.652),(.020,.024,.022),.004) for x in(-.13,-.085,-.042,0,.042,.085,.13)]
        for i in range(10):f.ell((0,-.02+i*.125,1.075+.205*sin(.25+i*.26)),(.030,.055,.045),.02)
    elif key=='석수':   # 여장 끝에 앉은 짐승
        f=F((-.42,-.52,-.04),(.42,.56,1.32),.0135);f.rbox((0,0,.06),(.34,.42,.08),.02);f.path([(0,-.18,.36),(0,-.02,.62),(0,.10,.86)],[.27,.25,.20],.07);f.ell((0,.17,1.02),(.215,.22,.20),.05).ell((0,.36,.96),(.14,.12,.10),.04).ell((0,.46,1.01),(.065,.04,.04),.015)
        for s in(-1,1):
            f.path([(s*.14,.14,.66),(s*.15,.27,.38),(s*.15,.30,.18)],[.10,.08,.085],.03).ell((s*.15,.38,.16),(.085,.11,.055),.02).ell((s*.22,-.12,.26),(.13,.24,.17),.05).ell((s*.09,.35,1.10),(.055,.05,.045),.012).ell((s*.10,.32,1.15),(.07,.06,.03),.015).path([(s*.15,.16,1.18),(s*.215,.05,1.17),(s*.235,-.02,1.08)],[.045,.05,.025],.02)
            for y,z in((.02,1.0),(-.06,.86),(.0,.74),(-.12,.98)):
                for i in range(9):q=i/8;a=1.5*tau*q;f.ell((s*(.20+.02*sin(z*9)),y+.055*(1-q)*cos(a),z+.055*(1-q)*sin(a)),(.028,.016,.016),.006)
        f.ell((0,.47,.925),(.12,.07,.012),.008,None,'s');f.path([(0,-.42,.2),(0,-.44,.5),(0,-.34,.66)],[.07,.08,.05],.04)
    elif key=='봉황':   # 답도: 구름 테 안에서 마주 보는 봉황 한 쌍을 얕게 도드라지게
        f=F((-.56,-.76,-.05),(.56,.76,.085),.0088);f.rbox((0,0,-.02),(.53,.725,.028),.008)
        for g,r in((.95,.013),(.87,.010)):
            ps=[(.53*g*max(-1,min(1,1.14*cos(a)))*(1-.07*abs(sin(2*a))),.725*g*max(-1,min(1,1.14*sin(a)))*(1-.07*abs(sin(2*a))),.010) for a in seq(44,0,tau)];f.path(ps,[r]*len(ps),.006)
        for e in(-1,1):
            q=lambda x,y,z=.012:(e*x,y,z)
            f.ell(q(.20,.02,.018),(.068,.10,.032),.02);f.path([q(.18,-.05,.02),q(.12,-.15,.024),q(.155,-.25,.026),q(.10,-.33,.026)],[.034,.026,.022,.024],.012);f.ell(q(.088,-.345,.028),(.036,.032,.022),.008);f.path([q(.065,-.35,.024),q(.02,-.335,.02)],[.012,.004],.004)
            for j in range(3):f.path([q(.10,-.37,.022),q(.12+.03*j,-.43-.012*(j==1),.018),q(.15+.035*j,-.45+.02*j,.014)],[.008,.009,.006],.004)
            for a0,n,L in((-1.15,8,.25),(.10,6,.20)):   # 두 날개
                for j in range(n):
                    a=a0+j*.17;c,d=cos(a),sin(a);f.path([q(.23+.03*c,-.02+.05*d,.022),q(.23+L*.62*c,-.02+L*.78*d,.022),q(.23+L*c*(1-.03*j),-.02+L*1.25*d,.012)],[.014,.017,.010],.004)
            for j in range(4):
                x=.17-.045*j;f.path([q(.19,.10,.018),q(x+.03,.24,.02),q(x+.10-.02*j,.38+.02*j,.018),q(x+.02,.50+.025*j,.016),q(x-.05+.05*(j==0),.56+.02*j,.012)],[.018,.014,.013,.012,.010],.005);f.ell(q(x+.02,.50+.025*j,.018),(.026,.030,.014),.006)
            for x,y,r in((.36,-.42,.075),(.38,.40,.075),(.12,-.58,.06),(.40,.22,.045),(.29,-.54,.05)):   # 구름
                for h in(-1,1):f.path([q(x+h*r*.75+h*r*(1-i/12)*cos(1.5*tau*i/12+pi*.5),y+r*(1-i/12)*sin(1.5*tau*i/12+pi*.5)) for i in range(12)],[.010]*12,.004)
        f.ell((0,-.24,.016),(.035,.035,.020),.008)
    else:   # 귀면
        f=F((-.40,-.10,-.40),(.40,.34,.44),.0115);f.ell((0,.02,0),(.30,.13,.31),.04).ell((0,.17,-.03),(.085,.08,.06),.03).ell((0,.12,.10),(.05,.08,.14),.03)
        for s in(-1,1):f.ell((s*.125,.13,.075),(.072,.065,.062),.012).ell((s*.125,.19,.075),(.03,.02,.03),.004).path([(s*.03,.15,.15),(s*.14,.17,.20),(s*.25,.12,.16)],[.03,.042,.025],.012).cone((s*.13,.06,.26),(s*.24,.10,.40),.055,.018,.02).ell((s*.20,.10,-.06),(.08,.06,.07),.03).ell((s*.05,.185,-.055),(.03,.025,.024),.01)
        f.ell((0,.15,-.155),(.19,.10,.035),.01,None,'s')
        for x in(-.12,-.07,-.025,.025,.07,.12):f.ell((x,.115,-.14),(.02,.03,.03),.004)
        for s in(-1,1):f.cone((s*.15,.135,-.13),(s*.14,.15,-.05),.02,.006,.004)
        for i in range(9):a=pi*(1.08+.84*i/8);f.ell((.27*cos(a),.06,.29*sin(a)-.01),(.05,.05,.06),.02)
    g=openvdb.FloatGrid(1.0);g.copyFromArray(np.ascontiguousarray(f.d));v,t,q=g.convertToPolygons(0.0,.0);_S[key]=(v*f.h+f.lo,[tuple(int(x) for x in r) for r in q.tolist()]+[tuple(int(x) for x in r) for r in t.tolist()]);return _S[key]
def put(b,key,x,y,z,yaw,k,c):
    """yaw=0이면 앞이 -y"""
    v,fs=sdf(key);a=yaw+pi;C,S=cos(a),sin(a);V=np.c_[x+k*(v[:,0]*C-v[:,1]*S),y+k*(v[:,0]*S+v[:,1]*C),z+k*v[:,2]];b.mesh(V.tolist(),fs,c)
def tendril(s,p,t,n,w,h,c,r=.015):
    """돌 앞면에 얕게 새긴 당초: 이어진 덩굴이 번갈아 말린다"""
    m=max(1,round(w/(h*1.25)));g=w/m;q0=p-n*r*.35;s.line([q0-t*w/2+Z_(h*.46),q0+t*w/2+Z_(h*.46)],r*.7,c,4);s.line([q0-t*w/2-Z_(h*.46),q0+t*w/2-Z_(h*.46)],r*.7,c,4)
    for i in range(m):
        x=g*(i+.5)-w/2;e=1 if i%2 else -1;s.line([q0+t*(x+g*.5*(1-j/18)*cos(pi+e*1.75*tau*j/18))+Z_(h*.40*(1-j/18)*sin(pi+e*1.75*tau*j/18)) for j in range(18)],r,c,5);s.line([q0+t*(x+g*.18)+Z_(e*h*.30),q0+t*(x+g*.38)+Z_(e*h*.38)],r*1.1,c,5);b=q0+t*(x+g*.42)+Z_(e*h*.30);s.orb(b.x,b.y,b.z,r*1.6,r*1.6,r*1.6,c,6,4)
def dapdo(s,ks,f,o0,o1,z0,z1,hw,c):
    """답도: 비스듬히 놓인 판돌"""
    A,D=f.p(0,o0,z0),f.p(0,o1,z1);e=D-A;L=e.length;v=e/L;n=f.t.cross(v);n=n if n.z>0 else -n;V=[A+f.t*x+v*y-n*.03 for x,y in((-hw,0),(hw,0),(hw,L),(-hw,L))];s.mesh(V+[Vector((p.x,p.y,0)) for p in V],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],c)
    v_,fs=sdf('봉황');m=np.array(A+v*L/2);W=m+np.outer(v_[:,0],np.array(f.t))+np.outer(v_[:,1]*L/1.45,np.array(v))+np.outer(v_[:,2]*1.15-.004,np.array(n));ks.mesh(W.tolist(),fs,mul(c,1.03))
def stairs(s,ks,f,o,zt,W,center=True,phx=True,n=4,dp=.40):
    """너른 돌계단. 가운데는 답도, 새김돌 디딤, 엎드린 해태 소맷돌"""
    cw=2.36 if center else 0;st=zt/n
    for i in range(1,n):
        top=zt-st*i;oo=o+dp*i;w=W+.22*i;runs=[(-w,-cw),(cw,w)] if cw else [(-w,w)]
        for a,c in runs:stones(s,[tuple(f.p(a,oo).xy),tuple(f.p(c,oo).xy)],-.05,top,dp+.16,1.1,2.2,0.,.008,.012,False)
    if not cw:return
    c0='cdc3b2'
    for i in range(1,n+1):   # 가운데 디딤돌과 새김
        top=zt-st*i+(.0 if i<n else .10);oo=o+dp*i
        if i==n:f.bz(s,0,oo-.05,-.05,top,2*cw+.2,dp+.1,mul(c0,.97));continue
        for e in(-1,1):f.bz(s,e*1.24,oo-dp/2-.05,-.05,top,1.40,dp+.1,mul(c0,U(.95,1.05)));tendril(s,f.p(e*1.24,oo+.002,top-st*.52),f.t,f.n,1.26,st*.86,mul(c0,1.05),.013)
    tendril(s,f.p(0,o+dp*(n-1)+.004+.03,st*.55),f.t,f.n,.9,st*.8,mul(c0,1.05),.013)
    if phx:dapdo(s,ks,f,o-.02,o+dp*(n-1)+.03,zt+.015,st+.04,.53,'cbc1b0')
    else:dapdo_plain(s,f,o-.02,o+dp*(n-1)+.03,zt+.015,st+.04,.53)
    for e in(-1,1):p=f.p(e*2.14,o-.18);put(ks,'해태',p.x,p.y,zt-1.02+.05,f.a+pi/2,1.0,mul('c2b6a3',U(.97,1.03)))
def dapdo_plain(s,f,o0,o1,z0,z1,hw):
    V=[f.p(x,oo,z) for x,oo,z in((-hw,o0,z0),(hw,o0,z0),(hw,o1,z1),(-hw,o1,z1))];s.mesh(V+[Vector((p.x,p.y,0)) for p in V],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'cbc1b0')
# ---------- 근정문·흥례문 ----------
def inner(name,y,X,Y,h,e1,top1,e2,zr,W1,D1,ux,ud,W2,D2,L,hanja,phx,z0=1.0,W=8.6):
    o=(0,y,0);s=B(name+' 기단','Granite',CP,o);ks=B(name+' 돌조각',KM,CP,o);b=B(name+' 목조','Dancheong',CP,o);t=B(name+' 지붕','Blue tile',CP,o);wx,dy=X[-1],Y[-1];bw,bd=wx+2.3,dy+2.3
    R=[(-bw,-bd),(bw,-bd),(bw,bd),(-bw,bd)]
    for z,z1,iv,d in((-.05,.36,.03,.6),(.36,.76,.05,.6),(.74,z0,-.03,.9)):
        for a,c in zip(R,R[1:]+R[:1]):stones(s,[a,c],z,z1,d,1.2,2.2,iv,.010,.012,False)
    nx,ny=round(2*(bw-.7)/1.05),round(2*(bd-.7)/.95);px,py=2*(bw-.75)/nx,2*(bd-.75)/ny
    s.box(0,0,z0-.12,2*bw-1.2,2*bd-1.2,.14,'8f877b')
    for i in range(nx):
        for j in range(ny):s.box(-bw+.75+px*(i+.5),-bd+.75+py*(j+.5),z0-.03,px-.018,py-.018,.055+U(-.006,.006),mul(random.choice(ST),U(.80,.97)))
    for f in(S4[0],S4[2]):stairs(s,ks,f,bd,z0,min(W,bw-.7),True,phx)
    zp=storey(b,s,z0,X,Y,h,.34);zc=z0+h-.5
    for i in(1,3):sidewall(b,S4[i],Y,wx,z0+.05,zc)
    f=S4[0]   # 가운데 기둥줄: 문선, 상인방, 풍혈판, 판문
    for x in X[1:-1]:col(b,s,x,0,z0,zp+.4,.33)
    for j,(a,c) in enumerate(zip(X,X[1:])):
        u=(a+c)/2;w=c-a-.62;zl=z0+(3.42 if j==1 else 3.02);pw=.40 if j==1 else .34
        for e in(-1,1):
            f.bz(b,u+e*(w/2-pw/2),0,z0,zl+.02,pw,.20,RED);f.bz(b,u+e*(w/2-pw-.035),.0,z0,zl,.07,.26,'8c2c1e')
        f.bz(b,u,0,zl,zl+.34,w+.06,.24,RED);pung(b,f,u,w,0.,zl+.34,z0+h-.34,2 if j!=1 else 1);f.bz(b,u,0,z0+h-.36,z0+h+.0,w+.4,.26,'2f8a6e');f.bz(b,u,0,z0,z0+.16,w,.22,'8c2c1e')
        dw=w/2-pw-.09
        for e in(-1,1):leafdoor(b,Vector((u+e*(w/2-pw-.12),.16,0)),Vector((0,1,0)),Vector((-e,0,0)),dw,z0+.12,zl-.04)
        if j==1:fence(b,f,u-w/2+pw+.1,u+w/2-pw-.1,.16,z0)
    b.box(0,0,zp+.62,2*wx-.1,2*dy-.1,.06,'2a5f50')   # 천장과 보
    for i in range(round(2*wx/.52)):x=-wx+.26+i*.52;b.box(x,0,zp+.55,.12,2*dy-.1,.12,GRN if i%2 else '2b7a62')
    for x in X[1:-1]:
        b.box(x,0,zp-.05,.36,2*dy-.2,.46,'2f8a6e')
        for e in(-1,1):b.box(x+e*.19,0,zp+.15,.02,2*dy-.3,.05,ORG);b.box(x+e*.19,0,zp-.26,.02,2*dy-.3,.05,ORG)
    # 아래 지붕과 위층
    E=ud+.10;Lx=ux+.10;lib.roof(t,e1,W1,D1,Lx,top1-e1,wx,dy,False,1.05,figs=0,E=E,inn=.62);ridges(b,t,ptf(e1,W1,D1,Lx,top1-e1,1.05,E),1.,w=.36,h=.56)
    X2=[-ux,X[1]*.93,X[2]*.93,ux];Y2=[-ud,0,ud];zw=top1+.10
    for f,q,oo in sides(X2,Y2):LL=q[-1]-q[0];f.bz(b,0,oo+.10,top1-.25,zw+.12,LL+.46,.30,YANG);f.bz(t,0,oo+.11,zw+.12,zw+.18,LL+.52,.36,TL)
    b.box(0,0,(e1+1.2+e2)/2,2*ux-.3,2*ud-.3,e2-e1-.6,'3c1812');z2=zw+.12;h2=.90+.46;zp2=storey(b,None,z2,X2,Y2,h2,.25,.94,.46,.22)
    for f,q,oo in sides(X2,Y2):panels(b,f,q,oo,z2+.10,z2+h2-.48,1.18)
    lib.roof(t,e2,W2,D2,L,zr-e2,ux,ud,True,1.15,figs=0,G=1,ridge=False,inn=zp2+1.17*.94+.55-e2+.30);ridges(b,t,ptf(e2,W2,D2,L,zr-e2,1.15,0.),.955,L,zr-.12,w=.38,h=.60,rh=.70)
    r=[q.done().name for q in(s,ks,b,t)];r.append(sign(name+' 현판',CP,hanja,ud+1.32,zp2+.16,2.55,.98,.80,tilt=.24,y0=y));return r
def sidewalls(name,y,wx,x1,yw,signs=None):
    """문 양옆과 행각 사이: 사고석 벽과 기와 덮개. 근정문은 행각 끝의 월화문·일화문(닫힌 모습)까지"""
    s=B(name+' 옆담','Granite',CP);t=B(name+' 옆담 기와','Blue tile',CP);b=B(name+' 옆문','Dancheong',CP);r=[]
    for e in(-1,1):
        a,c=sorted((e*(wx+.26),e*(x1+.12)));w=c-a;s.box((a+c)/2,yw,2.05,w,.42,3.0,'d8d0bf')
        for f in(-1,1):
            for j in range(11):   # 아래는 사고석, 위는 전돌
                z0=.78+.215*j;m=round(w/(.27 if j<8 else .36))
                for i in range(m):s.box(a+w*(i+.5)/m+(.06 if j%2 else -.06),yw+f*.215,z0+.10,w/m-.045,.05,.17 if j<8 else .06,mul(random.choice(['cbbb9c','c0ae90','d6c8ab','b7a78c']),U(.88,1.08)))
                if j>=8:
                    for i in range(m):s.box(a+w*(i+.5)/m+(-.06 if j%2 else .06),yw+f*.215,z0+.20,w/m-.045,.05,.06,mul('c9b998',U(.9,1.05)))
        coping(t,a+.02,c-.02,yw,.42,3.66,.30)
        if not signs:continue
        f=S4[0];u=e*(x1+1.62);o=-(yw-.30);d=2.0
        f.bz(b,u,o-.06,.75,3.35,d+.5,.16,DRED)
        for g in(-1,1):f.bz(b,u+g*(d/2+.12),o,.75,3.35,.24,.24,RED);leafdoor(b,Vector((u+g*d/2,-(o+.06),0)),Vector((-g,0,0)),Vector((0,-1,0)),d/2-.01,.84,2.92)
        f.bz(b,u,o,2.92,3.12,d+.5,.26,RED);f.bz(b,u,o,.72,.86,d+.5,.26,'8c2c1e')
        r.append(sign('월화문 현판' if e<0 else '일화문 현판',CP,signs[0] if e<0 else signs[1],o+.20,3.36,.98,.34,.32,'5a2a1e','14110f','e8dcc0',.12,ends=False,x0=u))
        for i,z in enumerate((.50,.25)):stones(s,[(u-1.5-.2*i,yw-1.0-.38*(i+1)),(u+1.5+.2*i,yw-1.0-.38*(i+1))],-.05,z,.6,.9,1.6,0.,.008,.012,False)
    for e in(-1,1):   # 문 기단과 행각 기단 사이를 장대석으로 잇는다(비워 두면 담 밑이 뚫려 보인다)
        x0_,x1_=wx+2.12,11.35;s.box(e*(x0_+x1_)/2,y,.30,x1_-x0_-.1,7.5,.72,'8f877b')
        for f in(-1,1):
            for z0_,z1_ in((-.05,.36),(.37,.73)):s.box(e*(x0_+x1_)/2,y+f*3.72,(z0_+z1_)/2,x1_-x0_,.34,z1_-z0_,mul('c2b7a5',U(.90,1.06)))
    return [q.done().name for q in(s,t,b) if q.V]+r
# ---------- 광화문 ----------
ZF,ZT,HX,HD,SX=.55,7.95,13.5,6.2,8.25;R0,R1=2.45,1.97   # 통로 바닥, 육축 윗면, 반폭·반깊이, 옆 홍예 중심 / 가운데·옆 홍예 반지름
AR=[(-SX,R1,ZF+4.98-R1,.50),(0,R0,ZF+5.35-R0,.58),(SX,R1,ZF+4.98-R1,.50)]
def slab(b,f,ps,o,th,c):
    """면에 붙은 판돌: (u,z) 다각형을 안쪽으로 th만큼 판다"""
    n=len(ps);V=[f.p(u,o,z) for u,z in ps]+[f.p(u,o-th,z) for u,z in ps];b.mesh(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],c)
def ashlar(b,f,x0,x1,zs,o,arches=(),pal=ST,lo=.85,hi=1.7,old=0.,th=.5):
    """장대석 쌓기. 홍예 자리는 이맛돌 바깥 선에 맞춰 곡선으로 잘라 낸다"""
    for za,zb in zip(zs,zs[1:]):
        xs=[x0]
        while xs[-1]<x1-.02:w=U(lo,hi);xs.append(x1 if x1-xs[-1]-w<lo*.55 else xs[-1]+w)
        for a,c in zip(xs,xs[1:]):
            col_=mul(random.choice(OLD if U(0,1)<old else pal),U(.90,1.07));k=U(-.008,.008);a,c,g=a+.006,c-.006,.006;S=set([a,c]+[a+(c-a)*i/10 for i in range(1,10)])
            for cx,r,z_,ring in arches:
                R=r+ring;S|={x for x in(cx-R,cx+R) if a<x<c}
                for z in(za,zb):
                    if 0<z-z_<R:q=sqrt(R*R-(z-z_)**2);S|={x for x in(cx-q,cx+q) if a<x<c}
            def low(x,side):
                m=za+g
                for cx,r,z_,ring in arches:
                    R=r+ring;d=abs(x+side*1e-4-cx)
                    if d<R:m=max(m,z_+sqrt(max(0,R*R-d*d))+g)
                return m
            S=sorted(S);runs=[];cur=[]
            for p,q in zip(S,S[1:]):
                l0,l1=low(p,1),low(q,-1);mid=low((p+q)/2,0)
                if mid>=zb-g-.004:
                    if cur:runs.append(cur);cur=[]
                    continue
                cur+=[(p,min(l0,zb-g)),(q,min(l1,zb-g))]
            if cur:runs.append(cur)
            for r in runs:
                if r[-1][0]-r[0][0]<.05:continue
                ps=[r[0]]+[v for u,v in zip(r,r[1:]) if (v[0]-u[0])**2+(v[1]-u[1])**2>1e-7];ps+=[(r[-1][0],zb-g),(r[0][0],zb-g)];ps=[p for i,p in enumerate(ps) if i==0 or (p[0]-ps[i-1][0])**2+(p[1]-ps[i-1][1])**2>1e-7];slab(b,f,ps,o+k,th,col_)
def hongye(b,ks,f,cx,r,zs,ring,o,dep,face=True):
    """홍예: 쐐기 홍예석과 선단석, 이맛돌의 귀면"""
    n=17 if r>2.2 else 15;R=r+ring
    for i in range(n):
        a,c=pi*i/n+.0028,pi*(i+1)/n-.0028;A=seq(4,a,c);col_=mul(random.choice(ST),U(.93,1.07));slab(b,f,[(cx+r*cos(t),zs+r*sin(t)) for t in A][::-1]+[(cx+R*cos(t),zs+R*sin(t)) for t in A],o+.035,dep,col_)
    m=4
    for e in(-1,1):
        for i in range(m):z0=ZF+(zs-ZF)*i/m-(.6 if i==0 else 0);z1=ZF+(zs-ZF)*(i+1)/m;f.bz(b,cx+e*(r+ring/2),o+.035-dep/2,z0+.004,z1-.004,ring,dep,mul(random.choice(ST),U(.93,1.07)))
    if face:
        slab(b,f,[(cx-.30,zs+R-.52),(cx+.30,zs+R-.52),(cx+.36,zs+R+.30),(cx-.36,zs+R+.30)],o+.10,.5,ST[1]);p=f.p(cx,o+.09);put(ks,'귀면',p.x,p.y,zs+R-.10,f.a+pi/2,1.02,ST[0])
def coping(t,x0,x1,y,hw,z,rise):
    """담 위 기와 덮개. 처마 단청이 없고 막새만 두른다"""
    lib.longroof(t,x0,y,x1,y,hw,z,rise,.30,plain=True);n=max(2,int((x1-x0)/.30));g=(x1-x0)/n
    for e in(-1,1):
        for i in range(n+1):p=Vector((x0+g*i,y+e*hw,z+.03));t.beam(p-Vector((0,e*.05,0)),p+Vector((0,e*.05,0)),.085,mul('4b5b70',U(.8,1.1)),12);t.beam(p+Vector((0,e*.05,0)),p+Vector((0,e*.062,0)),.06,'8d97a3',10)
        for i in range(n):plate(t,Vector((x0+g*(i+.5),y+e*(hw+.02),z-.01)),Vector((1,0,0)),[(-g*.42,.03),(-g*.3,-.06),(0,-.10),(g*.3,-.06),(g*.42,.03),(0,-.01)],.03,'3b475a','28313f')
    t.box((x0+x1)/2,y,z-.13,x1-x0,2*hw-.28,.14,'cfc8b8')
def lattice(b,f,u,o,z,w,h,kind,c0='ece4d4',c1='a4553f'):
    """여장 무늬판: 흰 바탕의 붉은 뇌문과 가운데 꽃, 또는 살 무늬"""
    f.bx(b,u,o,z,w,.06,h,c0);o+=.034;t=.030;k=lambda x,y,ww,hh:f.bx(b,u+x*w,o,z+y*h,ww*w+t,.014,hh*h+t,c1)
    if kind:
        for i in range(7):k(-.42+.14*i,0,0,.84)
        for j in range(7):k(0,-.42+.14*j,.84,0)
        return
    for e in(.46,):
        for s in(-1,1):k(0,s*e,2*e,0);k(s*e,0,0,2*e)
    for sx in(-1,1):
        for sy in(-1,1):   # 네 귀퉁이 뇌문
            q=lambda x,y,ww,hh:k(sx*x,sy*y,ww,hh)
            q(.23,.37,.30,0);q(.38,.28,0,.18);q(.28,.19,.20,0);q(.18,.24,0,.10);q(.24,.28,.10,0);q(.08,.30,0,.14);q(.40,.10,.12,0);q(.34,.05,0,.10)
    for i in range(8):a=tau*i/8;b_orb(b,f,f.p(u+.10*w*cos(a),o),z+.09*h*sin(a),.06*w,.02,.06*h,'f6f0e4')
    b_orb(b,f,f.p(u,o+.005),z,.05*w,.025,.05*h,'5a4238')
def parapet(b,f,a,c,o,z0,h,xs,kinds):
    """전돌 여장: 짙은 회색 벽돌을 어긋나게 쌓고 사이에 무늬판을 끼운다"""
    w=c-a;u=(a+c)/2;f.bz(b,u,o-.25,z0,z0+h,w,.42,'2c2f35');m=9;g=(h-.10)/m
    for j in range(m):
        n=round(w/.31)
        for i in range(n):
            x=a+w*(i+(.5 if j%2 else 0))/n+w/n/2
            if x>c-.08 or any(abs(x-q)<.62 for q in xs):continue
            f.bx(b,x,o-.235,z0+g*(j+.5),w/n-.014,.48,g-.014,mul(random.choice(BRK),U(.85,1.18)))
    f.bz(b,u,o-.23,z0+h-.10,z0+h-.02,w+.04,.62,'3a3e46');n=round(w/.9)
    for i in range(n):f.bz(b,a+w*(i+.5)/n,o-.23,z0+h-.02,z0+h+.06,w/n-.01,.54,mul('484c55',U(.88,1.12)))
    for x,kd in zip(xs,kinds):lattice(b,f,x,o-.0,z0+h*.46,1.08,h-.14,kd)
def gwang():
    s=B('광화문 육축','Granite',GC);ks=B('광화문 돌조각',KM,GC);y=B('광화문 여장','Granite',GC);b=B('광화문 목조','Dancheong',GC);t=B('광화문 지붕','Blue tile',GC);zs=seq(12,.0,ZT-.22);zs=[0,ZF]+[ZF+(ZT-.22-ZF)*i/11 for i in range(1,12)]
    for f in(S4[0],S4[2]):
        ashlar(s,f,-HX,HX,zs,HD,AR)
        for cx,r,z_,ring in AR:hongye(s,ks,f,cx,r,z_,ring,HD,1.15)
        f.bz(s,0,HD-.35,ZT-.22,ZT-.0,2*HX+.24,.94,mul(ST[1],.98));n=18
        for i in range(n):f.bz(s,-HX-.12+(2*HX+.24)*(i+.5)/n,HD-.33,ZT-.215,ZT+.012,(2*HX+.24)/n-.012,.94,mul(random.choice(ST),U(.93,1.06)))
        for x in(-10.5,-5.95,-2.70,2.70,5.95,10.5):   # 석누조
            f.bx(s,x,HD+.02,ZT-.62,.46,.18,.40,ST[1]);f.bx(s,x,HD+.30,ZT-.62,.30,.52,.26,mul(ST[0],.98));f.bx(s,x,HD+.57,ZT-.60,.15,.02,.13,'2a2622');slab(s,f,[(x-.23,ZT-.46),(x+.23,ZT-.46),(x+.10,ZT-.34),(x-.10,ZT-.34)],HD+.44,.42,ST[3])
    for f in(S4[1],S4[3]):ashlar(s,f,-HD+.02,HD-.02,zs,HX)
    # 속을 채운 벽체와 통로
    G=[(-SX,2.21,ZF+5.35),(0,2.745,ZF+5.75),(SX,2.21,ZF+5.35)];xs=[-HX+.45]+[v for cx,w,_ in G for v in(cx-w,cx+w)]+[HX-.45]
    for a,c in zip(xs[::2],xs[1::2]):s.box((a+c)/2,0,ZT/2-.1,c-a-.9 if c-a>1.4 else c-a-.4,2*HD-1.0,ZT-.3,'8f887c')
    for cx,w,zc in G:
        for e in(-1,1):ashlar(s,S4[1] if e<0 else S4[3],-HD+1.12,HD-1.12,[ZF-.1]+[ZF+(zc-ZF)*i/8 for i in range(1,9)],-(abs(cx)*(1 if cx*(-e)>0 else -1)+w) if 0 else (cx-w if e<0 else -(cx+w)),pal=ST,th=.45)
        s.box(cx,0,zc+.55,2*w+.9,2*HD-1.0,1.0,'7c756a')
        ceil(b,cx,w,zc,2*HD-2.3,0 if cx==0 else (1 if cx<0 else 2))
        for i in range(round(2*w/.9)):   # 통로 바닥
            m=round(2*w/.9)
            for j in range(13):s.box(cx-w+2*w*(i+.5)/m,-HD+2*HD*(j+.5)/13,ZF-.14,2*w/m-.014,2*HD/13-.014,.27+U(-.008,.008),mul(random.choice(ST),U(.82,1.)))
        for i,z in enumerate((.38,.21)):stones(s,[(cx+w+.5,HD+.42*(i+1)),(cx-w-.5,HD+.42*(i+1))],-.05,z,.7,1.0,1.9,0.,.008,.012,False)
        dw=w-.12
        for e in(-1,1):leafdoor(b,Vector((cx+e*(w-.09),-HD+1.22,0)),Vector((0,1,0)),Vector((-e,0,0)),dw,ZF+.03,zc-.25,'4b2a21')
        b.box(cx,-HD+1.26,zc-.12,2*w,.22,.24,'6a2a1c')
    s.box(0,0,ZT-.45,2*HX-1.,2*HD-1.,.8,'7c756a')
    nx,ny=60,28
    for i in range(nx):
        for j in range(ny):y.box(-HX+.6+(2*HX-1.2)*(i+.5)/nx,-HD+.6+(2*HD-1.2)*(j+.5)/ny,ZT-.01,(2*HX-1.2)/nx-.012,(2*HD-1.2)/ny-.012,.05+U(-.004,.004),mul(random.choice(BRK),U(1.1,1.5)))
    px=[(p-929.5)/37.4 for p in(487,557,623,698,777,855,931,1006,1085,1163,1239,1307,1376)];kd=[0,0,1,0,0,0,1,0,0,0,1,0,0]
    for f in(S4[0],S4[2]):parapet(y,f,-HX+.28,HX-.28,HD-.02,ZT,.92,px,kd)
    for f in(S4[1],S4[3]):parapet(y,f,-HD+.4,HD-.4,HX-.02,ZT,.92,[-4.0,-1.4,1.4,4.0],[0,1,0,0])
    for x in(-1,1):
        for e in(-1,1):s.box(x*(HX-.17),e*(HD-.20),ZT+.50,.32,.46,1.02,ST[1]);s.box(x*(HX-.17),e*(HD-.20),ZT+1.05,.38,.52,.10,ST[3])
    wings(s,ks,y,t)
    # 문루
    X=[-11.97,-4.21,4.21,11.97];Y=[-3.1,0,3.1];z0=ZT+.03;h=2.18;zp=storey(b,s,z0,X,Y,h,.245,1.,.5,.24)
    for x in X[1:-1]:col(b,s,x,0,z0,zp+.5,.26)
    b.box(0,0,zp+.62,2*X[-1]-.1,2*Y[-1]-.1,.06,'2a5f50')
    for i in range(46):b.box(-X[-1]+.26+i*.52,0,zp+.55,.12,6.1,.12,GRN if i%2 else '2b7a62')
    ux,ud=11.1,2.25;e1,top1,W1,D1=11.45,13.2,15.7,6.45;E=ud+.1;Lx=ux+.1;lib.roof(t,e1,W1,D1,Lx,top1-e1,X[-1],Y[-1],False,1.30,figs=0,E=E,inn=zp+1.17+.55-e1+.30);ridges(b,t,ptf(e1,W1,D1,Lx,top1-e1,1.30,E),1.,w=.40,h=.60)
    X2=[-ux,-4.12,4.12,ux];Y2=[-ud,0,ud];zw=top1+.06
    for f,q,oo in sides(X2,Y2):LL=q[-1]-q[0];f.bz(b,0,oo+.10,top1-.25,zw+.12,LL+.46,.30,YANG);f.bz(t,0,oo+.11,zw+.12,zw+.18,LL+.52,.36,TL)
    e2,zr,W2,D2,L=15.95,18.95,14.9,5.55,8.3;b.box(0,0,(e1+1.2+e2)/2,2*ux-.3,2*ud-.3,e2-e1-.6,'3c1812');z2=zw+.12;h2=.88+.48;zp2=storey(b,None,z2,X2,Y2,h2,.21,1.,.48,.22)
    for f,q,oo in sides(X2,Y2):panels(b,f,q,oo,z2+.10,z2+h2-.50,1.70,board=True)
    lib.roof(t,e2,W2,D2,L,zr-e2,ux,ud,True,1.45,figs=0,G=1,ridge=False,inn=zp2+1.17+.55-e2+.30);ridges(b,t,ptf(e2,W2,D2,L,zr-e2,1.45,0.),.96,L,zr-.12,w=.42,h=.64,rh=.78,k=1.06)
    r=[q.done().name for q in(s,ks,y,b,t)];r.append(sign('광화문 현판',GC,'門化光',ud+1.42,zp2+.06,4.28,1.14,1.02,tilt=.24));return r
def ceil(b,cx,w,z,d,k):
    """통로 천장 그림: 구름 사이의 주작(가운데)·거북·천마를 단순한 모양으로"""
    b.box(cx,0,z-.02,2*w,d,.05,'2f6f78');n=10
    for e in(-1,1):b.box(cx+e*(w-.12),0,z-.06,.24,d,.06,'a5432c');b.box(cx,e*(d/2-.12),z-.06,2*w,.24,.06,'a5432c')
    Zc=z-.05;fl=lambda ps,c,q=0:b.mesh([(cx+x,y,Zc-.004*q) for x,y in ps],[tuple(range(len(ps)))],c)
    for i in range(26):   # 구름
        x,y=U(-w+.5,w-.5),U(-d/2+.6,d/2-.6)
        for j in range(4):r=U(.14,.26);a,c=x+.24*j-.36,y+.07*sin(j*2);fl([(a+r*cos(tau*q/12),c+r*.8*sin(tau*q/12)) for q in range(12)],['e6dcc8','a9cfd0','d99a86','8fb9c9'][i%4],1+j%2);b.line([Vector((cx+a+r*.6*(1-q/9)*cos(tau*1.3*q/8),c+r*.5*(1-q/9)*sin(tau*1.3*q/8),Zc-.014)) for q in range(9)],.010,'2f4f63',4)
    for e in((-1,1) if k==0 else (1,)):
        S=lambda ps,c,q:fl([(e*x*w*.9,y*1.5) for x,y in ps],c,q)
        if k==0:
            S([(.10,-.10),(.34,-.24),(.60,-.10),(.66,.14),(.42,.30),(.16,.20)],'c8432b',4)
            for i in range(6):a=-1.1+.42*i;S([(.42,.0),(.42+.52*cos(a-.13),.75*sin(a-.13)),(.42+.60*cos(a),.85*sin(a)),(.42+.52*cos(a+.13),.75*sin(a+.13))],['e0803e','c8432b','e6b45c'][i%3],5)
            for i in range(4):S([(.30-.05*i,.24),(.10+.16*i,1.2+.12*i),(.20+.16*i,1.25+.1*i),(.38-.05*i,.24)],['e6b45c','2f8f74','c8432b','2b6ca0'][i],5)
            S([(.10,-.10),(.02,-.45),(.12,-.62),(.24,-.50),(.20,-.22)],'e0803e',6);S([(.02,-.55),(.10,-.72),(.22,-.62),(.14,-.48)],'c8432b',7);S([(.06,-.60),(-.06,-.56),(.05,-.52)],'e6b45c',8)
        elif k==1:
            S([(.52*cos(tau*i/14),.62*sin(tau*i/14)) for i in range(14)],'4d5a44',4);[S([(x+.10*cos(tau*i/6),yy+.12*sin(tau*i/6)) for i in range(6)],'8a8f5e',5) for x in(-.24,0,.24) for yy in(-.24,0,.24)];S([(-.10,-.6),(-.13,-.95),(0,-1.08),(.13,-.95),(.10,-.6)],'6f7a52',4);[S([(x*.40,yy*.42),(x*.66,yy*.60),(x*.60,yy*.78),(x*.34,yy*.58)],'6f7a52',4) for x in(-1,1) for yy in(-1,1)]
        else:
            S([(-.40,-.14),(.0,-.24),(.40,-.16),(.46,.10),(.20,.18),(-.30,.18)],'eae2d0',4);S([(-.40,-.14),(-.62,-.52),(-.80,-.46),(-.78,-.34),(-.60,-.20),(-.42,.05)],'eae2d0',4);S([(-.36,-.18),(-.54,-.54),(-.44,-.52),(-.24,-.2)],'c8432b',5)
            for x,q in((-.34,-.62),(-.10,.30),(.18,.26),(.38,.62)):S([(x,.10),(q-.03,.74),(q+.05,.74),(x+.12,.10)],'dcd2bd',4)
            S([(.44,-.10),(.80,-.30),(.92,-.06),(.72,-.02),(.48,.06)],'c8432b',5);S([(-.10,-.20),(-.02,-.66),(.16,-.58),(.18,-.20)],'a9cfd0',5)
def wings(s,ks,y,t):
    """육축 옆 낮아지는 날개담. 앞면은 사진에서 본 두 단, 두께와 뒤쪽은 어림"""
    for e in(-1,1):
        x0,x1,x2=HX-.1,18.3,22.7
        def R(a,c):return (a,c) if e>0 else (-c,-a)
        F,Bk=S4[0],S4[2];rows=lambda z:[z*i/round(z/.6) for i in range(round(z/.6)+1)]
        for (a,c,yf,yb,zt,old) in((x0,x1,-3.2,2.0,6.95,.30),(x1,x2,-2.35,-.25,5.75,.35)):
            p,q=R(a,c);ashlar(s,F,p,q,rows(zt),-yf,pal=ST,old=old);ashlar(s,Bk,-q,-p,rows(zt),yb,pal=ST,old=old);s.box((p+q)/2,(yf+yb)/2,zt/2,q-p-.1,yb-yf-.8,zt-.05,'8f887c');ashlar(s,S4[1] if e>0 else S4[3],*((yf+.02,yb-.02) if e>0 else (-yb+.02,-yf-.02)),rows(zt),c,pal=ST,old=old)
            f=F;f.bz(s,(p+q)/2,-(yf+yb)/2,zt,zt+.16,q-p+.10,yb-yf+.16,mul(ST[1],.98))
        p,q=R(x0+.2,x1);yw=-1.75;z=7.11;y.box((p+q)/2,yw,z+.40,q-p,.42,.80,'dcd5c6');n=round((q-p)/.16)
        for f_ in(-1,1):   # 흰 바탕 살 무늬 띠
            for i in range(n+1):y.box(p+(q-p)*i/n,yw+f_*.215,z+.42,.022,.02,.60,'5b5f66')
            for j in range(6):y.box((p+q)/2,yw+f_*.217,z+.13+.116*j,q-p,.02,.022,'5b5f66')
        coping(t,p,q,yw,.58,z+.95,.42);p,q=R(x1-.1,x2+.1);coping(t,p,q,-1.30,1.42,6.06,.70);put(ks,'석수',e*(HX+1.05),-2.62,7.10,0.,1.0,ST[2])
# ---------- 묶음 ----------
OLDN=['육축 · 장대석','문루 · 1층','문루 · 2층','금자 현판','하층 기와','상층 기와','현판 門政勤','현판 門禮興','현판 글자 門政勤','현판 글자 門禮興']
def build():
    """옛 세 문을 지우고 새로 세운다. 난수 상태를 되돌려 뒤따르는 배치가 v10과 같게 둔다"""
    if '광화문 육축' in bpy.data.objects:return
    for o in list(bpy.data.objects):
        if o.name in OLDN or o.name.startswith(('근정문 ','흥례문 ')):bpy.data.objects.remove(o,do_unlink=True)
    if KM not in bpy.data.materials:bpy.data.materials.new(KM).use_nodes=True
    st=random.getstate();random.seed(1123);d=lib.DENS;lib.DENS=.8;r=gwang()
    r+=inner('근정문',200,[-7.4,-2.62,2.62,7.4],[-3.7,0,3.7],4.65,7.3,8.95,11.75,14.1,10.45,6.6,6.5,2.65,9.75,5.45,4.1,'門政勤',True);r+=sidewalls('근정문',200,7.4,11.,197.1,('門華月','門華日'))
    r+=inner('흥례문',114,[-7.75,-2.78,2.78,7.75],[-4.65,0,4.65],4.75,7.45,9.15,11.95,14.7,10.9,7.6,6.8,3.45,10.15,6.35,4.0,'門禮興',False);r+=sidewalls('흥례문',114,7.75,11.,111.1)
    lib.DENS=d;random.setstate(st);HY.finish([n for n in r if n in bpy.data.objects]);print('두 문',{n:len(bpy.data.objects[n].data.polygons) for n in r})
def lamps():
    """저녁 등불(연출): 근정문·흥례문 앞뒤 칸에 사각유리등, 광화문은 문루 안쪽과 홍예 통로, 두 층 처마 밑을 비추는 빛"""
    if '문 등 유리' in bpy.data.objects:return
    import deungrong as DR,toon;CN=toon.CN;w=B('문 등 틀','단청 나무',CN);g=B('문 등 유리','등불 빛',CN);q=B('문 등 술','등 비단',CN,smooth=True);LD={};n=0
    def lamp(x,y,z,en,k,size=.25):
        d=LD.get(k)
        if not d:d=LD[k]=bpy.data.lights.new(k,'POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=size
        o=bpy.data.objects.new(k,d);o.visible_glossy=False;o.location=(x,y,z);bpy.data.collections[CN].objects.link(o)
    for y,dy,zc,zu,X in((200,3.7,5.15,9.55,(-5.0,0,5.0)),(114,4.65,5.25,9.75,(-5.25,0,5.25))):
        for e in(-1,1):
            for x in X:DR.glassbox(w,g,q,x,y+e*dy,zc-.42,zc,1.,0,n);n+=1;lamp(x,y+e*(dy+.35),zc-.95,210,'문 등 빛')
            for x in X:lamp(x,y+e*(dy+.9),zu,120,'문 위층 처마 빛',.5)
    for x in(-SX,0,SX):lamp(x,-1.,4.6,330,'홍예 통로 빛',.3)
    for e in(-1,1):
        for x in(-9.9,-6.,-2.1,2.1,6.,9.9):lamp(x,e*3.75,9.05,150,'광화문 문루 빛',.4);lamp(x,e*3.9,14.05,150,'광화문 위층 처마 빛',.5)
    for x in(-12.1,-4.35,4.35,12.1):lamp(x,-8.2,.95,240,'광화문 석축 빛',.18)   # 홍예 사이 벽을 아래에서 비춘다
    DR.nolight([w.done(),DR.lit(g.done())]+[bpy.data.objects[k] for k in('등 틀','등 유리') if k in bpy.data.objects]);q.done()
