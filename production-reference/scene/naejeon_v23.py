"""v23 내전 뜰: 강녕전·교태전·사정전 둘레의 기단과 섬돌, 강녕전 월대, 양의문과 벽돌 굴뚝 두 기, 돌길, 아궁이, 화분과 앙부일구.
자료로 확인한 것: 강녕전 뒤에 양의문이 있고 그 안이 교태전이다. 양의문 동쪽과 서쪽 행각에 굴뚝이 하나씩 있다(한국민족문화대백과 '경복궁' 사진 설명).
굴뚝의 글자(萬壽無疆·千世萬歲)는 널리 알려진 내용이지만 원문으로는 확인하지 못했다. 돌길의 모양, 계단 수, 아궁이 자리, 화분·등불·앙부일구 자리와 굴뚝의 무늬는 연출이다."""
import bpy,bmesh,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
import palace_real as PR,nature as N,kkotdam as K,apmadang as AP,jogak as J,jojeong as JJ,mulga as MG,deungrong as DR,madang as M,gates as GT,hyang as HY,lib
from lib import B
from jogak import V,bx,cp,el
A=np.asarray;RG=np.random.default_rng(2323);CN='28   내전 뜰  /  Inner court';G=.05;ST,DK,LT=JJ.ST,JJ.DK,JJ.LT;PAL=JJ.PAL;rgb=AP.rgb
HALL='강녕전 교태전 사정전 경성전 연생전 응지당 연길당 흠경각 함원전 만춘전 천추전 함홍각'.split();FRONT={'강녕전':(-.55,.55),'교태전':(-.55,0,.55),'사정전':(-.55,0,.55)}
def put(nm,me,x,y,z,a=0.,s=1.):
    o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(s,)*3 if not hasattr(s,'__len__') else s;N.coll(CN).objects.link(o);return o
def somae():return AP.proto('소맷돌 낮은',lambda:JJ.somae(.0145,1.98,1.10),'화강암 v06')
def agung(h=.0115):
    """온돌 아궁이: 돌 이맛돌과 무쇠 문"""
    b=V((-.62,-.20,-.02),(.62,.10,.94),h,ST,430);b.add(bx((-.43,-.05,.36),(.15,.10,.38),.03)).add(bx((.43,-.05,.36),(.15,.10,.38),.03),LT,.01).add(bx((0,-.065,.80),(.60,.115,.095),.035),None,.012).add(bx((0,-.06,.04),(.58,.12,.07),.03),None,.012)
    b.add(bx((0,.02,.40),(.30,.06,.36),.0),'1d1716');[b.add(bx((e*.142,-.055,.40),(.128,.018,.285),.012),'3b3634').add(bx((e*.142,-.075,.40),(.100,.010,.235),.008),'4a4441',.006).add(el((e*.045,-.095,.42),(.022,.022,.022)),'8a6a3a') for e in(-1,1)]
    for z in(.22,.58):[b.add(bx((e*.225,-.078,z),(.050,.012,.020),.004),'6a5a48') for e in(-1,1)]
    return b.wob(.03,.0014).floor(0)
