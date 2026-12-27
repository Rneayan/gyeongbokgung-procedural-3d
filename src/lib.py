"""공용 도형 도구. 단위 m, +Y 북쪽, Z 위. v01/v02 build.py의 기와·단청 방식을 치수 인자로 일반화했다."""
import bpy, random, math
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector, Matrix
random.seed(1223)
U=random.uniform
def rgb(h):
    if not isinstance(h,str): return tuple(h[:3])
    return tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in bytes.fromhex(h))
def mul(c,a): return tuple(v*a for v in rgb(c))
def mix(a,b,f): return tuple(x*(1-f)+y*f for x,y in zip(rgb(a),rgb(b)))
STONE='c9c5ba';TILE='2f3950';RED='b8331f';JADE='14806f';GOLD='ebb864';DARK='1a2632';IV='efe0c2';GREEN='428968';GABLE='8e3323';COBALT='245a8c'
GABLE_KIND='널'   # v13: '꽃담'이면 합각을 살구색 회벽과 벽돌 무늬로
WHT='e6e0d4'   # 양성바름과 막새의 흰 회. texmat이 회벽 재질로 넘긴다
DETAIL=False   # v06: True면 반원 기와, 머리초 그림, 매끈한 기둥
DENS=1.   # 기와 골 수 배율(v07은 더 굵고 성기게)
V10=False  # v10: 겹처마·막새·앙서 공포·띠살과 솟을빗살 창호
SOSEUL=False  # 근정전 솟을빗살문과 교창
ARC=[(-.085,0),(-.066,.055),(0,.092),(.066,.055),(.085,0)]
def arc(b,p0,p1,ax,c):
    b.mesh([p+ax*u+Vector((0,0,h)) for p in(p0,p1) for u,h in ARC],[(k,k+1,k+6,k+5) for k in range(4)],c)
def dan(b,a,c,z,h,o=(0,0)):
    """창방 앞면에 머리초 그림 세 조각(끝머리·가운데·끝머리)"""
    a,c=Vector((a[0]+o[0],a[1]+o[1],z)),Vector((c[0]+o[0],c[1]+o[1],z));L=(c-a).length;t=(c-a)/L;e=min(4.4*h,L/2);v=Vector((0,0,h/2))
    for p,q,u0,u1 in((a,a+t*e,0,.5),(a+t*e,c-t*e,.52,.98),(c-t*e,c,.5,0)):
        if (q-p).length>.02:b.T.append(([p-v,q-v,q+v,p+v],[(u0,0),(u1,0),(u1,1),(u0,1)]))
class B:
    """한 오브젝트로 묶이는 메시. 면마다 색을 갖는다."""
    def __init__(s,name,mat,coll,origin=(0,0,0),rot=0,smooth=False,bevel=0):
        s.name,s.mat,s.coll,s.smooth,s.bevel=name,mat,coll,smooth,bevel
        s.M=Matrix.Translation(origin)@Matrix.Rotation(rot,4,'Z'); s.V=[];s.F=[];s.C=[];s.T=[]
    def mesh(s,v,f,c):
        k=len(s.V); s.V.extend(tuple(p) for p in v); s.F.extend(tuple(k+j for j in t) for t in f); s.C.extend([rgb(c)]*len(f))
    def face(s,v,c): s.mesh(v,[tuple(range(len(v)))],c)
    def box(s,x,y,z,w,d,h,c,rot=0):
        ca,sa=cos(rot),sin(rot)
        vs=[(x+ca*u-sa*v,y+sa*u+ca*v,z+k) for k in (-h/2,h/2) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
        s.mesh(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    def beam(s,a,b,r,c,n=6,r2=None):
        a,b=Vector(a),Vector(b);t=(b-a).normalized()
        u=t.cross(Vector((0,0,1) if abs(t.z)<.9 else (1,0,0))).normalized();v=t.cross(u);r2=r if r2 is None else r2
        ring=[cos(tau*i/n+pi/n)*u+sin(tau*i/n+pi/n)*v for i in range(n)]
        vs=[tuple(p+R*d) for p,R in [(a,r),(b,r2)] for d in ring]
        s.mesh(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],c)
    def orb(s,x,y,z,w,d,h,c,n=8,m=5):
        vs=[(x,y,z-h)];fs=[]
        for j in range(1,m):
            v=pi*(j/m-.5)
            for i in range(n):
                t=tau*(i+.35*(j%2))/n; vs.append((x+w*cos(v)*cos(t),y+d*cos(v)*sin(t),z+h*sin(v)))
        end=len(vs);vs.append((x,y,z+h))
        for i in range(n):
            a=1+i;b=1+(i+1)%n;fs.append((0,b,a))
            for j in range(m-2): fs+=[(a,b,b+n,a+n)];a+=n;b+=n
            fs.append((a,b,end))
        s.mesh(vs,fs,c)
    def line(s,ps,r,c,n=6):
        for a,b in zip(ps,ps[1:]): s.beam(a,b,r,c,n)
    def done(s):
        me=bpy.data.meshes.new(s.name);me.from_pydata(s.V,[],s.F);me.update()
        col=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
        buf=[]
        for c,f in zip(s.C,s.F): buf.extend((*c,1)*len(f))
        col.data.foreach_set('color',buf);me.color_attributes.active_color=col
        me.materials.append(bpy.data.materials[s.mat] if isinstance(s.mat,str) else s.mat)
        if DETAIL and not s.smooth and s.mat in('Dancheong','Blue tile') and '동네' not in s.name:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=.9)
        if s.T:
            tm=bpy.data.meshes.new(s.name+' 머리초');tm.from_pydata([tuple(p) for q,_ in s.T for p in q],[],[tuple(range(i*4,i*4+4)) for i in range(len(s.T))]);uv=tm.uv_layers.new(name='UV');uv.data.foreach_set('uv',[x for _,u in s.T for p in u for x in p]);tm.materials.append(bpy.data.materials['단청 머리초']);to=bpy.data.objects.new(tm.name,tm);to.matrix_world=s.M;s.extra=to
        if s.smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        ob=bpy.data.objects.new(s.name,me);ob.matrix_world=s.M
        c=bpy.data.collections.get(s.coll)
        if not c: c=bpy.data.collections.new(s.coll);bpy.context.scene.collection.children.link(c)
        c.objects.link(ob)
        if s.T:c.objects.link(s.extra)
        if s.bevel:
            b=ob.modifiers.new('모서리 빛','BEVEL');b.width=s.bevel;b.segments=2;b.limit_method='ANGLE';b.harden_normals=True
        return ob
