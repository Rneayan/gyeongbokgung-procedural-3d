"""v18 금천과 영제교: 흥례문과 근정문 사이의 물길, 무지개다리, 물길을 내려다보는 돌짐승 넷.
물길의 자리와 폭, 다리 앞뒤 길이는 OSM 좌표(대은암천 612929594, 다리 길 381956900)를 따랐다. 그전 판은 y=163에 추정으로 두었다.
돌짐승 넷이 다리 양옆에 둘씩 있고 표정과 자세가 다르다는 점은 자료로 확인했다. 깊이, 홍예 치수, 난간 기둥의 짐승, 다리발의 도깨비 얼굴은 연출이다."""
import bpy,bmesh,math,random
import numpy as np
from math import sin,cos,pi,tau
from lib import B
import nature as N,kkotdam as K,madang as M,apmadang as AP,jogak as J
from jogak import V,el,cp,bx,sy,mix,ST,LT,DK,spir
A=np.asarray;RG=np.random.default_rng(1818);rgb=AP.rgb;col=AP.col if hasattr(AP,'col') else K.col
CN='22   금천과 영제교  /  Bridge';G=.095
Y0,Y1=147.75,152.35;YC=(Y0+Y1)/2;XE=48.75;HW=5.15;BA,BB=143.6,156.5;WZ=-1.22;BED=-1.62
deck=lambda y:.17+.58*(1-((np.asarray(y,float)-YC)/((BB-BA)/2+.05))**2)
# ---------- 조각 ----------
def mane(b,c,r,cs,D):
    """소라처럼 말린 갈기"""
    for x,y,z,q in cs:
        b.add(el((x,y,z),(q,q*.92,q)),None,.008)
