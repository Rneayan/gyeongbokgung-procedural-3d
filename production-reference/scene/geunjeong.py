"""v13 근정전을 다시 만든다. 월대와 기단은 그대로 두고 몸채와 지붕만 바꾼다.
모양 근거: 국가유산청 국가유산 디지털 서비스의 경복궁 이미지(2층 칸마다 줄지은 초록 창, 빈틈없이 겹친 공포, 앞으로 숙은 큰 현판, 흰 양성바름 지붕마루와 취두·용두·잡상).
과장(도깨비풍): 공포는 수를 줄이고 1.4배로 굵게, 처마는 더 길고 더 들리게, 기와 골은 굵고 성기게, 지붕 짐승은 1.5배."""
import bpy,math,random
from math import sin,cos,pi,tau
from mathutils import Vector
import lib,gates as GT,hyang as HY,palace_real as Q
from lib import B,mul,seq,plate,bar,Z_
from gates import RED,DRED,GRN,DGRN,TEAL,ORG,CRM,YANG,TL,TD,CP,S4,sides
U=random.uniform;NAMES=('근정전 전각','근정전 전각 머리초','근정전 지붕','현판 殿政勤','현판 글자 殿政勤')
def doors(b,f,E,o,z,h,r):
    """아래층: 솟을빗살 꽃살문과 교창"""
    lib.SOSEUL=True
    for a,c in zip(E,E[1:]):
        P=lambda u,oo:tuple(f.p(u,o+oo).xy)
        def bx(u,oo,zz,w,d,hh,co):f.bx(b,u,o+oo,zz,w,d,hh,co)
        lib.doorset(b,P,bx,(a+c)/2,z,c-a-2*r,h)
    lib.SOSEUL=False
def build():
    if '근정전 목조' in bpy.data.objects:return
    for n in NAMES:
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o,do_unlink=True)
    st=random.getstate();random.seed(1313);dn=lib.DENS;arc=lib.ARC;lib.DENS=.62;lib.ARC=[(u*1.28,h*1.28) for u,h in arc]
    G=Q.GJ;y=G['y'];z=2*Q.H_WD+.55;X,Y=G['ex'],G['ey'];wx,dy=X[-1],Y[-1];ux,ud=G['ux'],G['ud'];o=(0,y,0)
    b=B('근정전 목조','Dancheong',CP,o);s=B('근정전 초석','Granite',CP,o);t=B('근정전 기와','Blue tile',CP,o)
    # 아래층
    k1=1.42;h=4.72;pb=.30;e1=z+h+pb+1.17*k1+.24;W1,D1,l1=20.9,15.4,1.55;rise1=2.95
    b.box(0,0,z+h*.5,2*wx-1.0,2*dy-1.0,h,'4a2019');zp=GT.storey(b,s,z,X,Y,h,.44,k1,.62,pb,1.78)
    for f,E,oo in sides(X,Y):doors(b,f,E,oo,z,h-.66,.44)
    b.box(0,0,zp+1.0,2*wx-.4,2*dy-.4,.08,'2a5f50')
    lx,ly=ux+.12,ud+.12;lib.roof(t,e1,W1,D1,lx,rise1,wx,dy,False,l1,figs=0,E=ly,inn=.62*k1);GT.ridges(b,t,GT.ptf(e1,W1,D1,lx,rise1,l1,ly),1.,w=.52,h=.74,figs=7,k=1.45)
    top=e1+rise1;zw=top+.12
    for f,E,oo in sides([-ux,ux],[-ud,ud]):   # 위층 밑을 두른 흰 회벽과 기와 띠
        L=E[-1]-E[0];f.bz(b,0,oo+.12,top-.35,zw+.16,L+.6,.40,YANG);f.bz(t,0,oo+.13,zw+.16,zw+.24,L+.68,.48,TL)
    # 위층: 창이 줄지은 띠
    b.box(0,0,(e1+top)/2+.6,2*ux-.6,2*ud-.6,rise1+2.6,'3c1812');z2=zw+.26;h2=2.24;k2=1.36;pb2=.28
    X2=[-ux,-9.0,-3.42,3.42,9.0,ux];Y2=[-ud,-4.6,0,4.6,ud];zp2=GT.storey(b,None,z2,X2,Y2,h2,.34,k2,.56,pb2,1.72)
    for f,E,oo in sides(X2,Y2):GT.panels(b,f,E,oo,z2+.12,z2+h2-.52,1.36,p=.215,q_=.062,cl='b4e6c8')
    e2=zp2+1.17*k2+.24;W2,D2,L,l2=19.8,14.5,11.4,2.15;rise2=8.2;zr=e2+rise2
    lib.roof(t,e2,W2,D2,L,rise2,ux,ud,True,l2,figs=0,G=.65,ridge=False,inn=.62*k2)
    ridge(b,t,e2,W2,D2,L,rise2,l2,.65,zr)
    r=[q.done().name for q in(b,s,t)]
    r.append(GT.sign('근정전 현판',CP,'殿政勤',ud+1.75,zp2+.30,4.7,1.75,1.52,tilt=.30,y0=y))
    lib.DENS=dn;lib.ARC=arc;random.setstate(st);HY.finish(r);print('근정전',{n:len(bpy.data.objects[n].data.polygons) for n in r},'처마',round(e1,2),round(e2,2),'용마루',round(zr,2))
def ridge(b,t,base,W,D,L,rise,lift,G,zr,k=1.45,w=.62,h=.86,figs=9):
    """팔작지붕 마루: 추녀마루(합각 밑까지), 내림마루(합각 옆), 용마루. 셋 다 흰 양성바름"""
    def pt(f,s,u):return Vector((s*(W+(L-W)*min(1,u/G)),f*D*(1-u),base+rise*(.32*u+.68*u*u)+lift*(1-.76*u)))
    for f in(-1,1):
        for s in(-1,1):
            ps=[pt(f,s,u) for u in seq(16,.04,G)];hs=[h*(1.12-.22*min(1,i/6)) for i in range(17)];at,Lg=GT.yang(b,t,ps,w,hs,'c4bcaa',rows=False);d=ps[0]-ps[4];d.z=0;d.normalize();x=.24
            for i in range(figs):GT.japsang(t,at(x),d,i,k);x+=.44*k
            GT.yongdu(t,at(min(Lg-.6,x+.35)),d,1.12*k)
            # 내림마루: 합각 끝에서 용마루까지
            qs=[Vector((s*(L+.02),p.y,p.z)) for p in(pt(f,s,u) for u in seq(12,G-.012,.985))];at2,L2=GT.yang(b,t,qs,w*.92,h*.86,TL,rows=False);d2=Vector((0,f,0));GT.yongdu(t,at2(.35),d2,1.25*k)
    ps=[Vector((x*(L+.30),0,zr-.10+.62*abs(x)**3.)) for x in seq(28,-1,1)];GT.yang(b,t,ps,w*1.18,h*1.18,TL)
    for s in(-1,1):GT.chwidu(t,Vector((s*(L+.30),0,zr+.48)),Vector((s,0,0)),1.55*k)
