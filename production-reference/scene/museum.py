"""궁 안 박물관 두 동. 외곽선은 지도, 모습은 위키미디어 공용 사진을 보고 맞췄다. 높이와 지붕 나눔은 사진 비율로 어림한 값 [추정]"""
from lib import *
import lib,palace as P,palace_real as Q,plan_real as R,math
CM='13   박물관  /  Museums';W0='e9e4d9'
def side(b,p,q,z0,z1,win=(),panel=(1.25,.62),col=W0,glass=None,band=None,rough=0):
    """화강암 판벽 한 면. win=[(바닥z, 폭, 높이, 간격)]"""
    L=math.dist(p,q);a=math.atan2(q[1]-p[1],q[0]-p[0]);tx,ty=(q[0]-p[0])/L,(q[1]-p[1])/L;nx,ny=ty,-tx;G=lambda u,o:(p[0]+tx*u+nx*o,p[1]+ty*u+ny*o)
    b.box(*G(L/2,-.2),(z0+z1)/2,L,.42,z1-z0,mul(col,.86),a);ws=[]
    for wz,ww,wh,gap in win:
        n=int((L-1.6)/gap)
        for i in range(n):ws.append((L/2+(i-(n-1)/2)*gap,wz,ww,wh))
    m=max(1,round((z1-z0)/panel[1]));n=max(1,round(L/panel[0]));ph=(z1-z0)/m
    for j in range(m):
        z=z0+ph*(j+.5)
        for i in range(n+(j%2)):
            u0=max(0,(i-(.5 if j%2 else 0))*L/n);u1=min(L,(i+1-(.5 if j%2 else 0))*L/n)
            if u1-u0<.05:continue
            c=mul(col,U(.95,1.02))
            if band and band[0]<z<band[1]:continue
            P_=[(u0,u1,z-ph/2,z+ph/2)]   # 창 구멍만큼 판석을 잘라 낸다
            for cc,wz,w,h in ws:
                a0,a1,b0,b1=cc-w/2,cc+w/2,wz,wz+h;N_=[]
                for x0,x1,y0,y1 in P_:
                    if x1<=a0 or x0>=a1 or y1<=b0 or y0>=b1:N_.append((x0,x1,y0,y1));continue
                    if x0<a0:N_.append((x0,a0,y0,y1))
                    if x1>a1:N_.append((a1,x1,y0,y1))
                    m0,m1=max(x0,a0),min(x1,a1)
                    if y0<b0:N_.append((m0,m1,y0,b0))
                    if y1>b1:N_.append((m0,m1,b1,y1))
                P_=N_
            for x0,x1,y0,y1 in P_:
                if x1-x0>.03 and y1-y0>.03:b.box(*G((x0+x1)/2,.02),(y0+y1)/2,x1-x0-.016,.1,y1-y0-.016,c,a)
    if band:   # 벽돌 문양 띠: 잿빛 전돌 바탕에 붉은 네모 무늬
        n=int(L/.26);r=max(3,round((band[1]-band[0])/.13));bh=(band[1]-band[0])/r
        for j in range(r):
            for i in range(n):
                k=i%11;red=(3<=k<=6 and 1<=j<r-1) and not(k in(4,5) and r//2-1<=j<=r//2);b.box(*G((i+.5)*L/n,.0),band[0]+bh*(j+.5),L/n-.012,.1,bh-.012,mul('a4583c' if red else 'a69d8d',U(.86,1.1)),a)
    for c,wz,w,h in ws:
        glass.box(*G(c,-.04),wz+h/2,w,.06,h,'101820',a)
        for e in(-1,1):b.box(*G(c+e*(w/2+.06),.04),wz+h/2,.14,.2,h+.26,mul(col,1.03),a);b.box(*G(c,.05),wz+h/2+e*(h/2+.06),w+.3,.22,.14,mul(col,1.03),a)
        for k in range(1,5):b.box(*G(c-w/2+w*k/5,.0),wz+h/2,.035,.05,h,'2b2a28',a)
        for k in range(1,4):b.box(*G(c,.0),wz+h*k/4,w,.05,.035,'2b2a28',a)
def ccw(p):
    p=p[:-1] if p[0]==p[-1] else list(p);return p if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))>0 else p[::-1]
