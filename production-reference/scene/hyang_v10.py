"""v10 향원정·취향교·향원지를 부재 단위로 다시 만든다. 옛 모델은 1층에도 지붕을 얹은 잘못이 있어 지우고 새로 세운다.
근거: 한국민족문화대백과 '경복궁 향원정'(육모기둥, 몰익공, 1층 평난간·2층 계자난간 툇마루, 완자살창, 겹처마 육모지붕, 절병통),
      높이 10.5m(위키백과), 취향교 길이 32m·폭 165cm 흰 아치 목교(서울시 내 손안에 서울), 평면·방향·다리 위치는 OSM 842192001·1222739095·196076172
사진 비례로 어림한 것: 층별 높이, 난간·서까래 개수, 무늬. 주련 글씨는 확인하지 못해 비워 둔다."""
import bpy,bmesh,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import lib
from lib import B,rgb,mul,U,seq,plate,bar
import palace as P,plan_real as R
CG=P.CG;CX,CY,ROT=-10.78,716.45,math.radians(2.9);T30=math.tan(pi/6);C30=cos(pi/6)
G,ZP,F1,F2,W2,CB0,CB1,ZE=.95,1.42,2.10,4.22,5.55,5.65,5.95,6.62   # 섬 바닥, 기단 윗면, 1·2층 마루, 2층 창 위, 창방 아래·위, 처마 끝
A0,A1,A2,AW=4.3,3.8,3.68,3.1*C30   # 기단·1층 마루·2층 마루·벽의 중심에서 면까지 거리
AC,EXT,H,LIFT=4.806,.19,2.75,.52
RED,DRED,GRN,DGRN,LGRN,PAPER,WHITE,ORG,TEAL,GOLD='a5301f','7c2418','2a8a6b','1c5a4a','6fb59f','f1e8d4','f0e8d8','cf6a38','1f9576','e6b45c'
TL='3a4558';TD='28313f';TLt='8d97a3'
class Fc:
    """육각형의 한 면. u=면을 따라 오른쪽, o=중심에서 바깥쪽"""
    def __init__(s,k,a=None):s.a=k*pi/3-pi/2 if a is None else a;s.n=Vector((cos(s.a),sin(s.a),0));s.t=Vector((-sin(s.a),cos(s.a),0));s.r=s.a+pi/2;s.k=k
    def p(s,u,o,z=0):return s.t*u+s.n*o+Vector((0,0,z))
    def bx(s,b,u,o,z,w,d,h,c):q=s.p(u,o);b.box(q.x,q.y,z,w,d,h,c,s.r)   # z는 가운데
    def bz(s,b,u,o,z0,z1,w,d,c):s.bx(b,u,o,(z0+z1)/2,w,d,z1-z0,c)
FS=[Fc(k) for k in range(6)]
def vert(k,r,z=0):a=k*pi/3-pi/3;return Vector((r*cos(a),r*sin(a),z))   # k면의 오른쪽 모서리
def vdir(k):a=k*pi/3-pi/3;return Vector((cos(a),sin(a),0))
def prism(b,q,z0,z1,c,jit=0):
    n=len(q)
    if sum(a[0]*e[1]-e[0]*a[1] for a,e in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
    j=lambda:random.uniform(-jit,jit);b.mesh([(x+j(),y+j(),z0) for x,y in q]+[(x+j(),y+j(),z1+j()) for x,y in q],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c)
def sweep(b,ps,w,h,c,dz=0):
    """길을 따라 이어지는 각재"""
    n=len(ps);V=[]
    for i,p in enumerate(ps):
        t=(ps[min(i+1,n-1)]-ps[max(i-1,0)]);t.z=0;t.normalize();s=Vector((t.y,-t.x,0))*w/2;V+=[p+s+Vector((0,0,dz)),p-s+Vector((0,0,dz)),p-s+Vector((0,0,dz+h)),p+s+Vector((0,0,dz+h))]
    b.mesh(V,[(i*4+a,i*4+(a+1)%4,i*4+4+(a+1)%4,i*4+4+a) for i in range(n-1) for a in range(4)]+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)],c)
def curl(b,o,d,th,x,z,r,c,turn=1.6,e=1,w=.011):
    """부재 옆면에 새긴 소용돌이"""
    d=d.normalized();s=Vector((d.y,-d.x,0))
    for f in(-1,1):
        ps=[o+d*(x+e*r*(1-i/13)*cos(turn*tau*i/11))+Vector((0,0,z+r*(1-i/13)*sin(turn*tau*i/11)))+s*f*th/2 for i in range(12)]
        b.line(ps,w,c,4)
def flower(b,f,u,o,z,w,h,c1='f3ecdc',c2='c2452f',leaf='2f8f78'):
    """궁판·풍혈판의 모란 무늬를 얕게 도드라지게"""
    def el(x,y,a,q,c,d=.012):v=f.p(u+x*w,o);b_orb(b,f,v,z+y*h,a*w,d,q*h,c)
    for e in(-1,1):el(e*.36,-.08,.15,.2,c1);el(e*.25,.12,.13,.22,c1);el(e*.40,.1,.07,.12,c2,.014);el(e*.2,-.24,.14,.1,leaf)
    el(0,.02,.17,.34,c1,.014);el(0,-.02,.10,.24,c2,.02);el(0,.0,.045,.12,'f0c266',.026)
def b_orb(b,f,v,z,a,d,q,c,n=8,m=4):
    V=[(v+f.n*d+Vector((0,0,z)))];ring=[]
    for j,(rr,dd) in enumerate(((.62,.75),(1.,0))):
        for i in range(n):t=tau*i/n;V.append(v+f.t*a*rr*cos(t)+f.n*d*dd+Vector((0,0,z+q*rr*sin(t))))
    b.mesh(V,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],c)
# ---------- 창호 ----------
SEG=[((.35,.35),(.65,.35)),((.65,.35),(.65,.65)),((.35,.65),(.65,.65)),((.35,.35),(.35,.65)),((.18,.5),(.35,.5)),((.65,.5),(.82,.5)),((.5,.65),(.5,.84)),((.5,.16),(.5,.35)),
 ((.18,.3),(.18,.7)),((.82,.3),(.82,.7)),((0,.3),(.18,.3)),((.82,.3),(1,.3)),((0,.7),(.18,.7)),((.82,.7),(1,.7)),((.22,.84),(.78,.84)),((.22,.16),(.78,.16)),((.22,-.16),(.22,.16)),((.78,-.16),(.78,.16)),((0,0),(.22,0)),((.78,0),(1,0)),((.38,0),(.62,0)),((.38,0),(.38,.16)),((.62,0),(.62,.16))]
def leaf(b,f,u,o,z0,z1,w,low,seed):
    """창 한 짝: 울거미, 완자살, 궁판"""
    e=.05;f.bz(b,u,o-.03,z0+.01,z1-.01,w-.02,.012,PAPER)
    for s in(-1,1):f.bz(b,u+s*(w/2-e/2),o,z0,z1,e,.06,GRN)
    zl=z0+.06+low*.235
    for z in [z0+.03,z1-.03]+[z0+.06+.235*(i+1)-.02 for i in range(low)]:f.bx(b,u,o,z,w-2*e,.056,.06,GRN)
    for i in range(low):
        z=z0+.06+.235*i+.0875;f.bx(b,u,o-.012,z,w-2*e,.03,.175,'3f9c88');f.bx(b,u,o+.004,z,w-2*e-.05,.014,.125,'58ab9a');flower(b,f,u,o+.011,z,(w-2*e)*.86,.16)
    x0=u-w/2+e;W=w-2*e;zt=z1-.06;n=max(1,round((zt-zl)/(W*.56)));h=(zt-zl)/n;t=.017
    for i in range(n):
        for (a,q),(c,d) in SEG:
            if q<0:q=0 if i==0 else q
            za,zb=zl+(i+q)*h,zl+(i+d)*h
            if a==c:f.bz(b,x0+a*W,o,za-t/2,zb+t/2,t,.034,TEAL)
            else:f.bx(b,x0+(a+c)/2*W,o,za,(c-a)*W+t,.034,t,TEAL)
    if seed%4==1:b_orb(b,f,f.p(u+w/2-e*.5,o+.03),(z0+z1)/2-.1,.018,.02,.03,'2a2622')