def plate(b,o,d,poly,th,c,ce):
    """d 방향과 높이로 그린 옆모습을 th 두께로 판다. ce=테두리 색(목록이면 번갈아)"""
    d=d.normalized();s=Vector((d.y,-d.x,0))*th/2;n=len(poly);ar=sum(a[0]*q[1]-q[0]*a[1] for a,q in zip(poly,poly[1:]+poly[:1]))
    if ar<0:poly=poly[::-1]
    V=[o+d*x+Vector((0,0,z))+e for e in(s,-s) for x,z in poly];k=len(b.V);b.V.extend(tuple(v) for v in V);b.F.append(tuple(k+i for i in range(n)));b.C.append(rgb(c));b.F.append(tuple(k+2*n-1-i for i in range(n)));b.C.append(rgb(c))
    for i in range(n):j=(i+1)%n;b.F.append((k+i,k+n+i,k+n+j,k+j));b.C.append(rgb(ce if isinstance(ce,str) else ce[i%len(ce)]))
def bar(b,p,q,w,h,c,up=Vector((0,0,1))):
    """네모 각재"""
    p,q=Vector(p),Vector(q);t=(q-p).normalized();s=t.cross(up).normalized()*w/2;v=s.cross(t).normalized()*h/2;V=[e+f for e in(p,q) for f in(-s-v,s-v,s+v,-s+v)];b.mesh(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],c)
TONG=[(0,0),(0,.17),(.52,.17),(.68,.23),(.82,.36),(.90,.50),(.97,.48),(.98,.34),(.90,.17),(.78,.05),(.62,-.02),(.42,-.03),(.30,-.08),(.12,-.10),(0,-.11)]   # 위로 말린 앙서
EDGE=['d67a45','f0dcb8','d67a45','c4552f','f0dcb8']
Z_=lambda z:Vector((0,0,z))
def eave2(b,p,q,r0,r1,o,ov,i,pit):
    """v10 처마: 막새, 연함, 이매기, 네모 부연, 초매기, 둥근 서까래, 개판. p-q는 기와 끝, r은 벽 위"""
    r0,r1=r0+Z_(.25),r1+Z_(.25);dbl=ov>1.05;d1=min(1.0,ov*.36);k=min(1.,max(.72,pit/.42));m=(p+q)/2;R=ARC[-1][0]*.98
    for lo,hi,co,n in((0,.09,'1b2b35',.03),(.09,.15,'e8cd9e',.05),(.15,.25,'b84d29',.06)):b.face([p-o*n-Z_(lo),q-o*n-Z_(lo),q-o*n-Z_(hi),p-o*n-Z_(hi)],co)
    c=mul('4b5b70',U(.8,1.1));b.beam(p-o*.04+Z_(.025),p+o*.05+Z_(.012),R,c,12);b.beam(p+o*.05+Z_(.012),p+o*.06+Z_(.01),R*.80,WHT,12);b.beam(p+o*.055+Z_(.01),p+o*.075+Z_(.008),R*.34,c,8)   # 수막새
    t=(q-p);w=t.length*.8;plate(b,m+o*.02,t,[(w*(x-.5),.05-.05*(1-(2*x-1)**2)) for x in(0,.25,.5,.75,1)]+[(w*(x-.5),-.05-.075*(1-(2*x-1)**2)**.6) for x in(1,.75,.5,.25,0)],.035,mul('3b475a',U(.85,1.1)),'28313f')   # 암막새
    if dbl:
        b.face([p-o*.05-Z_(.25),q-o*.05-Z_(.25),q-o*(d1+.1)-Z_(.345),p-o*(d1+.1)-Z_(.345)],'2c6b58')
        A,C=p-o*(d1+.3)-Z_(.405),p-o*.10-Z_(.318);d=C-A
        for x0,x1,co in((0,.70,GREEN),(.70,.76,IV),(.76,.90,'cf6a38'),(.90,1.,'2b7f9a')):bar(b,A+d*x0,A+d*x1,.12*k,.125*k,co)
        e=d.normalized();bar(b,C,C+e*.01,.105*k,.11*k,IV);bar(b,C+e*.008,C+e*.018,.055*k,.06*k,'c8432b' if i%2 else '2a6fa0')
        for lo,hi,co,n in((.345,.375,IV,-.02),(.375,.45,'b84d29',.0)):b.face([p-o*(d1+n)-Z_(lo),q-o*(d1+n)-Z_(lo),q-o*(d1+n)-Z_(hi),p-o*(d1+n)-Z_(hi)],co)   # 초매기
        h0=p-o*(d1+.03)-Z_(.45+.088*k)
    else:d1=.0;h0=p-o*.16-Z_(.25+.088*k)
    zt=.45 if dbl else .25;b.face([p-o*(d1+.05)-Z_(zt),q-o*(d1+.05)-Z_(zt),r1,r0],'2a6552')
    r=.088*k;A=r0-Z_(r);d=h0-A;L=max(.3,d.length)
    f=1-.36/L if L>.7 else .5;b.beam(A,A+d*f,r,GREEN,8)
    for x0,x1,co in((0,.12,IV),(.12,.5,'cf6a38'),(.5,.62,IV),(.62,1.,'2c8272')):b.beam(A+d*(f+(1-f)*x0),A+d*(f+(1-f)*x1),r*1.01,co,8)
    e=d.normalized();b.beam(h0,h0+e*.012,r*.93,'ecd3a8',10);b.beam(h0+e*.01,h0+e*.02,r*.62,'c8432b',8);b.beam(h0+e*.018,h0+e*.03,r*.26,'f0dcb8',6)