def flat(b,p,z,c):b.face([(*v,z) for v in p],c)
def tiled(t,w,x,y,W,D,z,rot,rise=None,h=0):
    """처마 밑에 회색 서까래를 둔 우진각/팔작 지붕"""
    if D>W:W,D,rot=D,W,rot+90
    b=B(f'박물관 지붕 {x:.0f},{y:.0f}','Blue tile',CM,(x,y,0),math.radians(rot));lib.roof(b,z,W/2,D/2,max(1,W/2-D*.42),rise or D*.3,W/2-1.6,D/2-1.6,True,.9,4.2,0,G=1);b.done()
def palace_museum():
    ring=ccw([q for i,t,p in R.W if i=='r2270998' for r,q in p if r=='outer'][0]);s=B('고궁박물관 외벽','Granite',CM);g=B('고궁박물관 창','박물관 유리',CM);rc=B('고궁박물관 옥상','Granite',CM)
    for p,q in zip(ring,ring[1:]+ring[:1]):
        L=math.dist(p,q)
        if L<.5:continue
        side(s,p,q,0,8.6,[(1.6,1.5,2.0,4.2),(6.2,1.7,1.6,2.7)] if L>7 else (),glass=g,band=(4.62,5.66))
        a=math.atan2(q[1]-p[1],q[0]-p[0]);nx,ny=math.sin(a),-math.cos(a);m=((p[0]+q[0])/2,(p[1]+q[1])/2)
        for z,o,h in((.35,.16,.7),(4.45,.1,.18),(8.55,.16,.3)):s.box(m[0]+nx*o*.5,m[1]+ny*o*.5,z,L+.2,.3+o,h,mul(W0,.96),a)
    flat(rc,ring,8.7,'8d8b85')
    A=3.7;c,sn=math.cos(math.radians(A)),math.sin(math.radians(A));O=(-168.1,66.2);G=lambda u,v:(O[0]+c*u-sn*v,O[1]+sn*u+c*v)
    # 둘레 날개와 가운데 높은 몸채
    for u,v,W,D in((0,33,86,17),(-39,1,16,54),(-4,-27,66,16),(34,-4,15,46)):tiled(None,None,*G(u,v),W,D,8.75,A)
    x,y=G(-2,3);w,d=44,30;k=[G(-2+e*w/2,3+f*d/2) for e,f in((-1,-1),(1,-1),(1,1),(-1,1))]
    for p,q in zip(k,k[1:]+k[:1]):side(s,p,q,8.7,13.4,[(11.0,1.7,1.6,2.8)],glass=g,band=(9.5,10.4))
    tiled(None,None,x,y,w+4.4,d+4.4,13.5,A,7.6)
    # 동쪽 정문: 넓은 계단, 돌기둥, 나무 공포를 드러낸 차양 [방향 추정]
    ex,ey=G(45.5,-1);an=math.radians(A);T=lambda u,v:(ex+c*u-sn*v,ey+sn*u+c*v);n=14
    for i in range(n):s.box(*T(1+(n-i)*.42,0),(2.1*(i+1)/n)/2,.43,26,2.1*(i+1)/n,mul('d6d0c4',U(.93,1.02)),an)
    s.box(*T(-2.2,0),1.05,6.6,26.6,2.1,mul(W0,.95),an);wd=B('고궁박물관 차양','Dancheong',CM)
    for f in(-1,1):s.box(*T(3.6,f*13.6),1.2,7.4,.9,2.4,W0,an);P.railing(s,[T(.6,f*13.6),T(7,f*13.6)],2.4,1.6,.9)
    for v in(-10.5,-6.3,-2.1,2.1,6.3,10.5):p=T(-.6,v);s.beam((*p,2.1),(*p,6.2),.48,mul(W0,.95),20)
    g.box(*T(-3.4,0),4.1,.1,22.5,4.0,'101820',an);[wd.box(*T(-3.3,-11.2+k*1.6),4.1,.1,.09,4.0,'3b332c',an) for k in range(15)]
    for k in range(27):
        for j in range(3):wd.box(*T(.2+j*.55,-12.4+k*.955),6.35+j*.3,1.5+j*.5,.16,.22,'7a4a2c',an)
    for j in range(3):wd.box(*T(.7+j*.75,0),6.5+j*.3,.18,25.4,.2,'8a5636',an)
    wd.box(*T(4.0,0),6.7,.14,9.5,1.15,'20262c',an);wd.done();tiled(None,None,*T(-.6,0),10.4,29,8.0,A,2.8)
    t=label('국립고궁박물관',(*T(4.09,0),6.77),.72,an+math.pi/2)
    s.done();g.done();rc.done()