def cheonrok(i,h=.0105):
    """물길을 내려다보는 천록. 머리는 -y 쪽으로 가장자리를 넘는다. i마다 고개와 표정이 다르다"""
    b=V((-.62,-1.22,-.26),(.62,1.16,1.02),h,ST,40+i);D=mix(ST,DK,.42);L=mix(ST,'fff4dc',.22);S=lambda c,r,**k:sy(el(c,r,**k));w=(.30,-.22,.10,-.34)[i];hz=(0,.05,-.02,.03)[i];c0,s0=cos(w),sin(w)
    H=lambda x,y,z:(x*c0-(y+.42)*s0,x*s0+(y+.42)*c0-.42,z+hz);HE=lambda c,r,rx=0:el(H(*c),r,rx,0,w)
    b.add(cp([(0,.72,.27),(0,.35,.33),(0,-.05,.36),(0,-.34,.40)],[.27,.30,.30,.27]),None,.04).add(S((.27,.52,.25),(.20,.33,.27)),None,.05).add(S((.25,-.20,.33),(.15,.21,.24)),None,.05)   # 몸, 엉덩이, 어깨
    b.add(sy(cp([(.30,.62,.10),(.40,.36,.09),(.41,.10,.085)],[.12,.105,.085])),None,.03).add(sy(el((.42,.04,.075),(.105,.15,.078))),None,.02)   # 뒷다리
    b.add(sy(cp([(.30,-.14,.28),(.39,-.02,.13),(.36,-.38,.10),(.33,-.62,.085)],[.125,.105,.088,.080])),None,.03).add(sy(el((.33,-.70,.075),(.112,.145,.080))),None,.02)   # 앞다리로 가장자리를 짚는다
    for x0,y0 in((.33,-.80),(.42,-.07)):
        for d in(-.052,0,.052):b.add(sy(el((x0+d,y0,.055),(.030,.050,.045))),None,.006).add(sy(cp([(x0+d,y0-.035,.050),(x0+d,y0-.075,.022)],[.014,.005])),L,.003)
    b.add(cp([H(0,-.28,.42),H(0,-.52,.48),H(0,-.70,.44)],[.235,.215,.20]),None,.05).add(HE((0,-.74,.45),(.225,.235,.205),-.25),None,.04)   # 목과 머리
    b.add(HE((0,-.965,.335),(.165,.150,.115),-.30),None,.035).add(HE((0,-.93,.235),(.140,.140,.062),-.25),None,.02)   # 주둥이와 턱
    b.cut(HE((0,-1.02,.268),(.165,.12,(.012,.030,.012,.026)[i]),-.28),.006,mix(ST,'3a3029',.75))
    b.add(HE((0,-1.105,.395),(.060,.042,.042)),None,.012);[b.cut(HE((e*.032,-1.145,.388),(.016,.018,.014)),.003,DK) for e in(-1,1)]
    for e in(-1,1):
        b.add(HE((e*.115,-.905,.505),(.066,.058,.062)),L,.006).add(HE((e*.118,-.950,.505),(.030,.022,.034)),mix(ST,'2c2723',.8),.002)
        b.add(cp([H(e*.035,-.955,.555),H(e*.115,-.945,.590),H(e*.205,-.860,.575)],[.022,.034,.016]),None,.010)   # 눈썹
        b.add(cp([H(e*.17,-.70,.56),H(e*.255,-.60,.625),H(e*.29,-.50,.60)],[.050,.042,.012],(1,1,1)),None,.012)   # 귀
        b.add(cp([H(e*.10,-1.02,.300),H(e*.105,-1.045,.225)],[.016,.005]),LT,.002)
        b.add(HE((e*.135,-.93,.335),(.065,.085,.060)),None,.02)
        for k,(y,z,q) in enumerate(((-.60,.33,.082),(-.49,.24,.078),(-.46,.44,.080),(-.36,.33,.074),(-.52,.58,.070),(-.38,.55,.068))):
            p=H(e*(.215+.012*(k%2)),y,z);b.add(el(p,q),None,.008);b.line(spir(p[1],p[2],q*.74,1.0+k,1.0,1),.0180,.050,'4c463e','오' if e>0 else '왼',.95)   # 갈기 소용돌이
    b.add(cp([H(0,-.80,.625),H(0,-.66,.72),H(0,-.50,.735),H(0,-.40,.69)],[.046,.042,.032,.010]),L,.012);[b.line([H(-.05,y,z+.03),H(.05,y,z+.03)],.007,.006,DK) for y,z in((-.74,.68),(-.66,.72),(-.58,.735))]   # 외뿔
    if i==3:b.add(cp([H(0,-1.02,.255),H(.015,-1.10,.215),H(.025,-1.125,.135)],[.050,.048,.030],(1,.6,1)),mix(ST,'b98a78',.45),.004)   # 혀를 내민 하나
    if i==1:b.add(HE((0,-1.06,.262),(.035,.035,.030)),LT,.002)   # 구슬을 문 하나
    for k in range(9):   # 등줄기
        y=.70-k*.135;z=b.hit([(0,y)],'위')[0][2];b.add(el((0,y,z-.004),(.034,.062,.046)),None,.010)
    scales(b)
    hug=lambda Q,q:b.add(sy(cp(b.hit(Q,'오'),q)),None,.010)
    hug([(-.02,.30),(.08,.40),(.20,.44),(.33,.43)],[.050,.046,.034,.010]);hug([(.00,.20),(.10,.27),(.21,.30),(.31,.28)],[.042,.038,.028,.009])   # 어깨 불꽃 갈기
    for e in(-1,1):
        v='오' if e>0 else '왼'
        for cy,cz,q in((.55,.27,.150),(-.17,.38,.110)):Q=spir(cy,cz,q,.4,1.6,1);b.line(Q,.022,.034,DK,v,.62)
    b.add(cp([(0,.88,.24),(.02,1.02,.40),(-.03,1.00,.60),(.05,.86,.70),(.10,.80,.62)],[.085,.080,.075,.060,.030]),None,.02);[b.add(cp([(0,.98,.42),(x*.6,1.02,.60),(x,.96,.74)],[.040,.034,.010]),None,.012) for x in(-.16,.15)]
    return b.wob(.10,.0028)
def scales(b,d=.125,amp=.040):
    """등을 덮은 비늘. 뒤쪽 비늘이 앞쪽 비늘을 덮고 끝이 들린다"""
    X,Y,Z=np.meshgrid(*b.ax,indexing='ij');k=(np.abs(b.D)<4*b.h)&(Y>-.24)&(Y<.86)&(Z>.20);x,y,z=X[k],Y[k],Z[k];u=np.arctan2(x,z-.10)*.42;best=np.zeros(len(x));got=np.zeros(len(x),bool);rim=np.zeros(len(x))
    for r in range(9,-4,-1):   # 머리 쪽부터 얹어 끝이 꼬리 쪽 비늘을 덮는다
        cy=.80-r*d;off=(r%2)*.5;c=(np.round(u/d-off)+off)*d;e=np.sqrt(((u-c)/(d*.60))**2+((y-cy)/(d*1.02))**2);m=(e<1)&~got&(y>cy-d*.35);best[m]=(.15+.85*e[m]**2);rim[m]=np.clip((e[m]-.80)/.2,0,1);got|=m
    f=np.clip((np.abs(u)-.045)/.03,0,1)*np.clip((.50-np.abs(u))/.06,0,1)*np.clip((y+.24)/.08,0,1)*np.clip((.86-y)/.10,0,1);b.D[k]-=(amp*best*f).astype('f');q=((1-best)*.55*f*got+(~got)*.5*f)[:,None];b.C[k]=b.C[k]*(1-q)+rgb(DK)*q