def corner2(b,p,r0,big):
    """추녀, 사래, 토수"""
    d=p-r0;d.z=0;L=d.length;d.normalize();s=1. if big else .75;A=r0+Z_(-.02);C=p-d*min(1.35,L*.36)-Z_(.62);bar(b,A,C,.26*s,.32*s,GREEN);bar(b,A-Z_(.17*s),C-Z_(.17*s),.265*s,.03,'cf6a38');n=(C-A).normalized();bar(b,C,C+n*.02,.23*s,.28*s,IV);bar(b,C+n*.018,C+n*.03,.13*s,.16*s,'c8432b')
    A,C=A.lerp(C,.62)+Z_(.28*s),p-d*.12-Z_(.36);bar(b,A,C,.22*s,.24*s,'2f9474');bar(b,A-Z_(.13*s),C-Z_(.13*s),.225*s,.025,'cf6a38');n=(C-A).normalized();t=Vector((-d.y,d.x,0))   # 토수: 사래 끝에 끼운 장식기와
    b.beam(C-n*.05,C+n*.16*s,.17*s,'3a4558',8,.15*s);b.orb(*(C+n*.24*s),.13*s,.13*s,.12*s,'465467',8,5);b.orb(*(C+n*.38*s-Z_(.03)),.09*s,.09*s,.06*s,'3a4558',8,4);[b.beam(C+n*.16*s+t*e*.08*s+Z_(.1*s),C+n*.02*s+t*e*.13*s+Z_(.26*s),.03*s,'5d6877',5,.01) for e in(-1,1)]
def gable(b,a,c,d,f):
    """합각: 세로 널, 쫄대, 박공 띠, 가운데 꽃무늬"""
    o=Vector((f,0,0))*.05;L=(c-a).length;n=max(4,round(L/.42));H=(d-(a+c)/2).length
    if GABLE_KIND=='꽃담':flowerwall(b,a,c,d,f,n);return
    for i in range(1,n):
        t=i/n;q=a.lerp(c,t);e=a.lerp(d,2*t) if t<.5 else c.lerp(d,2-2*t)
        if (e-q).length>.25:bar(b,q+o,q.lerp(e,.97)+o,.07,.07,mul('6e2417',U(.85,1.15)),Vector((0,1,0)))
    for s,k,co in((.10,.20,'2c8272'),(.19,.06,IV),(.24,.07,'cf6a38')):
        m=(a+c+d)/3
        for p,q in((a,d),(c,d),(a,c)):p,q=p.lerp(m,s),q.lerp(m,s);bar(b,p+o*1.8,q+o*1.8,k*min(1,L/7),.05,co,o)
    m=(a+c)/2*.62+d*.38;r=min(.62,L*.055)
    for i in range(8):t=tau*i/8;e=(d-(a+c)/2).normalized();y=(c-a).normalized();q=m+o*2.2+(y*cos(t)+e*sin(t))*r;b.orb(*q,.06*r/.4,r*.42,r*.42,'e6c08a',6,4)
    b.orb(*(m+o*2.4),.1*r/.4,r*.5,r*.5,'c8503a',8,4)