# ---------- 기단 ----------
def bases(s,bk,names=HALL,cn=None):
    """상자였던 기단을 줄눈 있는 장대석과 갑석, 디딤 단으로 다시 쌓는다"""
    ag=AP.proto('아궁이',agung,'화강암 조각');sm=somae();n=0
    for nm in names:
        o=bpy.data.objects.get(nm if '기단' in nm else nm+' 기단')
        if not o:continue
        me=A([q.co[:] for q in o.data.vertices]);H=float(me[:,2].max())+o.location.z;t=me[me[:,2]>me[:,2].max()-.02];W,D=np.abs(t[:,0]).max(),np.abs(t[:,1]).max();a=o.rotation_euler[2];c,sn=cos(a),sin(a);ox,oy=o.location[:2];T=lambda u,v:(ox+c*u-sn*v,oy+sn*u+c*v);R=lambda u,v:(c*u-sn*v,sn*u+c*v)
        bk.box(ox,oy,H/2-.02,2*W-.30,2*D-.30,H-.06,'7d7466',a);W-=.06;D-=.06;m=max(1,round((H-.21)/.36));h=(H-.21)/m;rows=[(j*h,(j+1)*h,.04 if j==0 else 0.,1.1,2.1) for j in range(m)];rows[0]=(-.05,)+rows[0][1:]
        for p,q,no in(((-W,-D),(W,-D),(0,-1)),((W,-D),(W,D),(1,0)),((W,D),(-W,D),(0,1)),((-W,D),(-W,-D),(-1,0))):
            JJ.wall(s,T(*p),T(*q),R(*no),rows);k=.0 if no[1] else .5;e=np.sign(A(q,float)-A(p,float))*A([1,1]);p2,q2=A(p,float)+e*(k-.07*(k==0)),A(q,float)-e*(k-.07*(k==0));JJ.rim(s,T(*p2),T(*q2),R(*no),H,.07,.50,.21)
            i=A(no,float)*-.50;p3,q3=A(p,float)+e*.5+i,A(q,float)-e*.5+i;JJ.rim(s,T(*p3),T(*q3),R(*no),H-.006,.0,.72,.12)
        wx=W-1.1;us=[0] if wx<5 else [-wx*.5,wx*.5];ns=max(2,round((H-G)/.21));big=nm in FRONT
        for f in(-1,1):
            U=[wx*u for u in FRONT[nm]] if big and f<0 else us
            if nm=='강녕전' and f<0:continue   # 앞은 월대가 덮는다
            for u in U:
                b=1.30 if big else 1.15;x,y=T(u,f*(D+.05));JJ.steps(s,x,y,R(0,f),((-b,b),),H-G+.02,H,ns,.33)
                if big:
                    for e in(-1,1):
                        x,y=T(u+e*(b+.19),f*(D+.03));put('소맷돌',sm,x,y,0.,a+f*pi/2,(ns*.33/1.98,.92,(H+.02)/1.12))
        if nm in('강녕전','교태전','경성전','연생전','함원전'):   # 온돌채 옆구리의 아궁이
            for e in(-1,1):
                for v in((-.42,.42) if big else (0,)):x,y=T(e*(W+.05),v*D);put('아궁이',ag,x,y,G,a+e*pi/2,min(1.,(H-.20)/.94));n+=1
        bpy.data.objects.remove(o,do_unlink=True)
    print('아궁이',n)
def woldae(s,bk):
    """강녕전 월대와 어도"""
    o=bpy.data.objects.get('강녕전 월대')
    if o:bpy.data.objects.remove(o,do_unlink=True)
    for o in[o for o in bpy.data.objects if o.name.startswith('강녕전 드므')]:bpy.data.objects.remove(o,do_unlink=True)
    x0,yf,D,W,T=-.73,392.21,6.4,7.80,1.15;y0=yf-D;xa,xb=x0-W,x0+W;bk.box(x0,(y0+yf)/2,T/2-.03,2*W-.3,D-.2,T-.06,'7d7466');R_=[(-.05,.34,.06,1.4,2.4),(.34,.90,.0,1.2,2.2)]
    for p,q,no in(((xa,y0),(xb,y0),(0,-1)),((xb,y0),(xb,yf),(1,0)),((xa,yf),(xa,y0),(-1,0))):JJ.wall(s,p,q,no,R_)
    g=.11;JJ.rim(s,(xa-g,y0),(xb+g,y0),(0,-1),T,g,.50,.25);JJ.rim(s,(xb,y0+.5),(xb,yf),(1,0),T,g,.50,.25);JJ.rim(s,(xa,yf),(xa,y0+.5),(-1,0),T,g,.50,.25);MG.floor(s,xa+.5,xb-.5,y0+.5,yf-.02,T-.004,.96,.95,1.75)
    sm=somae();n=6;JJ.steps(s,x0,y0-.08,(0,-1),((-2.9,-.95),(-.95,.95),(.95,2.9)),T-G+.02,T,n,.33);S=[(x0+e*3.08,y0-.06,-pi/2) for e in(-1,1)];ym=y0+D*.55
    for e in(-1,1):JJ.steps(s,x0+e*(W+.08),ym,(e,0),((-1.15,1.15),),T-G+.02,T,n,.33);S+=[(x0+e*(W+.06),ym+f*1.33,0 if e>0 else pi) for f in(-1,1)]
    for x,y,a in S:put('소맷돌',sm,x,y,.03,a)
    ds=AP.proto('드므 받침',lambda:J.dais(.80,.26,.0135),'화강암 v06');dm=AP.proto('드므',JJ.deumeu,'옹기')
    for e in(-1,1):put('드므 받침',ds,x0+e*(W-1.25),y0+1.35,T-.01,.2*e,.86);put('드므',dm,x0+e*(W-1.25),y0+1.35,T+.21,.3*e,.86)
    return x0,y0