def yong(h=.0082):
    """난간 끝 기둥에 앉은 작은 용"""
    b=V((-.24,-.36,-.02),(.24,.28,.70),h,ST,50);S=lambda c,r,**k:sy(el(c,r,**k));L=mix(ST,'fff4dc',.25)
    b.add(bx((0,0,.02),(.17,.19,.03),.012),None,.004).add(cp([(0,.09,.12),(0,.07,.26),(0,-.02,.42)],[.135,.130,.105]),None,.03).add(S((.105,.05,.12),(.075,.125,.10)),None,.02).add(sy(cp([(.085,-.05,.32),(.105,-.12,.18),(.095,-.14,.07)],[.050,.042,.036])),None,.015).add(sy(el((.095,-.165,.065),(.045,.060,.032))),None,.01)
    b.add(el((0,-.075,.50),(.108,.125,.098)),None,.03).add(el((0,-.205,.475),(.075,.085,.055)),None,.02).add(el((0,-.19,.418),(.062,.075,.026)),None,.01);b.cut(bx((0,-.235,.440),(.09,.07,.007),.003),.003,'463d36');b.add(S((.030,-.275,.500),(.024,.022,.020)),None,.006)
    b.add(S((.058,-.155,.555),(.030,.027,.029)),L,.004).add(S((.060,-.178,.556),(.013,.010,.015)),DK,.002);b.add(sy(cp([(.045,-.03,.58),(.075,.05,.65),(.070,.12,.67)],[.022,.017,.006])),L,.006).add(sy(cp([(.095,-.05,.52),(.155,.0,.545)],[.028,.010])),None,.006)
    for y,z,q in((-.02,.45,.045),(.05,.40,.044),(.03,.50,.042),(.09,.31,.040)):b.add(S((.095,y,z),q),None,.006);[b.line(spir(y,z,q*.72,1.,1.05,1),.0095,.015,DK,v,.7) for v in('오','왼')]
    b.add(cp([(0,.19,.10),(.03,.235,.24),(-.01,.20,.36)],[.045,.036,.010]),None,.01);b.add(sy(cp([(.05,-.262,.455),(.115,-.25,.42),(.13,-.20,.36)],[.009,.009,.003])),L,.003)
    return b.wob(.07,.0018)
def gwi(h=.012):
    """다리발의 도깨비 얼굴"""
    b=V((-.52,-.30,-.46),(.52,.10,.46),h,ST,51);S=lambda c,r,**k:sy(el(c,r,**k));L=mix(ST,'fff4dc',.25);b.add(bx((0,.03,0),(.47,.07,.41),.03),None,.01).add(el((0,-.02,.0),(.37,.14,.34)),None,.04)
    b.add(S((.155,-.135,.105),(.085,.065,.082)),L,.012).add(S((.155,-.190,.105),(.036,.022,.036)),DK,.003).add(el((0,-.175,.0),(.085,.075,.070)),None,.02).add(S((.070,-.150,-.020),(.050,.045,.040)),None,.012);b.add(sy(cp([(.040,-.15,.185),(.150,-.165,.230),(.300,-.11,.215),(.36,-.08,.29)],[.034,.044,.036,.010])),None,.012)
    b.cut(el((0,-.165,-.165),(.225,.075,.070)),.01,'4a4038');[b.add(bx((x,-.145,-.135),(.024,.022,.030),.008),LT,.002) for x in(-.13,-.078,-.026,.026,.078,.13)];b.add(sy(cp([(.165,-.16,-.21),(.178,-.185,-.115)],[.026,.007])),LT,.003);b.add(sy(cp([(.10,-.10,.30),(.19,-.13,.40),(.30,-.10,.42)],[.045,.034,.010])),L,.012)
    for x,z,q in((.36,.10,.075),(.38,-.04,.072),(.34,-.17,.072),(.25,-.29,.070),(.12,-.34,.062)):b.add(S((x,-.06,z),(q,q*.9,q)),None,.008);Q=spir(x,z,q*.72,1.5,1.2,-1);b.line(Q,.008,.012,DK,mir=True)
    return b.wob(.09,.0025)