def flowerwall(b,a,c,d,f,n):
    """침전 합각: 살구색 회벽, 아래 벽돌 띠, 가운데 길상 글자 무늬판, 둘레 박공"""
    for i in range(1,n):   # 널 합각과 난수 쓰임을 맞춰 뒤따르는 배치를 그대로 둔다
        t=i/n;q=a.lerp(c,t);e=a.lerp(d,2*t) if t<.5 else c.lerp(d,2-2*t)
        if (e-q).length>.25:U(.85,1.15)
    o=Vector((f,0,0))*.05;L=(c-a).length;m0=(a+c)/2;y=(c-a).normalized();z=(d-m0);H=z.length;z.normalize();P=lambda u,v,k=1.:m0+y*u+z*v+o*k;up=Vector((0,1,0))
    b.mesh([P(-L/2,0,.4),P(L/2,0,.4),P(0,H,.4)],[(0,1,2) if f>0 else (0,2,1)],'eaa98c')
    for j in range(2):   # 벽돌 띠
        w=L*(1-(.30+.09*j)/1.)*.86;k=max(4,round(w/.42));v=H*.115+j*min(.17,H*.055)
        for i in range(k):bar(b,P(-w/2+w*(i+.08+.0)/k,v,1.6),P(-w/2+w*(i+.92)/k,v,1.6),min(.12,H*.04),.05,mul('8f9097' if (i+j)%3 else 'c9694a',.95+.1*((i*7+j)%3)/2),o)
    q=min(.34*H,.17*L);cy=.40*H;g=q/7   # 글자 무늬판
    b.mesh([P(-q*.62,cy-q*.62,1.5),P(q*.62,cy-q*.62,1.5),P(q*.62,cy+q*.62,1.5),P(-q*.62,cy+q*.62,1.5)],[(0,1,2,3) if f>0 else (0,3,2,1)],'f3e9d6')
    S=[((-3,3),(3,3)),((-3,1),(3,1)),((-3,-1),(3,-1)),((-3,-3),(3,-3)),((0,3),(0,-3)),((-3,3),(-3,1)),((3,3),(3,1)),((-3,-1),(-3,-3)),((3,-1),(3,-3)),((-1.5,1),(-1.5,-1)),((1.5,1),(1.5,-1)),((-4.2,-4.2),(4.2,-4.2)),((-4.2,4.2),(4.2,4.2)),((-4.2,-4.2),(-4.2,4.2)),((4.2,-4.2),(4.2,4.2))]
    for (u0,v0),(u1,v1) in S:bar(b,P(u0*g,cy+v0*g,2.),P(u1*g,cy+v1*g,2.),g*.62,.04,'c25a3c',o)
    for e in(-1,1):   # 양옆 꽃
        for i in range(6):t=tau*i/6;b.orb(*P(e*q*1.05+q*.13*cos(t),cy*.72+q*.13*sin(t),1.8),.03,q*.075,q*.075,'d9724a',6,4)
        b.orb(*P(e*q*1.05,cy*.72,2.2),.03,q*.07,q*.07,'f3dca0',6,4)
    for s,k,co in((.10,.20,'2c8272'),(.19,.06,IV),(.24,.07,'cf6a38')):
        m=(a+c+d)/3
        for p,r in((a,d),(c,d),(a,c)):p,r=p.lerp(m,s),r.lerp(m,s);bar(b,p+o*1.8,r+o*1.8,k*min(1,L/7),.05,co,o)
def lime(b,ps,w,h,cap=True):
    """양성: 흰 회를 두껍게 바른 마루와 위를 덮은 수키와"""
    n=len(ps);V=[]
    for i,p in enumerate(ps):t=ps[min(i+1,n-1)]-ps[max(i-1,0)];t.z=0;t.normalize();s=Vector((t.y,-t.x,0));V+=[p+s*e*w/2+Z_(v) for e,v in((1,-.12),(-1,-.12),(-.9,h),(.9,h))]
    b.mesh(V,[(i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k) for i in range(n-1) for k in range(4)]+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)],WHT)
    if cap:b.line([p+Z_(h+.01) for p in ps],w*.40,'4b5b70',8)
def clip(x0,z0,dx,dz,w,h):
    """직선을 사각형 안으로 자른다"""
    a,c=-1e9,1e9
    for p,d,lim in((x0,dx,w),(z0,dz,h)):
        if abs(d)<1e-9:
            if not 0<=p<=lim:return
            continue
        t0,t1=sorted(((0-p)/d,(lim-p)/d));a=max(a,t0);c=min(c,t1)
    if c-a>.03:return (x0+dx*a,z0+dz*a),(x0+dx*c,z0+dz*c)
