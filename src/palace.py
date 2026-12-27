"""경복궁 안쪽: 흥례문·근정문·행각·근정전·품계석·경회루. 남북 중심축 x=0."""
from lib import *
CP='10   경복궁 안뜰  /  Palace';CG='11   경회루  /  Pavilion';CB='12   북촌 골목  /  Alley'
import lib
DETAILED=lambda:lib.DETAIL
Y_HR=100;Y_GJM=186;Y_GJ=262
def railing(s,pts,z,gap=2.6,h=1.0,animals=()):
    """돌난간: 연봉 기둥, 팔각 돌란대, 연잎 모양 동자기둥(v13에서 돌란대까지 받치게 고침)"""
    for (x0,y0),(x1,y1) in zip(pts[::2],pts[1::2]):
        a,c=Vector((x0,y0,z)),Vector((x1,y1,z));L=(c-a).length;n=max(1,round(L/gap));an=math.atan2(y1-y0,x1-x0)
        for i in range(n+1):
            p=a.lerp(c,i/n);q=mul(STONE,U(.94,1.08));s.box(p.x,p.y,z+h*.50,.30,.30,h*1.0,q,an);s.box(p.x,p.y,z+h*1.03,.36,.36,.08,q,an)
            s.beam((p.x,p.y,z+h*1.07),(p.x,p.y,z+h*1.15),.10,STONE,12,.17);s.orb(p.x,p.y,z+h*1.27,.185,.185,.16,IV,14,8);s.beam((p.x,p.y,z+h*1.38),(p.x,p.y,z+h*1.52),.085,STONE,10,.012)
        s.beam(a+Vector((0,0,h*.86)),c+Vector((0,0,h*.86)),.13,IV,8)
        for i in range(n):
            p=a.lerp(c,(i+.5)/n);q=mul(STONE,.96+.02*((i*7)%5));s.box(p.x,p.y,z+.10,.36,.30,.20,q,an);s.beam((p.x,p.y,z+.20),(p.x,p.y,z+h*.40),.13,q,12,.085);s.beam((p.x,p.y,z+h*.40),(p.x,p.y,z+h*.50),.085,q,12,.105)
            s.beam((p.x,p.y,z+h*.50),(p.x,p.y,z+h*.66),.10,IV,12,.23);s.beam((p.x,p.y,z+h*.66),(p.x,p.y,z+h*.74),.23,IV,12,.17)
def beast(b,x,y,z,k,rot):
    ca,sa=cos(rot),sin(rot)
    def e(u,v,w,a,d,h,c='bdb5a5'): b.orb(x+k*(ca*u-sa*v),y+k*(sa*u+ca*v),z+k*w,a*k,d*k,h*k,c,12,8)
    e(0,.1,.42,.26,.36,.34);e(0,-.12,.66,.24,.24,.3);e(0,-.26,.98,.25,.24,.23);e(0,-.46,.92,.16,.12,.1)
    for s in (-1,1): e(.13*s,-.28,.2,.09,.1,.24);e(.15*s,-.36,.05,.11,.15,.07);e(.2*s,-.18,1.15,.07,.06,.11);e(.1*s,-.45,1.06,.045,.04,.045,'4d463d')
def terrace(s,cx,cy,w,d,z0,h,front=4.4,side=True):
    n=int(w/2.2)
    s.box(cx,cy,z0+h*.42,w-.24,d-.24,h*.84,mul(STONE,.88))
    for zz,o,c in [(.09,.12,IV),(h*.9,.16,IV)]: s.box(cx,cy,z0+zz,w+o,d+o,.2,c)
    for k in range(n):
        for f in (-1,1): s.box(cx-w/2+w*(k+.5)/n,cy+f*(d/2-.1),z0+h*.48,w/n-.04,.12,h*.66,mul(STONE,U(.9,1.08)))
    for k in range(int(d/2.2)):
        m=int(d/2.2)
        for f in (-1,1): s.box(cx+f*(w/2-.1),cy-d/2+d*(k+.5)/m,z0+h*.48,.12,d/m-.04,h*.66,mul(STONE,U(.9,1.08)))
    # 바닥 전돌
    q=1.5
    for i in range(int(w/q)):
        for j in range(int(d/q)): s.box(cx-w/2+(i+.5)*w/int(w/q),cy-d/2+(j+.5)*d/int(d/q),z0+h,w/int(w/q)-.03,d/int(d/q)-.03,.06,mul('bdb4a6',U(.9,1.09)))