# ---------- 땅 ----------
def clip(P,ax,v,s):
    """볼록 다각형에서 s*(축-v)<=0인 쪽만 남긴다"""
    o=[]
    for a,b in zip(P,P[1:]+P[:1]):
        da,db=s*(a[ax]-v),s*(b[ax]-v)
        if da<=0:o.append(a)
        if (da<0<db) or (db<0<da):t=da/(da-db);o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return o
def punch(bm,D,x0,x1,y0,y1):
    """삼각형에서 네모 구멍을 빼고 남은 조각을 다시 잇는다. 높이·색·결 좌표는 원래 면에서 그대로 옮긴다"""
    LL=[l for k in('uv','float_color','color') for l in getattr(bm.loops.layers,k).values()];VL=[l for k in('float_color','color') for l in getattr(bm.verts.layers,k).values()];dead=[];n=0
    val=lambda q,l:A(q[l].uv if hasattr(q[l],'uv') else q[l],float)
    for f in D:
        f.normal_update();P=[(v.co.x,v.co.y) for v in f.verts]
        if abs(f.normal.z)<.05:
            if all(x0<=x<=x1 and y0<=y<=y1 for x,y in P):dead.append(f)
            continue
        mid=clip(clip(P,0,x0,-1),0,x1,1);R=[clip(P,0,x0,1),clip(P,0,x1,-1),clip(mid,1,y0,1),clip(mid,1,y1,-1)]
        M=np.linalg.inv(A([(x,y,1.) for x,y in P]));up=f.normal.z>0;Z=A([v.co.z for v in f.verts]);lv=[A([val(q,l) for q in f.loops]) for l in LL];vv=[A([val(v,l) for v in f.verts]) for l in VL]
        for Q in R:
            Q=[q for i,q in enumerate(Q) if i==0 or math.dist(q,Q[i-1])>1e-5]
            if len(Q)<3 or abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(Q,Q[1:]+Q[:1])))<1e-7:continue
            W=[A([x,y,1.])@M for x,y in Q];V=[bm.verts.new((x,y,float(w@Z))) for (x,y),w in zip(Q,W)];g=bm.faces.new(V);g.material_index=f.material_index;g.smooth=f.smooth
            for v,w in zip(V,W):
                for l,c in zip(VL,vv):v[l]=w@c
            for q,w in zip(g.loops,W):
                for l,c in zip(LL,lv):
                    if hasattr(q[l],'uv'):q[l].uv=w@c
                    else:q[l]=w@c
        dead.append(f);n+=1
    bmesh.ops.delete(bm,geom=dead,context='FACES');return n