def seq(n,a=0,b=1): return [a+(b-a)*i/n for i in range(n+1)]
def roof(b,base,W,D,L,rise,wx,dy,upper,lift=1.0,dens=6.0,figs=7,E=0,ridge=True,G=None,inn=0.):
    """팔작/하층 지붕. G=합각 시작 비율(실측 정면도 0.65, 1이면 우진각). W,D 처마 반폭·반깊이, L 용마루 반길이, wx,dy 벽 반폭·반깊이. inn=서까래가 벽 쪽으로 올라가는 높이(v11 두 문)."""
    def pt(f,t,u,side):
        z=base+rise*(.32*u+.68*u*u)+lift*(abs(t)**3.5)*(1-.76*u); w=W+(L-W)*(min(1,u/G) if G else u); d=D+(E-D)*u
        if side: return (f*w,t*d,z)
        return (t*w,f*d,z)
    ks=min(1.3,max(.55,W/13))   # 마루와 장식기와 크기
    for side in (False,True):
        for f in (-1,1):
            n=int((D if side else W)*dens*DENS); top=(G or .62) if side and upper else (1 if upper or E else .86)
            for i in range(n):
                a=-1+2*i/n;c2=a+2/n; c=mul(TILE,U(.82,1.28))
                path=lambda t,u:pt(f,t,u,side)
                for j in range(7):
                    u=top*j/7;v=u+top/7; vs=[path(a,u),path(c2,u),path(c2,v),path(a,v)]
                    if (f>0 and not side) or (f<0 and side): vs.reverse()
                    b.face(vs,mul(c,1-.09*(j%2)))
                    p0=Vector(path(a,u));p1=Vector(path(a,v)); ax=Vector((0,1,0) if side else (1,0,0))
                    if DETAIL:(arc(b,p0+Vector((0,0,.022)),p1,ax,mul('4b5b70',U(.72,1.08))) if V10 else arc(b,p0,p1,ax,mul('4b5b70',.9)));continue
                    for e in (-1,1):
                        lip=ax*.075*e;h=Vector((0,0,.09)); b.face([p0+lip,p1+lip,p1+h,p0+h],mul('4b5b70',1 if e==1 else .78))
                p=Vector(path(a,0));q=Vector(path(c2,0))
                if DETAIL and V10:
                    if side:r0=Vector((f*wx,p.y*dy/D,base-.55+inn));r1=Vector((f*wx,q.y*dy/D,base-.55+inn))
                    else:r0=Vector((p.x*wx/W,f*dy,base-.55+inn));r1=Vector((q.x*wx/W,f*dy,base-.55+inn))
                    o=(p-r0);o.z=0;ov=o.length;o.normalize();eave2(b,p,q,r0,r1,o,ov,i,(q-p).length);continue
                for lo,hi,co in [(0,.13,'1b2b35'),(.13,.21,'e8cd9e'),(.21,.33,'b84d29'),(.33,.47,'2c8272')]:
                    v=Vector((0,0,lo));w=Vector((0,0,hi)); b.face([p-v,q-v,q-w,p-w],co)
                e=Vector((0,0,.45))
                if side: r0=Vector((f*wx,p.y*dy/D,base-.55));r1=Vector((f*wx,q.y*dy/D,base-.55))
                else: r0=Vector((p.x*wx/W,f*dy,base-.55));r1=Vector((q.x*wx/W,f*dy,base-.55))
                b.face([p-e,q-e,r1,r0],mul(JADE,.9))
                o=(p-r0);o.z=0;o.normalize();h0=p-Vector((0,0,.6))-o*.12;b.beam(h0,r0-Vector((0,0,.12)),.1,'8f3423' if i%2 else GREEN,8)
                b.beam(h0+o*.0,h0+o*.03,.108,IV,8);b.beam(h0+o*.03,h0+o*.045,.06,['d0482c','2a6fa0','2c8272'][i%3],8)
                b.orb(p.x,p.y,p.z,.11,.11,.11,'3d4d62',6,3)
            if side and upper and top<1:
                a=pt(f,-1,top,True);c=pt(f,1,top,True);d=(f*L,0,base+rise); b.face([a,c,d] if f>0 else [a,d,c],GABLE if GABLE_KIND=='널' else 'eaa98c')
                if DETAIL and V10:gable(b,Vector(a),Vector(c),Vector(d),f)
                for s in (-1,1):
                    qs=[Vector(pt(f,s,t,True)) for t in seq(7,top,1)];(lime(b,qs,.42*ks,.44*ks),ear(b,qs[0]+Z_(.40*ks),Vector((0,s,0)),.62*ks)) if DETAIL and V10 else b.line(qs,.16,IV)
            if not side:
                for s in (-1,1):
                    ps=[Vector(pt(f,s,t,False))+Vector((0,0,.15)) for t in seq(12,0,top)]
                    if DETAIL and V10:corner2(b,Vector(pt(f,s,0,False)),Vector((s*wx,f*dy,base-.32+inn)),W-wx>2)
                    if DETAIL and V10 and upper:lime(b,ps,.40*ks,.34*ks)
                    else:b.line(ps,.17,IV if upper else '56616c',7); b.line([p+Vector((0,0,.17)) for p in ps],.11,TILE,6)
                    for j in range(1,figs+1):
                        x,y,z=pt(f,s,.02+j*.04,False); b.beam((x,y,z+.25),(x+.06*s,y+.05*f,z+.62),.12,DARK,6,.08); b.orb(x+.08*s,y+.08*f,z+.64,.13,.13,.1,'242c37',6,4)
                    b.beam(ps[0],ps[0]+Vector((.2*s,f*.25,.55)),.17,'28394b',6,.05)
    if upper and ridge and DETAIL and V10:
        lime(b,[Vector((t*(L+.25),0,base+rise+.36*abs(t)**3)) for t in seq(18,-1,1)],.50*ks,.62*ks)
        for s in(-1,1):ear(b,Vector((s*(L+.25),0,base+rise+.34)),Vector((s,0,0)),1.25*ks,True)
    elif upper and ridge:
        for dh,r,co in [(0,.28,TILE),(.29,.24,IV),(.55,.24,IV),(.8,.16,TILE)]:
            b.line([(t*(L+.4),0,base+rise+dh+.3*t**4) for t in seq(18,-1,1)],r,co,8)
        for s in (-1,1):
            b.beam((s*(L+.2),0,base+rise+.3),(s*(L+.7),0,base+rise+1.7),.38,DARK,8,.2); b.orb(s*(L+.55),0,base+rise+1.4,.42,.33,.38,TILE)
