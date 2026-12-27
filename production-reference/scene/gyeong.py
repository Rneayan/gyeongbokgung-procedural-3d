"""v14 2층 창살 문·계단·현판, v13 경회루 지붕마루·섬·난간 짐승, 근정전 월대 짐승과 향로, 못가 앞쪽 꽃.
근거: 한국민족문화대백과 '경복궁 경회루'(난간 기둥의 십이지, 네모 섬에 흙을 쌓고 나무를 심음), 국가유산청 이미지(흰 지붕마루와 큰 장식기와).
추정·연출: 짐승이 앉은 자리, 섬 둔덕 높이와 소나무 수, 못가의 바위와 꽃."""
import bpy,bmesh,math,random
from mathutils import Vector
import numpy as np
from math import sin,cos,pi,tau
import lib,hyang as HY,gates as GT,geunjeong as GJ,nature as N,palace_real as Q,plan_real as R,seosu,kkot
from lib import B,mul,seq,bar
from gates import CP,GRN,RED,S4
CG=HY.CG;O=(Q.KH['x'],Q.KH['y'],0)
def roof():
    for n in('경회루 지붕',):
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o,do_unlink=True)
    KX,KY=Q.KH['x'],Q.KH['y'];o=(KX,KY,0);t=B('경회루 기와','Blue tile',CG,o);b=B('경회루 양성바름','Dancheong',CG,o);dn,arc=lib.DENS,lib.ARC;lib.DENS=.62;lib.ARC=[(u*1.28,h*1.28) for u,h in arc]
    z,W,D,L,rise,lift=11.95,21.7,18.8,11.8,9.0,2.35;lib.roof(t,z,W,D,L,rise,17,14.15,True,lift,figs=0,G=.65,ridge=False);GJ.ridge(b,t,z,W,D,L,rise,lift,.65,z+rise,k=1.45,w=.62,h=.88,figs=9);lib.DENS,lib.ARC=dn,arc;return [t.done().name,b.done().name]
def isles():
    """네모 섬 둘: 장대석 위에 흙을 쌓고 소나무를 심는다"""
    W={i:p for i,t,p in R.W};g=B('경회루 섬 흙','grass_path_2',CG);rn=random.Random(88);rg=np.random.default_rng(88);P=[];pines=list(bpy.data.collections['원형 소나무'].objects);s=B('경회루 섬 장대석','Granite',CG);k=0
    for r,q in W['r4005465']:
        o=R.obb(q)
        if r!='inner' or o[2]>=20:continue
        x,y,w,d=o[:4];hw,hd=w/2-.45,d/2-.45;H=lambda a,b:1.02+1.75*np.clip(1-np.abs(a/hw)**2.2,0,1)**.7*np.clip(1-np.abs(b/hd)**2.2,0,1)**.7+.10*np.sin(a*1.7+k)*np.sin(b*1.9)
        n=22;A=np.linspace(-hw,hw,n+1);C=np.linspace(-hd,hd,n+1);Z=H(*np.meshgrid(A,C,indexing='ij'))
        for i in range(n):
            for j in range(n):g.mesh([(x+A[i+e],y+C[j+f],Z[i+e,j+f]) for e,f in((0,0),(1,0),(1,1),(0,1))],[(0,1,2,3)],mul('738c49',rn.uniform(.92,1.08)))
        c=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]
        for z0,z1,e in((.0,.45,.02),(.45,.86,-.0),(.86,1.10,-.05)):
            for a,b in zip(c,c[1:]+c[:1]):HY.stones(s,[a,b],z0,z1,.4,1.0,1.9,e-.04,.012,.012,False)
        T=[(-.42,-.30,1.15),(.30,.34,1.35),(.44,-.42,.92),(-.30,.50,.95),(.02,-.04,1.45)]
        for a,b,sc in T:
            a,b=a*hw+rn.uniform(-.5,.5),b*hd+rn.uniform(-.5,.5);o_=bpy.data.objects.new('섬 소나무',pines[rn.randrange(len(pines))].data);o_.location=(x+a,y+b,float(H(np.array(a),np.array(b)))-.12);o_.scale=(sc,)*3;o_.rotation_euler[2]=rn.uniform(0,tau);bpy.data.collections[CG].objects.link(o_)
        for i in range(13):
            t=tau*i/13+rn.uniform(-.2,.2);a,b=.80*hw*cos(t),.80*hd*sin(t);z=float(H(np.array(a),np.array(b)))-.10
            if i%4==0:seosu.stone(rn.randrange(4),x+a,y+b,z,rn.uniform(0,6),(.62,.5,.55),CG)
            else:kkot.bush(['철쭉','진달래','영산홍'][i%3],x+a,y+b,z,rn.uniform(.65,1.05),CG,rn)
        a=rg.uniform(-hw,hw,1500);b=rg.uniform(-hd,hd,1500);P.append(np.c_[x+a,y+b,H(a,b)-.03]);k+=1
    P=np.concatenate(P);N.scatter('경회루 섬 풀',P,rg.uniform(.7,1.7,len(P)),'풀',CG);g.done();return [s.done().name]