def label(txt,loc,size,rot):
    cu=bpy.data.curves.new(txt,'FONT');cu.body=txt;cu.align_x=cu.align_y='CENTER';cu.size=size;cu.extrude=.015;cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleGothic.ttf',check_existing=True)
    o=bpy.data.objects.new('글자 '+txt,cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o,do_unlink=True)
    b=B('글자 '+txt,'Dancheong',CM,loc,rot);b.mesh([(v.co.x,-v.co.z,v.co.y) for v in me.vertices],[tuple(p.vertices) for p in me.polygons],'efe7d6');b.done()
def tower(name,x,y,z,rot,tiers,bx,by,top,palsang=False):
    """tiers: (벽 반폭, 벽 반깊이, 처마 내밀기, 벽 높이, 지붕 높이)"""
    o=(x,y,0);r=math.radians(rot);w=B(name+' 목조','Dancheong',CM,o,r);t=B(name+' 지붕','Blue tile',CM,o,r)
    for i,(a,d,e,h,rs) in enumerate(tiers):
        last=i==len(tiers)-1;lib.hall(w,z,a,d,h,max(1,bx-(i if palsang else 0)),max(1,by-(i if palsang else 0)),'lattice' if i==0 else 'wall',.2);zb=z+h+.3
        if last:lib.roof(t,zb,a+e,d+e,.12 if palsang else a+e-(d+e)*.55,top,a,d,True,.7,5,3,ridge=not palsang,G=1 if palsang else .65)
        else:na,nd=tiers[i+1][:2];lib.roof(t,zb,a+e,d+e,na,rs,a,d,False,.7,5,3,E=nd);w.box(0,0,zb+rs/2-.1,na*2-.2,nd*2-.2,rs+.5,'5a261c')
        z=zb+(top if last else rs-.12)
    if palsang:
        t.beam((0,0,z-.3),(0,0,z+3.4),.07,DARK,8);[t.orb(0,0,z+.2+k*.42,.42-.05*k,.42-.05*k,.1,'3a4750',14,6) for k in range(6)]
    w.done();t.done()