def wall(b,f,z0,z1,low,top):
    L=2*AW*T30;w=L-.34-.2   # 기둥 사이, 문선 안쪽
    f.bz(b,0,AW,z0,z0+.09,L-.3,.15,RED);f.bz(b,0,AW,z1,top,L-.3,.17,RED)
    for e in(-1,1):f.bz(b,e*(w/2+.05),AW,z0,z1,.11,.13,RED);f.bz(b,e*(w/2+.13),AW-.04,z0,z1,.08,.08,DRED)
    for i in range(4):leaf(b,f,(i-1.5)*w/4,AW+.01,z0+.09,z1,w/4-.006,low,i)
    for i in(0,2):b.beam(f.p((i-1)*w/4,AW+.045,z0+.6),f.p((i-1)*w/4,AW+.045,z0+.72),.012,'2a2622',6)
# ---------- 난간 ----------
def lowrail(b,f):
    """1층 평난간. 남·북 가운데는 드나드는 자리라 비운다"""
    L=2*A1*T30;o=A1-.09;gap=.92 if f.k in(0,3) else 0;runs=[(-L/2+.08,-gap),(gap,L/2-.08)] if gap else [(-L/2+.08,L/2-.08)]
    for a,c in runs:
        m=(a+c)/2;w=c-a;n=max(3,round(w/.46));f.bz(b,m,o,F1,F1+.045,w,.09,RED);f.bz(b,m,o,F1+.205,F1+.26,w,.085,RED)
        for i in range(n+1):f.bz(b,a+w*i/n,o,F1+.04,F1+.21,.055,.075,RED)
        for i in range(n):
            u=a+w*(i+.5)/n;cw=w/n-.055;f.bz(b,u,o-.01,F1+.045,F1+.205,cw,.02,'bcd0c0');f.bx(b,u,o+.004,F1+.125,cw-.05,.012,.118,'86b5a6');flower(b,f,u,o+.01,F1+.125,cw*.8,.13)
            v=f.p(u,o);b.orb(v.x,v.y,F1+.305,.05,.05,.03,GRN,8,4);b.beam((v.x,v.y,F1+.26),(v.x,v.y,F1+.35),.02,DGRN,6)
        b.beam(f.p(a,o,F1+.385),f.p(c,o,F1+.385),.036,RED,10)
        if gap:
            u=c if a<0 and c<0 else a;f.bz(b,u,o,F1-.02,F1+.56,.1,.1,RED);v=f.p(u,o);b.orb(v.x,v.y,F1+.6,.05,.05,.045,DRED,8,4)
def crane(b,o,d,z,c=RED,k=1.):
    """계자다리: S자로 휘어 바깥으로 벌어진다"""
    poly=[(0,-.2),(.055,-.2),(.09,-.14),(.075,-.07),(.115,0),(.13,.09),(.10,.19),(.085,.27),(.10,.36),(.15,.46),(.215,.545),(.235,.62),(.225,.66),(.155,.66),(.13,.575),(.075,.49),(.035,.40),(.02,.3),(.02,.1),(0,0)]
    q=o+Vector((0,0,z));plate(b,q,d,[(x*k,y*k) for x,y in poly],.062*k,DGRN,c);curl(b,q,d,.062*k,.065*k,.05*k,.036*k,LGRN,1.3,1,.007*k);curl(b,q,d,.062*k,.135*k,.53*k,.032*k,LGRN,1.3,-1,.007*k)
def cranerail(b,f,L=2*A2*T30,o=A2,Z=F2,n=10,k=1.,ext=T30):
    """계자난간: 풍혈판 두 단, 계자다리, 하엽, 돌난대"""
    for z0,z1 in((0,.045),(.165,.205),(.325,.375)):f.bz(b,0,o-.02,Z+z0*k,Z+z1*k,L,.08*k,RED)
    for i in range(n):
        u=L*((i+.5)/n-.5);w=L/n-.05*k
        for z in(.105,.265):f.bx(b,u,o-.04,Z+z*k,L/n,.02,.125*k,'c3d3c2');f.bx(b,u,o-.026,Z+z*k,w-.05,.012,.092*k,'8fbbae');flower(b,f,u,o-.02,Z+z*k,w*.78,.1*k)
    for i in range(1,n):
        u=L*(i/n-.5);f.bz(b,u,o-.015,Z,Z+.35*k,.05*k,.085*k,RED);crane(b,f.p(u,o+.01),f.n,Z,k=k)
        v=f.p(u,o+.195*k,Z+.675*k);b.orb(*v,.055*k,.055*k,.03*k,LGRN,8,4);b.orb(v.x,v.y,v.z-.03*k,.035*k,.035*k,.03*k,DGRN,8,4)
    e=L/2+.195*k*ext+.09;b.beam(f.p(-e,o+.195*k,Z+.725*k),f.p(e,o+.195*k,Z+.725*k),.032*k,RED,10)
def skirt(b,f):
    """2층 마루 밑 물결 치마널"""
    L=2*A2*T30-.1;n=52
    def dep(x):
        q=abs(abs(x)-L*.23);return .15+.028*abs(sin(x*tau/.34))+(.13*(1-q/.24)**1.3 if q<.24 else 0)+(.06*(1-(L/2-abs(x))/.16) if abs(x)>L/2-.16 else 0)
    for k,(o,s,c,ce) in enumerate(((A2+.012,0,'e9efe2','e9efe2'),(A2+.03,.026,'7fc0b4','4f9c90'),(A2+.042,.062,'a5d5cb','7fc0b4'))):
        X=[-L/2+s+(L-2*s)*i/n for i in range(n+1)];plate(b,f.p(0,o,F2-.2),f.t,[(X[0],-s*.4),(X[-1],-s*.4)]+[(x,-dep(x)+s) for x in X[::-1]],.018,c,ce)
    for e in(-1,1):b_orb(b,f,f.p(e*L*.23,A2+.05),F2-.36,.07,.02,.06,'e7efe6');b_orb(b,f,f.p(e*L*.23,A2+.062),F2-.36,.035,.02,.03,'c2452f')
# ---------- 마루 ----------
def deck(b,A,z,c):
    """마루널: 바깥 면에 직각으로 깐다"""
    for f in FS:
        n=int(2*A*T30/.21)
        for i in range(n):
            u=(i+.5-n/2)*2*A*T30/n;a=max(AW-.12,abs(u)/T30-.1);q=f.p(u,(a+A-.03)/2)
            if A-a>.06:b.box(q.x,q.y,z-.02,2*A*T30/n-.008,A-.03-a,.04,mul(c,U(.82,1.15)),f.r)
def beams(b,A,z,h,c,o=.0):
    for f in FS:f.bz(b,0,A-.06+o,z-h,z,2*(A+o)*T30,.12,c)