def beasts():
    """난간 기둥머리 짐승. 방위에 맞는 십이지를 앉힌다(북 쥐, 동 토끼, 남 말, 서 닭)"""
    Z=seosu.KIND
    def by(x,y,cx,cy):return Z[round(((math.atan2(x-cx,y-cy))%tau)/(tau/12))%12]   # 북쪽에서 시계 방향
    o=bpy.data.objects.get('월대 서수')
    if o:bpy.data.objects.remove(o,do_unlink=True)
    y=Q.GJ['y']
    for k,q in enumerate(Q.WD):
        w,y0,y1=q['w'],q['y0'],q['y1'];z=Q.H_WD*(k+1);x=w/2-.3;a0,a1=y0+.3,y1-.3
        L=[(-x,a0,-pi/4),(x,a0,pi/4),(-3.7,a0,0),(3.7,a0,0),(-x,a1,-pi*.75),(x,a1,pi*.75),(-1.7,a1,pi),(1.7,a1,pi)]+[(e*x,yy,e*pi/2) for e in(-1,1) for yy in(-16,-12.8,-1.6,1.6)]
        for px,py,ro in L:
            n='용' if k and px>x-1 and abs(py)<2 else '호랑이' if k and px<1-x and abs(py)<2 else '닭' if k and abs(px)<4 and py<0 else by(px,py,0,(y0+y1)/2);seosu.animal(n,px,y+py,z+1.04,ro,.78,CP)
    b=B('근정전 향로','Granite',CP)
    for e in(-1,1):b.box(e*16.6,y-12.2,3.06,1.9,1.9,.16,'cdc4b4');seosu.cauldron(b,e*16.6,y-12.2,3.13,1.08)
    KX,iy=Q.KH['x'],417.4;hx,hy=39.1/2-.4,46.5/2-.4;W={i:p for i,t,p in R.W};po=[q for r,q in W['r4005465'] if r=='outer'][0];X,_,w,*_=R.obb(po);x1=X+w/2
    L=[(KX+e*hx,iy+f*hy,math.atan2(e,-f)) for e in(-1,1) for f in(-1,1)]
    for yy in(-15,0,15):L+=[(KX+hx,iy+yy+f*1.7,pi/2) for f in(-1,1)]+[(x1,iy+yy+f*1.5,pi/2) for f in(-1,1)]
    L+=[(KX-hx,iy+v,-pi/2) for v in(-7.5,7.5)]+[(KX+v,iy-hy,0) for v in(-6.3,6.3)]
    for px,py,ro in L:seosu.animal(by(px,py,KX,iy),px,py,1.32+1.03,ro,.80,CG)
    return [b.done().name]
def shore():
    """경회루 서남쪽 못가 카메라 앞: 바위, 꽃, 풀"""
    rn=random.Random(17)
    G=lambda f,r:(-186+f*.777+r*.629,352+f*.629-r*.777)   # 33_경회루 카메라에서 앞으로 f, 오른쪽으로 r
    # 앞의 다섯 포기는 화면 앞 잔디밭, 나머지는 석축과 길 사이 잔디 띠에 둔다(포장길 위에는 심지 않는다)
    for k,f,r,s in(('철쭉',14.8,4.6,.95),('영산홍',15.2,6.6,.62),('들꽃',14.6,5.7,.55),('진달래',14.3,8.2,.72),('들꽃',15.6,3.4,.5),('진달래',19.2,5.0,.60),('영산홍',22.4,7.6,.55),('철쭉',26.6,11.0,.62),('진달래',32.,15.4,.66),('들꽃',29.,12.9,.5)):x,y=G(f,r);kkot.bush(k,x,y,-.02,s,CG,rn)
    for i,f,r,s in((0,14.4,7.4,.62),(1,14.9,3.6,.42),(2,20.6,6.1,.36),(3,15.0,8.9,.34)):x,y=G(f,r);seosu.stone(i,x,y,-.02,i*1.3,(s,s*.8,s*.9),CG)
    rg=np.random.default_rng(17);p=np.c_[rg.uniform(-185,-168,2600),rg.uniform(353,361.0,2600),np.full(2600,.02)];N.scatter('경회루 못가 풀',p,rg.uniform(.6,2.0,2600),'풀',CG)