def folk_museum():
    s=B('민속박물관 석축','Granite',CM);g=B('민속박물관 창','박물관 유리',CM);rc=B('민속박물관 옥상','Granite',CM)
    def block(x0,y0,x1,y1,z0,z1,win=(),rail=True,panel=(1.6,.8),skip=()):
        k=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];flat(rc,k,z1,'cfc9bd')
        for i,(p,q) in enumerate(zip(k,k[1:]+k[:1])):
            if i in skip:continue
            side(s,p,q,z0,z1,win,panel,glass=g);a=math.atan2(q[1]-p[1],q[0]-p[0]);m=((p[0]+q[0])/2,(p[1]+q[1])/2)
            for z,o in((z1-.12,.28),(z0+.2,.22)):s.box(m[0]+math.sin(a)*o/2,m[1]-math.cos(a)*o/2,z,math.dist(p,q)+o,.4+o,.28,IV,a)
        return k
    def rails(k,z,cut=None):
        i=.35;k=[(x+(i if x==min(q[0] for q in k) else -i),y+(i if y==min(q[1] for q in k) else -i)) for x,y in k]
        for n,(p,q) in enumerate(zip(k,k[1:]+k[:1])):
            if n==0 and cut:P.railing(s,[p,(cut[0],p[1]),(cut[1],p[1]),q],z)
            else:P.railing(s,[p,q],z)
    X=159.6
    k=block(139,580,180,623,0,6.6,());rails(k,6.6,(X-9.5,X+9.5));k=block(144.5,585.5,174.7,619,6.6,10.2,[(7.7,3.2,1.2,5.2)]);rails(k,10.2,(X-3,X+3));k=block(148.5,590,170.7,615,10.2,13.2);rails(k,13.2,(X-3,X+3))
    # 정면 계단: 좌우 두 줄이 6.6m까지, 가운데 무지개문 위 다리에서 꼭대기까지 이어진다
    n=40;d=.36
    for e in(-1,1):
        cx=X+e*6.3
        for i in range(n):h=6.6*(i+1)/n;s.box(cx,580-(n-i-.5)*d,h/2,5.6,d+.01,h,mul('d9d4c8',U(.93,1.02)))
        for u in(-3.05,3.05):
            y0=580-n*d;s.mesh([(cx+u+o,y,z) for o in(-.25,.25) for y,z in((y0-.5,0),(580,0),(580,7.1),(y0-.5,.6))],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,3,7,4)],W0)
            for i in range(8):yy=y0+i*(580-y0)/7;zz=.6+6.5*i/7;s.box(cx+u,yy,zz+.45,.3,.3,.95,W0);s.orb(cx+u,yy,zz+1.02,.2,.2,.17,IV,10,6)
            s.beam((cx+u,y0,1.35),(cx+u,580,7.85),.12,IV,8)
    for i in range(17):   # 무지개문
        a0,a1=math.pi*i/17,math.pi*(i+1)/17;pt=lambda a,r_:(X+r_*math.cos(a),2.0+r_*math.sin(a))
        q=[pt(a0,2.4),pt(a1,2.4),pt(a1,3.1),pt(a0,3.1)];s.mesh([(x,y,z) for y in(568.0,580) for x,z in q],[(3,2,1,0),(0,1,5,4)],mul(W0,U(.9,1.03)))
    for e in(-1,1):s.box(X+e*2.78,574,1,.7,12,2.0,W0)
    s.mesh([(X-3.2,567.98,4.0),(X-2.2,567.98,4.9),(X-3.2,567.98,6.2),(X+3.2,567.98,6.2),(X+2.2,567.98,4.9),(X+3.2,567.98,4.0),(X,567.98,5.12)],[(0,1,2),(3,4,5),(1,6,4,3,2)],W0);s.box(X,574,6.4,6.6,12.4,.5,IV);P.railing(s,[(X-3.1,568),(X-3.1,580),(X+3.1,568),(X+3.1,580),(X-3.1,568),(X+3.1,568)],6.62)
    g.box(X,579.6,2.2,4.8,.2,4.4,'0b0d10')
    m=37
    for i in range(m):zz=6.6+6.6*(i+1)/m;s.box(X,577.5+(i+.5)*.34,(6.6+zz)/2,5.6,.35,zz-6.6,mul('d9d4c8',U(.93,1.02)))
    for e in(-1,1):s.mesh([(X+e*3+o,y,z) for o in(-.22,.22) for y,z in((577.3,6.6),(590.1,6.6),(590.1,13.8),(577.3,7.2))],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,3,7,4)],W0)
    tower('민속박물관 5층탑',X,603,13.25,0,[(4.9,4.9,2.7,2.1,.95),(4.1,4.1,2.5,1.75,.9),(3.3,3.3,2.25,1.65,.85),(2.55,2.55,2.05,1.6,.8),(1.85,1.85,1.8,1.55,0)],5,5,2.2,True);s.box(X,603,13.4,11.6,11.6,.5,IV)
    # 북쪽 낮은 본관(지도 외곽선)과 3층·2층 전각
    ring=ccw([(180,611),(224.6,611),(224.6,670),(171,670),(171,689),(151,690),(151,707.5),(129,708),(129,711),(115,711),(114,623),(139,623),(180,623)]);flat(rc,ring,7.0,'b9b4a9')
    for p,q in zip(ring,ring[1:]+ring[:1]):
        L=math.dist(p,q)
        if L<1 or (p[1]==623 and q[1]==623 and p[0]>=139):continue
        side(s,p,q,0,7.0,[(2.2,2.6,2.6,5.4)] if L>16 else (),(1.6,.8),glass=g);a=math.atan2(q[1]-p[1],q[0]-p[0]);m_=((p[0]+q[0])/2,(p[1]+q[1])/2);s.box(m_[0]+math.sin(a)*.15,m_[1]-math.cos(a)*.15,6.95,L+.3,.7,.32,IV,a);i=.4;P.railing(s,[(p[0]-math.sin(a)*i,p[1]+math.cos(a)*i),(q[0]-math.sin(a)*i,q[1]+math.cos(a)*i)],7.1)
    s.box(204,644,7.5,27,20,1.0,W0);tower('민속박물관 3층 전각',204,644,8.0,0,[(9.6,6.2,2.8,3.4,1.6),(8.0,4.9,2.6,2.6,1.5),(6.6,3.8,2.6,2.5,0)],5,4,4.0)
    s.box(133,672,7.4,17,27,.9,W0);tower('민속박물관 2층 전각',133,672,7.85,90,[(10,5.8,2.8,3.3,1.7),(8.4,4.4,2.7,2.5,0)],7,5,4.2)
    # 서쪽 현관 차양
    s.box(110.5,650,4.5,7.4,26,.5,W0);[s.beam((107.6,y,0),(107.6,y,4.3),.28,W0,16) for y in(638.5,646,654,661.5)];g.box(113.7,650,2.1,.2,22,4.0,'101820');label('국립민속박물관',(106.75,650,4.5),.42,-math.pi/2)
    s.done();g.done();rc.done()
def build():palace_museum();folk_museum()
