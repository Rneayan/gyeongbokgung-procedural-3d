"""v13 교태전 뒤 아미산: 장대석 꽃계단 네 단, 육각 굴뚝 네 기, 괴석과 돌물확, 꽃나무.
근거: 한국민족문화대백과 '경복궁 아미산 굴뚝'(육각 평면, 벽돌 30~31단, 면마다 십장생·사군자·만자문·당초문 회벽, 위에 기와지붕과 연가), 국가유산청 이미지(주황 벽돌, 흰 무늬판, 짙은 기와).
자리: OSM 446766413·446766417의 돌벽 선과 '아미산굴뚝' 구역. v12까지 446766417을 기와 담장으로 잘못 세워 두어 지운다.
어림·과장: 단 높이, 굴뚝 키(지붕까지 약 4m로 크게), 무늬 그림, 꽃과 돌의 자리."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import lib,hyang as HY,gates as GT,nature as N,kkot,seosu
from lib import B,mul,seq,bar,plate,rgb,Z_
from hyang import Fc,prism,flower
CA='17   아미산  /  Amisan';X0,X1=-25.6,3.45;YS=(456.2,459.0,461.9,464.9);ZS=(.95,1.75,2.55,3.35);CX=(-21.6,-16.0,-10.4,-4.8);CY=467.5
U=random.uniform;BR=['c48b6d','cf9a7b','b67a5d','d8a98d','be8468'];JO='ead9c0';WH='f2eadb';LN='b04f2c';CLAY='4a5464'
def ground(x,y):
    """맨 윗단 뒤 둔덕 높이"""
    h=ZS[3]-.04+1.7*np.exp(-((y-476.5)/5.2)**2)*np.clip((x+43)/9,0,1)*np.clip((12-x)/7,0,1)+.12*np.sin(x*.9+y*.4)*np.sin(y*.7)
    return h*np.clip((487.2-y)/5.5,0,1)**.8
def motif(b,f,k,o,z,w,h):
    """흰 회벽 판에 붙인 구운 흙 그림. x -1~1, y 0~1"""
    P=lambda x,y,d=0:f.p(x*w/2,o+d,z+y*h)
    ln=lambda ps,r,c=LN:b.line([P(*p) for p in ps],r,c,6)
    el=lambda x,y,a,q,c,d=.02:HY.b_orb(b,f,f.p(x*w/2,o),z+y*h,a*w/2,d,q*h,c,8)
    def leaf(x,y,a,L,c,t=.18):
        e=Vector((cos(a),sin(a)));n=Vector((-e.y,e.x));S=[(0,0),(.35,t),(1,0),(.35,-t)];b.mesh([P(x+(e.x*u+n.x*v)*L,y+(e.y*u+n.y*v)*L*w/h/2,.016) for u,v in S],[(0,3,2,1),(0,1,2,3)],c)
    if k==0:   # 매화
        ln([(-.55,.02),(-.30,.25),(.05,.42),(.0,.65),(.25,.95)],.022);ln([(.05,.42),(.50,.55),(.72,.80)],.015);ln([(-.30,.25),(-.62,.50),(-.50,.72)],.015)
        for x,y in((.25,.93),(.70,.80),(-.50,.74),(.02,.68),(.46,.52),(-.60,.46),(-.16,.92)):[el(x+.13*cos(tau*i/5),y+.055*sin(tau*i/5),.09,.040,'e2683f') for i in range(5)];el(x,y,.05,.022,'f3cf6a',.03)
    elif k==1:   # 대나무
        for x,t in((-.45,.92),(.0,.99),(.42,.84)):
            ln([(x,.02),(x+.06,t)],.018,'5d7d4c');[el(x+.06*q,q,.055,.012,'3f5f38',.026) for q in(.25,.5,.75) if q<t]
            for q in(.45,.68,t):[leaf(x+.06*q,q,a,.62,'6f9455') for a in(-.5,-1.0,3.6,4.1)]
    elif k==2:   # 국화
        for x,y,x1 in((-.42,.62,-.10),(.40,.80,.05),(.05,.40,.0)):
            ln([(x1,.02),(x,y)],.014,'5d7d4c');[leaf(x1+(x-x1)*q,.02+(y-.02)*q,a,.40,'6f9455',.3) for q in(.35,.6) for a in(.4,2.7)]
            for i in range(10):a=tau*i/10;el(x+.20*cos(a),y+.085*sin(a),.085,.036,'e58a45')
            el(x,y,.12,.052,'f0b64e',.032)
    elif k==3:   # 소나무와 불로초
        ln([(-.35,.02),(-.12,.30),(-.35,.55),(.05,.85)],.028);ln([(-.12,.30),(.45,.45)],.018);ln([(-.35,.55),(-.65,.66)],.015)
        for x,y,q in((.05,.88,.34),(.50,.50,.32),(-.62,.72,.28),(.30,.72,.26)):el(x,y,q,.075,'5f8350',.03);el(x-.05,y+.03,q*.7,.05,'7ba064',.04)
        for x in(.35,.62):ln([(x,.02),(x,.13)],.010);el(x,.15,.13,.032,'d9724a',.03)
    elif k==4:   # 학과 구름
        el(.0,.52,.30,.085,'ffffff',.04);ln([(.22,.56),(.45,.70),(.38,.84)],.018,'ffffff');el(.36,.87,.09,.030,'ffffff',.03);el(.38,.90,.05,.014,'c8432b',.035);ln([(.32,.87),(.12,.86)],.008,'4a4036');ln([(-.05,.46),(-.02,.12)],.009,'4a4036');ln([(.08,.46),(.14,.12)],.009,'4a4036')
        for i in range(4):leaf(-.20,.56+.03*i,2.6+.16*i,.62,'3b3a3c' if i<2 else 'ffffff',.12)
        for x,y in((-.55,.28),(.60,.32),(-.5,.90)):[el(x+.15*(i-1),y+.02*(i==1),.13,.034,'d98a5c') for i in range(3)]
    else:   # 포도
        ln([(-.70,.92),(-.2,.86),(.2,.94),(.70,.84)],.017)
        for x,y in((-.35,.80),(.32,.82)):
            ln([(x,y+.08),(x,y)],.010)
            for r in range(5):[el(x+(i-(4-r)/2)*.13,y-.055*r,.070,.030,'8a4a6a' if (i+r)%3 else 'b06a86',.034) for i in range(5-r)]
        for x,y in((-.70,.80),(.0,.84),(.68,.70)):[leaf(x,y,a,.36,'6f9455',.35) for a in(.2,1.8,3.4,5.0)]
        ln([(-.62,.02),(-.55,.22),(-.30,.30)],.014);ln([(.55,.02),(.50,.25),(.20,.32)],.014);[el(x,y,.12,.03,'d9724a') for x,y in((-.25,.32),(.15,.34),(.55,.10))]
def chimney(i,x,y,z):
    o=(x,y,0);b=B(f'아미산 굴뚝 {i+1}','회벽',CA,o,0);t=B(f'아미산 굴뚝 지붕 {i+1}','Blue tile',CA,o,0);S=1.02;AP=S*cos(pi/6);FS=[Fc(k) for k in range(6)];hx=lambda r:[(r*cos(k*pi/3),r*sin(k*pi/3)) for k in range(6)]
    prism(b,hx(S+.16),z-.3,z+.16,'c9c0b0');prism(b,hx(S+.08),z+.16,z+.30,'d6cebf');z0=z+.30;ch=.088;n=30;H=ch*n;prism(b,hx(S-.012),z0,z0+H+.2,JO)
    for f in FS:
        for j in range(n):
            zc=z0+ch*(j+.5);m=4;g=S/m;off=.5 if j%2 else 0
            for q in range(m+(1 if off else 0)):
                a=max(-S/2,-S/2+g*(q-off));e=min(S/2,-S/2+g*(q+1-off));f.bx(b,(a+e)/2,AP+.004,zc,e-a-.014,.030,ch-.014,mul(random.choice(BR),U(.90,1.08)))
        def panel(zz,w,h,c=WH):
            f.bx(b,0,AP+.018,zz+h/2,w+.10,.03,h+.10,'b85a34');f.bx(b,0,AP+.030,zz+h/2,w+.03,.03,h+.03,JO);f.bx(b,0,AP+.036,zz+h/2,w,.03,h,c)
        k=(f.k*5+i)%6;panel(z0+.22,.46,.32,'d9cdb8');flower(b,f,0,AP+.052,z0+.38,.44,.30,'e8a274','c8553a','8a9a68');panel(z0+.76,.66,1.00);motif(b,f,k,AP+.052,z0+.78,.62,.94)
        panel(z0+1.98,.42,.28,'d9cdb8');q=f.p(0,AP+.055)
        for e in(-1,1):   # 박쥐 모양 길상 무늬
            b.line([f.p(e*x,AP+.06,z0+2.12+yy) for x,yy in((.0,.0),(.07,.07),(.15,.05),(.17,-.03),(.11,-.05),(.09,.0))],.013,LN,6)
        b.orb(q.x,q.y,z0+2.12,.035,.035,.05,'d9724a',8,5);GT.tendril(b,f.p(0,AP+.032,z0+2.47),f.t,f.n,.94,.17,WH,.012)
    zt=z0+H;r=S
    for j,(dr,c) in enumerate(((.05,BR[0]),(.12,BR[3]),(.20,BR[1]))):prism(b,hx(S+dr),zt+j*.10,zt+j*.10+.088,c);prism(b,hx(S+dr-.03),zt+j*.10+.08,zt+j*.10+.105,JO)
    for f in FS:
        for q in range(7):u=(q-3)*.145;f.bx(b,u,(S+.12)*cos(pi/6)+.03,zt+.14,.075,.07,.085,BR[3 if q%2 else 0])
    z1=zt+.30;R0,R1,h=S+.62,.44,.78;prof=lambda u:(R0+(R1-R0)*u,z1+h*(.35*u+.65*u*u)+.0);prism(t,hx(S+.32),z1-.02,z1+.05,JO)   # 지붕: 짙은 기와, 통통한 골
    for f in FS:
        us=seq(5)
        for a,e in zip(us,us[1:]):
            (ra,za),(re,ze)=prof(a),prof(e);t.face([f.p(-ra/2,ra*cos(pi/6),za),f.p(ra/2,ra*cos(pi/6),za),f.p(re/2,re*cos(pi/6),ze),f.p(-re/2,re*cos(pi/6),ze)],'28313f')
        t.face([f.p(R0/2,R0*cos(pi/6),z1-.10),f.p(R0/2,R0*cos(pi/6),z1),f.p(-R0/2,R0*cos(pi/6),z1),f.p(-R0/2,R0*cos(pi/6),z1-.10)],'39455a');t.face([f.p(-R0/2,R0*cos(pi/6),z1-.10),f.p(-S/2,AP,z1+.02),f.p(S/2,AP,z1+.02),f.p(R0/2,R0*cos(pi/6),z1-.10)],'6d5a4c')
        for q in range(7):
            v=(q-3)/3.5;c=mul(CLAY,U(.85,1.15));top=1 if abs(v)<.35 else 1.0;ps=[]
            for u in us:rr,zz=prof(u);ps.append(f.p(v*rr/2,rr*cos(pi/6),zz+.02))
            for a,e in zip(ps,ps[1:]):t.beam(a,e,.082,c,10,.070)
            q0=ps[0];t.beam(q0+f.n*.0,q0+f.n*.045,.090,c,12);t.beam(q0+f.n*.045,q0+f.n*.055,.062,'e2dccf',12);t.beam(q0+f.n*.05,q0+f.n*.066,.030,c,8)
    for k in range(6):
        a=k*pi/3;ps=[Vector((prof(u)[0]*cos(a),prof(u)[0]*sin(a),prof(u)[1]+.07+(.16*(1-u)**3))) for u in seq(7,-.02,1)];t.line(ps,.115,CLAY,8);t.orb(*(ps[0]+Z_(.05)),.13,.13,.14,'5d6877',8,6)
    prism(b,hx(.50),z1+h-.06,z1+h+.16,WH);prism(t,hx(.56),z1+h+.16,z1+h+.24,CLAY);zz=z1+h+.24   # 연가 넷
    for e in(-1,1):
        for g in(-1,1):
            c=Vector((e*.21,g*.21,zz));t.beam(c,c+Z_(.10),.13,'6a5a50',10,.115);t.beam(c+Z_(.10),c+Z_(.34),.105,'7b685b',10,.095);[t.box(c.x+.10*cos(a),c.y+.10*sin(a),zz+.22,.05,.05,.12,'1c1a1a',a) for a in seq(3,0,1.5*pi)];t.beam(c+Z_(.34),c+Z_(.39),.17,CLAY,10,.16);t.beam(c+Z_(.39),c+Z_(.52),.16,CLAY,10,.03);t.orb(c.x,c.y,zz+.55,.045,.045,.05,'5d6877',8,5)
    b.done();t.done()
def pot(s,x,y,z,k=1.):
    """괴석을 앉힌 돌분: 잘록한 다리와 네모 물확"""
    s.box(x,y,z+.07*k,.86*k,.70*k,.14*k,'cdc4b4');s.beam((x,y,z+.14*k),(x,y,z+.36*k),.34*k,'d6cebf',8,.22*k);s.beam((x,y,z+.36*k),(x,y,z+.52*k),.22*k,'d6cebf',8,.40*k);s.box(x,y,z+.62*k,.92*k,.74*k,.22*k,'d9d1c2');s.box(x,y,z+.745*k,.78*k,.60*k,.03*k,'5b5a48')
def basin(s,w,x,y,z,k=1.):
    """연꽃 모양 돌물확"""
    for i in range(8):a=tau*i/8;s.orb(x+.36*k*cos(a),y+.36*k*sin(a),z+.24*k,.20*k,.20*k,.24*k,mul('d2c9b9',U(.95,1.05)),10,7)
    s.beam((x,y,z),(x,y,z+.42*k),.40*k,'cdc4b4',20,.50*k);s.beam((x,y,z+.42*k),(x,y,z+.50*k),.54*k,'ddd5c6',24,.54*k);w.mesh([(x+.45*k*cos(tau*i/20),y+.45*k*sin(tau*i/20),z+.507*k) for i in range(20)],[tuple(range(20))],'20434a')
def well(x,y,z=.06):
    """강녕전 일대 우물: 팔각 돌바닥과 둥근 통돌. 국가유산청 이미지에서 모양만 확인했고 자리는 흠경각 앞 빈터로 어림했다"""
    s=B('강녕전 우물','Granite',CA,(x,y,0));w=B('강녕전 우물 물','Water',CA,(x,y,0));P=lambda r,a,zz:(r*cos(a),r*sin(a),zz);A=[pi/8+k*pi/4 for k in range(8)]
    def ring(r0,r1,z0,z1,n,c,gap=.012,poly=True):   # 부채꼴 돌을 두른다
        for k in range(8):
            for i in range(n):
                def q(r,t,zz):
                    a,e=Vector(P(r,A[k],zz)),Vector(P(r,A[(k+1)%8],zz));return a.lerp(e,t)
                t0,t1=i/n+gap/r0/.76,(i+1)/n-gap/r0/.76;v=[q(r,t,zz) for zz in(z0,z1) for r,t in((r0,t0),(r1,t0),(r1,t1),(r0,t1))];s.mesh(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mul(c,U(.92,1.06)))
    ring(2.62,2.95,z-.1,z+.24,2,'cdc5b6');ring(1.78,2.60,z-.1,z+.10,2,'d3cbbc');ring(.96,1.76,z-.1,z+.12,1,'cbc3b4')
    n=36;R0,R1=.62,.94;C=[(R1,z),(R1+.03,z+.30),(R1,z+.66),(R1-.06,z+.74),(R0+.05,z+.74),(R0,z+.68),(R0,z-.05)];V=[P(r,tau*i/n,h) for r,h in C for i in range(n)]
    c=B('강녕전 우물 통돌',seosu.KM,CA,(x,y,0),smooth=True);c.mesh(V,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(C)-1) for i in range(n)],'ddd5c6');c.done();w.mesh([P(R0,tau*i/20,z+.12) for i in range(20)],[tuple(range(20))],'16343a')
    for o in list(bpy.data.objects):   # 겹치는 나무와 풀은 비켜 둔다
        if o.type=='MESH' and o.users_collection and o.users_collection[0].name.startswith('16') and math.hypot(o.location.x-x,o.location.y-y)<3.2:o.location.z=-60
    w.done();return s.done().name
def build():
    if '아미산 돌단' in bpy.data.objects:return
    for n in('담장 446766417','담장 446766417 기와','석축 446766413'):
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o,do_unlink=True)
    st=random.getstate();random.seed(446);R=random.Random(4467);dt=lib.DETAIL;s=B('아미산 돌단','Granite',CA);g=B('아미산 흙','grass_path_2',CA)
    P1=[(-45.4,477.5),(-44.6,459.3),(X0-.2,459.6),(X0,YS[0]),(X1,YS[0]),(X1,466.8),(15.,467.1)];P2=[(X0,463.4),(X0,YS[1]),(X1,YS[1]),(X1,469.5)];P3=[(X0,463.4),(X0,YS[2]),(X1,YS[2]),(X1,469.5)];P4=[(-43.4,479.6),(-42.6,463.3),(X0,463.5),(X0,YS[3]),(X1,YS[3]),(X1,469.6),(12.,469.8),(12.,484.5)]
    for P,z0,z1,m in((P1,-.05,ZS[0],2),(P2,ZS[0],ZS[1],2),(P3,ZS[1],ZS[2],2),(P4,ZS[0],ZS[3],5)):
        for j in range(m):a,e=z0+(z1-z0)*j/m,z0+(z1-z0)*(j+1)/m;HY.stones(s,P,a,e,.55,1.1,2.3,-.05 if j==m-1 else 0.,.012,.014,False)
    gr=lambda:mul('738c49',U(.92,1.08));q=lambda x0,x1,y0,y1,z:[g.mesh([(a,c,z),(a+2,c,z),(a+2,min(c+1.5,y1),z),(a,min(c+1.5,y1),z)],[(0,1,2,3)],gr()) for a in np.arange(x0,x1-.5,2.) for c in np.arange(y0,y1-.05,1.5)]
    q(X0+.2,X1-.8,YS[0]+.3,YS[1]+.1,ZS[0]-.05);q(X0+.2,X1-.8,YS[1]+.3,YS[2]+.1,ZS[1]-.05);q(X0+.2,X1-.8,YS[2]+.3,YS[3]+.1,ZS[2]-.05);q(-44.2,X0-.6,459.7,463.5,ZS[0]-.05);q(-44.6,-43.4,463,478,ZS[0]-.05);q(X1,12.8,467.0,469.9,ZS[0]-.05)
    xs=np.arange(-43.4,12.3,.7);ys=np.arange(463.4,487.6,.7);G=ground(*np.meshgrid(xs,ys,indexing='ij'))
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            x,y=xs[i],ys[j]
            if y<464.8 and x>X0-.5 or y<469.7 and x>X1-.5:continue
            g.mesh([(xs[i+e],ys[j+f],G[i+e,j+f]) for e,f in((0,0),(1,0),(1,1),(0,1))],[(0,1,2,3)],gr())
    g.done();[chimney(i,x,CY,ZS[3]) for i,x in enumerate(CX)]
    w=B('아미산 물확 물','Water',CA)
    for x,y,z,k in((-19.0,460.4,ZS[1],1.),(-8.0,460.4,ZS[1],1.05),(-13.2,463.3,ZS[2],.95),(-1.2,463.3,ZS[2],1.)):pot(s,x,y,z-.05,k);seosu.stone(R.randrange(3),x,y,z+.62*k,R.uniform(0,6),(.40*k,.34*k,.56*k),CA,7,'9d978c')
    for x,y,z,k in((-13.6,457.7,ZS[0],1.1),(-2.6,460.3,ZS[1],1.),(-23.2,463.2,ZS[2],1.)):basin(s,w,x,y,z-.05,k)
    for x,y,z in((-7.4,463.4,ZS[2]),):   # 네모 돌못
        s.box(x,y,z+.18,1.7,.95,.46,'d2c9b9');[s.box(x+e*.77,y,z+.45,.16,.95,.10,'ddd5c6') for e in(-1,1)];[s.box(x,y+e*.40,z+.45,1.7,.15,.10,'ddd5c6') for e in(-1,1)];w.mesh([(x-.7,y-.33,z+.44),(x+.7,y-.33,z+.44),(x+.7,y+.33,z+.44),(x-.7,y+.33,z+.44)],[(0,1,2,3)],'20434a')
    s.done();w.done()
    # 꽃: 단마다 무리 지어 심고 돌물확 앞은 비운다
    keep=[(-19.0,460.4),(-8.0,460.4),(-13.2,463.3),(-1.2,463.3),(-13.6,457.7),(-2.6,460.3),(-23.2,463.2),(-7.4,463.4)];K=['철쭉','진달래','영산홍','모란','들꽃'];n=0
    for (y0,y1,z,step,big) in((456.9,458.5,ZS[0],.95,.62),(459.7,461.4,ZS[1],1.05,.66),(462.6,464.3,ZS[2],1.1,.66),(465.5,466.2,ZS[3],1.2,.52)):
        x=X0+.8;k=R.choice(K)
        while x<X1-.9:
            if R.random()<.32:k=R.choice(K)
            y=R.uniform(y0,y1);s_=big*R.uniform(.72,1.2)*(.75 if k=='들꽃' else 1)
            if min(math.dist((x,y),q_) for q_ in keep)>1.05 and R.random()<.80:
                (kkot.bush(k,x,y,z-.08,s_,CA,R) if R.random()<.84 else kkot.green(x,y,z-.08,s_,CA,R));n+=1
            x+=step*R.uniform(.55,1.35)
    for i in range(70):   # 둔덕의 꽃과 떨기, 바위
        x,y=R.uniform(-41,10),R.uniform(469.2,482)
        if y<470.5 and x>X1-1:continue
        z=float(ground(np.array(x),np.array(y)))-.1;(kkot.bush(R.choice(K[:3]),x,y,z,R.uniform(.7,1.15),CA,R) if R.random()<.6 else kkot.green(x,y,z,R.uniform(.8,1.4),CA,R))
    for i in range(16):x=R.uniform(-43,X0-1.2);kkot.bush(R.choice(K[:3]),x,R.uniform(460.3,462.6),ZS[0]-.08,R.uniform(.6,.95),CA,R)
    for x,y,z,k in((-24.4,457.6,ZS[0],.42),(2.4,457.4,ZS[0],.40),(-17.0,457.5,ZS[0],.30),(-5.9,460.2,ZS[1],.30),(1.9,463.2,ZS[2],.42),(-18.6,469.6,ZS[3],.7),(-7.6,470.2,ZS[3],.8)):seosu.stone(R.randrange(4),x,y,z-.06,R.uniform(0,6),(k,k*.8,k*.8),CA)
    rg=np.random.default_rng(446);pts=[]
    for a,c,y0,y1,z,m in((X0+.2,X1-.4,456.8,458.9,ZS[0],1500),(X0+.2,X1-.4,459.6,461.8,ZS[1],1500),(X0+.2,X1-.4,462.5,464.8,ZS[2],1500),(X0+.2,X1-.4,465.4,470,ZS[3],2600),(-44,X0-.4,460.1,463.2,ZS[0],1100)):p=np.c_[rg.uniform(a,c,m),rg.uniform(y0,y1,m)];pts.append(np.c_[p,np.full(m,z-.07)])
    p=np.c_[rg.uniform(-43,11,9000),rg.uniform(467,484,9000)];p=p[(p[:,0]<X1-.6)|(p[:,1]>470.4)];pts.append(np.c_[p,ground(p[:,0],p[:,1])-.04]);p=np.concatenate(pts);N.scatter('아미산 풀',p,rg.uniform(.7,1.7,len(p)),'풀',CA)
    # 이미 있던 큰 나무: 둔덕 위로 올리고, 꽃계단 한가운데 나무는 서쪽 둔덕으로 옮긴다
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.users_collection or not o.users_collection[0].name.startswith('16') or o.name.startswith(('박석','강녕전')):continue
        x,y=o.location.x,o.location.y
        if -45<x<15 and 454<y<488:
            if y<468.5 and X0-1<x<X1+1:o.location.x,o.location.y=-35.,474.5
            o.location.z=float(ground(np.array(o.location.x),np.array(o.location.y)))-.15 if o.location.y<486 else o.location.z
    for nm in('궁 안 활엽수','궁 안 소나무','궁 안 떨기나무','궁 안 꽃'):
        if nm not in bpy.data.objects:continue
        m=bpy.data.objects[nm].data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=(v[:,0]>-45.5)&(v[:,0]<13)&(v[:,1]>455)&(v[:,1]<487);v[k,2]=-60;m.vertices.foreach_set('co',v.ravel());m.update();print(nm,'뺌',int(k.sum()))
    well(-41.4,410.4);random.setstate(st);HY.finish([o.name for o in bpy.data.collections[CA].objects if o.name.startswith(('아미산 굴뚝','아미산 돌단')) or o.name=='강녕전 우물']);print('아미산 꽃',n)