SX,SA,SB=14.6,-13.55,-8.75   # 계단 가운데 x(좌우 대칭), 발치와 머리의 y(누각 가운데 기준)
HX,HA,HB=1.12,-11.9,-8.62    # 마루 구멍의 반폭과 앞뒤
def deck():
    """마루판과 우물천장에 계단 구멍 둘을 낸다: 옛 판과 천장 살을 지우고 구멍을 비켜 다시 깐다"""
    for n,f in(('경회루 누각',lambda c:all(abs(v.x)>17.4 and abs(v.y)>14.5 and 5.9<v.z<6.66 for v in c)),('경회루 난간',lambda c:all(5.88<v.z<6.012 for v in c))):
        me=bpy.data.objects[n].data;bm=bmesh.new();bm.from_mesh(me);D=[q for q in bm.faces if f([l.vert.co for l in q.loops])];print('지운 면',n,len(D));bmesh.ops.delete(bm,geom=D,context='FACES');bm.to_mesh(me);bm.free()
    b=B('경회루 마루','Dancheong',CG,O);inn=lambda x,y:abs(abs(x)-SX)<HX and HA<y<HB
    for z,h,W,D,c in((6.35,.5,35.4,29.7,'8b2f20'),(6.1,.2,34.9,29.2,lib.JADE)):
        b.box(0,(HA-D/2)/2,z,W,HA+D/2,h,c);b.box(0,(HB+D/2)/2,z,W,D/2-HB,h,c);y,d=(HA+HB)/2,HB-HA;b.box(0,y,z,2*(SX-HX),d,h,c)
        for e in(-1,1):w=W/2-SX-HX;b.box(e*(SX+HX+w/2),y,z,w,d,h,c)
    m,q=34,29
    for i in range(m+1):
        x=-17.4+34.8*i/m;c=GRN if i%2 else '237a60'
        for y0,y1 in(((-14.6,HA),(HB,14.6)) if abs(abs(x)-SX)<HX else ((-14.6,14.6),)):b.box(x,(y0+y1)/2,5.945,.13,y1-y0,.11,c)
    for j in range(q+1):
        y=-14.6+29.2*j/q
        for x0,x1 in(((-17.4,-SX-HX),(-SX+HX,SX-HX),(SX+HX,17.4)) if HA<y<HB else ((-17.4,17.4),)):b.box((x0+x1)/2,y,5.95,x1-x0,.13,.10,GRN)
    for i in range(m):
        for j in range(q):
            x,y=-17.4+34.8*(i+.5)/m,-14.6+29.2*(j+.5)/q
            if inn(x,y):continue
            for rr,c,z in((.30,'e9dcc4',5.992),(.23,'c8503a',5.985),(.12,'e6b45c',5.978)):b.mesh([(x+rr*cos(tau*k/8),y-rr*sin(tau*k/8),z) for k in range(8)],[tuple(range(8))],c)
    for e in(-1,1):   # 구멍 테두리와 마루 위 난간
        x=e*SX
        for s in(-1,1):b.box(x+s*(HX+.07),(HA+HB)/2,6.24,.14,HB-HA+.28,.78,'9b2f20');b.box(x,(HA if s<0 else HB)+s*.07,6.24,2*HX,.14,.78,'9b2f20')
        P=[(x-HX-.07,HB),(x-HX-.07,HA-.07),(x+HX+.07,HA-.07),(x+HX+.07,HB)]
        for (xa,ya),(xc,yc) in zip(P,P[1:]):
            for zz,w in((7.42,.10),(7.05,.06)):bar(b,(xa,ya,zz),(xc,yc,zz),w,w,RED)
            k=max(2,round(math.dist((xa,ya),(xc,yc))/1.1))
            for i in range(k+1):px,py=xa+(xc-xa)*i/k,ya+(yc-ya)*i/k;b.box(px,py,7.03,.11,.11,.86,RED);b.orb(px,py,7.52,.085,.085,.075,'d98a6a',8,5)
    return [b.done().name]