def lane(s,x,ya,yb,w=(.95,1.45),z=.20):
    """돌길: 가운데가 한 단 높은 어도와 양옆 길. 결은 y축"""
    def row(a,b,zz,lo,hi,h):y=ya+JJ.cut(yb-ya,lo,hi);n=len(y)-1;AP.stones(s,np.full(n,x+(a+b)/2),(y[1:]+y[:-1])/2,b-a-.014,np.diff(y)-.014,0,zz-h,h+RG.uniform(-.004,.004,n),AP.col(PAL,n),.024)
    row(-w[0],0.,z,.9,1.7,.15);row(0.,w[0],z,.9,1.7,.15)
    for e in(-1,1):row(*sorted((e*w[0],e*(w[0]+w[1]*.55))),z-.07,.8,1.5,.12);row(*sorted((e*(w[0]+w[1]*.55),e*(w[0]+w[1]))),z-.07,.9,1.6,.12);row(*sorted((e*(w[0]+w[1]),e*(w[0]+w[1]+.22))),z-.04,1.2,2.1,.20)
    return w[0]+w[1]+.22
def path(x0,x1,y0,y1):
    """부드럽게 흩어지는 가장자리"""
    return lambda x,y:np.clip((.55-np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1))-.45*np.sin(x*1.3+y*.7)*np.cos(y*.9))/.7,0,1)*.96
# ---------- 양의문과 굴뚝 ----------
GX,GY=1.14,416.62
def openwing():
    """행각 한가운데를 문 너비만큼 비운다"""
    k=0
    for o in list(bpy.data.objects):
        if not o.name.startswith('전각 279961706') or o.type!='MESH':continue
        bm=bmesh.new();bm.from_mesh(o.data);mw=o.matrix_world;w=2.05 if '지붕' not in o.name else 2.3;F=[]
        for f in bm.faces:
            c=mw@f.calc_center_median()
            if abs(c.x-GX)<w and 412.<c.y<421.5:F.append(f)
        k+=len(F);bmesh.ops.delete(bm,geom=F,context='FACES');bm.to_mesh(o.data);bm.free()
    print('비운 면',k)
def word(t,sz,col='74301d'):
    nm='글자 '+t+str(sz);me=bpy.data.meshes.get(nm)
    if me:return me
    cu=bpy.data.curves.new('tmp','FONT');cu.body=t;cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf',check_existing=True);cu.align_x='CENTER';cu.align_y='CENTER';cu.size=sz;cu.extrude=.014;cu.offset=.020;cu.resolution_u=6;ob=bpy.data.objects.new('tmp',cu);bpy.context.scene.collection.objects.link(ob);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));bpy.data.objects.remove(ob);bpy.data.curves.remove(cu);me.name=nm
    v=A([q.co[:] for q in me.vertices]);v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2;v=np.c_[v[:,0],-v[:,2],v[:,1]];me.vertices.foreach_set('co',v.astype('f').ravel());a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.tile(np.r_[rgb(col),1].astype('f'),len(v)));me.materials.clear();me.materials.append(bpy.data.materials['회벽']);me.use_fake_user=True;return me