def stair(s,cx,yf,z0,h,w,sgn=-1,n=8,rot=0):
    st=h/n
    for i in range(n): s.box(cx,yf+sgn*(i+.5)*.34,z0+(h-(i+1)*st)/2+st*0,w,.36,max(.05,h-(i+1)*st+.001)+st*.0,mul(IV,U(.88,1.0)))
    for e in (-1,1):
        s.mesh([(cx+e*(w/2+.18)+o,yf+sgn*a,z) for o in (-.17,.17) for a,z in [(0,z0),(0,z0+h+.12),(n*.34+.15,z0)]],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2)],mul(STONE,1.03))
        s.orb(cx+e*(w/2+.18),yf+sgn*(n*.34+.1),z0+.28,.26,.3,.3,STONE,10,6)
def gate(cx,y,wx,dy,name,h1=5.2,h2=2.8,hanja=None):
    s=B(name+' 기단','Granite',CP,(cx,y,0));terrace(s,0,0,wx*2+5,dy*2+5,0,1.1)
    for f in (-1,1): 
        for x in (-wx*.66,0,wx*.66): stair(s,x,f*(dy+2.5),0,1.1,3.6,f,5)
    s.done()
    b=B(name+' 문루','Dancheong',CP,(cx,y,0))
    hall(b,1.1,wx,dy,h1,3,2,'open',.36)
    for x in (-wx*.667,0,wx*.667):
        for e in (-1,1):  # 열린 문짝
            b.box(x+e*(wx/3-.42),.9,1.1+2.05,.12,1.8,4.1,'8e2a1c')
            for k in range(5):
                for m in range(3): b.orb(x+e*(wx/3-.5),.25+m*.6,1.7+k*.75,.05,.05,.05,GOLD,6,4)
    ux,ud=wx*.86,dy*.62
    hall(b,1.1+h1+1.25,ux,ud,h2,3,2,'wall',.28)
    # 층 사이 막음
    b.box(0,0,1.1+h1+.9,ux*2-.3,ud*2-.3,1.6,'5a261c'); b.done()
    t=B(name+' 지붕','Blue tile',CP,(cx,y,0))
    roof(t,1.1+h1+.42,wx+2.9,dy+2.9,wx*.52,2.5,wx,dy,False,.85)
    roof(t,1.1+h1+1.25+h2+.42,ux+3,ud+3,ux*.9,3.6,ux,ud,True,.95); t.done()
    if hanja: plaque(hanja,(cx,y-ud-1.45,1.1+h1+1.25+h2*.62),3.3,1.25)
def plaque(txt,loc,w,h):
    b=B('현판 '+txt,'Dancheong',CP,loc);b.box(0,0,0,w,.16,h,'141b22')
    for e in (-1,1): b.box(e*w/2,-.05,0,.14,.18,h+.14,'b3472c');b.box(0,-.05,e*h/2,w+.14,.18,.14,'b3472c')
    b.done()
    font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True)
    cu=bpy.data.curves.new('tmp','FONT');cu.body=txt;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=h*.86;cu.extrude=.01
    ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update()
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); vs=[v.co.copy() for v in me.vertices]
    mx=sum(max(v[i] for v in vs)+min(v[i] for v in vs) for i in [0])/2;my=(max(v.y for v in vs)+min(v.y for v in vs))/2
    g=B('현판 글자 '+txt,'Dancheong',CP,loc);g.mesh([(v.x-mx,-.1-v.z,v.y-my) for v in vs],[tuple(p.vertices) for p in me.polygons],mul('ffc45c',1.8));g.done()
    bpy.data.objects.remove(ob,do_unlink=True)