def column(b,k,z0,z1,r=.175):
    p=vert(k,3.1);V=[(p+Vector((r*s*cos(a),r*s*sin(a),z))) for z,s in((z0,1.),(z1,.93)) for a in[j*pi/3 for j in range(6)]];b.mesh(V,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[tuple(range(6,12))],RED)
# ---------- 공포 ----------
P1=[(0,.0),(0,.15),(.30,.15),(.40,.21),(.47,.32),(.505,.43),(.555,.42),(.575,.33),(.545,.20),(.47,.08),(.36,-.01),(.30,-.03),(.27,-.09),(.18,-.10),(.13,-.17),(.05,-.18),(0,-.24)]
P2=[(0,.0),(0,.19),(.58,.19),(.70,.14),(.80,.03),(.84,-.10),(.79,-.11),(.71,-.02),(.60,.03),(.50,.02),(.44,-.03),(.34,-.02),(.28,.0)]
EDGE=['d67a45','f0dcb8','d67a45','c4552f','f0dcb8']
def bracket(b,o,d,s=1.):
    """몰익공 짜임: 끝이 말려 올라간 헛첨차, 아래로 휜 익공, 행공첨차와 소로"""
    d=d.normalized();t=Vector((-d.y,d.x,0));z=CB0+.12
    plate(b,o+Vector((0,0,z)),d,[(x*s,y) for x,y in P1],.10,GRN,EDGE);curl(b,o+Vector((0,0,z)),d,.10,.17*s,.05,.065,WHITE,1.6);curl(b,o+Vector((0,0,z)),d,.10,.40*s,.10,.05,ORG,1.4,-1)
    plate(b,o+Vector((0,0,z+.34)),d,[(x*s,y) for x,y in P2],.10,'237a60',EDGE);curl(b,o+Vector((0,0,z+.34)),d,.10,.62*s,.09,.055,WHITE,1.5);curl(b,o+Vector((0,0,z+.34)),d,.10,.33*s,.09,.06,ORG,1.5,-1)
    for x,zz,w in((.02,.22,.78),(.5*s,.36,.62)):   # 첨차: 배 모양 곡선
        plate(b,o+d*x+Vector((0,0,z+zz)),t,[(-w/2,.10),(w/2,.10),(w/2,.045),(w*.36,.0),(w*.2,-.02),(-w*.2,-.02),(-w*.36,0),(-w/2,.045)],.09,'2f9474',['f0dcb8','d67a45','2f9474'])
        for e in(-1,0,1):q=o+d*x+t*e*(w/2-.06);a=math.atan2(t.y,t.x);b.box(q.x,q.y,z+zz+.125,.11,.12,.05,'d8a24e',a);b.box(q.x,q.y,z+zz+.17,.135,.14,.045,RED,a)
def upper(b,f):
    """2층 기둥 위: 창방 머리초, 화반 자리 연꽃 판, 뜬창방, 장혀, 도리"""
    L=2*AW*T30;f.bz(b,0,AW,CB0,CB1,L-.3,.15,'2f9474');lib.dan(b,f.p(-L/2+.17,AW+.079),f.p(L/2-.17,AW+.079),(CB0+CB1)/2,.28)
    f.bz(b,0,AW,CB1,CB1+.04,L-.2,.2,RED);f.bz(b,0,AW-.02,CB1+.04,CB1+.36,L-.25,.05,'8f3a28')
    for i in range(3):   # 연꽃 반원 판
        u=(i-1)*L/3;w=.72;poly=[(-w/2,0),(w/2,0)]+[(w/2*cos(a),.24*sin(a)**.8*(1+.08*cos(6*a))) for a in[pi*j/14 for j in range(1,14)]]
        plate(b,f.p(u,AW+.03,CB1+.04),f.t,poly,.03,'f1ead8',ORG);plate(b,f.p(u,AW+.05,CB1+.045),f.t,[(x*.82,y*.8) for x,y in poly],.02,'8fc0b2','c2452f');flower(b,f,u,AW+.063,CB1+.135,.44,.19,'f6efe0','a8406a')
    f.bz(b,0,AW,CB1+.36,CB1+.60,L-.2,.13,'2b8468');lib.dan(b,f.p(-L/2+.17,AW+.069),f.p(L/2-.17,AW+.069),CB1+.48,.22)
    f.bz(b,0,AW,CB1+.60,CB1+1.02,L,.10,DGRN)
    o=AW+.5;hl=o*T30;f.bz(b,0,o,6.585,6.675,2*hl+.3,.09,'2f9474');b.beam(f.p(-hl-.26,o,6.755),f.p(hl+.26,o,6.755),.085,GRN,14)
    for e in(-1,1):
        for x,c in((.0,ORG),(.05,'f0dcb8'),(.10,'2b6ca0')):b.beam(f.p(e*(hl+.02-x),o,6.755),f.p(e*(hl-.02-x),o,6.755),.089,c,14)
        b.beam(f.p(e*(hl+.26),o,6.755),f.p(e*(hl+.275),o,6.755),.07,'f0dcb8',14);bracket(b,f.p(e*L/6,AW+.06),f.n)
# ---------- 처마와 지붕 ----------
def oe(t):return AC-EXT+EXT*abs(t)**2.5   # 처마 끝 거리(모서리로 갈수록 길어진다)
def surf(f,u,o):
    t=min(1.,abs(u)/max(o*T30,1e-4));s=max(0.,(AC-o)/AC);return f.p(u,o,ZE+H*(.42*s+.58*s*s)+LIFT*t**3*(1-s)**2)
def eave(b,f):
    n=17;TT=[(i+.5)/n*2-1 for i in range(n)]
    def rl(t,o,z,k=.86):return f.p(t*o*T30,o,z+LIFT*k*abs(t)**3*max(0,(o-AW)/(AC-AW))**1.5)
    for i,t in enumerate(TT):
        p=rl(t,AW-.2,7.153);q=rl(t,4.05+EXT*abs(t)**2.5,6.58);d=q-p;b.beam(p,p+d*.80,.06,GRN,12)   # 둥근 서까래
        for x0,x1,c in((.80,.835,'f0dcb8'),(.835,.90,ORG),(.90,.925,'f0dcb8'),(.925,1.,'2b7f9a')):b.beam(p+d*x0,p+d*x1,.0605,c,12)
        e=d.normalized();b.beam(q,q+e*.006,.056,'e9c9a0',12);u=e.cross(Vector((0,0,1))).normalized();v=u.cross(e)
        for j in range(6):c=q+e*.008+(u*cos(tau*j/6)+v*sin(tau*j/6))*.033;b.beam(c-e*.004,c+e*.004,.014,'c8432b',6)
        b.beam(q,q+e*.014,.013,'2a8a6b',6)
        p=rl(t,3.45,6.915);q=rl(t,oe(t)-.07,6.505,1.);d=q-p;w=.072;bar(b,p,p+d*.72,w,.088,GRN)   # 네모 부연
        for x0,x1,c in((.72,.76,'f0dcb8'),(.76,.86,ORG),(.86,.89,'f0dcb8'),(.89,1.,GRN)):bar(b,p+d*x0,p+d*x1,w+.001,.089,c)
        e=d.normalized();bar(b,q,q+e*.006,.066,.08,'f0dcb8');bar(b,q+e*.004,q+e*.01,.04,.05,'2b7f9a')
    m=24;ts=[-1+2*i/m for i in range(m+1)]
    for (o0,z0,o1,z1,k0,k1,c) in((AW-.2,7.225,4.1,6.655,.86,.86,'2c6b58'),(3.4,6.99,4.78,6.56,.86,1.,'2c6b58')):   # 개판
        A=[rl(t,o0,z0,k0) for t in ts];D=[rl(t,o1-(.06 if o1>4.5 else 0)+EXT*(abs(t)**2.5-(1 if o1>4.5 else 0)),z1,k1) for t in ts];[b.face([A[i+1],A[i],D[i],D[i+1]],mul(c,1. if i%2 else .85)) for i in range(m)]
    ed=lambda o,z,k:[rl(t,o+EXT*abs(t)**2.5,z,k) for t in ts]
    sweep(b,ed(4.07,6.64,.86),.07,.05,RED);sweep(b,ed(4.085,6.69,.86),.04,.05,'f0dcb8')   # 초매기
    sweep(b,ed(AC-EXT-.08,6.548,1.),.08,.045,RED);sweep(b,ed(AC-EXT-.05,6.593,1.),.05,.03,GRN)   # 이매기