def stack(x,y,txt):
    """행각 앞에 붙여 쌓은 벽돌 굴뚝. 앞면에 넉 자를 세로로 박는다"""
    s,m,b=K.Q(),K.Q(),K.Q();W,D,H=2.30,1.25,5.35;f=K.Face(x,y,-pi/2);F=[(K.Face(x-W/2,y,-pi/2),W),(K.Face(x+W/2,y,0),D),(K.Face(x-W/2,y+D,pi),D),(K.Face(x+W/2,y+D,pi/2),W)]
    for g,L in F:
        m.grid(g(*np.meshgrid(A([0,L]),A([0.]),A([0,H]),indexing='ij')).reshape(1,2,2,3),A(rgb(K.CREAM)))
        for j,(z,h) in enumerate(((.0,.30),(.31,.24))):n=max(1,round(L/.95));u=(np.arange(n)+.5)*L/n;s.pillow(g,u,np.full(n,z+h/2),L/n-.014,h-.012,.02 if j else .07,.05,K.col(K.STN,n),.02)
        K.tight(b,g,0,L,.57,H-.34)
        for j,(z,h,pr) in enumerate(((H-.34,.09,.05),(H-.25,.09,.10),(H-.16,.09,.16),(H-.07,.09,.22))):n=max(2,round(L/(.17 if j==1 else .30)));u=(np.arange(n)+.5)*L/n;b.pillow(g,u,np.full(n,z+h/2),L/n*(.62 if j==1 else 1)-.008,h-.008,0,pr+.02,K.col(K.ORG if j!=2 else ['e9dac4'],n),.03,4)
    # 글자판 네 칸: 흰 바탕, 벽돌 테두리
    pw,ph,z0=1.16,.92,.90
    for i,t in enumerate(txt):
        z=z0+(3-i)*(ph+.075);u=W/2
        m.box(F[0][0],u-pw/2,u+pw/2,-.05,.030,z,z+ph,'f1e6d2');n=9
        for zz in(z-.036,z+ph+.036):b.pillow(F[0][0],u-pw/2+(np.arange(n)+.5)*pw/n,np.full(n,zz),pw/n-.012,.058,0,.062,K.col(K.ORG,n),.02,4)
        k=6
        for uu in(u-pw/2-.036,u+pw/2+.036):b.pillow(F[0][0],np.full(k,uu),z+(np.arange(k)+.5)*ph/k,.058,ph/k-.012,0,.062,K.col(K.ORG,k),.02,4)
        q=put('굴뚝 글자',word(t,1.02),x,y-.036,G+z+ph/2)
    for e in(-1,1):   # 양옆 무늬 줄
        for i in range(4):K.hang('굴뚝 무늬판',K.field('삿',.35,i%2),F[0][0],W/2+e*(pw/2+.31)-.175,.018,z0+i*.995+.02,1.,G)
    r=K.make('양의문 굴뚝',[(s,'화강암 v06'),(m,'회벽'),(b,'회벽')],CN);r.location.z=G;t,l=K.Q(),K.Q();LW_=W+.62;hw=D/2+.40;K.giwa(t,l,LW_,hw,.50,0.,.30,1.12);r=K.make('양의문 굴뚝 지붕',[(t,'기와 v06'),(l,'회벽')],CN);cy=y+D/2;zr=H+.17;r.location=(x-LW_/2,cy,zr);c=K.cap('양의문 굴뚝 끝',hw,.50,0.,1.12).data
    for e in(-1,1):o=put('굴뚝 박공',c,x+e*LW_/2,cy,zr,0 if e<0 else pi)
    q=bpy.data.objects.get('양의문 굴뚝 끝')
    if q:bpy.data.objects.remove(q)
    g,h=K.Q(),K.Q();TL=K.TL   # 연가 여섯
    for i in range(6):
        u=(i-2.5)*.37
        for k in range(4):
            a2=k*pi/2;ff=K.Face(u+.115*cos(a2),.115*sin(a2),a2);g.pillow(ff,[0],[.20],.22,.40,-.02,.028,A([rgb(['4a4446','544c4c','433e42'][i%3])]),.03,6,0);h.relief(ff,0,.25,.052,.085,pi/2,.004,.006,'0d0c0e');g.pillow(ff,[0],[.43],.34,.07,.03,.035,A([rgb(TL[i%4])]),.06,6,0)
            P=A([[(ff(-.19,.075,.46)),(ff(-.03,-.095,.60))],[(ff(.19,.075,.46)),(ff(.03,-.095,.60))]]);g.grid(P[None],A(rgb(TL[(i+k)%4]))*1.1)
        for e in(-1,1):g.relief(K.Face(u,e*.03,e*pi/2),0,.63,.050,.055,0,-.0,.055,TL[2],TL[0])
    r=K.make('양의문 연가',[(g,'기와 v06'),(h,'단청 나무')],CN);r.location=(x,cy,zr+.50+.22)