def corridor(b,s,x0,y0,x1,y1,wall):
    """복랑: 붉은 기둥 2열, 바깥벽. wall=+1/-1 바깥벽 방향"""
    a,c=Vector((x0,y0,0)),Vector((x1,y1,0));t=(c-a);L=t.length;t.normalize();q=Vector((t.y,-t.x,0));n=round(L/4.0);hw=2.9;z=.75
    import math; ang=math.atan2(t.y,t.x);m=(a+c)/2
    s.box(m.x,m.y,.36,L+.6,hw*2+1.5,.72,mul(STONE,.97),ang);s.box(m.x,m.y,.7,L+.7,hw*2+1.7,.1,IV,ang)
    for i in range(n+1):
        for e in (-1,0,1):
            p=a+t*(L*i/n)+q*(e*hw); 
            b.beam((p.x,p.y,z),(p.x,p.y,z+3.5),.2,RED,12);b.beam((p.x,p.y,z-.02),(p.x,p.y,z+.14),.3,IV,12)
            b.beam((p.x,p.y,z+2.75),(p.x,p.y,z+3.1),.22,JADE,12)
            if e: 
                o=p+q*(e*.35);b.box(o.x,o.y,z+3.3,.3,.9,.24,GREEN,ang);b.orb(o.x+q.x*e*.5,o.y+q.y*e*.5,z+3.3,.13,.13,.13,GOLD,8,5)
    for e in (-1,0,1):
        p=m+q*(e*hw)
        for zz,co,hh in [(3.18,JADE,.28),(3.36,GOLD,.05),(3.5,'a63a28',.2)]: b.box(p.x,p.y,z+zz,L,.3,hh,co,ang)
    if DETAILED():
        for i in range(n):
            for e in(-1,0,1):
                for k in((-1,1) if e==0 else (-wall,) if e==wall else (-1,1)):
                    if e==-wall or e==0 or k==-wall:o=q*(e*hw+k*.165);A,C2=a+t*(L*i/n+.2)+o,a+t*(L*(i+1)/n-.2)+o;dan(b,A,C2,z+3.18,.29)
        p=m+q*(wall*hw);b.box(p.x,p.y,z+3.0,L,.18,.4,'ecb79c',ang)
        for i in range(int(L/.62)):   # 드러난 서까래와 가운데 도리
            for e in(-1,1):
                p=a+t*(.3+i*.62);u,v=p+q*(e*.05),p+q*(e*4.6);b.beam((u.x,u.y,z+3.68),(v.x,v.y,z+3.62),.085,GREEN,8);b.beam((v.x,v.y,z+3.62),(v.x+q.x*e*.04,v.y+q.y*e*.04,z+3.62),.09,'e9b04a',8)
        b.beam((a.x,a.y,z+3.58),(c.x,c.y,z+3.58),.16,'a63a28',10)
    p=m+q*(wall*hw); b.box(p.x,p.y,z+1.45,L,.2,2.9,'ecb79c',ang);b.box(p.x-q.x*wall*.03,p.y-q.y*wall*.03,z+.45,L,.24,.9,'b05238',ang);b.box(p.x,p.y,z+.95,L,.28,.1,IV,ang)