def ear(b,p,d,k,big=False):
    """마루 끝 장식기와: 취두(big) 또는 용두"""
    from gates import CH,YD
    plate(b,p,d,[(x*k,z*k) for x,z in(CH if big else YD)],.34*k,'333e4d','4a5668');s=Vector((d.y,-d.x,0))
    for e in(-1,1):b.orb(*(p+s*e*.18*k+d*(-.20 if big else .28)*k+Z_((.56 if big else .36)*k)),.06*k,.06*k,.06*k,'8d97a3',7,4)
def doorset(b,P,bx,u,z,w,H):
    """v10 창호: 하인방, 문선, 분합문(띠살 또는 솟을빗살), 궁판, 교창"""
    P3=lambda a,o,zz:Vector((*P(a,o),zz));FR,BR='2f7f62','2f9c7c';paper='f3d9a0';bx(u,-.1,z+H/2,w,.10,H,'5a1d15');bx(u,.02,z+.09,w,.2,.18,'9c3020')
    top=z+H-.06;tr=.62 if SOSEUL else 0
    for e in(-1,1):bx(u+e*(w/2-.05),.01,z+H/2,.10,.17,H,'a33323')
    bx(u,.02,top,w,.18,.14,'9c3020')
    if tr:bx(u,.02,top-tr,w,.18,.13,'9c3020')
    def lat(x0,z0,W,hh,kind):
        bx(x0+W/2,-.03,z0+hh/2,W,.02,hh,paper)
        if kind=='띠살':
            m=max(4,round(W/.105));[bx(x0+W*i/m,.0,z0+hh/2,.024,.05,hh,BR) for i in range(1,m)]
            for c in(.0,.5,1.):
                for i in range(5):
                    zz=z0+hh*c+(i-2)*.075+(.2 if c==0 else -.2 if c==1 else 0);bx(x0+W/2,.004,zz,W,.05,.022,BR)
        else:   # 솟을빗살: 세로살과 두 방향 빗살이 한 점에서 만난다
            g=.21;dz=g/math.sqrt(3)*2;n=max(2,round(W/g));g=W/n;dz=g*2/math.sqrt(3)
            [bx(x0+g*i,.0,z0+hh/2,.026,.05,hh,BR) for i in range(1,n)]
            for sg in(-1,1):
                k0=-int(W/math.sqrt(3)/dz)-2
                for k in range(k0,int((hh+W/math.sqrt(3))/dz)+3):
                    q=clip(0,k*dz,1,sg/math.sqrt(3),W,hh)
                    if q:(a,za),(c,zc)=q;bar(b,P3(x0+a,.0,z0+za),P3(x0+c,.0,z0+zc),.05,.026,BR)
    n=4 if w>2.6 else 2;iw=w-.2;lw=iw/n;zt=top-tr-.07;zb=z+.18
    for k in range(n):
        x=u-iw/2+lw*k;W=lw-.012;fw=.075;lo=zb+.72
        for e in(fw/2,W-fw/2):bx(x+e,.035,(zb+zt)/2,fw,.10,zt-zb,FR)
        for zz in(zb+fw/2,lo-fw/2,zt-fw/2):bx(x+W/2,.035,zz,W-2*fw,.096,fw,FR)
        pz=(zb+lo)/2;pw=W-2*fw;ph=lo-zb-2*fw;bx(x+W/2,.0,pz,pw,.05,ph,'256b55');bx(x+W/2,.02,pz,pw-.09,.045,ph-.09,'3a9a80');bx(x+W/2,.034,pz,pw-.16,.03,ph-.16,'2a7a62')
        if SOSEUL:
            c=P3(x+W/2,.055,pz);t=(P3(u+1,0,0)-P3(u,0,0));no=(P3(u,1,0)-P3(u,0,0));R=min(pw*.3,ph*.36)
            def el(q,ax,ay,co,k,N=8):b.mesh([q+no*k]+[q+ax*cos(tau*j/N)+ay*sin(tau*j/N) for j in range(N)],[(0,1+j,1+(j+1)%N) for j in range(N)],co)
            for i in range(8):v=t*cos(tau*i/8)+Z_(sin(tau*i/8));y=t*-sin(tau*i/8)+Z_(cos(tau*i/8));el(c+v*R*.62,v*R*.36,y*R*.24,'f0dcc0' if i%2 else 'e9b89a',.016)
            el(c+no*.004,t*R*.34,Z_(R*.34),'c8503a',.024);el(c+no*.02,t*R*.13,Z_(R*.13),'ecc061',.012)
        lat(x+fw,lo,pw,zt-fw-lo,'솟을' if SOSEUL else '띠살')
        if k%2:
            q=P3(x+.035,.10,lo+.25);b.orb(*q,.035,.035,.05,'2a2622',6,4)
    if tr:
        for k in range(n):x=u-iw/2+lw*k;W=lw-.012;[bx(x+e,.035,top-tr/2,.06,.09,tr-.14,FR) for e in(.03,W-.03)];lat(x+.06,top-tr+.065,W-.12,tr-.135,'솟을')