def corner(b,k):
    """추녀와 사래"""
    v=vdir(k);R0=5.55
    def q(r,z):return v*r+Vector((0,0,z+LIFT*.95*max(0,(r-3.1)/2.45)**1.5))
    ps=[q(2.7+(4.75-2.7)*i/8,7.02-.36*(i/8*2.05)*.86) for i in range(9)];sweep(b,ps,.20,.24,GRN,-.17);sweep(b,ps,.205,.03,ORG,-.175)
    e=ps[-1];a=math.atan2(v.y,v.x);b.box(e.x+v.x*.006,e.y+v.y*.006,e.z-.05,.014,.17,.2,'f0dcb8',a);b.box(e.x+v.x*.014,e.y+v.y*.014,e.z-.05,.01,.11,.13,'c8432b',a)
    ps=[q(4.0+(R0-.1-4.0)*i/6,6.80-.27*(i/6*1.45)*.8) for i in range(7)];sweep(b,ps,.17,.17,'2f9474',-.08);sweep(b,ps,.175,.025,ORG,-.085)
    e=ps[-1];b.box(e.x+v.x*.006,e.y+v.y*.006,e.z+.0,.014,.15,.14,'f0dcb8',a);b.box(e.x+v.x*.014,e.y+v.y*.014,e.z+.0,.01,.08,.08,'2b7f9a',a)
def tile(b,f,u,o0,o1,c,r=.068,cap=True,n=6):
    """수키와 한 장"""
    a,q=surf(f,u,o0),surf(f,u,o1);t=(q-a).normalized();s=f.t;w=s.cross(t);w=w if w.z>0 else -w;V=[]
    for p,rr,li in((a,r*1.06,.016),(q,r*.95,.0)):V+=[p+s*rr*cos(pi*i/n)+w*(li+rr*1.05*sin(pi*i/n)) for i in range(n+1)]
    b.mesh(V,[(i,i+1,n+2+i,n+1+i) for i in range(n)]+[tuple(range(n,-1,-1))],c)
def pan(b,f,u,o0,o1,g,c,n=4):
    """암키와 한 장: 오목하게"""
    a,q=surf(f,u,o0),surf(f,u,o1);t=(q-a).normalized();s=f.t;w=s.cross(t);w=w if w.z>0 else -w;V=[]
    for p,li in((a,.03),(q,.004)):V+=[p+s*g*(i/n-.5)+w*(li+.034*(2*i/n-1)**2) for i in range(n+1)]
    V+=[v-w*.022 for v in V[:n+1]];b.mesh(V,[(i,i+1,n+2+i,n+1+i) for i in range(n)]+[(2*n+2+i,2*n+3+i,i+1,i) for i in range(n)],c)
def tiles(b,f):
    n=23;g=2*(AC-EXT*.6)*T30/n;top=.62
    for i in range(n+1):
        for kind in(0,1):
            u=(i-n/2+(0 if kind==0 else .5))*g
            if abs(u)>AC*T30-.10:continue
            o=oe(u/(AC*T30));lim=max(top,abs(u)/T30+(.10 if kind==0 else .02));L=.285;j=0;tint=U(.86,1.14)
            while o>lim+.04:
                q=max(lim,o-L);c=mul(TL if U(0,1)>.09 else '5d6877',tint*U(.8,1.22));(tile(b,f,u,o,q,c) if kind==0 else pan(b,f,u,o,q,g*.98,mul(TD,tint*U(.85,1.25))));o=q;j+=1
            o=oe(u/(AC*T30));p=surf(f,u,o)
            if kind==0:   # 수막새: 둥근 드림새와 꽃무늬
                a=p+Vector((0,0,.03))+f.n*.0;e=(f.n+Vector((0,0,-.18))).normalized();b.beam(a-e*.02,a+e*.028,.079,mul(TL,.95),14);b.beam(a+e*.028,a+e*.036,.066,TD,14);b.beam(a+e*.030,a+e*.042,.020,TLt,8);x=f.t;y=e.cross(x)
                for j in range(8):c=a+e*.036+(x*cos(tau*j/8)+y*sin(tau*j/8))*.043;b.beam(c-e*.004,c+e*.005,.013,TLt,5)
            else:   # 암막새: 아래로 처진 드림새
                w=g*.94;poly=[(w*(x-.5),.055-.045*(1-(2*x-1)**2)) for x in seq(8)]+[(w*(x-.5),-.055-.06*(1-(2*x-1)**2)**.6) for x in seq(8)[::-1]];plate(b,p+f.n*.012,f.t,poly,.026,mul(TL,.9),TD);plate(b,p+f.n*.022,f.t,[(x*.82,y*.72-.012) for x,y in poly],.02,'4a5669',TD)
def hip(b,k):
    """추녀마루: 적새를 겹겹이 쌓고 수키와로 덮는다"""
    v=vdir(k);f=FS[k]
    def q(r):o=r*C30;return surf(f,o*T30,o)
    ps=[q(5.46-(5.46-.80)*i/18)+Vector((0,0,.0)) for i in range(19)]
    for w,h,z,c in((.30,.07,.0,TD),(.25,.035,.07,'c9c3b4'),(.27,.035,.105,TL),(.235,.025,.14,'b9b3a5'),(.25,.035,.165,TL),(.22,.022,.20,'c9c3b4')):sweep(b,ps,w,h,c,z)
    s=Vector((-v.y,v.x,0));N=17
    for i in range(N):
        a,e=q(5.50-(5.5-.80)*i/N),q(5.50-(5.5-.80)*(i+1)/N);V=[]
        for p,r in((a,.092),(e,.082)):V+=[p+s*r*cos(pi*j/7)+Vector((0,0,.222+(.008 if r>.09 else 0)+r*sin(pi*j/7))) for j in range(8)]
        b.mesh(V,[(j,9+j-1,8+j+1,j+1) for j in range(7)]+[tuple(range(8))],mul(TL,U(.85,1.2)))
    e=q(5.52);poly=[(-.125,.0),(.125,.0),(.135,.12),(.11,.23),(.06,.29),(0,.31),(-.06,.29),(-.11,.23),(-.135,.12)];plate(b,e+Vector((0,0,.03)),s,poly,.055,mul(TL,1.1),TD);o=e+v*.03
    plate(b,o+Vector((0,0,.06)),s,[(x*.72,y*.76) for x,y in poly],.03,TLt,TL);b.beam(o+v*.005+Vector((0,0,.17)),o+v*.03+Vector((0,0,.17)),.035,TL,10)
    b.beam(e+v*.02+Vector((0,0,-.03)),e+v*.075+Vector((0,0,-.045)),.088,TL,14);b.beam(e+v*.07+Vector((0,0,-.045)),e+v*.082+Vector((0,0,-.048)),.07,TLt,14)