def yangui(s):
    openwing();y,dv=lib.V10,lib.DETAIL;lib.V10=lib.DETAIL=True;PR.house('양의문',GX,GY,7.4,7.2,0.,cn=CN,h=3.75,pod=.66,ridge=True,doors='open');nm=['양의문 기단','양의문 목조','양의문 지붕'];e=min(2.3,.19*7.2+.35);wx,dy=7.4/2-e,7.2/2-e;w=B('양의문 문짝','단청 나무',CN)
    # 접이문 여섯 짝: 가운데 두 짝은 열고 양옆 두 짝씩 접었다
    z0,z1=.86,3.05;yy=GY;w.box(GX,yy,z0-.05,2*wx,.24,.16,'8c2c1e');w.box(GX,yy,z1+.09,2*wx,.24,.18,'8c2c1e');w.box(GX,yy,z1+.62,2*wx,.10,.10,'8c2c1e')
    for x in np.linspace(-wx+.25,wx-.25,13):w.box(GX+x,yy,z1+.42,.055,.055,.56,'a63a26')
    def leaf(x0_,y0_,a,L=.62):
        c,sn=cos(a),sin(a);P=lambda u,o,z:(x0_+c*u-sn*o,y0_+sn*u+c*o,z);w.box(*P(L/2,0,(z0+z1)/2+.03),L-.02,.055,z1-z0-.04,'2f7d62',a);w.box(*P(L/2,-.034,z0+.42),L-.16,.02,.58,'a63a26',a);w.box(*P(L/2,-.034,z0+1.45),L-.16,.02,1.18,'c9593a',a)
        for k in range(1,4):w.box(*P(L/2,-.046,z0+.86+k*.295),L-.16,.02,.035,'2f7d62',a);
        for k in(-1,1):w.box(*P(L/2+k*.11,-.046,z0+1.45),.030,.02,1.18,'2f7d62',a)
        w.orb(*P(L-.09,-.06,z0+1.02),.035,.035,.035,'d9a441',10,6)
    for e_ in(-1,1):   # 문 양옆, 잘린 행각 지붕의 끝을 널과 박공으로 막는다
        x=GX+e_*2.27;Y0,Y1,YM,Z0,ZM=413.35,419.95,GY-.02,3.42,5.42;q=[(Y0,Z0),(Y1,Z0),(Y1,Z0+.16),(YM,ZM),(Y0,Z0+.16)];k=len(q);V_=[(x+d,y_,z_) for d in(-.04,.04) for y_,z_ in q];w.mesh(V_,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)],'7c4a34')
        for ya_,yb_ in((Y0-.12,YM),(Y1+.12,YM)):w.beam((x-e_*.07,ya_,Z0+.12),(x-e_*.07,yb_,ZM+.03),.085,'9b2f20',4)
        w.box(x,GY,(.62+Z0)/2,.10,5.05,Z0-.62,'c98f6c')
    for e_ in(-1,1):
        x=GX+e_*(wx-.10);a=pi/2 if e_<0 else pi/2;leaf(x,yy+.02,pi/2+e_*.10);leaf(x-e_*.12,yy+.05,pi/2+e_*.02);leaf(x-e_*.24,yy+.05,pi/2-e_*.12)
    nm.append(w.done().name);nm.append(GT.sign('양의문 현판',CN,'門儀兩',dy+.62,3.98,1.75,.62,.50,tilt=.24,y0=GY,x0=GX));HY.finish([n for n in nm if n in bpy.data.objects and n!='양의문 문짝']);lib.V10,lib.DETAIL=y,dv
    for n in list(bpy.data.objects):
        if n.name.startswith('양의문 기단'):bpy.data.objects.remove(n,do_unlink=True)
    W,D=wx+1.10,dy+1.32;bk=B('양의문 속돌','화강암 v06',CN);bk.box(GX,GY,.34,2*W-.3,2*D-.3,.62,'7d7466');bk.done();H=.72;R_=[(-.05,.27,.04,1.0,1.7),(.27,.53,0.,1.0,1.7)]
    for p,q,no in(((-W,-D),(W,-D),(0,-1)),((W,-D),(W,D),(1,0)),((W,D),(-W,D),(0,1)),((-W,D),(-W,-D),(-1,0))):
        p,q=(GX+p[0],GY+p[1]),(GX+q[0],GY+q[1]);JJ.wall(s,p,q,no,R_);JJ.rim(s,p,q,no,H,.06,.46,.19)
    MG.floor(s,GX-W+.46,GX+W-.46,GY-D+.46,GY+D-.46,H-.01,.9,.8,1.4);sm=somae()
    for f in(-1,1):
        JJ.steps(s,GX,GY+f*(D+.05),(0,f),((-1.45,1.45),),H-G+.02,H,3,.34)
        for e_ in(-1,1):put('소맷돌',sm,GX+e_*1.63,GY+f*(D+.03),.0,f*pi/2,(3*.34/1.98,.9,.66))
    stack(GX-5.30,412.45,'萬壽無疆');stack(GX+5.30,412.45,'千世萬歲');return GY-D-1.1,GY+D+1.1