def hall(b,z,wx,dy,h,bx,by,doors='lattice',r=.32,ex=None,ey=None):
    """기둥·창호·공포를 갖춘 한 층. bx,by 칸 수."""
    if doors not in('open','rail'):
        b.box(0,0,z+h*.48,wx*2-.5,dy*2-.5,h*.96,'4a2019')
    def bracket(x,y,nx,ny):
        for k in range(3):
            col=[JADE,'277060','448a68'][k];o=.23+k*.24;tx,ty=abs(ny),abs(nx)
            b.box(x+nx*o,y+ny*o,z+h-.5+k*.26,tx*(.3+k*.16)+ty*(.6+k*.24),ty*(.3+k*.16)+tx*(.6+k*.24),.2,col)
            b.box(x+nx*(o+.33+k*.12),y+ny*(o+.33+k*.12),z+h-.5+k*.26,tx*.24+ty*.06,ty*.24+tx*.06,.13,[GOLD,COBALT,RED][k])
        if DETAIL and V10:
            N=3 if r>.36 else 2;d=Vector((nx,ny,0))
            for k in range(N):plate(b,Vector((x+nx*.12,y+ny*.12,z+h-.66+k*.25)),d,[(X*(.62+k*.27)*(1 if r>.25 else .85),Y*.8) for X,Y in TONG],.13,[GREEN,'237a60','2f9474'][k],EDGE)
            return
        b.beam((x,y,z+h-.7),(x+nx*1.2,y+ny*1.2,z+h+.2),.12,GREEN,6); b.beam((x+nx*1.2,y+ny*1.2,z+h+.17),(x+nx*1.29,y+ny*1.29,z+h+.17),.12,IV,8)
    for axis in (0,1):
        n=bx if axis==0 else by; hw,hd=(wx,dy) if axis==0 else (dy,wx); ed=(ex if axis==0 else ey) or [-hw+2*hw*j/n for j in range(n+1)]
        for f in (-1,1):
            P=lambda u,o:(u,f*(hd+o)) if axis==0 else (f*(hd+o),u)
            def bx_(u,o,zz,w,d,hh,c):
                x,y=P(u,o); b.box(x,y,zz,w if axis==0 else d,d if axis==0 else w,hh,c)
            for j in range(n+1):
                x,y=P(ed[j],0)
                sq=doors=='rail' and V10;b.beam((x,y,z),(x,y,z+h),r*(1.2 if sq else 1),RED,4 if sq else 14,r*(1.04 if sq else .86))   # 경회루 바깥기둥은 네모
                if not sq:b.beam((x,y,z-.02),(x,y,z+.2),r*1.45,IV,14,r*1.2)
                for dh,rr,col in [(h-1.0,r*1.03,GREEN),(h-.84,r*1.04,'d0683a'),(h-.68,r*1.1,JADE)]: b.beam((x,y,z+dh),(x,y,z+dh+.15),rr,col,14)
            for j in range(n):
                cw=ed[j+1]-ed[j];u=(ed[j]+ed[j+1])/2;w=cw-2*r;H=h-1.15
                if doors=='lattice' and DETAIL and V10:doorset(b,P,bx_,u,z,w,H)
                elif doors=='lattice':
                    bx_(u,-.1,z+H/2,w,.12,H,'7d2318')
                    leaves=4 if w>2.6 else 2
                    for k in range(leaves):
                        cx=u-w/2+w*(k+.5)/leaves;lw=w/leaves-.08
                        bx_(cx,0,z+.42,lw,.1,.62,'1c7365'); bx_(cx,.06,z+.42,lw*.7,.04,.34,'d9a55a')
                        lo=z+.85;hi=z+H-.12
                        bx_(cx,-.02,(lo+hi)/2,lw,.05,hi-lo,'f3d9a0')
                        for e in (-1,1): bx_(cx+e*lw/2,.05,z+H/2,.09,.1,H,'9e3222')
                        for e in (lo,hi): bx_(cx,.05,e,lw,.1,.09,'9e3222')
                        m=max(3,int(lw/.17));q=max(4,int((hi-lo)/.2))
                        for i in range(1,m): bx_(cx-lw/2+lw*i/m,.03,(lo+hi)/2,.032,.05,hi-lo,'2d7a69')
                        for i in range(1,q):
                            bx_(cx,.035,lo+(hi-lo)*i/q,lw,.05,.032,'2d7a69')
                            if i%2 and axis==0:
                                for a in range(1,m,2): x,y=P(cx-lw/2+lw*a/m,.07); b.orb(x,y,lo+(hi-lo)*i/q,.045,.03,.045,'e2583b',6,3)
                elif doors=='wall':
                    bx_(u,-.05,z+H/2,w,.15,H,'a53121')
                    for k in range(9): bx_(u-w*.45+k*w/10+w*.05,.04,z+H/2,.06,.06,H,'c4543a')
                    bx_(u,.08,z+H*.8,w,.08,.09,GOLD)
                elif doors=='rail' and V10:pass   # 난간·낙양각은 hyang.gyeonghoe()가 만든다
                elif doors=='rail':
                    bx_(u,0,z+.95,w,.13,.13,RED); bx_(u,0,z+.35,w,.09,.09,RED)
                    for k in range(8): bx_(u-w/2+w*(k+.5)/8,0,z+.62,.07,.07,.6,'1c7365')
                    bx_(u,0,z+h-1.35,w,.06,.5,'2d7a69')
                elif doors=='open':
                    if axis==1: bx_(u,-.05,z+H/2,w,.15,H,'a53121')
                if DETAIL:dan(b,P(u-cw/2,.215),P(u+cw/2,.215),z+h-.62,.31)
                # 창방·평방 단청
                for zz,c,hh,dd in [(h-.62,JADE,.3,.42),(h-.44,GOLD,.05,.46),(h-.26,'a63a28',.3,.55),(h-.08,'277259',.13,.65)]:
                    bx_(u,0,z+zz,cw,dd,hh,c)
                for e in (-1,1) if not DETAIL else ():
                    for m,cc in enumerate(('e9e0c8','c43a26','e9b04a','2a5f95','e9e0c8','2c8272')): bx_(u+e*(cw/2-r-.05-m*.075),.018*(6-m)/6+.0,z+h-.62,.07,.44,.285,cc)
                    cx=u+e*(cw/2-r-.62)
                    for m in range(5):
                        a=pi*(m-2)/5;x,y=P(cx-e*.13*cos(a),.225);b.orb(x,y,z+h-.62+.105*sin(a),.06,.035,.045,['d2452c','f0c063'][m%2],8,4)
                    x,y=P(cx,.23);b.orb(x,y,z+h-.62,.065,.045,.075,'f3ead2',10,5)
                for k in range(5) if not DETAIL else ():
                    x,y=P(u-w/2+w*(k+.5)/5,.24); b.orb(x,y,z+h-.62,.1,.1,.1,['f0c063','d2452c','e9e0c8'][k%3],8,4)
                bn=max(2,round(w/1.0))
                for k in range(bn):
                    x,y=P(u-cw/2+cw*(k+.5)/bn,.1); bracket(x,y,0 if axis==0 else f,f if axis==0 else 0)