def lathe(b,pr,c,n=28,z=0):
    V=[(r*cos(tau*i/n),r*sin(tau*i/n),z+h) for r,h in pr for i in range(n)];k=len(pr);cs=c if isinstance(c,list) else [c]*(k-1)
    for j in range(k-1):b.mesh(V[j*n:(j+2)*n],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],cs[j])
def finial(b):
    """절병통: 기왓장으로 두른 두 단 받침 위의 호리병"""
    for r0,r1,z,n in((.98,.50,8.93,22),(.72,.36,9.20,16)):
        lathe(b,[(r0-.10,z-.14),(r0-.10,z),(r1,z+.18)],TD)
        for i in range(n):
            a=tau*(i+.5)/n;d=Vector((cos(a),sin(a),0));s=Vector((-d.y,d.x,0));p,q=d*r0+Vector((0,0,z+.02)),d*r1+Vector((0,0,z+.19));w=pi*r0/n*.62;V=[]
            for x,rr in((p,w),(q,w*.55)):V+=[x+s*rr*cos(pi*j/6)+Vector((0,0,rr*sin(pi*j/6))) for j in range(7)]
            b.mesh(V,[(j,j+1,8+j,7+j) for j in range(6)]+[tuple(range(6,-1,-1))],mul(TL,U(.85,1.2)));b.beam(p-d*.01,p+d*.022,w*1.02,TL,10);b.beam(p+d*.02,p+d*.03,w*.7,TLt,8)
    g='77808a';pr=[(.44,0),(.47,.03),(.47,.09),(.41,.12),(.36,.13),(.39,.19),(.40,.27),(.36,.36),(.26,.44),(.17,.49),(.135,.53),(.15,.56),(.15,.59),(.115,.62),(.13,.68),(.185,.76),(.21,.85),(.195,.94),(.14,1.03),(.095,1.10),(.082,1.16),(.10,1.18),(.10,1.21),(.078,1.24),(.074,1.45),(.083,1.68),(.11,1.84),(.135,1.90),(.14,1.93),(.11,1.95),(.05,1.97),(.055,2.0),(.05,2.05),(.01,2.09)]
    lathe(b,pr,[mul(g,.8 if pr[i][0]<.12 else 1.) for i in range(len(pr)-1)],32,9.38)
# ---------- 돌 ----------
STN=['cfc6b4','c3bbab','d8cfbd','b9b2a6','cbbda6','c6c0b6']
def stones(b,path,z0,z1,d,lo,hi,inn=0.,jit=.014,gap=.014,closed=True,out=1):
    """길을 따라 크기가 조금씩 다른 돌을 한 줄 쌓는다. out=바깥 방향 부호"""
    pts=[Vector((x,y,0)) for x,y in path];pts=pts+[pts[0]] if closed else pts;cum=[0]
    for a,c in zip(pts,pts[1:]):cum.append(cum[-1]+(c-a).length)
    def at(s):
        i=min(len(pts)-2,max(0,int(np.searchsorted(cum,s))-1));a,c=pts[i],pts[i+1];return a.lerp(c,(s-cum[i])/max(1e-6,cum[i+1]-cum[i]))
    s=0;L=cum[-1]
    while s<L-.05:
        w=min(random.uniform(lo,hi),L-s);w=w if L-s-w>lo*.6 else L-s;a,c=at(s),at(s+w);t=(c-a).normalized();n=Vector((t.y,-t.x,0))*out;k=random.uniform(-.022,.022)-inn
        q=[a+t*gap/2+n*k,c-t*gap/2+n*k,c-t*gap/2+n*(k-d),a+t*gap/2+n*(k-d)];prism(b,[(v.x,v.y) for v in q],z0+random.uniform(0,.008),z1-random.uniform(0,.016),mul(random.choice(STN),random.uniform(.84,1.1)),jit);s+=w
def smooth(p,n=5):
    """지도 외곽선을 매끈하게"""
    p=p[:-1] if p[0]==p[-1] else p;m=len(p);o=[]
    for i in range(m):
        a,b,c,d=(np.array(p[(i+j)%m]) for j in(-1,0,1,2))
        for k in range(n):t=k/n;o.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return o if sum(a[0]*e[1]-e[0]*a[1] for a,e in zip(o,o[1:]+o[:1]))>0 else o[::-1]
def base(s):
    """기단, 초석, 고막이, 동바리, 돌계단(정자 좌표)"""
    for f in FS:
        for A,D,z0,z1,n in((A0+.07,.5,.84,.97,4),(A0,.62,.97,ZP,3)):
            cut=[-1]+sorted(-1+2*(i+U(-.12,.12))/n for i in range(1,n))+[1]
            for a,c in zip(cut,cut[1:]):e=.006;q=[f.p(a*A*T30+e,A),f.p(c*A*T30-e,A),f.p(c*(A-D)*T30-e,A-D),f.p(a*(A-D)*T30+e,A-D)];prism(s,[(v.x,v.y) for v in q],z0,z1,mul(random.choice(STN),U(.92,1.1)),.008)
        for A,D,n in((A0-.63,.62,5),(A0-1.26,.62,4),(A0-1.89,.7,3)):   # 기단 위 박석
            for i in range(n):a,c=-1+2*i/n,-1+2*(i+1)/n;q=[f.p(a*A*T30+.006,A),f.p(c*A*T30-.006,A),f.p(c*(A-D)*T30-.006,A-D),f.p(a*(A-D)*T30+.006,A-D)];prism(s,[(v.x,v.y) for v in q],ZP-.12,ZP-.012+U(-.006,.006),mul(random.choice(STN),U(.8,1.)),.004)
        L=2*AW*T30
        for r in range(3):   # 고막이
            n=6 if r%2 else 5
            for i in range(n):f.bz(s,L*((i+.5)/n-.5),AW-.12,ZP+r*.2,ZP+r*.2+.19,L/n-.012,.16,mul(random.choice(['a78f74','9c8a76','b39c80']),U(.85,1.1)))
        for u in(-.72,.72):q=f.p(u,A1-.2);s.beam((q.x,q.y,ZP-.02),(q.x,q.y,F1-.25),.115,mul(random.choice(STN),1.05),4,.1)
        p=vert(f.k,A1/C30-.22);s.beam((p.x,p.y,ZP-.02),(p.x,p.y,F1-.25),.125,STN[2],4,.108)
        p=vert(f.k,3.1);a=math.atan2(p.y,p.x);s.box(p.x,p.y,ZP+.12,.62,.62,.26,STN[0],a);s.beam((p.x,p.y,ZP+.24),(p.x,p.y,F1+.03),.25,STN[2],6,.215)
    for k in(0,3):
        f=FS[k]
        for i,(z1,w) in enumerate(((F1-.27,1.86),(F1-.52,1.98),(ZP-.02,2.12),(1.10,2.28))):
            o=A1-.02+i*.29;f.bz(s,0,o-.06,z1-.27,z1,w+U(-.02,.02),.62,mul(STN[(i*2+k)%6],U(.95,1.08)))
