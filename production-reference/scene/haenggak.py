"""v14 행각 천장: 기둥 줄을 가로지르는 들보와 기둥머리의 덩굴 받침.
모양 근거: 국가유산청 국가유산 디지털 서비스의 경복궁 행각 이미지(칸마다 걸린 굵은 초록 들보, 양 끝의 꽃과 물결 띠, 물결 테두리를 두른 덩굴 조각 받침).
추정·연출: 들보 굵기와 받침 크기는 실제보다 크게, 무늬는 단순하게 새로 그렸다."""
import bpy,math,random
from math import pi,tau
from mathutils import Vector,Matrix
import lib,hyang as HY,palace_real as Q,texmat
from lib import B,mul,bar,plate,Z_
CN='16   행각 들보  /  Beams';HEAD=.40;U=random.uniform
BH,BW,ZB=.53,.31,3.05   # 들보 높이, 두께, 밑면 높이(행각 바닥 .75 위)
X,S,N=53.6,200.0,Q.GJ['y']+39.6
RUNS=[(-X,S,-11,S),(11,S,X,S),(-X,S,-X,N),(X,S,X,N),(-X,N,-5.6,N),(5.6,N,X,N),(-X,114,-11,114),(11,114,X,114),(-X,114,-X,S-5),(X,114,X,S-5)]   # palace_real.court()의 행각 줄과 같다
def sheet():
    m=bpy.data.materials.get('보 머리초')
    if m:return m
    m=bpy.data.materials['단청 머리초'].copy();m.name='보 머리초'
    for t in m.node_tree.nodes:
        if t.bl_idname=='ShaderNodeTexImage' and '머리초' in t.image.name:t.image=bpy.data.images.load(str(texmat.D/'보 머리초.png'),check_existing=True)
    return m
def curl(b,x,z,r,th,w,c,turn,e):
    """양쪽 옆면에 도드라진 매끈한 소용돌이"""
    n=30
    for f in(-1,1):b.line([Vector((x+e*r*(1-.92*i/n)*math.cos(turn*tau*i/n),f*th/2,z+r*(1-.92*i/n)*math.sin(turn*tau*i/n))) for i in range(n+1)],w,c,4)
def bracket(L=.86,H=.60):
    """덩굴 받침 한 짝: 기둥에 붙는 쪽이 길게 내려오고 물결 테두리를 두른다. x=들보 방향, z=0이 들보 밑"""
    b=B('덩굴 받침','Dancheong',CN);P=[(0,.02),(L,.02),(L+.015,-.035)];n=8
    base=lambda t:(L*(1-t)**1.12+.05*t,-(.05+(H-.05)*t**1.55))
    for i in range(n):   # 볼록한 물결 여덟
        (x0,z0),(x1,z1)=base(i/n),base((i+1)/n);dx,dz=x1-x0,z1-z0;l=math.hypot(dx,dz);nx,nz=-dz/l,dx/l
        if nx<0:nx,nz=-nx,-nz
        for k in range(1,9):s=k/8;h=l*.30*math.sin(pi*s);P.append((x0+dx*s+nx*h,z0+dz*s-abs(nz)*h))
    P.append((0,-H-.02));o=Vector((0,0,0));d=Vector((1,0,0))
    plate(b,o,d,P,.085,'f3bd94','eeb08a');plate(b,o,d,[(max(.0,x*.945-.004),z*.915 if z<0 else z-.012) for x,z in P],.104,'1b5546','1b5546')
    for x,z,r,e,tn in((.185,-.185,.120,1,1.8),(.445,-.110,.080,1,1.7),(.115,-.415,.075,-1,1.6),(.655,-.062,.048,1,1.5),(.305,-.300,.055,-1,1.5)):
        curl(b,x,z,r,.106,.0175,'74d6b2',tn,e);curl(b,x,z,r*.97,.132,.0060,'d9f5e2',tn,e)
    return b.done()
def build():
    if '행각 들보' in bpy.data.objects:return
    st=random.getstate();random.seed(1616);b=B('행각 들보','Dancheong',CN);T=[];br=bracket();G=[];hw,z=2.9,.75;zc=z+ZB+BH/2
    def quad(p,q,u0,u1,h):v=Z_(h/2);T.append(([p-v,q-v,q+v,p+v],[(u0,0),(u1,0),(u1,1),(u0,1)]))
    for x0,y0,x1,y1 in RUNS:
        a,c=Vector((x0,y0,0)),Vector((x1,y1,0));t=c-a;L=t.length;t.normalize();q=Vector((t.y,-t.x,0));n=round(L/4.0)
        for i in range(n+1):
            m=a+t*(L*i/n)
            for e in(-1,0):   # 가운데 기둥 줄을 사이에 두고 두 토막
                A,C=m+q*(e*hw+.15),m+q*((e+1)*hw-.15);A.z=C.z=zc;l=(C-A).length;co=mul('2f8a6c',U(.92,1.06));bar(b,A,C,BW,BH,co)
                for w,h_,cc in((.20,.022,'f0dcb8'),(.13,.034,'b8432c')):bar(b,A-Z_(BH/2+h_/2-.004),C-Z_(BH/2+h_/2-.004),w,h_,cc)
                g=BH*1.6
                for s in(-1,1):
                    o=t*s*(BW/2+.006);p0,p1=A+o+q*.04,C+o-q*.04
                    for p,r,u0,u1 in((p0,p0+q*g,0,HEAD),(p0+q*g,p1-q*g,HEAD+.02,.98),(p1-q*g,p1,HEAD,0)):quad(p,r,u0,u1,BH-.01)
                for p,dr in((m+q*(e*hw+.17),q),(m+q*((e+1)*hw-.17),-q)):G.append((p+Z_(z+ZB),dr,1.))
            for e in(-1,0,1):   # 기둥 줄 방향(창방 밑)
                for sg in(-1,1):
                    if 0<=i+sg<=n:G.append((m+q*(e*hw)+t*sg*.17+Z_(z+ZB-.012),t*sg,.84))
    c=bpy.data.collections[CN];r=[b.done().name,br.name]
    tm=bpy.data.meshes.new('행각 들보 머리초');tm.from_pydata([tuple(p) for f,_ in T for p in f],[],[tuple(range(i*4,i*4+4)) for i in range(len(T))]);tm.uv_layers.new(name='UV').data.foreach_set('uv',[x for _,u in T for p in u for x in p]);tm.materials.append(sheet());c.objects.link(bpy.data.objects.new(tm.name,tm))
    HY.finish(r)
    for i,(p,d,k) in enumerate(G):   # 같은 모양을 나눠 쓴다
        o=br if i==0 else bpy.data.objects.new('덩굴 받침',br.data);o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z')@Matrix.Scale(k,4)
        if i:c.objects.link(o)
    random.setstate(st);print('행각 들보',len(T)//6,'받침',len(G),'면',len(br.data.polygons))