def build_palace():
    g=B('궁 안 마사토','Granite',CP);g.box(0,390,-.02,560,768,.16,'d9c5a0')
    # 어도: 광화문 → 근정전
    for i in range(int((Y_GJ-30-9)/1.6)):
        y=9+i*1.6
        if abs(y-Y_HR)<9 or abs(y-Y_GJM)<9: continue
        for x,w,z in [(0,3.0,.2),(-2.6,2.0,.13),(2.6,2.0,.13)]: g.box(x,y,z/2+.05,w-.04,1.56,z,mul('d6cebf',U(.92,1.06)))
    g.box(0,217,.05,83,48,.05,'7f8a4e')
    # 근정전 마당 박석
    for i in range(54):
        for j in range(33):
            x=-40.5+i*1.53+U(-.12,.12);y=194+j*1.42+U(-.1,.1)
            if abs(x)<4: continue
            w,d=1.36+U(-.1,.13),1.27+U(-.12,.1);k=[(x+a*w/2+U(-.12,.12),y+e*d/2+U(-.12,.12)) for a,e in [(-1,-1),(1,-1),(1,1),(-1,1)]];zz=.115+U(0,.035)
            g.mesh([(p[0],p[1],.03) for p in k]+[(p[0]*.985+x*.015,p[1]*.985+y*.015,zz) for p in k],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mul('d3cabb',U(.87,1.09)))
    g.done()
    p=B('품계석','Granite',CP,bevel=.03)
    for i in range(12):
        for e in (-1,1): p.box(e*5.4,200+i*3.1,.52,.52,.3,.92,mul(IV,U(.92,1.02)));p.box(e*5.4,200+i*3.1,.12,.85,.6,.16,STONE);p.box(e*5.4,199.84+i*3.1,.6,.2,.02,.5,'6d665c')
    p.done()
    gate(0,Y_HR,10.5,5.2,'흥례문',hanja='門禮興'); gate(0,Y_GJM,10.8,5.4,'근정문',5.6,3.0,hanja='門政勤')
    c=B('행각 목조','Dancheong',CP);s=B('행각 기단','Granite',CP);r=B('행각 지붕','Blue tile',CP)
    runs=[(-48,Y_GJM,-13.6,Y_GJM,1),(13.6,Y_GJM,48,Y_GJM,1),(-48,Y_GJM,-48,322,-1),(48,Y_GJM,48,322,1),(-48,322,48,322,-1),
          (-48,Y_HR,-13.4,Y_HR,1),(13.4,Y_HR,48,Y_HR,1),(-48,Y_HR,-48,Y_GJM-4,-1),(48,Y_HR,48,Y_GJM-4,1)]
    for q in runs: corridor(c,s,*q);longroof(r,*q[:4],4.5,4.55,2.3)
    c.done();s.done();r.done()
    # 근정전 이중 월대
    t=B('근정전 월대','Granite',CP,(0,Y_GJ,0));H=1.5
    terrace(t,0,-3,54,46,0,H);terrace(t,0,-2,44,36,H,H)
    for (w,d,cy,z) in [(54,46,-3,H),(44,36,-2,2*H)]:
        x,y0,y1=w/2-.3,cy-d/2+.3,cy+d/2-.3
        railing(t,[(-x,y0),(-5.6,y0),(-2.9,y0),(-2.8,y0),(2.8,y0),(2.9,y0),(5.6,y0),(x,y0),(-x,y0),(-x,-6),(-x,-1),(-x,y1),(x,y0),(x,-6),(x,-1),(x,y1),(-x,y1),(x,y1)],z)
        stair(t,0,y0-.3,z-H,H,2.6,-1,7);
        for e in (-1,1): stair(t,e*4.2,y0-.3,z-H,H,2.1,-1,7)
        t.face([(-1.0,y0-2.7,z-H+.1),(1.0,y0-2.7,z-H+.1),(1.0,y0-.25,z+.1),(-1.0,y0-.25,z+.1)],'e6dcc6')
        for k in range(16):
            a=k*tau/16;t.orb(.55*cos(a),y0-1.5+.62*sin(a),z-H*.5+.12+.38*sin(a),.13,.13,.08,'cbbfa8',8,5)
    t.done()
    a=B('월대 서수','Granite',CP,(0,Y_GJ,0),smooth=True)
    for (w,d,cy,z) in [(54,46,-3,H),(44,36,-2,2*H)]:
        x,y0,y1=w/2-.3,cy-d/2+.3,cy+d/2-.3
        for px,py,ro in [(-x,y0,-pi/4),(x,y0,pi/4),(-5.6,y0,0),(5.6,y0,0),(-x,-6,-pi/2),(x,-6,pi/2),(-x,y1,-pi*.75),(x,y1,pi*.75)]: beast(a,px,py,z+1.12,.72,ro)
    for e in (-1,1):  # 정(鼎) 향로
        a.orb(e*17,-16,4.15,.75,.75,.62,'6b5a3c',16,10);a.beam((e*17,-16,4.5),(e*17,-16,4.75),.72,'7d6a48',18,.8)
        for k in range(3): q=k*tau/3;a.beam((e*17+.5*cos(q),-16+.5*sin(q),3.0),(e*17+.45*cos(q),-16+.45*sin(q),3.9),.12,'5a4b33',8)
        for q in (-1,1): a.beam((e*17+q*.6,-16,4.7),(e*17+q*.75,-16,5.15),.09,'7d6a48',8)
    a.done()
    z=2*H;b=B('근정전 전각','Dancheong',CP,(0,Y_GJ,0));wx,dy,h1,h2=15,10.5,6.6,3.4;ux,ud=11.9,7.5
    f=B('근정전 기단','Granite',CP,(0,Y_GJ,0));f.box(0,0,z+.3,wx*2+3.2,dy*2+3.2,.6,IV);
    for x in (-6,0,6): f.box(x,-dy-1.85,z+.15,4.4,.5,.3,STONE)
    f.done();z+=.6
    hall(b,z,wx,dy,h1,5,5,'lattice',.42);zu=z+h1+1.45
    b.box(0,0,z+h1+1.1,ux*2-.3,ud*2-.3,1.8,'5a261c');hall(b,zu,ux,ud,h2,5,5,'wall',.34);b.done()
    t=B('근정전 지붕','Blue tile',CP,(0,Y_GJ,0))
    roof(t,z+h1+.45,wx+3.6,dy+3.6,6.5,3.1,wx,dy,False,1.15);roof(t,zu+h2+.45,ux+3.7,ud+3.7,ux*.86,5.2,ux,ud,True,1.35);t.done()
    plaque('殿政勤',(0,Y_GJ-ud-1.7,zu+h2*.55),4.6,1.7)