def props(s):
    rs=random.Random(23);p=K.Q();j_=K.Q();ds=AP.proto('여덟모 받침',lambda:J.dais(.95,.62,.0135),'화강암 조각')
    put('여덟모 받침',ds,5.6,337.6,G-.01,.2);put('앙부일구',AP.proto('앙부일구',J.angbu,'옹기'),5.6,337.6,G+.60,.3)
    for x,y,k in((-6.4,432.6,0),(7.7,432.6,1),(-9.2,432.9,1),(10.5,432.9,0),(-5.2,340.2,0),(4.2,340.2,1),(-8.6,340.4,1),(7.6,340.4,0),(-2.6,411.4,0),(4.9-.1,411.4,1)):   # 분재와 꽃 화분
        AP.stones(s,x,y,.84,.84,0,0,.36,AP.col(PAL,1),.04);M.pot(j_,x,y,1.22,('39424a','e8e4da')[k]);z=G+.80
        if k==0 and '소나무 0' in bpy.data.objects:
            me=bpy.data.objects['소나무 %d'%rs.randrange(4)].data;h=max(v.co.z for v in me.vertices);q=1.55/h;put('분 소나무',me,x,y,z,rs.uniform(0,tau),(q*1.1,q*1.1,q))
        else:
            import kkot;kkot.bush(('모란','영산홍','철쭉')[rs.randrange(3)],x,y,z-.06,.50,CN,rs)
    gs=[m for m in bpy.data.meshes if m.name.startswith('원형 괴석')]or[o.data for o in bpy.data.objects if o.name.startswith('괴석')]
    for i,(x,y) in enumerate(((-13.6,430.4),(14.9,430.4),(-15.5,338.6),(14.6,338.6))):   # 돌 받침 위의 괴석
        put('괴석 받침',AP.proto('드므 받침',lambda:J.dais(.80,.26,.0135),'화강암 v06'),x,y,G,.3)
        if gs:put('괴석',gs[i%len(gs)],x,y,G+.24,i*1.9,.62)
    K.make('내전 화분',[(j_,'옹기')],CN)