def isle(coll):
    W={i:p for i,t,p in R.W};po=W['r13407146'];out,inn=smooth(po[0][1][:-1] if po[0][1][0]==po[0][1][-1] else po[0][1],3),smooth(po[1][1],4);s=B('향원지 석축','Granite',coll)
    # 못가: 장대석 두 단과 갑석
    stones(s,out,-.12,.20,.7,.9,1.7,-.06,.012,.018,True,-1);stones(s,out,.20,.50,.62,.8,1.5,.0,.012,.016,True,-1);stones(s,[(x,y) for x,y in out],.44,.56,.95,1.1,1.9,.10,.008,.012,True,-1)
    # 섬: 거친 돌 세 단
    for i,(z0,z1,iv) in enumerate(((-.12,.22,.0),(.22,.52,.05),(.52,.80,.11))):stones(s,inn,z0,z1,.55,.45,1.05,iv,.02,.02)
    s.done()
    # 섬 잔디 둔덕
    c=np.array([CX,CY]);I=np.array(inn);m=len(I);rs=[1.-.035,.93,.86,.78,.68,.56,.42,.30];hs=[.76,.83,.88,.92,.94,.95,.95,.95];V=[]
    for k,(r,h) in enumerate(zip(rs,hs)):
        for i in range(m):p=c+(I[i]-c)*r;V.append((p[0],p[1],h+.03*sin(p[0]*1.7+1)*cos(p[1]*1.3)*(1 if k else .2)))
    g=B('향원정 섬 잔디','grass_path_2',coll);g.mesh(V,[(k*m+i,k*m+(i+1)%m,(k+1)*m+(i+1)%m,(k+1)*m+i) for k in range(len(rs)-1) for i in range(m)],'78934a');g.done()
    # 디딤돌: 남쪽 계단에서 못가까지, 북쪽 계단에서 다리까지
    d=B('향원정 디딤돌','Granite',coll);rn=random.Random(5)
    def slab(x,y,w,h,a):
        q=[(x+w*.5*rn.uniform(.78,1.08)*cos(a+tau*j/6+.2),y+h*.5*rn.uniform(.78,1.08)*sin(a+tau*j/6+.2)) for j in range(6)];prism(d,q,.86,.985+rn.uniform(-.008,.012),mul(rn.choice(STN),rn.uniform(.88,1.08)),.0)
    sx=lambda u,o:(CX+u*cos(ROT)+o*sin(ROT),CY+u*sin(ROT)-o*cos(ROT))
    for i in range(12):
        for j in range(3):x,y=sx((j-1)*.74+(.3 if i%2 else 0)+rn.uniform(-.06,.06),5.35+i*.62);slab(x,y,.74,.62,rn.uniform(-.2,.2)) if i<13 else 0
    a,q=Vector((*sx(0,-5.3),0)),Vector((-7.6,724.5,0))
    for i in range(6):v=a.lerp(q,i/5.5);slab(v.x-.38,v.y,.72,.6,rn.uniform(-.3,.3));slab(v.x+.40,v.y+.2,.72,.6,rn.uniform(-.3,.3))
    d.done();return inn,out
def grass(inn):
    """섬 잔디 결: 짧은 풀 포기"""
    import nature as N
    if '원형 풀' not in bpy.data.collections:return
    rg=np.random.default_rng(12);I=np.array(inn);c=np.array([CX,CY]);q=rg.uniform(I.min(0),I.max(0),(26000,2));ok=np.array([R.inside(inn,*p) for p in q]);q=q[ok];d=q-c;L=np.hypot(*d.T);a=np.arctan2(d[:,1],d[:,0])-ROT;hx=np.max([L*np.cos(a-k*pi/3-pi/6) for k in range(6)],0);k=(hx>A0+.12);q=q[k];d=d[k];L=L[k]
    st=np.array([(o.x,o.y) for o in SLABS]) if SLABS else np.zeros((0,2));m=np.min(np.hypot(q[:,None,0]-st[None,:,0],q[:,None,1]-st[None,:,1]),1)>.36 if len(st) else np.ones(len(q),bool);q=q[m]
    e=np.array([min(math.hypot(x-p[0],y-p[1]) for p in inn[::2]) for x,y in q]);q=q[e>.75];e=e[e>.75];z=np.interp(e,[.6,2,4.5,8],[.80,.88,.93,.95])-.015
    N.scatter('향원정 섬 풀',np.c_[q,z],rg.uniform(.28,.62,len(q)),'풀',CG);print('섬 풀',len(q))
def bushes(inn):
    """섬 떨기나무: 옛 사진처럼 낮은 꽃나무류만, 길과 다리 앞은 비운다. 자리는 연출"""
    c=bpy.data.collections.get('원형 떨기')
    if not c:return
    sh=list(c.objects);rn=random.Random(8);n=0;I=[math.dist(p,(CX,CY)) for p in inn];A=[math.atan2(p[1]-CY,p[0]-CX) for p in inn]
    for t in(-2.55,-2.45,-2.7,-2.2,-.62,-.5,-.72,-.3,.05,.18,-.06,.62,.75,2.05,2.2,2.32,2.75,2.9,3.05,-2.95):
        e=I[min(range(len(A)),key=lambda i:abs((A[i]-t+pi)%tau-pi))];r=e-rn.uniform(1.5,2.7);s=rn.uniform(.42,.78);o=bpy.data.objects.new(f'섬 떨기 {n}',sh[n%len(sh)].data);o.location=(CX+r*cos(t),CY+r*sin(t),.84);o.scale=(s,s,s*.78);o.rotation_euler[2]=t*3;bpy.data.collections[CG].objects.link(o);n+=1
SLABS=[]
def lilies(coll,inn,out):
    """수련: 못가와 섬 가까이에 무리 지어 뜬다. 무리 자리는 연출"""
    b=B('향원지 수련','Leaf',coll);fl=B('향원지 수련 꽃','Leaf',coll);R_=random.Random(41);n=0;OK=[];nf=0
    for cx,cy,rad,m in((-20,690,5.5,150),(2,687,5,130),(14,703,5,110),(-34,700,6,150),(-33,726,5,110),(15,728,5,120),(-8,694,3.2,60),(5,741,3,50)):
        for _ in range(m):
            a=R_.uniform(0,tau);r=rad*math.sqrt(R_.random())*(.6+.5*sin(3*a+cx));x,y=cx+r*cos(a)*1.35,cy+r*sin(a);w=R_.uniform(.10,.26)
            if not R.inside(out,x,y) or R.inside(inn,x,y) or min(math.hypot(x-p[0],y-p[1]) for p in out)<.9 or min(math.hypot(x-p[0],y-p[1]) for p in inn)<.7 or any((x-u)**2+(y-v)**2<((w+q)*.86)**2 for u,v,q in OK):continue
            OK.append((x,y,w));t=R_.uniform(0,tau);k=13;tx,ty=R_.uniform(-.04,.04),R_.uniform(-.04,.04);c=mul(R_.choice(['4f7d3a','5f8c42','456f38','6f9448','7c8a45']),R_.uniform(.8,1.15));z=.135+R_.uniform(0,.006)
            V=[(x,y,z)]+[(x+w*rr*cos(t+.22+(tau-.44)*i/k),y+w*rr*sin(t+.22+(tau-.44)*i/k),z+(rr*w*(tx*cos(t+i)+ty*sin(t+i))*.4)+(.012 if rr>.95 else .004)*(1+sin(3*i+cx))) for rr in(.55,1.) for i in range(k+1)]
            b.mesh(V,[(0,1+i,2+i) for i in range(k)]+[(1+i,k+2+i,k+3+i,2+i) for i in range(k)],c);n+=1
            if R_.random()<.035:
                nf+=1
                for j,(q,h,el) in enumerate(((8,.075,.5),(7,.06,.95),(5,.04,1.25))):
                    for i in range(q):a=tau*(i+.5*j)/q;d=Vector((cos(a),sin(a),0));p=Vector((x,y,z+.015));e=p+d*h*1.5*cos(el)+Vector((0,0,h*1.5*sin(el)));m_=(p+e)/2+d*.012;s=Vector((-d.y,d.x,0))*h*.36;fl.mesh([p,m_+s,e,m_-s],[(0,1,2,3)],['f6e6e2','f3cfd2','f5dcc0'][j])
                fl.orb(x,y,z+.03,.018,.018,.022,'e9b03c',6,4)
    b.done();fl.done();print('수련잎',n,'꽃',nf)