def build_pavilion():
    X,Y=-112,318
    g=B('연못 석축','Granite',CG);w=B('연못 물','Water',CG)
    x0,x1,y0,y1=-178,-66,262,366
    w.face([(x0,y0,.32),(x1,y0,.32),(x1,y1,.32),(x0,y1,.32)],'1f6f7c');w.done()
    for a,c,L,ax in [((x0+x1)/2,y0,x1-x0,0),((x0+x1)/2,y1,x1-x0,0),(x0,(y0+y1)/2,y1-y0,1),(x1,(y0+y1)/2,y1-y0,1)]:
        n=int(L/2)
        for i in range(n):
            u=-L/2+L*(i+.5)/n; px,py=(a+u,c) if ax==0 else (a,c+u)
            g.box(px,py,.5,(L/n-.03) if ax==0 else 1.2,1.2 if ax==0 else (L/n-.03),.95,mul(STONE,U(.88,1.08)))
    PX=-92;g.box(PX,Y,.75,42,36,1.3,mul(STONE,.96));g.box(PX,Y,1.42,42.3,36.3,.16,IV)
    x=20.8;y=17.8;railing(g,[(PX-x,Y-y),(PX+x,Y-y),(PX-x,Y+y),(PX+x,Y+y),(PX-x,Y-y),(PX-x,Y+y),(PX+x,Y-y),(PX+x,Y-9),(PX+x,Y+9),(PX+x,Y+y)],1.45)
    for yy in (-9,0,9):
        g.box(PX+23.5,Y+yy,1.2,6.4,3.4,.5,IV)
        railing(g,[(PX+21,Y+yy-1.6),(PX+26,Y+yy-1.6),(PX+21,Y+yy+1.6),(PX+26,Y+yy+1.6)],1.4)
    wx,dy=17,14
    for i in range(8):
        for j in range(6):
            px,py=PX-wx+2*wx*i/7,Y-dy+2*dy*j/5;o=i in(0,7) or j in (0,5)
            g.beam((px,py,1.45),(px,py,6.4),.52 if o else .45,mul(IV,U(.93,1.02)),4 if o else 14,.42)
    g.done()
    b=B('경회루 누각','Dancheong',CG,(PX,Y,0));b.box(0,0,6.6,wx*2+1.4,dy*2+1.4,.5,'8b2f20');b.box(0,0,6.36,wx*2+.9,dy*2+.9,.2,JADE)
    for i in range(8):
        for j in range(6): b.beam((-wx+2*wx*i/7,-dy+2*dy*j/5,6.8),(-wx+2*wx*i/7,-dy+2*dy*j/5,11.6),.3,RED,10)
    hall(b,6.85,wx,dy,4.9,7,5,'rail',.34);b.box(0,0,11.7,wx*2,dy*2,.2,'1c6a5c');b.done()
    t=B('경회루 지붕','Blue tile',CG,(PX,Y,0));roof(t,12.2,wx+3.8,dy+3.8,wx*.66,7.2,wx,dy,True,1.6);t.done()
    isl=B('섬','Granite',CG)
    for cx,cy in [(-152,292),(-152,342)]:
        isl.beam((cx,cy,-.2),(cx,cy,1.0),9,STONE,20,8.7);isl.beam((cx,cy,1.0),(cx,cy,1.5),8.5,'6f9145',20,6.5)
    isl.done()