def cutground():
    """물길 자리의 땅을 네모로 도려낸다"""
    for nm in('마당 박석','궁 안 마사토','보행 포장 · 서쪽 보행로와 광장','북악산 · 실제 지형'):
        o=bpy.data.objects.get(nm)
        if not o:print('없음',nm);continue
        bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);im=o.matrix_world.inverted();print(nm,'방향',[round(q,3) for q in o.matrix_world.to_euler()]);x0,x1,y0,y1=-XE,XE,Y0,Y1
        def near():return [f for f in bm.faces if min(v.co.x for v in f.verts)<x1 and max(v.co.x for v in f.verts)>x0 and min(v.co.y for v in f.verts)<y1 and max(v.co.y for v in f.verts)>y0]
        if nm=='마당 박석':   # 예전 추정 자리의 다리·물·둑과 새 다리 밑의 길돌을 덩어리째 뺀다
            bm.verts.ensure_lookup_table();seen=set();dead=[]
            for v in bm.verts:
                if v.index in seen:continue
                st=[v];seen.add(v.index);g=[]
                while st:
                    u=st.pop();g.append(u)
                    for e in u.link_edges:
                        w=e.other_vert(u)
                        if w.index not in seen:seen.add(w.index);st.append(w)
                xs=[u.co.x for u in g];ys=[u.co.y for u in g];zs=[u.co.z for u in g];old=min(ys)>158.6 and max(ys)<167.4;new=min(ys)>BA-.9 and max(ys)<BB+.9 and max(abs(min(xs)),abs(max(xs)))<HW+1.2;bank=max(ys)-min(ys)<60 and min(ys)>Y0-1.3 and max(ys)<Y1+1.3
                under=min(ys)>142.3 and max(ys)<167.8 and max(abs(min(xs)),abs(max(xs)))<48.7 and max(zs)-min(zs)<.35 and max(xs)-min(xs)<3.4   # 새 박석 밑에 남아 비집고 나오던 옛 박석
                if old or new or bank or under:dead+=g
            bmesh.ops.delete(bm,geom=dead,context='VERTS');print('뺀 옛 다리 돌',len(dead))
        bmesh.ops.triangulate(bm,faces=near());D=near();n=punch(bm,D,x0,x1,y0,y1);bm.transform(im);bm.to_mesh(o.data);bm.free();o.data.update();print('도려냄',nm,n)
    for o in bpy.data.objects:   # 심어 둔 풀·잔돌은 크기를 0으로
        if o.type!='MESH' or '크기' not in o.data.attributes:continue
        n=len(o.data.vertices);v=np.empty(n*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=(np.abs(v[:,0])<XE+.3)&(v[:,1]>Y0-1.1)&(v[:,1]<Y1+1.1)&(v[:,2]<3)|(np.abs(v[:,0])<HW+.5)&(v[:,1]>BA-.4)&(v[:,1]<BB+.4)&(v[:,2]<3)
        if k.any():a=o.data.attributes['크기'];c=np.empty(n,'f');a.data.foreach_get('value',c);c[k]=0;a.data.foreach_set('value',c);o.data.update()
    for nm in('마당 낙엽','담 밑 마른 잎'):
        o=bpy.data.objects.get(nm)
        if not o:continue
        n=len(o.data.vertices);v=np.empty(n*3,'f');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=(np.abs(v[:,0])<XE)&(v[:,1]>Y0-.3)&(v[:,1]<Y1+.3);v[k,2]=-60;o.data.vertices.foreach_set('co',v.ravel());o.data.update()
def movetrees():
    """추정 자리에 맞춰 심었던 물가 나무를 새 물가로 옮긴다"""
    n=0
    for o in bpy.data.objects:
        if o.users_collection and o.name.split(' ')[0] in('느티','회화','버들','은행','노송') and abs(o.location.x)<47 and 148<o.location.y<180:o.location.y+=-11.2 if o.location.y<160 else -13.4;n+=1
    print('옮긴 물가 나무',n)
# ---------- 짓기 ----------
def arch(y):
    """홍예 둘의 안쪽 높이. 다리발 자리는 None"""
    for c in(Y0+1.21,Y1-1.21):
        d=abs(y-c)
        if d<.92:return -1.15+math.sqrt(.92**2-d*d)*1.02
    return None
def bridge(s):
    b=B('영제교 돌','화강암 v06',CN,bevel=.018);R=random.Random(18);pal=['cbbfac','c0b4a0','d5cab8','b9ae9b'];pc=lambda:pal[R.randrange(4)]
    n=round((BB-BA)/.64);ys=np.linspace(BA,BB,n+1)   # 바닥: 가운데가 조금 높은 세 줄
    for i in range(n):
        y=(ys[i]+ys[i+1])/2;L=ys[i+1]-ys[i];z=float(deck(y));t=math.atan2(float(deck(ys[i+1])-deck(ys[i])),L)
        for x0,x1,up in((-4.55,-1.52,0),(-1.48,1.48,.10),(1.52,4.55,0)):
            k=2 if x1-x0<3 else 2+(i%2);e=np.linspace(x0,x1,k+1)
            for j in range(k):
                xa,xb=e[j]+.008,e[j+1]-.008;c=pc();v=[]
                for zz in(-.30,0):
                    for xx,yy in((xa,ys[i]+.008),(xb,ys[i]+.008),(xb,ys[i+1]-.008),(xa,ys[i+1]-.008)):v.append((xx,yy,float(deck(yy))+up+zz))
                b.mesh(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    for e in(-1,1):   # 옆면: 귀틀돌, 홍예돌, 채운 돌
        for i in range(8):
            ya,yb=BA+(BB-BA)*i/8+.01,BA+(BB-BA)*(i+1)/8-.01;v=[]
            for xx in(e*4.58,e*(HW+.08)):
                for yy,zz in((ya,deck(ya)-.34),(yb,deck(yb)-.34),(yb,deck(yb)+.06),(ya,deck(ya)+.06)):v.append((xx,yy,float(zz)))
            b.mesh(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pc())
        m=46;yy=np.linspace(Y0,Y1,m+1);x=e*(HW-.12);P=np.zeros((1,2,m+1,3));up=deck(yy)-.32;lo=np.array([arch(y) if arch(y) is not None else BED for y in yy]);P[0,0]=np.c_[np.full(m+1,x),yy,lo];P[0,1]=np.c_[np.full(m+1,x),yy,up];s.grid(P[:,::1 if e<0 else -1],rgb('a89e8c'))
        for c in(Y0+1.21,Y1-1.21):
            for k in range(9):
                a0,a1=pi*k/9+.012,pi*(k+1)/9-.012;v=[]
                for xx in(e*(HW-.55),e*(HW+.0)):
                    for r,a in((.90,a0),(.90,a1),(1.20,a1),(1.20,a0)):v.append((xx,c+r*cos(a),-1.15+1.02*r*sin(a)))
                b.mesh(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pc())
    for c in(Y0+1.21,Y1-1.21):   # 홍예 안쪽 면
        t=np.linspace(0,pi,19);xs=np.linspace(-HW+.1,HW-.1,12);P=np.zeros((1,19,12,3));P[0,...,0]=xs[None];P[0,...,1]=(c+.92*np.cos(t))[:,None];P[0,...,2]=(-1.15+.94*np.sin(t))[:,None];s.grid(P[:,::-1],np.array([rgb(('8f8675','9c9280','857c6c')[(i//2+j)%3]) for i in range(19) for j in range(12)]).reshape(1,19,12,3))
    b.box(0,YC,(-1.15+BED)/2+.05,HW*2+.5,.42,abs(BED+1.15)+.35,'9b9180',0)
    for e in(-1,1):b.box(e*(HW+.25),YC,-1.13,.9,.62,.55,'a89e8c',0)   # 물가름돌
    for e in(-1,1):   # 난간
        x=e*4.86;q=np.linspace(BA+.35,BB-.35,7)
        for i,y in enumerate(q):
            z=float(deck(y));end=i in(0,6);w=.40 if end else .30;hh=.98 if end else .92;b.box(x,y,z+hh/2,w,w,hh,pc(),0);b.box(x,y,z+hh+.03,w+.08,w+.08,.09,pc(),0)
            if not end:b.beam((x,y,z+hh+.07),(x,y,z+hh+.15),.10,'c5baa7',14,.165);b.orb(x,y,z+hh+.27,.18,.18,.15,'d5cab8',16,10);b.beam((x,y,z+hh+.38),(x,y,z+hh+.50),.075,'c5baa7',12,.012)
        for y0,y1 in zip(q[:-1],q[1:]):
            a=(y0+y1)/2;za,zb=float(deck(y0)),float(deck(y1));zm=float(deck(a));b.beam((x,y0,za+.80),(x,y1,zb+.80),.115,'cfc4b1',8)
            v=[(x+dx,yy,zz) for dx in(-.10,.10) for yy,zz in((y0+.17,za+.05),(y1-.17,zb+.05),(y1-.17,zb+.36),(y0+.17,za+.36))];b.mesh(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pc())
            b.beam((x,a,zm+.34),(x,a,zm+.50),.085,'c0b4a0',12,.10);b.beam((x,a,zm+.50),(x,a,zm+.64),.10,'d5cab8',12,.21);b.beam((x,a,zm+.64),(x,a,zm+.72),.21,'d5cab8',12,.15)
    b.done()
def banks(s):
    """물길 양쪽의 다듬은 돌 석축과 덮개돌, 물 밑 자갈"""
    SB=['b3a895','a79c89','beb39f','9c9281','aba290'];hs=[.40,.38,.36,.40];
    for y,e in((Y0,-1),(Y1,1)):
        z=BED
        for j,h in enumerate(hs):
            x=-XE
            xs=[];Ls=[]
            while x<XE-.3:L=min(RG.uniform(.75,1.45),XE-x);xs.append(x+L/2);Ls.append(L-.014);x+=L
            n=len(xs);c=col(SB,n);wet=np.clip(1-(j)/2.2,0,1)*.45;c=c*(1-wet)+rgb('566045')*wet;s_=e*(.24-.03*j);stones(s,A(xs),np.full(n,y+s_)+RG.normal(0,.006,n),A(Ls),.52,0,z,h-.012,c,.035);z+=h
        x=-XE;xs=[];Ls=[]
        while x<XE-.3:L=min(RG.uniform(1.0,1.7),XE-x);xs.append(x+L/2);Ls.append(L-.016);x+=L
        k=[i for i,q in enumerate(xs) if abs(q)>HW-.2];xs,Ls=A(xs)[k],A(Ls)[k];stones(s,xs,np.full(len(xs),y+e*.26),Ls,.78,0,z-.005,G+.135-z,col(['c9bea9','bcb09c','d3c9b7'],len(xs)),.035)
    for e in(-1,1):   # 양 끝 물구멍 벽
        for j in range(5):
            for i in range(4):
                y=Y0+.575+1.15*i;z=BED+.36*j
                if abs(y-YC)<1.2 and j<3:continue
                stones(s,A([e*(XE-.12)]),A([y]),A([1.13]),.5,pi/2,z,.35,col(SB,1),.03)
def water():
    m=WM();o=B('금천 물',m,CN);o.face([(-XE,Y0-.05,WZ),(XE,Y0-.05,WZ),(XE,Y1+.05,WZ),(-XE,Y1+.05,WZ)],'2f6d68');o.done();q=K.Q();q.grid(A([[[-XE,Y0,BED],[-XE,Y1,BED]],[[XE,Y0,BED],[XE,Y1,BED]]])[None][:,:,:],rgb('6d6a55'));q.grid(A([[[-XE-.6,Y0-.6,BED-.03],[-XE-.6,Y1+.6,BED-.03]],[[XE+.6,Y0-.6,BED-.03],[XE+.6,Y1+.6,BED-.03]]])[None],rgb('2a2822'))
    for e in(-1,1):q.grid(A([[[e*XE+e*.5,Y0,BED],[e*XE+e*.5,Y1,BED]],[[e*XE+e*.5,Y0,.0],[e*XE+e*.5,Y1,.0]]])[None],rgb('0e0d0c'))
    K.make('금천 바닥',[(q,'마사토')],CN)
    n=2600;P=np.c_[RG.uniform(-XE,XE,n),np.where(RG.random(n)<.6,np.where(RG.random(n)<.5,Y0+RG.exponential(.35,n),Y1-RG.exponential(.35,n)),RG.uniform(Y0,Y1,n)),np.full(n,BED)];N.scatter('금천 자갈',P,np.minimum(RG.gamma(2.2,.75,n)+.5,5.5),'잔돌',CN)
def WM():
    return 'Water'
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);movetrees();cutground();s=K.Q();gr=[];gz=[];bridge(s);banks(s);water()
    # 예전 다리 자리의 길과 박석을 다시 깐다
    for y in np.arange(158.55,167.7,1.56):
        for x,w,z in((0,2.88,.27),(-2.5,1.96,.20),(2.5,1.96,.20)):stones(s,A([x]),A([y]),w,1.50,0,G-.06,z-G+.06,col(['cbbfac','d3c8b6','c2b6a2'],1),.03)
    for y0,y1,xa in((142.6,Y0-.80,HW+.3),(Y1+.80,167.6,3.65)):
        for y in np.arange(y0+.44,y1-.2,.88):
            for e in(-1,1):
                x=xa if not(y>BA-.5 and y<BB+.5) else HW+.35
                while x<48.2:
                    L=RG.uniform(.8,1.55);
                    if RG.random()<.90:stones(s,A([e*(x+L/2)]),A([y+RG.normal(0,.02)]),L-.03,.84,0,G-.03,.075+RG.normal(0,.006),col(AP.PV,1),.03)
                    else:gr.append((e*(x+L/2),y,G))
                    x+=L
    q=A([(x,y,z) for e in(-1,1) for x,y,z in np.c_[RG.uniform(-XE,XE,700),np.where(e<0,Y0-.70,Y1+.70)+RG.normal(0,.07,700),np.full(700,G)]]);q=q[np.abs(q[:,0])>HW+.2];gr=np.r_[A(gr).reshape(-1,3),q];cr=np.c_[RG.uniform(-XE,XE,260),np.where(RG.random(260)<.5,Y0+.06,Y1-.06),RG.choice([-.86,-.48,-.12],260)];cr=cr[np.abs(cr[:,0])>HW];N.scatter('금천 풀',np.r_[gr,cr],np.r_[RG.uniform(.4,1.15,len(gr)),RG.uniform(.5,1.2,len(cr))],'풀',CN)
    K.make('금천 돌',[(s,'화강암 v06')],CN)
    pr=lambda k,f:AP.proto(k,f,'화강암 v06')
    for i,(x,y,yaw) in enumerate(((-7.6,Y0-.10,pi),(7.6,Y0-.10,pi),(-7.6,Y1+.10,0),(7.6,Y1+.10,0))):   # 돌짐승 넷: 물길 쪽을 본다
        o=bpy.data.objects.new(f'천록 {i+1}',pr(f'천록 {i}',lambda i=i:cheonrok(i)));N.coll(CN).objects.link(o);o.location=(x,y+(-.72 if yaw else .72),G+.13);o.rotation_euler[2]=yaw;o.scale=(1.12,)*3
    for ex in(-1,1):
        for y,yw in((BA+.35,0),(BB-.35,pi)):o=bpy.data.objects.new('난간 용',pr('난간 용',yong));N.coll(CN).objects.link(o);o.location=(ex*4.86,y,float(deck(y))+1.05);o.rotation_euler[2]=yw;o.scale=(1.05,)*3
        o=bpy.data.objects.new('다리발 도깨비',pr('다리발 도깨비',gwi));N.coll(CN).objects.link(o);o.location=(ex*(HW+.02),YC,-.42);o.rotation_euler[2]=pi/2 if ex>0 else -pi/2;o.scale=(.86,)*3
    rs=random.Random(181)
    for x,y in((-12.5,Y0-1.5),(13.2,Y1+1.6),(-19.5,Y1+1.5),(21.0,Y0-1.6),(-31,Y0-1.6),(33.5,Y1+1.7),(-41,Y1+1.6),(42,Y0-1.5)):
        AP.shrubs(rs,[(rs.choice(('영산홍','철쭉','풀')),x+rs.gauss(0,.8),y+rs.gauss(0,.22),rs.uniform(.45,.8)) for _ in range(5)])
def lamps():
    """저녁 등불(연출): 다리 네 귀와 물가"""
    if '금천 등대' in bpy.data.objects:return
    import deungrong as DR
    w,s,b=B('금천 등대','단청 나무',CN),B('금천 등 받침','화강암 v06',CN),B('금천 등 비단','등 비단',CN,smooth=True);P=[(e*6.15,y,e,75) for e in(-1,1) for y in(144.2,155.9)]+[(e*x,y,1,65) for e in(-1,1) for x,y in((17.5,146.1),(28,154.0),(38.5,146.1))];L={}
    for n,(x,y,e,en) in enumerate(P):
        DR.stand(w,s,b,x,y,G-.02,e,300+n);d=L.get(en)
        if not d:d=L[en]=bpy.data.lights.new(f'금천 등 빛 {en}','POINT');d['밤 세기']=float(en);d.color=(1,.62,.30);d.shadow_soft_size=.2
        o=bpy.data.objects.new('금천 등 빛',d);o.visible_glossy=False;o.location=(x-e*.27,y,1.18);bpy.data.collections[CN].objects.link(o)
    d=bpy.data.lights.new('석축 빛','POINT');d['밤 세기']=34.;d.color=(1,.64,.33);d.shadow_soft_size=.25
    for x in(-24,-15.5,-8.6,8.6,15.5,24):o=bpy.data.objects.new('석축 빛',d);o.visible_glossy=False;o.location=(x,YC,-.25);bpy.data.collections[CN].objects.link(o)
    d=bpy.data.lights.new('홍예 안 빛','POINT');d['밤 세기']=26.;d.color=(1,.66,.36);d.shadow_soft_size=.15
    for y in(Y0+1.21,Y1-1.21):
        for x in(-3.2,3.2):o=bpy.data.objects.new('홍예 안 빛',d);o.visible_glossy=False;o.location=(x,y,-.62);bpy.data.collections[CN].objects.link(o)
    DR.nolight([w.done(),DR.soft(b.done())]);s.done()
stones=AP.stones