def bridge(coll):
    """취향교: 흰 아치 목교. 지도의 두 끝점, 폭 1.65m"""
    b=B('취향교','Dancheong',coll);s=B('취향교 돌받침','Granite',coll);p,q=Vector((-7.5,724.9,0)),Vector((-.1,755.2,0));d=(q-p);L=d.length;d.normalize();t=Vector((d.y,-d.x,0));a=math.atan2(d.y,d.x);W=.825;WH='f1ede4'
    zf=lambda f:1.02*(1-f)+.42*f+1.72*sin(pi*f)**1.08
    at=lambda f,e=0,z=0:p+d*L*f+t*e+Vector((0,0,zf(f)+z))
    fs=seq(48)
    for e in(-1,1):
        sweep(b,[at(f,e*(W-.09)) for f in fs],.13,.40,WH,-.46);sweep(b,[at(f,e*(W-.0)) for f in fs],.05,.13,'e4dfd3',-.13);sweep(b,[at(f,e*(W-.0)) for f in fs],.11,.035,WH,.93);sweep(b,[at(f,e*W) for f in fs],.06,.07,WH,.855);sweep(b,[at(f,e*W) for f in fs],.055,.06,WH,.09)
        n=33
        for i in range(n+1):
            f=i/n;v=at(f,e*W);b.box(v.x,v.y,v.z+.45,.075,.065,.98,WH,a)
            if i==n:continue
            g=(i+1)/n;A,C=at(f,e*W,.15),at(g,e*W,.15);A2_,C2=at(f,e*W,.86),at(g,e*W,.86);bar(b,A,C2,.032,.045,WH);bar(b,A2_,C,.032,.045,'e9e4d9');m=(A+C2)/2;b.box(m.x,m.y,m.z,.07,.05,.07,WH,a)
    n=int(L/.17)
    for i in range(n):v=at((i+.5)/n);sl=(zf((i+1)/n)-zf(i/n));c=at(i/n,0,-.03),at((i+1)/n,0,-.03);bar(b,c[0]+d*.004,c[1]-d*.004,2*W-.02,.04,mul('d8d2c4',U(.86,1.08)))
    for i in range(1,31):v=at(i/31);b.box(v.x,v.y,v.z-.16,.10,2*W-.3,.12,'dcd6c9',a)
    for f in(.205,.37,.535,.70):   # 벌어진 다리기둥
        v=at(f);b.box(v.x,v.y,v.z-.56,.26,2*W+.25,.2,WH,a)
        for e in(-1,1):
            u=at(f,e*.66,-.6);w=p+d*L*f+t*e*1.28;b.beam(u,(w.x,w.y,-.1),.115,WH,14,.10);b.beam((w.x,w.y,-.1),(w.x+0,w.y,.16),.135,'c9c4b8',14)
    for f,n,z in((.012,3,1.0),(.988,3,.38)):   # 양 끝 돌받침
        v=p+d*L*f;[s.box(v.x-d.x*(.35-j*.0),v.y-d.y*.35,z-.12-j*.3,.95+j*.3,2.5+j*.35,.28,mul(STN[j],1.02),a) for j in range(n)]
    for f,e in((0,-1),(0,1),(1,-1),(1,1)):v=at(f,e*(W+.02));b.box(v.x,v.y,v.z+.5,.13,.13,1.16,WH,a);b.orb(v.x,v.y,v.z+1.12,.085,.085,.07,WH,10,5)
    b.done();s.done()
def plaque(coll):
    f=FS[0];b=B('향원정 현판','Dancheong',coll,(CX,CY,0),ROT);o=AW+.50;z=6.28;w,h=.90,.34;f.bx(b,0,o,z,w,.05,h,'12100f')
    for e in(-1,1):f.bx(b,e*(w/2+.02),o+.01,z,.06,.08,h+.1,RED);f.bx(b,0,o+.01,z+e*(h/2+.02),w+.1,.08,.06,RED);f.bx(b,e*(w/2-.015),o+.03,z,.012,.02,h-.02,GOLD);f.bx(b,0,o+.03,z+e*(h/2-.015),w-.02,.02,.012,GOLD)
    cu=bpy.data.curves.new('tmp','FONT');cu.body='亭遠香';cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.25;cu.extrude=.006;ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update()
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=[x.co.copy() for x in me.vertices];mx,my=((max(x[i] for x in v)+min(x[i] for x in v))/2 for i in(0,1));b.mesh([f.p(x.x-mx,o+.03+x.z,z+x.y-my) for x in v],[tuple(q.vertices) for q in me.polygons],'f0c05a');bpy.data.objects.remove(ob,do_unlink=True);b.done()
def nakyang(b,f,u,o,w,z,hh=2.3):
    """낙양각: 창방 밑과 기둥 옆을 따라 도는 물결 초각판"""
    I=[]
    for i in range(23):   # 오른쪽 기둥을 따라 올라간다
        t=i/22;zz=-hh+t*(hh-.62);I.append((w/2-(.05+.10*t+.045*abs(sin(t*pi*4.5))),zz))
    for i in range(41):   # 창방 아래를 가로지른다
        t=i/40;x=(w/2-.30)*(1-2*t);e=abs(1-2*t);I.append((x,-(.17+.40*e**3.2+.055*abs(sin(t*pi*7)))))
    I+=[(-x,zz) for x,zz in I[:23][::-1]];poly=[(-w/2,-hh),(-w/2,0),(w/2,0),(w/2,-hh)]+I
    plate(b,f.p(u,o,z),f.t,poly,.09,GRN,'e58a55');plate(b,f.p(u,o+.05,z),f.t,[(x*.985,zz*.96) for x,zz in poly],.02,'3fa585','f0dcb8')
    for e in(-1,1):
        for x,zz,r in((w/2-.20,-.24,.10),(w/2-.52,-.15,.075),(w/2-.10,-.62,.05),(w/2-.85,-.11,.055)):curl(b,f.p(u,o,z),f.t,.135,e*x,zz,r,'f0dcb8',1.7,-e,.012)