def pine(name,seed):
    random.seed(seed);b=B(name,'Leaf',CP);p=Vector((0,0,0));d=Vector((U(-.2,.2),U(-.2,.2),1)).normalized();pts=[p]
    for i in range(7): p=p+d*1.15;d=(d+Vector((U(-.35,.35),U(-.35,.35),.25))).normalized();pts.append(p)
    for i,(a,c) in enumerate(zip(pts,pts[1:])): b.beam(a,c,.3-.032*i,mix('8a4b32','5b3a2c',U(0,1)),9,.3-.032*(i+1))
    for i in range(13):
        base=pts[min(7,3+i//3)];a=i*2.4+U(-.3,.3);L=U(1.6,3.2)*(1-.04*i);e=base+Vector((cos(a)*L,sin(a)*L,U(.1,.7)));b.beam(base,e,.09,'6b4030',6,.04)
        r=U(1.1,1.75)
        for k in range(230):
            q=sqrt(U(0,1))*r;t=U(0,tau);h=(1-(q/r)**2)*.62*U(.2,1);c=e+Vector((q*cos(t),q*sin(t),h))
            u=Vector((U(-1,1),U(-1,1),U(.2,.9))).normalized()*U(.16,.3);v=u.cross(Vector((U(-1,1),U(-1,1),U(-1,1)))).normalized()*.045
            col=mix('1d4a35','6fa346',max(0,min(1,h*1.3+U(-.1,.25))))
            for m in range(2): b.face([c-u*.4+v,c-u*.4-v,c+u],col);v=v.cross(u).normalized()*.045
    ob=b.done();ob.hide_render=True;ob.hide_viewport=False;ob.location=(0,0,-60);return ob
def plant():
    pines=[pine('소나무 원목 %d'%i,40+i) for i in range(3)];leafy=[bpy.data.meshes.get('원목 %d'%i) for i in range(3)]
    random.seed(77);col=bpy.data.collections.get(CP)
    def put(me,x,y,s,z=.05):
        o=bpy.data.objects.new('나무',me);col.objects.link(o);o.location=(x,y,z);o.scale=(s,s,s*U(.92,1.1));o.rotation_euler.z=U(0,tau)
    for i in range(210):
        e=random.choice((-1,1));x=e*U(58,170);y=U(18,480)
        if -186<x<-58 and 252<y<376: continue
        if random.random()<.45: put(random.choice(pines).data,x,y,U(.9,1.4))
        else: put(random.choice(leafy),x,y,U(8,13))
    for i in range(420):
        e=random.choice((-1,1));x=e*U(60,275);y=U(14,740)
        if -190<x<-56 and 246<y<382: continue
        put(random.choice(leafy) if random.random()<.72 else random.choice(pines).data,x,y,0) if False else (put(random.choice(leafy),x,y,U(9,15)) if random.random()<.72 else put(random.choice(pines).data,x,y,U(1.1,1.7)))
    for i in range(70): x=U(-54,54);y=U(334,460);put(random.choice(pines).data if i%2 else random.choice(leafy),x,y,U(1,1.5) if i%2 else U(8,13))
    for cx,cy in [(-152,292),(-152,342)]:
        for k in range(5): put(pines[k%3].data,cx+U(-5,5),cy+U(-5,5),U(.8,1.15),1.3)
    for k in range(26): put(random.choice(leafy) if k%3 else pines[0].data,U(-182,-64),random.choice((U(368,378),U(250,259))),(U(8,11) if k%3 else 1.2))
def build_alley():
    """북촌 언덕 골목. 원점 (1500,0). 카메라는 남쪽 내리막을 보고, 끝에 남산타워."""
    O=(1500,0,0);S=lambda y:max(-14,y*.16)
    g=B('골목 바닥','Granite',CB,O)
    for i in range(70):
        y=6-i*1.0
        for k in range(6): g.box(-2.25+k*.9,y,S(y)-.1,.88,.98,.2,mul('b9afa3',U(.86,1.1)))
        for e in (-1,1): g.box(e*2.85,y,S(y)-.02,.28,.98,.3,IV)
    b=B('골목 한옥 목조','Dancheong',CB,O);r=B('골목 한옥 지붕','Blue tile',CB,O)
    for e in (-1,1):
        y=8
        for n in range(8):
            L=U(7,9.5);yc=y-L/2;z=S(y);x=e*3.25
            g.box(x+e*.25,yc,z-.3,.6,L-.15,2.6,mul('cfc4b2',1.0))
            for q in range(4):
                for k in range(int(L/.75)): g.orb(x-e*.06,y-.4-k*.75-(q%2)*.3,z-.6+q*.42,.1,.34,.2,mul(['a89f90','c2b6a2','8e877c','b9a58c'][(k*3+q)%4],U(.9,1.1)),10,6)
            b.box(x+e*.2,yc,z+1.75,.4,L-.2,1.5,'efe3cd');
            for k in range(4): b.box(x-e*.02,y-.2-k*(L-.4)/3,z+1.75,.2,.2,1.6,'7b4a30')
            for w in (-1,1):
                yy=yc+w*L*.22;b.box(x-e*.02,yy,z+1.85,.08,1.3,.8,'f6e6b9')
                for k in range(6): b.box(x-e*.07,yy-.6+k*.24,z+1.85,.04,.035,.8,'6a3d27')
                for k in range(4): b.box(x-e*.07,yy,z+1.5+k*.23,.04,1.3,.035,'6a3d27')
            if n in (1,4):
                b.box(x-e*.05,yc,z+.75,.16,1.7,2.3,'6a3d27')
                for w in (-1,1): b.box(x-e*.12,yc+w*.42,z+.7,.1,.78,2.1,'94603d');b.orb(x-e*.2,yc+w*.12,z+.75,.05,.05,.05,'d9b26a',8,5)
            longroof(r,O[0]*0+x+e*2.3,y+.1,x+e*2.3,y-L-.1,3.1,z+2.75,1.5,.3)
            # 화분
            if n%2==0:
                b.beam((e*2.35,yc,z-.25),(e*2.35,yc,z+.12),.2,'b5613c',12,.26)
                for k in range(26): a=U(0,tau);b.orb(e*2.35+.25*cos(a)*U(.2,1),yc+.25*sin(a)*U(.2,1),z+.2+U(0,.35),.08,.08,.07,random.choice(['e65a7a','f2b63e','4f9a4a','3f8a45','fff0e0']),7,5)
            y-=L+.25
    g.done();b.done();r.done()
    m=B('남산','Leaf',CB,O)
    for i in range(1700):
        a=U(0,tau);q=sqrt(U(0,1));x=q*cos(a)*230;yy=-560+q*sin(a)*90;h=76*(1-q*q)**1.2;rr=U(5,9);m.orb(x,yy,h-20,rr,rr,rr*.8,mix('4f8a5e','9cc276',U(0,1)*.8),7,5)
    m.done()
    t=B('N서울타워','Dancheong',CB,(1500,-560,50));wht='eef0ee'
    t.beam((0,0,0),(0,0,58),3.3,wht,20,2.6);t.beam((0,0,52),(0,0,58),3,wht,28,9)
    t.beam((0,0,58),(0,0,66),9.2,'5b7f98',28,9.2)
    for z in (58,61.8,66): t.beam((0,0,z),(0,0,z+.9),9.7,wht,28)
    t.beam((0,0,67),(0,0,73),7,wht,28,5);t.beam((0,0,73),(0,0,84),2.2,'d9dde0',12,1.7)
    for k in range(5): t.beam((0,0,84+k*7),(0,0,91+k*7),1.3-.2*k,['e0452f',wht][k%2],10,1.2-.2*k)
    t.done()
    c=B('남쪽 도심','Dancheong',CB,O);random.seed(9)
    for i in range(330):
        x=U(-330,330);y=U(-420,-95);h=U(8,26)+(U(20,60) if random.random()<.16 and abs(x)>45 else 0);w=U(9,20)
        co=random.choice(['e9e2d3','d5dbe0','c98d6b','b9c7d1','efe9dd','d9c4a6']);c.box(x,y,h/2-26,w,U(9,18),h,co)
        for k in range(int(h/3.4)): c.box(x,y+7,-26+2+k*3.4,w*.92,8,1.5,'6d90a8')
    c.done()

def lawn():
    """궁역 바깥 잔디. 연못과 전각 자리는 비운다."""
    g=B('궁역 잔디','grass_path_2',CP)
    for x0,x1,y0,y1 in [(-280,-190,8,770),(-190,-54,8,250),(-190,-54,378,770),(-66,-54,250,378),(54,280,8,770),(-54,54,328,770)]:
        nx=max(1,int((x1-x0)/12));ny=max(1,int((y1-y0)/12))
        for i in range(nx):
            for j in range(ny):
                a,b=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx;c,d=y0+(y1-y0)*j/ny,y0+(y1-y0)*(j+1)/ny;g.face([(a,c,.085),(b,c,.085),(b,d,.085),(a,d,.085)],'809d49')
    g.done()
def materials():
    """재질 보강: 기존 노드 끝에 얼룩·결·골을 더한다. 사진 텍스처는 v02에 있던 CC0 자료만 쓴다."""
    def ext(name,spec):
        m=bpy.data.materials[name];nt=m.node_tree;N=nt.nodes;L=nt.links;p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
        def nd(t,**k):
            n=N.new(t)
            for a,v in k.items(): setattr(n,a,v)
            return n
        geo=nd('ShaderNodeNewGeometry')
        def noise(sc,vec=(1,1,1),det=4):
            mp=nd('ShaderNodeMapping');mp.inputs['Scale'].default_value=vec;L.new(geo.outputs['Position'],mp.inputs[0]);t=nd('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;L.new(mp.outputs[0],t.inputs['Vector']);return t.outputs[0]
        def ramp(v,a,b,lo,hi):
            q=nd('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L.new(v,q.inputs[0]);[setattr(q.inputs[i+1],'default_value',x) for i,x in enumerate((a,b,lo,hi))];return q.outputs[0]
        def base(): return p.inputs['Base Color'].links[0].from_socket
        def mult(f):
            q=nd('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');q.inputs[0].default_value=1;L.new(base(),q.inputs[6]);L.new(f,q.inputs[7]);L.new(q.outputs[2],p.inputs['Base Color'])
        def tint(f,c):
            q=nd('ShaderNodeMix',data_type='RGBA');L.new(f,q.inputs[0]);L.new(base(),q.inputs[6]);q.inputs[7].default_value=(*rgb(c),1);L.new(q.outputs[2],p.inputs['Base Color'])
        def bump(h,st,di):
            q=nd('ShaderNodeBump');q.inputs['Strength'].default_value=st;q.inputs['Distance'].default_value=di;L.new(h,q.inputs['Height'])
            if p.inputs['Normal'].links: L.new(p.inputs['Normal'].links[0].from_socket,q.inputs['Normal'])
            L.new(q.outputs[0],p.inputs['Normal'])
        spec(p,nd,L,geo,noise,ramp,mult,tint,bump)
    def stone(p,nd,L,geo,noise,ramp,mult,tint,bump):
        mult(ramp(noise(.55,(1,1,.35),6),.32,.68,.66,.95));mult(ramp(noise(38,det=2),.35,.62,.8,1.04));mult(ramp(noise(2.6,(1,1,.18),5),.3,.55,.8,1));tint(ramp(noise(1.1,det=5),.6,.78,0,.35),'6f7450')
        bump(noise(9,det=6),.35,.02);L.new(ramp(noise(5),.3,.7,.62,.92),p.inputs['Roughness'])
    def wood(p,nd,L,geo,noise,ramp,mult,tint,bump):
        mult(ramp(noise(1.4,(1,1,.5),5),.3,.7,.74,1.06));mult(ramp(noise(14,(1,1,.07),4),.35,.65,.86,1.05));tint(ramp(noise(7,(1,1,.4),6),.66,.8,0,.35),'a98a6a')
        bump(noise(16,(1,1,.06),4),.22,.012);L.new(ramp(noise(3),.3,.7,.42,.68),p.inputs['Roughness'])
    def tile(p,nd,L,geo,noise,ramp,mult,tint,bump):
        sx=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sx.inputs[0]);m=nd('ShaderNodeMath',operation='MULTIPLY');L.new(sx.outputs[2],m.inputs[0]);m.inputs[1].default_value=6.2;f=nd('ShaderNodeMath',operation='FRACT');L.new(m.outputs[0],f.inputs[0])
        mult(ramp(f.outputs[0],0,.22,.55,1));bump(f.outputs[0],.5,.05);mult(ramp(noise(1.2,det=5),.3,.7,.72,1.18));tint(ramp(noise(.8,det=6),.6,.8,0,.3),'6b7355');L.new(ramp(noise(4),.3,.7,.38,.62),p.inputs['Roughness'])
    def leaf(p,nd,L,geo,noise,ramp,mult,tint,bump): mult(ramp(noise(.35,det=3),.3,.7,.72,1.12))
    ext('Granite',stone);ext('Dancheong',wood);ext('Blue tile',tile);ext('Leaf',leaf)
    # 연못: 짙고 매끈한 물 + 잔물결. 공용 Water와 분리한다.
    m=bpy.data.materials.new('연못 반사');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb('123c3a'),1);p.inputs['Roughness'].default_value=.035;p.inputs['IOR'].default_value=1.5
    g=nt.nodes.new('ShaderNodeNewGeometry');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.5,1.3,1);t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.1;t.inputs['Detail'].default_value=4;b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.05
    nt.links.new(g.outputs['Position'],mp.inputs[0]);nt.links.new(mp.outputs[0],t.inputs['Vector']);nt.links.new(t.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal']);bpy.data.objects['연못 물'].data.materials[0]=m
    for o in bpy.data.objects:  # 모서리 마모: 가까이 보이는 석재
        if o.name in('근정전 월대','근정전 기단','흥례문 기단','근정문 기단','행각 기단','연못 석축'):
            q=o.modifiers.new('모서리 마모','BEVEL');q.width=.025;q.segments=2;q.limit_method='ANGLE'
    S=bpy.context.scene;S.eevee.use_raytracing=True;S.eevee.ray_tracing_options.resolution_scale='1';S.view_settings.exposure=-.12
