"""공용 도형 도구. 단위 m, +Y 북쪽, Z 위. v01/v02 build.py의 기와·단청 방식을 치수 인자로 일반화했다."""
import bpy, random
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
DETAIL=False   # v06: True면 반원 기와, 머리초 그림, 매끈한 기둥
DENS=1.   # 기와 골 수 배율(v07은 더 굵고 성기게)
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
def seq(n,a=0,b=1): return [a+(b-a)*i/n for i in range(n+1)]
def roof(b,base,W,D,L,rise,wx,dy,upper,lift=1.0,dens=6.0,figs=7,E=0,ridge=True,G=None):
    """팔작/하층 지붕. G=합각 시작 비율(실측 정면도 0.65, 1이면 우진각). W,D 처마 반폭·반깊이, L 용마루 반길이, wx,dy 벽 반폭·반깊이."""
    def pt(f,t,u,side):
        z=base+rise*(.32*u+.68*u*u)+lift*(abs(t)**3.5)*(1-.76*u); w=W+(L-W)*(min(1,u/G) if G else u); d=D+(E-D)*u
        if side: return (f*w,t*d,z)
        return (t*w,f*d,z)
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
                    if DETAIL:arc(b,p0,p1,ax,mul('4b5b70',.9));continue
                    for e in (-1,1):
                        lip=ax*.075*e;h=Vector((0,0,.09)); b.face([p0+lip,p1+lip,p1+h,p0+h],mul('4b5b70',1 if e==1 else .78))
                p=Vector(path(a,0));q=Vector(path(c2,0))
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
                a=pt(f,-1,top,True);c=pt(f,1,top,True);d=(f*L,0,base+rise); b.face([a,c,d] if f>0 else [a,d,c],GABLE)
                for s in (-1,1): b.line([pt(f,s,t,True) for t in seq(7,top,1)],.16,IV)
            if not side:
                for s in (-1,1):
                    ps=[Vector(pt(f,s,t,False))+Vector((0,0,.15)) for t in seq(12,0,top)]
                    b.line(ps,.17,IV if upper else '56616c',7); b.line([p+Vector((0,0,.17)) for p in ps],.11,TILE,6)
                    for j in range(1,figs+1):
                        x,y,z=pt(f,s,.02+j*.04,False); b.beam((x,y,z+.25),(x+.06*s,y+.05*f,z+.62),.12,DARK,6,.08); b.orb(x+.08*s,y+.08*f,z+.64,.13,.13,.1,'242c37',6,4)
                    b.beam(ps[0],ps[0]+Vector((.2*s,f*.25,.55)),.17,'28394b',6,.05)
    if upper and ridge:
        for dh,r,co in [(0,.28,TILE),(.29,.24,IV),(.55,.24,IV),(.8,.16,TILE)]:
            b.line([(t*(L+.4),0,base+rise+dh+.3*t**4) for t in seq(18,-1,1)],r,co,8)
        for s in (-1,1):
            b.beam((s*(L+.2),0,base+rise+.3),(s*(L+.7),0,base+rise+1.7),.38,DARK,8,.2); b.orb(s*(L+.55),0,base+rise+1.4,.42,.33,.38,TILE)
def hall(b,z,wx,dy,h,bx,by,doors='lattice',r=.32,ex=None,ey=None):
    """기둥·창호·공포를 갖춘 한 층. bx,by 칸 수."""
    if doors not in('open','rail'):
        b.box(0,0,z+h*.48,wx*2-.5,dy*2-.5,h*.96,'4a2019')
    def bracket(x,y,nx,ny):
        for k in range(3):
            col=[JADE,'277060','448a68'][k];o=.23+k*.24;tx,ty=abs(ny),abs(nx)
            b.box(x+nx*o,y+ny*o,z+h-.5+k*.26,tx*(.3+k*.16)+ty*(.6+k*.24),ty*(.3+k*.16)+tx*(.6+k*.24),.2,col)
            b.box(x+nx*(o+.33+k*.12),y+ny*(o+.33+k*.12),z+h-.5+k*.26,tx*.24+ty*.06,ty*.24+tx*.06,.13,[GOLD,COBALT,RED][k])
        b.beam((x,y,z+h-.7),(x+nx*1.2,y+ny*1.2,z+h+.2),.12,GREEN,6); b.beam((x+nx*1.2,y+ny*1.2,z+h+.17),(x+nx*1.29,y+ny*1.29,z+h+.17),.12,IV,8)
    for axis in (0,1):
        n=bx if axis==0 else by; hw,hd=(wx,dy) if axis==0 else (dy,wx); ed=(ex if axis==0 else ey) or [-hw+2*hw*j/n for j in range(n+1)]
        for f in (-1,1):
            P=lambda u,o:(u,f*(hd+o)) if axis==0 else (f*(hd+o),u)
            def bx_(u,o,zz,w,d,hh,c):
                x,y=P(u,o); b.box(x,y,zz,w if axis==0 else d,d if axis==0 else w,hh,c)
            for j in range(n+1):
                x,y=P(ed[j],0)
                b.beam((x,y,z),(x,y,z+h),r,RED,14,r*.86)
                b.beam((x,y,z-.02),(x,y,z+.2),r*1.45,IV,14,r*1.2)
                for dh,rr,col in [(h-1.0,r*1.03,GREEN),(h-.84,r*1.04,'d0683a'),(h-.68,r*1.1,JADE)]: b.beam((x,y,z+dh),(x,y,z+dh+.15),rr,col,14)
            for j in range(n):
                cw=ed[j+1]-ed[j];u=(ed[j]+ed[j+1])/2;w=cw-2*r;H=h-1.15
                if doors=='lattice':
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
    for e in (-1,1):
        for i in range(n):
            c0=mul(TILE,U(.84,1.26))
            for k in range(3):
                q=[P(i,e,k),P(i+1,e,k),P(i+1,e,k+1),P(i,e,k+1)]
                if e<0:q.reverse()
                b.face(q,c0)
                if DETAIL:arc(b,P(i,e,k),P(i,e,k+1),t,mul('4b5b70',.9));continue
                for g in (-1,1):
                    l=t*.075*g;h=Vector((0,0,.085)); b.face([P(i,e,k)+l,P(i,e,k+1)+l,P(i,e,k+1)+h,P(i,e,k)+h],mul('4b5b70',1 if g==1 else .78))
        for lo,hh,co in [(-.05,.1,'2b3036'),(-.16,.14,'d9d2c3')] if plain else [(-.07,.14,'1b2b35'),(-.2,.13,'b84d29'),(-.36,.2,'2c8272')]:
            m=(P(0,e,0)+P(n,e,0))/2; ang=__import__('math').atan2(t.y,t.x); b.box(m.x,m.y,m.z+lo,L,.12,hh,co,ang)
    m=(a+c)/2;ang=__import__('math').atan2(t.y,t.x)
    b.box(m.x,m.y,base+rise+.12,L,.42,.42,TILE,ang);b.box(m.x,m.y,base+rise+.3,L+.1,.32,.18,IV,ang);b.box(m.x,m.y,base+rise+.46,L+.2,.4,.16,TILE,ang)
    for z,w in [(-.2 if plain else -.32,hw*1.7)]: b.box(m.x,m.y,base+z,L,w,.1,'cfc8b8' if plain else mul(JADE,.8),ang)