def lamps():
    if '내전 등대' in bpy.data.objects:return
    w,s,b=B('내전 등대','단청 나무',CN),B('내전 등 받침','화강암 v06',CN),B('내전 등 비단','등 비단',CN,smooth=True);L={}
    def light(x,y,z,en,r=.2):
        d=L.get((en,r))
        if not d:d=L[en,r]=bpy.data.lights.new(f'내전 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=r
        o=bpy.data.objects.new('내전 등 빛',d);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    P=[(GX+e*3.6,y,e,70) for y in(424.4,430.6) for e in(-1,1)]+[(e*3.6-.3,y,e,70) for y in(335.2,340.6) for e in(-1,1)]+[(GX+e*2.5,410.9,e,60) for e in(-1,1)]
    for n,(x,y,e,en) in enumerate(P):DR.stand(w,s,b,x,y,G-.02,e,1900+n);light(x-e*.27,y,1.18,en)
    light(GX,415.0,3.6,60,.3);light(GX,418.6,3.6,60,.3)
    for e in(-1,1):light(GX+e*5.3,410.8,1.5,60,.4)
    DR.nolight([w.done(),DR.soft(b.done())]);s.done()
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2323);s,soil=K.Q(),K.Q();bk=B('내전 속돌','화강암 v06',CN);bases(s,bk);x0,y0=woldae(s,bk);bk.done();ya,yb=yangui(s);gr=[]
    hw=lane(s,x0,370.5,y0-2.12);lane(s,GX-.2,yb+.1,434.85-2.1);lane(s,-.45,332.7,341.9-1.9);lane(s,GX,409.5+1.0,ya-.05,(.8,.9))
    X=GX-.2
    for nm,box,f,sp in(('교태전 뜰 박석',(-14,16,421.0,434.2),lambda x,y:np.maximum(path(X-6.4,X+6.4,422.6,432.2)(x,y),path(-13,15,431.0,433.6)(x,y))*(np.abs(x-X)>hw+.28),.66),('사정전 뜰 박석',(-26,26,333.0,341.2),lambda x,y:np.maximum(path(-7.2,6.4,333.6,340.4)(x,y),path(-24.5,23.5,336.2,338.4)(x,y))*(np.abs(x+.45)>hw+.28),.66),('강녕전 뒤 박석',(-20,20,409.6,412.6),lambda x,y:path(-19,19,410.2,411.6)(x,y)*(np.abs(x-GX)>1.95),.60),('경성전 앞 박석',(-28.2,-18,376,400),lambda x,y:path(-27.0,-24.9,376.5,399.5)(x,y),.62),('연생전 앞 박석',(17,28,376,400),lambda x,y:path(23.9,26.0,376.5,399.5)(x,y),.62)):gr.append(M.flags(nm,box,f,sp,q=s,und=soil))
    props(s);K.make('내전 돌',[(s,'화강암 v06')],CN);K.make('내전 흙',[(soil,'마사토')],CN);g=np.concatenate([q for q in gr if len(q)]);g=g[RG.random(len(g))<.62];N.scatter('내전 틈 풀',np.c_[g,np.full(len(g),G+.01)],RG.uniform(.35,1.05,len(g)),'풀',CN);lamps();random.setstate(st);print('틈 풀',len(g))