def gyeonghoe():
    """경회루: 마루 끝 계자난간, 창방 아래 낙양각, 아래층 우물천장, 장대석 축대(한국민족문화대백과 '경복궁 경회루')"""
    if '경회루 난간' in bpy.data.objects:return []
    import palace_real as Q
    KX,KY,ex,ey=Q.KH['x'],Q.KH['y'],Q.KH['ex'],Q.KH['ey'];r=B('경회루 난간','Dancheong',CG,(KX,KY,0));n=B('경회루 낙양각','Dancheong',CG,(KX,KY,0));Z=6.60;W,D=35.4,29.7
    S4=[Fc(0,-pi/2),Fc(1,0.),Fc(2,pi/2),Fc(3,pi)]
    for i,f in enumerate(S4):
        L,o=(W,D/2) if i%2==0 else (D,W/2);cranerail(r,f,L-.1,o-.06,Z,round(L/.62),1.32,1.);xs,oo=(ex,14.15) if i%2==0 else (ey,17.0);sg=1 if i in(0,1) else -1
        for a,c in zip(xs,xs[1:]):nakyang(n,f,sg*(a+c)/2,oo+.02,c-a-.62,Z+4.9-.83)
        f.bz(r,0,o+.012,Z-.46,Z-.06,L,.04,'8a2f22');[f.bx(r,(k+.5)*L/12-L/2,o+.035,Z-.26,L/12-.3,.02,.2,'9c3b2a') for k in range(12)]
        v=(f.n+f.t).normalized();e=f.p(L/2,o)-v*.06;crane(r,Vector((e.x,e.y,0)),v,Z,k=1.36);r.box(e.x-v.x*.05,e.y-v.y*.05,Z+.25,.13,.13,.56,RED,f.r)
    m=34;q=29   # 우물천장
    for i in range(m+1):r.box(-17.4+34.8*i/m,0,5.945,.13,29.2,.11,GRN if i%2 else '237a60')
    for j in range(q+1):r.box(0,-14.6+29.2*j/q,5.95,34.8,.13,.10,GRN)
    for i in range(m):
        for j in range(q):
            x,y=-17.4+34.8*(i+.5)/m,-14.6+29.2*(j+.5)/q
            for rr,c,z in((.30,'e9dcc4',5.992),(.23,'c8503a',5.985),(.12,'e6b45c',5.978)):r.mesh([(x+rr*cos(tau*k/8),y-rr*sin(tau*k/8),z) for k in range(8)],[tuple(range(8))],c)
    s=B('경회루 축대 장대석','Granite',CG);iw,id_,iy=39.1/2,46.5/2,417.4;P_=[(KX-iw,iy-id_),(KX+iw,iy-id_),(KX+iw,iy+id_),(KX-iw,iy+id_)]
    for z0,z1 in((-.05,.38),(.38,.80),(.80,1.20)):
        for a,c in zip(P_,P_[1:]+P_[:1]):stones(s,[a,c],z0,z1,.3,1.1,2.1,-.10,.010,.014,False)
    return [x.done().name for x in(r,n,s)]
def finish(names):
    """텍스처 나누기: 전각과 같은 규칙으로 재질을 나누고, 흰 창호지 면을 한지로 바꾼다"""
    import texmat
    for n in('Dancheong','Granite','Blue tile'):
        if n not in bpy.data.materials:bpy.data.materials.new(n)
    texmat.assign({k:bpy.data.materials[k] for k in('궁 밖 벽','기와 v06','단청 나무','마사토','사고석','화강암 v06','전돌 바닥','한지','회벽')})
    for n in names:
        me=bpy.data.objects[n].data;F=len(me.polygons);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*F);me.set_sharp_from_angle(angle=.62)
        if n in('향원정 목조',):
            ls=np.empty(F,'i');me.polygons.foreach_get('loop_start',ls);C=np.empty(len(me.loops)*4,'f');me.color_attributes['Pigment'].data.foreach_get('color',C);C=C.reshape(-1,4)[ls,:3];ix=np.empty(F,'i');me.polygons.foreach_get('material_index',ix);ix[np.abs(C-np.array(rgb(PAPER))).max(1)<.004]=1;me.polygons.foreach_set('material_index',ix)
def build():
    if '향원정 섬 잔디' in bpy.data.objects:return
    for n in('향원정 목조','향원정 목조 머리초','향원정 지붕','향원정 석축','취향교','취향교 머리초'):
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o,do_unlink=True)
    random.seed(1010);det=lib.DETAIL;lib.DETAIL=False;OR=((CX,CY,0),ROT)
    SLABS.clear();inn,out=isle(CG);grass(inn);bushes(inn);lilies(CG,inn,out);bridge(CG)
    s=B('향원정 기단','Granite',CG,*OR);base(s);s.done()
    b=B('향원정 목조','Dancheong',CG,*OR);c=B('향원정 처마','Dancheong',CG,*OR);r=B('향원정 난간','Dancheong',CG,*OR);t=B('향원정 지붕','Blue tile',CG,*OR);q=B('향원정 절병통','Granite',CG,*OR)
    hexa=lambda A:[tuple(vert(k,A/C30).xy) for k in range(6)]
    prism(b,hexa(AW-.14),F1-.05,CB1+.9,'2a1a16');prism(b,hexa(A1-.05),F1-.10,F1-.045,'6b3a28');prism(b,hexa(A2-.05),F2-.10,F2-.045,'7a3a28')
    deck(b,A1,F1,'a57c52');deck(b,A2,F2,'a57c52');beams(b,A1,F1,.27,RED);beams(b,A2,F2,.20,RED)
    for f in FS:
        wall(b,f,F1,3.84,2,3.95);wall(b,f,F2,W2,0,CB0);lowrail(r,f);cranerail(r,f);skirt(r,f);upper(c,f);eave(c,f);corner(c,f.k);tiles(t,f);hip(t,f.k)
        for i in range(6):u=(i-2.5)*.56;bar(b,f.p(u,AW,F2-.155),f.p(u,A2-.1,F2-.155),.085,.11,mul('8a3524',U(.9,1.1)));f.bx(b,u,A2-.125,F2-.155,.075,.02,.1,'dfe3d2')   # 장선
        column(b,f.k,F1-.08,CB1+.55);p=vert(f.k,3.1);v=vdir(f.k)
        x=p+v*.15+Vector((0,0,F2-.20));plate(b,x,v,[(0,0),(.70,0),(.71,-.05),(.62,-.09),(.50,-.10),(.40,-.16),(.35,-.27),(.29,-.36),(.20,-.42),(.17,-.54),(.13,-.66),(.07,-.76),(.06,-.88),(.03,-.95),(0,-.96)],.115,DGRN,RED)   # 까치발
        for cx,cz,cr in((.13,-.16,.095),(.40,-.075,.05),(.09,-.42,.06),(.045,-.68,.035)):curl(b,x,v,.115,cx,cz,cr,LGRN,1.7,1,.010)
        bracket(c,p+v*.10,v,1.12)
        e=vert(f.k,A1/C30-.10);a=math.atan2(v.y,v.x);r.box(e.x,e.y,F1+.17,.15,.15,.92,RED,a);r.box(e.x,e.y,F1+.645,.175,.175,.035,DRED,a);r.orb(e.x,e.y,F1+.69,.062,.062,.05,RED,10,5)   # 난간 모서리 기둥
        e=vert(f.k,A2/C30+.03);crane(r,Vector((e.x,e.y,0)),v,F2);r.beam((e.x,e.y,F2+.36),(e.x,e.y,F2-.56),.052,RED,10);[r.orb(e.x,e.y,F2+z,w,w,h,co,10,6) for z,w,h,co in((-.56,.07,.03,DRED),(-.635,.075,.065,RED),(-.705,.03,.035,'d98a6a'))];g=vert(f.k,(A2+.195)/C30,F2+.675);r.orb(*g,.06,.06,.035,LGRN,8,4)
        e=p+v*.185;b.box(e.x,e.y,(F2+W2)/2+.12,.022,.17,1.12,'f4f1e8',a);[b.box(e.x+v.x*.004,e.y+v.y*.004,(F2+W2)/2+.12+z,.022,.19,.02,'2b3440',a) for z in(-.565,.565)]   # 주련
    finial(q);names=[x.done().name for x in(b,c,r,t,q)];lib.DETAIL=det;plaque(CG);finish(names+gyeonghoe()+['향원정 기단','향원정 현판','취향교','향원지 석축'])
    print('향원정 면',{n:len(bpy.data.objects[n].data.polygons) for n in names})
