"""v30 세 성문: 건춘문(동), 영추문(서), 신무문(북). v29까지는 자리만 맞춘 문간채였다. 석축에 무지개문을 하나 내고 문루를 올린다.
자료로 확인한 것: 석축에 홍예 하나, 문루는 정면 3칸·측면 2칸의 겹처마 우진각지붕(건춘문·신무문), 석누조 둘(건춘문), 홍예 천장의 그림은 건춘문 청룡, 영추문 백호, 신무문 현무(한국민족문화대백과, 조선왕조실록사전, 서울시, 위키).
석축과 홍예의 치수, 공포의 크기, 여장 무늬판 수, 천장 그림의 모습, 현판의 색과 글씨체, 앞뒤 뜰과 등불은 어림하거나 연출한 것이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Matrix,Vector
import nature as N,kkotdam as K,apmadang as AP,naejeon as NJ,apgil as AG,bukjeong as BJ,madang as M,jojeong as JJ,deungrong as DR,kkot,lib,hyang as HY,gates as GT
from lib import B,mul
from gates import S4,ST,BRK,KM,U
A=np.asarray;RG=np.random.default_rng(3030);CN='35   세 성문  /  Three gates';G=.05
ZF,ZT,HX,HD,R0,ZS=.30,6.05,7.3,4.0,1.95,2.72
# 이름, 자리, 돌림(앞=바깥), 그림, 현판
GATES=(('건춘문',(209.9,253.55),1.545,'청룡','門春建'),('영추문',(-259.4,304.7),-1.437,'백호','門秋迎'),('신무문',(-150.85,839.6),pi+.263,'현무','門武神'))
# ---------- 홍예 천장 그림 ----------
class Pt:
    """아래에서 올려다보는 납작한 그림. u=오른쪽, v=위쪽(바깥에서 들어서며 볼 때)"""
    def __init__(s,b,z):s.b,s.z,s.q,s.k,s.o=b,z,0,1.,0.
    def poly(s,ps,c):s.q+=1;s.b.mesh([(u*s.k,-(v*s.k+s.o),s.z-.0003*s.q) for u,v in ps],[tuple(range(len(ps)))],c)
    def circ(s,x,y,r,c,ry=None,a=0.,n=20):ry=ry or r;s.poly([(x+r*cos(t)*cos(a)-ry*sin(t)*sin(a),y+r*cos(t)*sin(a)+ry*sin(t)*cos(a)) for t in np.linspace(0,tau,n+1)[:-1]],c)
    def rib(s,ps,ws,c):
        """굵기가 바뀌는 띠"""
        s.q+=1;P=A(ps,float);W=np.broadcast_to(A(ws,float),(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;n=np.c_[-T[:,1],T[:,0]]*W[:,None]/2;a,b_=P+n,P-n;V=[(u*s.k,-(v*s.k+s.o),s.z-.0003*s.q) for u,v in np.r_[a,b_]];k=len(P);s.b.mesh(V,[(i,i+1,k+i+1,k+i) for i in range(k-1)],c)
    def cap(s,ps,w,c,ink='22303a'):s.rib(ps,w+.030,ink);[s.circ(*A(p),(w+.030)/2,ink) for p in(ps[0],ps[-1])];s.rib(ps,w,c);[s.circ(*A(p),w/2,c) for p in(ps[0],ps[-1])]
    def out(s,ps,c,ink='22303a',k=.018):
        s.poly(ps,c);s.rib(list(ps)+[ps[0]],k,ink)
def bez(*P,n=22):
    P=A(P,float);t=np.linspace(0,1,n)[:,None]
    while len(P)>1:P=[P[i]*(1-t)+P[i+1]*t if i or 1 else 0 for i in range(len(P)-1)]
    return P[0]
def cloud(p,x,y,k,c,rs):
    """넝쿨 구름: 둥근 머리 셋과 말린 꼬리"""
    e=1 if rs.random()<.5 else -1
    for ink in(1,0):
        for dx,dy,r in((-.17,0,.105),(0,.055,.135),(.18,.0,.10)):p.circ(x+e*dx*k,y+dy*k,(r+.014*ink)*k,'274b5e' if ink else c)
        p.rib(bez((x-e*.2*k,y-.04*k),(x+e*.25*k,y-.17*k),(x+e*.62*k,y-.02*k)),np.linspace(.13+.02*ink,.02,22)*k,'274b5e' if ink else c)
    for dx,dy,r in((-.17,0,.06),(0,.055,.08),(.18,.0,.055)):t=np.linspace(0,tau*1.2,16);p.rib(np.c_[x+e*(dx+r*(1-t/9)*np.cos(t))*k,y+(dy+r*(1-t/9)*np.sin(t))*k],.013*k,'4c7f92')
def eye(p,x,y,r,a=0.):p.circ(x,y,r*1.28,'22303a');p.circ(x,y,r,'fbf6e6');p.circ(x,y,r*.66,'e6a93c');p.circ(x+r*.10,y-r*.05,r*.40,'14181c');p.circ(x-r*.12,y+r*.22,r*.15,'ffffff')
def flame(p,x,y,a,L,c):
    d=A([cos(a),sin(a)]);e=A([-d[1],d[0]]);P=bez((x,y),A([x,y])+d*L*.5+e*L*.32,A([x,y])+d*L);p.rib(P,np.linspace(L*.34+.02,.012,22),'7a2018');p.rib(P,np.linspace(L*.30,.004,22),c)
def dragon(p):
    t=np.linspace(0,1,90);X=1.12*np.sin(t*2.35*pi+2.5)*(1-.16*t);Y=1.62-3.55*t+.22*np.sin(t*7);P=np.c_[X,Y];W=.50*(1-.80*t**1.5)*np.minimum(1,.55+t*4)
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];Nn=np.c_[-T[:,1],T[:,0]]
    for i in range(4,86,3):q=P[i]+Nn[i]*W[i]*.46;a=P[i]+Nn[i]*(W[i]*.5+.15*(1-t[i]*.6))-T[i]*-.05;p.poly([q-T[i]*.055,a,q+T[i]*.055],'c8432b' if i%2 else 'e6a93c')
    for (i,sd) in((20,1),(28,-1),(56,1),(64,-1)):   # 다리와 발톱
        o=P[i]+Nn[i]*W[i]*.3*sd;k=o+Nn[i]*sd*.36+T[i]*.12;f=k+Nn[i]*sd*.10-T[i]*.30;p.cap(bez(o,k,f,n=12),.15,'2b7fa8');flame(p,*(k),math.atan2(*( Nn[i]*sd)[::-1]),.26,'2f8f74')
        for j in(-1,0,1,2):a=math.atan2(*(f-k)[::-1])+j*.55-.2;p.rib([f,f+A([cos(a),sin(a)])*.10,f+A([cos(a+.3),sin(a+.3)])*.19],[.055,.045,.008],'f3ead2')
    p.rib(P,W+.035,'1d3346');p.rib(P,W,'2b7fa8');p.rib(P-Nn*W[:,None]*.27,W*.40,'d9e4c0')
    for i in range(3,88,2):   # 배의 마디와 비늘
        a=P[i]-Nn[i]*W[i]*.08;b=P[i]-Nn[i]*W[i]*.46;p.rib([a,b],.012,'8fae94')
        for j in range(3):q=P[i]+Nn[i]*W[i]*(.06+.15*j)+T[i]*(.022 if j%2 else 0);p.circ(*q,.052*(W[i]/.5)+.008,('1f5f86','3f9cc0','63b8cf')[j],n=9)
    for a in(-.9,-.45,0.,.45,.9):flame(p,*P[-1],math.atan2(*T[-1][::-1])+a,.34,('2f8f74','c8432b','e6a93c','c8432b','2f8f74')[int((a+.9)/.45+.5)])
    hx,hy=P[0][0]-.02,P[0][1]+.10   # 머리
    for a,c in((2.0,'c8432b'),(2.5,'2f8f74'),(3.0,'e6a93c'),(3.6,'c8432b'),(4.1,'2f8f74'),(1.5,'e6a93c')):flame(p,hx-.10,hy,a,.52,c)
    for e,L in((1,.50),(-1,.42)):p.rib(bez((hx-.02,hy+.16),(hx-.16+.10*e,hy+.40),(hx-.36+.16*e,hy+.18+L)),np.linspace(.085,.02,22),'22303a');p.rib(bez((hx-.02,hy+.16),(hx-.16+.10*e,hy+.40),(hx-.36+.16*e,hy+.18+L)),np.linspace(.060,.008,22),'e9d7a4')
    p.out([(hx-.30,hy-.18),(hx-.33,hy+.10),(hx-.16,hy+.27),(hx+.12,hy+.25),(hx+.30,hy+.12),(hx+.56,hy+.15),(hx+.68,hy+.03),(hx+.62,hy-.08),(hx+.30,hy-.10),(hx+.10,hy-.12)],'2b7fa8')
    p.out([(hx+.02,hy-.13),(hx+.30,hy-.12),(hx+.60,hy-.10),(hx+.52,hy-.20),(hx+.28,hy-.28),(hx-.02,hy-.26)],'9c2a22');p.out([(hx-.22,hy-.20),(hx+.04,hy-.24),(hx+.28,hy-.30),(hx+.50,hy-.24),(hx+.44,hy-.34),(hx+.22,hy-.41),(hx-.06,hy-.38)],'3f9cc0')
    for j in range(5):u=hx+.16+.095*j;p.poly([(u-.028,hy-.10),(u+.028,hy-.10),(u,hy-.17)],'fbf6e6');p.poly([(u-.05,hy-.285+.008*j),(u+.0,hy-.285+.008*j),(u-.025,hy-.225)],'fbf6e6') if j<4 else 0
    p.circ(hx+.58,hy+.10,.075,'63b8cf');p.circ(hx+.60,hy+.09,.028,'1d3346');eye(p,hx+.06,hy+.11,.090);p.rib(bez((hx-.10,hy+.20),(hx+.06,hy+.33),(hx+.24,hy+.19)),[.02+.05*sin(pi*i/21) for i in range(22)],'e6a93c')
    for e in(0,1):p.rib(bez((hx+.56,hy+.02),(hx+.95,hy+.30-.5*e),(hx+.74,hy+.62-1.2*e)),np.linspace(.034,.006,22),'e6a93c')
    bx,by=hx+1.02,hy-.30 if hx<.3 else hy+.55;bx,by=min(bx,1.32),by-.10
    for a in np.linspace(0,tau,8)[:-1]:flame(p,bx+.12*cos(a),by+.12*sin(a),a+.5,.26,'e0803e' if int(a*3)%2 else 'e6a93c')
    p.circ(bx,by,.175,'7a2018');p.circ(bx,by,.155,'d8352a');p.circ(bx-.045,by+.05,.05,'ffc9b0')
def tiger(p):
    ink,wh,sh='23272c','f6f0e2','c9d2d2'
    p.cap(bez((-1.05,-.15),(-1.75,-.10),(-1.55,.75),(-1.05,.95),n=26),.15,wh)
    for i,(u,v) in enumerate(bez((-1.05,-.15),(-1.75,-.10),(-1.55,.75),(-1.05,.95),n=11)[2:]):p.circ(u,v,.085,ink,.028,a=(i*.35-.6))
    for x0,k,f,c in((-.70,(-.98,-.86),(-.78,-1.42),sh),(.62,(.95,-.80),(1.12,-1.34),sh),(-.95,(-1.18,-.80),(-1.22,-1.46),wh),(.42,(.40,-.92),(.42,-1.52),wh)):
        P=bez((x0,-.35),k,f,n=14);p.rib(P,np.linspace(.50,.24,14)+.035,ink);p.circ(f[0]+.09,f[1],.215,ink,.135);p.rib(P,np.linspace(.50,.24,14),c);p.circ(f[0]+.09,f[1],.198,c,.118)
        for j in(-1,0,1):p.rib([(f[0]+.12+.09*j,f[1]-.03),(f[0]+.15+.09*j,f[1]-.115)],[.016,.012],ink);p.rib([(f[0]+.14+.10*j,f[1]-.10),(f[0]+.19+.10*j,f[1]-.165)],[.036,.004],'e6a93c')
        for j in(4,7,10):q=P[j];p.rib([(q[0]-.17,q[1]+.03),(q[0]-.02,q[1]-.02),(q[0]+.10,q[1]+.02)],[.006,.05,.006],ink)
    bd=[(-1.18,-.30),(-1.12,.12),(-.72,.30),(-.20,.22),(.30,.36),(.82,.42),(1.05,.05),(.90,-.40),(.40,-.58),(-.25,-.52),(-.80,-.62)];q=A(bd+bd[:1]);th=np.linspace(0,len(bd),70);S=np.c_[[sum(q[int(i)%len(bd)][k]*w for i,w in ((t,1),)) for t in th] if 0 else None] if 0 else None
    C=A(bd);n=len(C);S=[]
    for i in range(n):
        p0,p1,p2,p3=C[i-1],C[i],C[(i+1)%n],C[(i+2)%n]
        for t in np.linspace(0,1,7)[:-1]:S.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    p.out(S,wh,ink,.03);p.rib(bez((-.75,-.52),(-.1,-.40),(.5,-.50)),[.02+.14*sin(pi*i/21) for i in range(22)],sh)
    for u,L in((-1.0,.34),(-.80,.42),(-.58,.40),(-.36,.34),(-.14,.34),(.08,.38),(.30,.42)):
        top=.18+.10*sin(u*2.2+.6)
        for e,l in((1,1.),(0,.62)):p.rib(bez((u+.09*(1-e),top+.02-.03*(1-e)),(u-.10,top-L*.55),(u+.05,top-L*l)),[.012+.055*l*sin(pi*(i/21)**.7) for i in range(22)],ink)
    for u in(-.85,-.55,-.2,.15):p.rib(bez((u,-.50),(u+.09,-.36),(u-.02,-.26)),[.036*sin(pi*(i/21)**.8)+.004 for i in range(22)],ink)
    x,y=.98,.52   # 얼굴
    for e in(-1,1):p.circ(x+e*.36,y+.36,.165,ink);p.circ(x+e*.36,y+.36,.145,wh);p.circ(x+e*.36,y+.35,.080,'d98a78')
    p.circ(x,y,.525,ink,.475);p.circ(x,y,.50,wh,.45)
    for e in(-1,1):
        for j,(a,b,c) in enumerate((((.50,.12),(.36,.10),(.27,.02)),((.51,-.04),(.38,-.05),(.29,-.10)),((.46,-.20),(.36,-.17),(.27,-.20)))):p.rib(bez(*[(x+e*u,y+v) for u,v in(a,b,c)]),np.linspace(.055,.006,22),ink)
        p.rib(bez((x+e*.09,y+.22),(x+e*.22,y+.34),(x+e*.36,y+.20)),[.012+.05*sin(pi*i/21) for i in range(22)],ink);eye(p,x+e*.205,y+.095,.105);p.circ(x+e*.115,y-.205,.150,ink,.118);p.circ(x+e*.115,y-.205,.134,'fffaf0',.102)
        for j in range(3):p.circ(x+e*(.09+.045*j),y-.19-.022*(j%2),.010,ink,n=8);p.rib([(x+e*.20,y-.19-.03*j),(x+e*.62,y-.13-.10*j)],[.012,.004],'7f8a8c')
    for v,w in((.36,.17),(.285,.13),(.215,.09)):p.rib([(x-w,y+v+.015),(x,y+v-.008),(x+w,y+v+.015)],[.006,.042,.006],ink)
    p.rib([(x,y+.40),(x,y+.20)],.034,ink);p.out([(x-.085,y-.085),(x+.085,y-.085),(x+.05,y-.155),(x,y-.185),(x-.05,y-.155)],'d5604e',ink,.014)
    p.out([(x-.15,y-.285),(x,y-.265),(x+.15,y-.285),(x+.10,y-.385),(x,y-.415),(x-.10,y-.385)],'8f2a22',ink,.014);p.circ(x,y-.365,.062,'e58a80',.034)
    for e in(-1,1):p.poly([(x+e*.125,y-.280),(x+e*.070,y-.274),(x+e*.095,y-.350)],'fffaf0')
def turtle(p):
    ink='1b2a26'
    for e,(kx,ky),(fx,fy) in((1,(.92,-.55),(1.12,-1.02)),(-1,(-.98,-.55),(-1.12,-1.02)),(1,(.42,-.75),(.52,-1.22)),(-1,(-.45,-.75),(-.52,-1.22))):
        P=bez((kx*.7,-.30),(kx,ky),(fx,fy),n=12);p.rib(P,np.linspace(.42,.27,12)+.035,ink);p.circ(fx,fy,.185,ink,.125);p.rib(P,np.linspace(.42,.27,12),'6f8f5a');p.circ(fx,fy,.168,'6f8f5a',.108);[p.circ(*P[i],.05,'93ad72',n=8) for i in(3,5,7,9)]
        for j in(-1,0,1):p.rib([(fx+.10*j,fy-.06),(fx+.13*j,fy-.165)],[.05,.004],'f3ead2')
    p.rib(bez((-1.05,-.2),(-1.5,-.35),(-1.62,.02)),np.linspace(.22,.02,22),ink);p.rib(bez((-1.05,-.2),(-1.48,-.33),(-1.60,.0)),np.linspace(.18,.008,22),'6f8f5a')
    nk=bez((.80,.02),(1.28,-.10),(1.40,.45),(1.12,.72),n=22);p.rib(nk,np.linspace(.42,.30,22)+.035,ink);p.rib(nk,np.linspace(.42,.30,22),'6f8f5a')
    for i in range(3,21,3):p.rib([nk[i]+A([-.10,-.03]),nk[i]+A([.12,.03])],[.01,.028],'49663f')
    p.circ(0,-.02,1.17,ink,.74);p.circ(0,-.02,1.14,'c9a24a',.71);p.circ(0,.02,1.02,'2f4f48',.61)
    for r in range(-2,3):
        for c in range(-3,4):
            u=.345*(c+(.5 if r%2 else 0));v=.02+.262*r
            if (u/.92)**2+((v-.02)/.53)**2<1.02:h=[(u+.185*cos(pi/6+tau*i/6),v+.168*sin(pi/6+tau*i/6)) for i in range(6)];p.poly(h,'d9c07a');p.poly([(u+(a-u)*.88,v+(b-v)*.88) for a,b in h],('3f7a68','2f6a78','4a8260')[(r+c)%3]);p.poly([(u+(a-u)*.50,v+(b-v)*.50) for a,b in h],('6fb09a','5fa0b4','86b884')[(r+c)%3]);p.circ(u,v,.026,'f0dca0',n=8)
    t=np.linspace(0,1,120);P=np.c_[1.02*np.sin(t*tau*1.5+.35)*(1-.10*t),-.62+1.55*t+.34*np.cos(t*tau*1.5*1.0+.3)*(1-t*.6)];S=np.r_[bez((-1.55,-.72),(-1.0,-1.02),P[0],n=20),P,bez(P[-1],P[-1]+A([-.35,.42]),(-.05,1.42),(.42,1.20),n=22)];W=.205*np.minimum(1,np.linspace(.12,3.2,len(S)))
    # 뱀: 등딱지를 감고 올라가 거북과 마주 본다
    p.rib(S,W+.035,'241a16');p.rib(S,W,'b8392c');T=np.gradient(S,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;Nn=np.c_[-T[:,1],T[:,0]];p.rib(S-Nn*W[:,None]*.30,W*.34,'f0d9a0')
    for i in range(6,len(S)-3,4):p.circ(*(S[i]+Nn[i]*W[i]*.12),.047,'e6a93c',n=8);p.circ(*(S[i]+Nn[i]*W[i]*.12),.024,'7a2018',n=8)
    sx,sy=S[-1];p.out([(sx-.10,sy+.14),(sx+.12,sy+.16),(sx+.36,sy+.04),(sx+.42,sy-.05),(sx+.20,sy-.06),(sx-.06,sy-.13)],'b8392c','241a16');p.out([(sx-.02,sy-.12),(sx+.20,sy-.08),(sx+.36,sy-.12),(sx+.18,sy-.20)],'e6a93c','241a16',.012);eye(p,sx+.09,sy+.055,.052);p.rib([(sx+.36,sy-.08),(sx+.50,sy-.10),(sx+.58,sy-.05)],[.016,.012,.004],'d8352a')
    tx,ty=nk[-1]   # 거북 얼굴
    p.out([(tx+.20,ty-.16),(tx+.26,ty+.10),(tx+.10,ty+.26),(tx-.16,ty+.24),(tx-.36,ty+.10),(tx-.42,ty-.02),(tx-.30,ty-.09),(tx-.10,ty-.12)],'83a566',ink);p.out([(tx+.10,ty-.15),(tx-.10,ty-.12),(tx-.36,ty-.06),(tx-.28,ty-.18),(tx-.02,ty-.25)],'d8c98a',ink,.014);eye(p,tx-.06,ty+.10,.075);p.circ(tx-.35,ty+.045,.016,ink,n=8);p.rib(bez((tx+.02,ty+.20),(tx-.08,ty+.30),(tx-.20,ty+.20)),[.014+.04*sin(pi*i/21) for i in range(22)],'e6a93c')
    for a in(.5,.95,1.4):flame(p,tx+.16,ty+.12,a,.34,'c8432b' if a!=.95 else 'e6a93c')
def ceiling(nm,kind,w,d,z,rs):
    b=B(nm+' 천장 그림','단청 나무',CN);b.box(0,0,z-.02,2*w,d,.05,'1f6a78')
    for e in(-1,1):
        b.box(e*(w-.10),0,z-.06,.20,d,.06,'a5432c');b.box(0,e*(d/2-.10),z-.06,2*w,.20,.06,'a5432c')
        for k in range(18):b.box(e*(w-.10),-d/2+d*(k+.5)/18,z-.093,.12,d/18*.62,.008,('2b6ca0','f0dcb8','2f8f74','e6a93c')[k%4])
        for k in range(12):b.box(-w+2*w*(k+.5)/12,e*(d/2-.10),z-.093,2*w/12*.62,.12,.008,('2b6ca0','f0dcb8','2f8f74','e6a93c')[k%4])
    p=Pt(b,z-.050);kk=0
    for i in range(400):
        x,y=rs.uniform(-w+.5,w-.5),rs.uniform(-d/2+.45,d/2-.45)
        if not hasattr(p,'pp'):p.pp=[]
        if min([math.hypot(x-a,(y-c)*1.5) for a,c in p.pp] or [9])<.80:continue
        p.pp.append((x,y));cloud(p,x,y,rs.uniform(.85,1.2),('e9e2cf','a9cfd0','e2a894','8fb9c9','f0d9a8')[kk%5],rs);kk+=1
        if kk>22:break
    p.k,p.o={'청룡':(1.06,.0),'백호':(1.18,.42),'현무':(1.14,.36)}[kind];{'청룡':dragon,'백호':tiger,'현무':turtle}[kind](p);return b.done()
# ---------- 석축과 문루 ----------
def gate(nm,hanja,kind,rs):
    s=B(nm+' 석축','Granite',CN);ks=B(nm+' 돌조각',KM,CN);y=B(nm+' 여장','Granite',CN);b=B(nm+' 문루','Dancheong',CN);t=B(nm+' 문루 지붕','Blue tile',CN);w=2.22;zc=ZF+4.86;zs=[0,ZF]+[ZF+(ZT-.22-ZF)*i/9 for i in range(1,10)]
    for f in(S4[0],S4[2]):
        GT.ashlar(s,f,-HX,HX,zs,HD,[(0,R0,ZS,.50)],old=.12);GT.hongye(s,ks,f,0,R0,ZS,.50,HD,1.10);f.bz(s,0,HD-.35,ZT-.22,ZT,2*HX+.24,.94,mul(ST[1],.98));n=11
        for i in range(n):f.bz(s,-HX-.12+(2*HX+.24)*(i+.5)/n,HD-.33,ZT-.215,ZT+.012,(2*HX+.24)/n-.012,.94,mul(random.choice(ST),U(.93,1.06)))
        for x in(-4.3,4.3):f.bx(s,x,HD+.02,ZT-.62,.46,.18,.40,ST[1]);f.bx(s,x,HD+.30,ZT-.62,.30,.52,.26,mul(ST[0],.98));f.bx(s,x,HD+.57,ZT-.60,.15,.02,.13,'2a2622');GT.slab(s,f,[(x-.23,ZT-.46),(x+.23,ZT-.46),(x+.10,ZT-.34),(x-.10,ZT-.34)],HD+.44,.42,ST[3])
    for f in(S4[1],S4[3]):GT.ashlar(s,f,-HD+.02,HD-.02,zs,HX,old=.12)
    for e in(-1,1):
        s.box(e*(w+HX)/2,0,ZT/2-.1,HX-w-.9,2*HD-1.0,ZT-.3,'8f887c');GT.ashlar(s,S4[1] if e<0 else S4[3],-HD+1.08,HD-1.08,[ZF-.1]+[ZF+(zc-ZF)*i/8 for i in range(1,9)],-w,pal=ST,th=.45)
        GT.leafdoor(b,Vector((e*(w-.09),-HD+1.22,0)),Vector((0,1,0)),Vector((-e,0,0)),w-.12,ZF+.03,zc-.25,'5a2f22')
        for i in range(4):s.box(-w+2*w*(i+.5)/4,e*(HD+.28),.09,2*w/4-.014,.56,.20,mul(random.choice(ST),U(.86,1.)))   # 디딤돌
    s.box(0,0,zc+.42,2*w+.9,2*HD-1.0,.76,'7c756a');s.box(0,0,ZT-.40,2*HX-1.,2*HD-1.,.7,'7c756a');b.box(0,-HD+1.26,zc-.12,2*w,.22,.24,'6a2a1c')
    for i in range(5):
        for j in range(9):s.box(-w+2*w*(i+.5)/5,-HD+2*HD*(j+.5)/9,ZF-.14,2*w/5-.014,2*HD/9-.014,.27+U(-.008,.008),mul(random.choice(ST),U(.82,1.)))
    nx,ny=32,17
    for i in range(nx):
        for j in range(ny):y.box(-HX+.6+(2*HX-1.2)*(i+.5)/nx,-HD+.6+(2*HD-1.2)*(j+.5)/ny,ZT-.01,(2*HX-1.2)/nx-.012,(2*HD-1.2)/ny-.012,.05+U(-.004,.004),mul(random.choice(BRK),U(1.1,1.5)))
    for f in(S4[0],S4[2]):GT.parapet(y,f,-HX+.28,HX-.28,HD-.02,ZT,.88,[-6.1,-4.07,-2.03,0,2.03,4.07,6.1],[0,1,0,1,0,1,0])
    for f in(S4[1],S4[3]):GT.parapet(y,f,-HD+.4,HD-.4,HX-.02,ZT,.88,[-2.1,0,2.1],[0,1,0])
    for x in(-1,1):
        for e in(-1,1):s.box(x*(HX-.17),e*(HD-.20),ZT+.48,.32,.46,.98,ST[1]);s.box(x*(HX-.17),e*(HD-.20),ZT+1.01,.38,.52,.10,ST[3])
    X,Y=[-5.15,-1.80,1.80,5.15],[-2.05,0,2.05];z0=ZT+.03;h=2.25;k=.70;pb=.20;zp=GT.storey(b,s,z0,X,Y,h,.205,k,.42,pb,1.15)
    for x in X[1:-1]:GT.col(b,s,x,0,z0,zp+.4,.21)
    for f,q,oo in GT.sides(X,Y):GT.panels(b,f,q,oo,z0+.12,z0+h-.44,1.12,board=True)
    b.box(0,0,zp+.50,2*X[-1]-.1,2*Y[-1]-.1,.06,'2a5f50')
    e=zp+.74;W,D=X[-1]+2.75,Y[-1]+2.65;L=3.05;rise=2.65;zr=e+rise;lib.roof(t,e,W,D,L,rise,X[-1],Y[-1],True,1.25,figs=0,G=1,ridge=False,inn=zp+1.17*k+.55-e+.30);GT.ridges(b,t,GT.ptf(e,W,D,L,rise,1.25,0.),.96,L,zr-.12,w=.36,h=.55,figs=5,rh=.70,k=.92)
    r=[q.done().name for q in(s,ks,y,b,t)];r.append(GT.sign(nm+' 현판',CN,hanja,Y[-1]+1.02,zp+.12,2.55,.88,.74,fg='f1e8d2',tilt=.22));HY.finish([n for n in r if n in bpy.data.objects and '돌조각' not in n]);ceiling(nm,kind,w,2*HD-2.2,zc,rs);return zp,zc
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(3030);rs=random.Random(3030);AP.turfproto();zf=GT.ZF;GT.ZF=ZF;y10,dv,dn=getattr(lib,'V10',None),getattr(lib,'DETAIL',None),lib.DENS;lib.DENS=.8;fl=0
    for o in list(bpy.data.objects):
        if any(o.name.startswith((nm+' ','경복궁 '+nm+' ')) for nm,*_ in GATES):bpy.data.objects.remove(o,do_unlink=True)
    dl={};allT=[]
    for gi,(nm,(cx,cy),an,kind,hanja) in enumerate(GATES):
        old=set(bpy.data.objects);zp,zc=gate(nm,hanja,kind,rs);s,gs=K.Q(),K.Q();T_,E_=[],[]
        w,Qs,b=B(nm+' 등대','단청 나무',CN),B(nm+' 등 받침','화강암 v06',CN),B(nm+' 등 비단','등 비단',CN,smooth=True)
        def light(x,y,z,en,r=.2,c=(1,.62,.30)):
            if (en,r) not in dl:d=dl[en,r]=bpy.data.lights.new('성문 등 빛','POINT');d['밤 세기']=float(en);d.color=c;d.shadow_soft_size=r
            o=bpy.data.objects.new('성문 등 빛',dl[en,r]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
        NJ.lane(s,0.,HD+.7,HD+15.);PN=[(-7.2,HD+7.4,6.6),(7.6,HD+9.6,5.8)] if gi!=2 else [(-6.6,HD+8.4,6.2),(7.6,HD+9.6,5.4)];skip=lambda x,y:np.min([np.hypot(x-u,y-v) for u,v,_ in PN],0)>.7
        for x0,x1,y0,y1 in((-10.6,-4.0,HD+3.4,HD+12.4),(4.0,10.6,HD+3.4,HD+12.4)):P,c=BJ.rrect(x0,x1,y0,y1,2.4);fl+=AG.lawn(s,gs,P,c,skip,rs,T_,E_)
        for x,y,h in PN:BJ.pine(x,y,h,rs)
        for x,y in((-5.4,HD+5.2),(-8.8,HD+10.6),(5.6,HD+5.4),(9.2,HD+6.6),(5.4,HD+11.2)):kkot.bush(('모란','영산홍','들꽃','철쭉')[(gi+int(abs(x)))%4],x,y,G+.06,rs.uniform(.75,1.),CN,rs)
        UP=.13 if gi==0 else 0.
        for j in range(4):   # 문 앞 장대석 바닥
            n=5+j%2;e=np.linspace(-3.6,3.6,n+1);e[1:-1]+=RG.uniform(-.16,.16,n-1);AP.stones(s,(e[:-1]+e[1:])/2,np.full(n,-HD-1.02-.86*j),np.diff(e)-.02,.84,0,-.06+UP,.20,AP.col(JJ.PAL,n),.03)
        AP.stones(s,[-3.75,3.75],[-HD-2.3]*2,.26,3.5,0,-.06+UP,.23,AP.col(JJ.PAL,2),.05);AP.stones(s,np.linspace(-3.1,3.1,6),np.full(6,-HD-4.06),1.22,.24,0,-.06+UP,.20,AP.col(JJ.PAL,6),.05)
        L=[(-2.9,HD+2.2,1),(2.9,HD+2.2,-1),(-2.9,HD+8.4,1),(2.9,HD+8.4,-1),(-4.7,-HD-1.6,1),(4.7,-HD-1.6,-1)]
        for i,(x,y,e) in enumerate(L):DR.stand(w,Qs,b,x,y,G-.01,e,3100+10*gi+i);light(x-e*.27,y,1.2,165.)
        for x,y,z,en,r in((0,-.8,3.1,210.,.45),(0,-1.4,zp-.5,120.,.5),(-3.6,0,zp-.6,70.,.4),(3.6,0,zp-.6,70.,.4),(-5.2,-HD-1.3,.9,170.,.2),(5.2,-HD-1.3,.9,170.,.2),(-5.2,HD+1.3,.9,170.,.2),(5.2,HD+1.3,.9,170.,.2)):light(x,y,z,en,r)
        for x in(-3.6,0,3.6):
            for e in(-1,1):light(x,e*3.55,zp-.75,95.,.4)
        if '홍예 되비침' not in bpy.data.lights:d=bpy.data.lights.new('홍예 되비침','AREA');d.energy=150.;d.shape='RECTANGLE';d.size,d.size_y=3.4,6.;d.color=(1,.93,.82)
        o=bpy.data.objects.new('홍예 되비침',bpy.data.lights['홍예 되비침']);o.visible_glossy=o.visible_camera=False;o.location=(0,0,ZF+.12);o.rotation_euler[0]=pi;N.coll(CN).objects.link(o)
        DR.nolight([DR.soft(b.done())]);w.done();Qs.done()
        T=np.concatenate(T_);N.scatter(nm+' 잔디결',T[:,:3],T[:,3],'잔디결',CN);e=np.concatenate(E_);q=np.c_[e,np.full(len(e),G)];N.scatter(nm+' 풀',q,RG.uniform(.35,1.,len(q)),'풀',CN)
        K.make(nm+' 뜰 돌',[(s,'화강암 v06')],CN);K.make(nm+' 잔디 땅',[(gs,'grass_path_2')],CN)
        bpy.context.view_layer.update();MX=Matrix.Translation((cx,cy,0))@Matrix.Rotation(an,4,'Z')
        for o in set(bpy.data.objects)-old:
            if o.users_collection and not o.parent and not any(q.name.startswith('원형') for q in o.users_collection):o.matrix_world=MX@o.matrix_world
    GT.ZF=zf;lib.DENS=dn;random.setstate(st);print('세 성문: 꽃',fl,'등',6*3)