def longroof(b,x0,y0,x1,y1,hw,base,rise,sp=.36,plain=False):
    a,c=Vector((x0,y0,0)),Vector((x1,y1,0));t=(c-a);L=t.length;t.normalize();s=Vector((t.y,-t.x,0));n=max(2,int(L/sp))
    prof=[(1,0),(.62,.24),(.3,.58),(0,1)]
    P=lambda i,e,k:a+t*(L*i/n)+s*(e*hw*prof[k][0])+Vector((0,0,base+rise*prof[k][1]))
    v10=DETAIL and V10 and not plain and hw>1.2
    for e in (-1,1):
        for i in range(n):
            c0=mul(TILE,U(.84,1.26))
            if v10:
                p,q=P(i,e,0),P(i+1,e,0);o=s*e;k=min(1.05,hw*.42);eave2(b,p,q,p-o*k-Z_(.40),q-o*k-Z_(.40),o,1.0,i,(q-p).length)
            for k in range(3):
                q=[P(i,e,k),P(i+1,e,k),P(i+1,e,k+1),P(i,e,k+1)]
                if e<0:q.reverse()
                b.face(q,c0)
                if DETAIL:(arc(b,P(i,e,k)+Z_(.02 if v10 else 0),P(i,e,k+1),t,mul('4b5b70',U(.75,1.05) if v10 else .9)));continue
                for g in (-1,1):
                    l=t*.075*g;h=Vector((0,0,.085)); b.face([P(i,e,k)+l,P(i,e,k+1)+l,P(i,e,k+1)+h,P(i,e,k)+h],mul('4b5b70',1 if g==1 else .78))
        for lo,hh,co in [(-.05,.1,'2b3036'),(-.16,.14,'d9d2c3')] if plain else [] if v10 else [(-.07,.14,'1b2b35'),(-.2,.13,'b84d29'),(-.36,.2,'2c8272')]:
            m=(P(0,e,0)+P(n,e,0))/2; ang=__import__('math').atan2(t.y,t.x); b.box(m.x,m.y,m.z+lo,L,.12,hh,co,ang)
    m=(a+c)/2;ang=__import__('math').atan2(t.y,t.x)
    b.box(m.x,m.y,base+rise+.12,L,.42,.42,TILE,ang);b.box(m.x,m.y,base+rise+(.38 if v10 else .3),L+.1,.34 if v10 else .32,.34 if v10 else .18,WHT if v10 else IV,ang);b.box(m.x,m.y,base+rise+(.60 if v10 else .46),L+.2,.4,.12 if v10 else .16,TILE,ang)
    for z,w in [(-.2 if plain else -.12 if v10 else -.32,hw*(1.25 if v10 else 1.7))]: b.box(m.x,m.y,base+z,L,w,.1,'cfc8b8' if plain else mul(JADE,.8),ang)
