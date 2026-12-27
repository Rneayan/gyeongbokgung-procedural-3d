"""v13 경회루 지붕마루·섬·난간 짐승, 근정전 월대 짐승과 향로, 못가 앞쪽 꽃.
근거: 한국민족문화대백과 '경복궁 경회루'(난간 기둥의 십이지, 네모 섬에 흙을 쌓고 나무를 심음), 국가유산청 이미지(흰 지붕마루와 큰 장식기와).
추정·연출: 짐승이 앉은 자리, 섬 둔덕 높이와 소나무 수, 못가의 바위와 꽃."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
import lib,hyang as HY,gates as GT,geunjeong as GJ,nature as N,palace_real as Q,plan_real as R,seosu,kkot
from lib import B,mul,seq
from gates import CP
CG=HY.CG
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
def build():
    if '경회루 기와' in bpy.data.objects:return
    st=random.getstate();random.seed(1414);r=roof()+isles()+beasts();shore();random.setstate(st);HY.finish(r)