def stairs():
    """남쪽 양 끝 칸에서 북쪽으로 오르는 나무 계단 둘(국가유산청 이미지)"""
    b=B('경회루 계단','Dancheong',CG,O);s=B('경회루 계단 디딤돌','Granite',CG,O);n=18;z0,z1=1.52,6.60;W=1.86;dy,dz=(SB-SA)/n,(z1-z0)/n
    for e in(-1,1):
        x=e*SX;s.box(x,SA-.30,1.44,W+.75,1.0,.17,'d9cfbd')
        for i in range(n):
            y=SA+dy*(i+.5);z=z0+dz*(i+1);b.box(x,y-.02,z-.035,W,dy+.05,.075,mul('b5402a',random.uniform(.92,1.08)));b.box(x,y-dy/2+.03,z-.06-dz/2,W,.035,dz,'7a241a')
        g=Vector((0,SB-SA,z1-z0)).normalized()
        for f in(-1,1):
            X=x+f*(W/2+.07);A,C=Vector((X,SA-.10,z0+.02)),Vector((X,SB+.02,z1+.02));bar(b,A,C,.15,.46,'9b2f20');bar(b,A+Vector((f*.08,0,0)),C+Vector((f*.08,0,0)),.02,.20,'b8432c');q=Vector((0,0,1.0));bar(b,A+q-g*.12,C+q+g*.05,.105,.10,'a8432e');bar(b,A+q*.62,C+q*.62,.06,.07,GRN)
            for i in range(6):p=A.lerp(C,(i+.12)/5.25);b.beam(p+Vector((0,0,.10)),p+Vector((0,0,1.03)),.055,RED,8);b.orb(p.x,p.y,p.z+1.12,.085,.085,.085,'e0a184',8,5)
    return [b.done().name,s.done().name]
def doors():
    """2층 안쪽 기둥 줄을 두른 들어열개 창살 문. 다섯 칸 × 세 칸"""
    b=B('경회루 분합문','Dancheong',CG,O);K=Q.KH;ex,ey=K['ex'][1:7],K['ey'][1:5];Z=6.60;H=3.46;w,d=ex[-1]-ex[0],ey[-1]-ey[0];cx,cy=(ex[0]+ex[-1])/2,(ey[0]+ey[-1])/2
    b.box(cx,cy,Z+.10,w+.9,d+.9,.20,'8a4a32');b.box(cx,cy,Z+.215,w+.96,d+.96,.05,'b5623f');b.box(cx,cy,Z+4.55,w-.3,d-.3,.10,'1c6a5c');LAT='c6ecd3'
    for f,E,o in((S4[0],ex,-ey[0]),(S4[1],ey,ex[-1]),(S4[2],[-v for v in ex[::-1]],ey[-1]),(S4[3],[-v for v in ey[::-1]],-ex[0])):
        for a,c in zip(E,E[1:]):
            u=(a+c)/2;W=c-a-.56;z=Z+.24;t=z+.14+H
            f.bz(b,u,o,z,z+.14,W,.24,RED)
            for z0,z1,dp,co in((t,t+.13,.24,RED),(t+.13,t+.47,.30,lib.JADE),(t+.47,t+.52,.34,'ebb864'),(t+.52,t+.92,.32,'a63a28')):f.bz(b,u,o,z0,z1,W+.3,dp,co)
            lib.dan(b,f.p(a+.24,o+.165),f.p(c-.24,o+.165),t+.30,.31)
            for e in(-1,1):f.bz(b,u+e*(W/2-.05),o,z,t+.05,.10,.20,'9c3322')
            n=4;lw=(W-.20)/n
            for i in range(n):
                x0=u-W/2+.10+lw*i+.008;w_=lw-.016;lo,hi=z+.14,t;fw=.085
                f.bx(b,x0+w_/2,o-.03,(lo+hi)/2,w_-.04,.02,hi-lo-.04,'f3d9a0')
                for x in(x0+fw/2,x0+w_-fw/2):f.bz(b,x,o+.03,lo,hi,fw,.10,GRN)
                for zz in(lo+fw/2,hi-fw/2):f.bx(b,x0+w_/2,o+.03,zz,w_-2*fw,.096,fw,GRN)
                iw=w_-2*fw;m=max(3,round(iw/.17))
                for k in range(1,m):f.bz(b,x0+fw+iw*k/m,o+.012,lo+fw,hi-fw,.050,.045,LAT)
                h=hi-lo-2*fw
                for g in(.10,.5,.90):   # 띠살: 위·가운데·아래에 가로살을 모은다
                    for j in range(5 if g==.5 else 4):f.bx(b,x0+w_/2,o+.018,lo+fw+h*g+(j-(2 if g==.5 else 1.5))*.115,iw,.045,.046,LAT)
                if i in(1,2):q=f.p(x0+(w_-fw/2 if i==1 else fw/2),o+.10,lo+1.15);b.orb(*q,.045,.045,.06,'2a2622',7,4)
    r=[b.done().name];r.append(GT.sign('경회루 현판',CG,'樓會慶',14.15+1.15,10.98,3.5,1.18,1.0,tilt=.28,y0=O[1],x0=O[0]));return r
def build():
    if '경회루 기와' in bpy.data.objects:return
    st=random.getstate();random.seed(1414);r=roof()+isles()+beasts();shore();r+=deck()+stairs()+doors();random.setstate(st);HY.finish(r)
