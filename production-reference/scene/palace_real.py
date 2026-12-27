"""실측 도면 치수와 OSM 외곽선으로 짓는 경복궁. 단위 m, +Y=궁 중심축 북쪽, 광화문 중심 원점.
[도면] 국가유산청 근정전 실측(2003 사업) 화면 축척으로 읽은 값 / 1914년 근정전 일곽 평면도 척수 / 경회루 상층 평면도(실측)
[지도] OSM 외곽선 / [추정] 나머지 높이"""
from lib import *
import lib,palace as P,plan_real as R,nature as N
import math
lib.GABLE='80503c'
CP=P.CP;CG=P.CG
# ===== 치수표: 바꾸면 여기만 =====
GJ=dict(y=290.8,ex=[-15.09,-9.80,-3.42,3.42,9.80,15.09],ey=[-10.51,-5.2,-1.75,1.75,5.2,10.51][::1],   # [도면] 1층 기둥 간격(정면 5.29·6.37·6.84)
   ux=13.57,ud=8.99,eave1=6.9,W1=20.4,D1=14.7,rise1=2.9,eave2=13.1,W2=19.0,D2=13.55,L=11.5,ridge=21.7)   # [도면] 정면도·종단면도
WD=[dict(w=52.8,y0=-34.2,y1=21.9),dict(w=43.5,y0=-27.7,y1=17.5)]  # [도면] 월대 상·하단, 근정전 중심 기준
H_WD=1.5
KH=dict(x=-95.0,y=421.0,ex=[-17.0,-12.2,-7.58,-2.65,2.64,7.57,12.14,17.0],ey=[-14.15,-8.32,-2.99,3.0,8.31,14.15])   # [도면] 칸 비율, [지도] 위치
def plinth(b,x,y,w,d,h,ang=0,row=.34,ln=1.5):
    """장대석 기단: 줄마다 긴 돌을 어긋나게 쌓고 위에 갑석을 얹는다"""
    ca,sa=math.cos(ang),math.sin(ang);G=lambda u,v:(x+ca*u-sa*v,y+sa*u+ca*v);b.box(x,y,h/2-.03,w-.12,d-.12,h-.02,mul(STONE,.62),ang);m=max(1,round((h-.14)/row));rh=(h-.14)/m
    for ax,L,O in((0,w,d/2),(1,d,w/2)):
        for f in(-1,1):
            for j in range(m+1):
                top=j==m;n=max(1,round(L/(ln*(1.25 if top else 1))));cut=[-L/2]+[-L/2+L*(k+(.5 if j%2 else 0)+U(-.12,.12))/n for k in range(1,n)]+[L/2]
                for a,c in zip(cut,cut[1:]):
                    if c-a<.05:continue
                    q=(a+c)/2;t=.34 if not top else .5;o=O-t/2+(.05 if top else U(0,.012));u,v=(q,f*o) if ax==0 else (f*o,q);b.box(*G(u,v),rh*(j+.5) if not top else h-.07,c-a-.014 if ax==0 else t,t if ax==0 else c-a-.014,rh-.014 if not top else .14,mul(IV if top else ['cbc4b6','bfb6a8','d3cbbd'][int(U(0,3))],U(.86,1.04)),ang)
    b.box(x,y,h-.05,w-.9,d-.9,.1,mul('bdb4a6',.95),ang)
def hipgable(b,z,W,D,wx,dy,rise=None,ridge=True,figs=5,L=None,lift=None,dens=5.):
    rise=rise or (.56*D+.35);L=L or max(.6,W-D*.55);lib.roof(b,z,W,D,L,rise,wx,dy,True,lift if lift is not None else min(1.3,.12*D+.15),dens,figs,ridge=ridge,G=.65)
    if not ridge:   # 무량각: 용마루 대신 둥글게 넘어가는 곡와
        for k in range(int(2*L*2.6)):
            x=-L+k/2.6;b.beam((x,-.5,z+rise-.13),(x,0,z+rise+.12),.16,mul(TILE,U(.85,1.2)),6);b.beam((x,0,z+rise+.12),(x,.5,z+rise-.13),.16,mul(TILE,U(.85,1.2)),6)
class Set:
    def __init__(s,name,cn,o=(0,0,0),rot=0):
        s.s=B(name+' 기단','Granite',cn,o,rot);s.w=B(name+' 목조','Dancheong',cn,o,rot);s.t=B(name+' 지붕','Blue tile',cn,o,rot)
    def done(s): [b.done() for b in (s.s,s.w,s.t) if b.V]
FLOWER=('강녕전','교태전','함원전','흠경각','자경전','연생전','경성전','연길당','응지당','함홍각','건순각','만경전','집경당','함화당')   # 침전 권역: 합각에 꽃담 무늬
def house(name,x,y,W,D,rot,cn=CP,h=None,pod=None,ridge=True,plain=False,doors='lattice'):
    """외곽선(처마) 크기에서 처마 내밀기를 빼 벽을 세우는 일반 전각. 높이는 [추정]"""
    e=min(2.3,.19*min(W,D)+.35);side=D>W*1.05
    if side:W,D=D,W;rot+=90
    wx,dy=W/2-e,D/2-e;big=min(W,D);h=h or min(4.6,2.5+.13*big);pod=pod if pod is not None else min(1.25,.35+.05*big)
    q=Set(name,cn,(x,y,.06),math.radians(rot));(plinth(q.s,0,0,wx*2+2.2,dy*2+2.2,pod) if lib.DETAIL else (q.s.box(0,0,pod/2,wx*2+2.2,dy*2+2.2,pod,mul(STONE,U(.94,1.03))),q.s.box(0,0,pod-.05,wx*2+2.35,dy*2+2.35,.12,IV)))
    for u in ([0] if wx<5 else [-wx*.5,wx*.5]):
        for k in range(3):
            for f in (-1,1):q.s.box(u,f*(dy+1.1+.17+k*.32),pod*(.75-.25*k)/2,2.4,.34,pod*(.75-.25*k),IV)
    lib.hall(q.w,pod,wx,dy,h,max(1,round(2*wx/3.1)),max(1,round(2*dy/3.1)),doors,.13+.012*big);lib.GABLE_KIND='꽃담' if name in FLOWER else '널';hipgable(q.t,pod+h+.42,W/2,D/2,wx,dy,ridge=ridge,figs=3 if big<9 else 5);lib.GABLE_KIND='널';q.done()
def rects(p,tol=1.3):
    """축에 맞는 다각형을 겹치지 않는 긴 직사각형들로 나눈다"""
    def cl(v):
        o=[]
        for a in sorted(v):
            if o and a-o[-1][-1]<tol:o[-1].append(a)
            else:o.append([a])
        return [sum(g)/len(g) for g in o]
    rings=[q for q in p];X=cl([v[0] for q in rings for v in q]);Y=cl([v[1] for q in rings for v in q]);n,m=len(X)-1,len(Y)-1
    G={(i,j) for i in range(n) for j in range(m) if sum(R.inside(q,(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2) for q in rings)%2};out=[]
    while G:
        best=None
        for i0,j0 in G:
            i1=i0
            while (i1+1,j0) in G:i1+=1
            for ie in range(i0,i1+1):
                j1=j0
                while all((i,j1+1) in G for i in range(i0,ie+1)):j1+=1
                w,d=X[ie+1]-X[i0],Y[j1+1]-Y[j0];s=max(w,d)*min(w,d,12)
                if best is None or s>best[0]:best=(s,i0,ie,j0,j1)
        _,i0,i1,j0,j1=best;G-={(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1)};out.append((X[i0],Y[j0],X[i1+1],Y[j1+1]))
    return out
def wing(q,r,main=False):
    """행각 한 줄: 벽·기둥·맞배 지붕. 좌표는 묶음의 지역 좌표"""
    x0,y0,x1,y1=r;w,d=x1-x0,y1-y0
    if min(w,d)<1.4:return
    ax=w>=d;L,D=(w,d) if ax else (d,w);cx,cy=(x0+x1)/2,(y0+y1)/2;ang=0 if ax else pi/2;hw=D/2;ew=max(.6,hw-.95);base=2.75+.11*D;rise=.5*hw+.25
    (plinth(q.s,cx,cy,L-.5,ew*2+.9,.5,ang) if lib.DETAIL else q.s.box(cx,cy,.25,L-.5,ew*2+.9,.5,mul(STONE,U(.93,1.02)),ang))
    a,c=((x0-.1,cy),(x1+.1,cy)) if ax else ((cx,y0-.1),(cx,y1+.1));lib.longroof(q.t,*a,*c,hw,base,rise,.38)
    q.w.box(cx,cy,.5+(base-.5)/2,L-1.0,ew*2-.2,base-.5,'4a2019',ang);n=max(2,round(L/2.7))
    for f in (-1,1):
        for i in range(n+1):
            u=-L/2+.6+(L-1.2)*i/n;px,py=(cx+u,cy+f*ew) if ax else (cx+f*ew,cy+u);q.w.beam((px,py,.5),(px,py,base-.15),.15,RED,8)
        for i in range(n):
            u=-L/2+.6+(L-1.2)*(i+.5)/n;z=.5+(base-.8)/2;k=(L-1.2)/n-.34
            def b(o,zz,ww,dd,hh,co):
                px,py=(cx+u+o,cy+f*(ew-.02)) if ax else (cx+f*(ew-.02),cy+u+o);q.w.box(px,py,zz,ww,dd,hh,co,ang)
            if i%3==1:
                b(0,.5+(base-1.1)/2,k,.1,base-1.1,'8c2c1e')
                for o in (-k/4,k/4):b(o,1.75,k*.42,.14,1.35,'efd6a2');[b(o+k*.42*(g/4-.5),1.75,.04,.18,1.35,'2d7a69') for g in range(5)];[b(o,1.15+.3*g,k*.42,.18,.04,'2d7a69') for g in range(5)]
            elif lib.DETAIL:   # 회벽 아래 사고석 화방벽, 가운데 중방
                b(0,z,k,.1,base-.8,'efc0a2');b(0,.88,k,.12,.76,'ded6c6');b(0,1.3,k+.2,.17,.12,'8c2c1e')
                for g in range(3):
                    m=max(2,round(k/.42))
                    for e in range(m):b(-k/2+k*(e+.5)/m,.62+.25*g,k/m-.03,.17,.22,mul(['b3a392','a8998a','bfae9b'][int(U(0,3))],U(.85,1.1)))
            else:b(0,z,k,.1,base-.8,'efc0a2');b(0,.85,k,.13,.7,mul('b8a890',U(.92,1.08)))
            if lib.DETAIL:
                A,C=((cx+u-(k+.3)/2,cy),(cx+u+(k+.3)/2,cy)) if ax else ((cx,cy+u-(k+.3)/2),(cx,cy+u+(k+.3)/2));lib.dan(q.w,A,C,base-.32,.23,(0,f*(ew+.14)) if ax else (f*(ew+.14),0))
        for zz,co,hh in ((base-.32,JADE,.24),(base-.14,'a63a28',.16)):
            px,py=(cx,cy+f*ew) if ax else (cx+f*ew,cy);q.w.box(px,py,zz,L-.9,.26,hh,co,ang)
def complexb(name,rings,cn=CP,head=None):
    """꺾인 외곽선 건물·행각"""
    o=R.obb(rings[0]);
    if not o:return
    x,y,w,d,a=o;c,s=math.cos(math.radians(a)),math.sin(math.radians(a));q=Set(name,cn,(x,y,.06),math.radians(a))
    loc=[[((u-x)*c+(v-y)*s,-(u-x)*s+(v-y)*c) for u,v in g] for g in rings];rs=rects(loc);
    for r in rs:
        if min(r[2]-r[0],r[3]-r[1])>9.5:   # 넓은 몸채는 팔작 전각으로
            u,v=(r[0]+r[2])/2,(r[1]+r[3])/2;house(name+' 몸채',x+u*c-v*s,y+u*s+v*c,r[2]-r[0],r[3]-r[1],a,cn)
        else:wing(q,r)
    q.done()
def wall(name,pts,h,th,cn=CP,cap=True):
    g=B(name,'Granite',cn);t=B(name+' 기와','Blue tile',cn) if cap else None
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0)
        if L<.4:continue
        if lib.DETAIL:
            a=math.atan2(y1-y0,x1-x0);big=h>3.5;brick=math.hypot((x0+x1)/2-91,(y0+y1)/2-490)<40 and not big and h>2;low=.55 if not big else 1.0
            g.box((x0+x1)/2,(y0+y1)/2,h/2,L+th*.5,th-.012,h,'e2dccf',a);z=0;j=0
            while z<h-.08:
                foot=z<low;rh=min(h-z,(.5 if big else .3) if foot else (.34 if big else .11 if brick else .235));lw=(1.35 if big else .9) if foot else (.62 if big else .24 if brick else .34);n=max(1,round(L/lw))
                for i in range(n):
                    k=(i+.5+(.5 if j%2 else 0))/n
                    if k>1:continue
                    c=['c9c0b2','bbb1a3','d2cabd'] if foot else ['b0623e','bb7048','a4573a'] if brick else ['c6bcac','b6aa9b','cfc4b2'] if big else ['b7a28f','a99a8b','c0ab96','9f948a'];jt=.012 if foot else .022
                    g.box(x0+(x1-x0)*k,y0+(y1-y0)*k,z+rh/2,L/n-jt,th+U(-.012,.02),rh-jt,mul(c[int(U(0,len(c)))],U(.84,1.1)),a)
                z+=rh;j+=1
            if cap and L>.8:e=.5*th+.32;ux,uy=(x1-x0)/L*.2,(y1-y0)/L*.2;lib.longroof(t,x0-ux,y0-uy,x1+ux,y1+uy,e,h+.2,.55,.3,plain=True)
            continue
        a=math.atan2(y1-y0,x1-x0);nx=max(1,round(L/(1.5 if h>3.5 else 1.0)));m=max(1,round(h/(.62 if h>3.5 else .42)))
        g.box((x0+x1)/2,(y0+y1)/2,h/2,L+th*.6,th-.1,h,mul('b7ab9a',.8),a)
        for j in range(m):
            for i in range(nx):
                k=(i+.5+(.5 if j%2 else 0))/nx
                if k>1:continue
                g.box(x0+(x1-x0)*k,y0+(y1-y0)*k,h*(j+.5)/m,L/nx-.05,th,h/m-.045,mul(('cfc3b0' if h>3.5 else 'b98f74') if j else 'b5ac9e',U(.86,1.1)),a)
        if cap and L>.8:
            e=.5*th+.32;ux,uy=(x1-x0)/L*.2,(y1-y0)/L*.2;lib.longroof(t,x0-ux,y0-uy,x1+ux,y1+uy,e,h+.12,.55,.32)
    g.done();t and t.done()
def gate2(name,y,wx,dy,Wo,Do,e1,top1,e2,ridge,hanja,z0=1.0):
    """중층 삼문. 높이는 근정문 단면에서 읽은 값 [도면]"""
    q=Set(name,CP,(0,y,0));P.terrace(q.s,0,0,wx*2+4.6,dy*2+4.6,0,z0)
    for f in (-1,1):
        for x in (-wx*.66,0,wx*.66):P.stair(q.s,x,f*(dy+2.3),0,z0,3.0,f,5)
    b=q.w;h1=e1-z0-.42;lib.hall(b,z0,wx,dy,h1,3,2,'open',.34)
    for x in (-wx*.667,0,wx*.667):
        for e in (-1,1):
            b.box(x+e*(wx/3-.42),.9,z0+1.9,.12,1.7,3.7,'8e2a1c')
            for k in range(5):
                for m in range(3):b.orb(x+e*(wx/3-.5),.25+m*.6,z0+.5+k*.7,.05,.05,.05,GOLD,6,4)
    ux,ud=wx*.9,dy*.68;zu=top1-.1;h2=e2-zu-.42;b.box(0,0,(e1+zu)/2,ux*2-.3,ud*2-.3,zu-e1+.8,'5a261c');lib.hall(b,zu,ux,ud,h2,3,2,'wall',.26)
    lib.roof(q.t,e1,Wo,Do,ux,top1-e1,wx,dy,False,.8,E=ud);W2,D2=Wo-1.1,Do-1.0;lib.roof(q.t,e2,W2,D2,W2-D2*.8,ridge-e2-.9,ux,ud,True,.95,G=1);q.done()
    P.plaque(hanja,(0,y-ud-1.35,zu+h2*.55),3.0,1.1)
def throne():
    y=GJ['y'];t=B('근정전 월대','Granite',CP,(0,y,0));a=B('월대 서수','Granite',CP,(0,y,0),smooth=True)
    for k,q in enumerate(WD):
        w,y0,y1=q['w'],q['y0'],q['y1'];z=H_WD*(k+1);P.terrace(t,0,(y0+y1)/2,w,y1-y0,H_WD*k,H_WD);x=w/2-.3;a0,a1=y0+.3,y1-.3
        P.railing(t,[(-x,a0),(-3.7,a0),(3.7,a0),(x,a0),(-x,a0),(-x,-16),(-x,-12.8),(-x,-1.6),(-x,1.6),(-x,a1),(x,a0),(x,-16),(x,-12.8),(x,-1.6),(x,1.6),(x,a1),(-x,a1),(-1.7,a1),(1.7,a1),(x,a1)],z)
        P.stair(t,0,y0,z-H_WD,H_WD,1.9,-1,7);[P.stair(t,e*2.35,y0,z-H_WD,H_WD,1.9,-1,7) for e in (-1,1)];P.stair(t,0,y1,z-H_WD,H_WD,3,1,6)
        t.face([(-.9,y0-2.4,z-H_WD+.12),(.9,y0-2.4,z-H_WD+.12),(.9,y0,z+.12),(-.9,y0,z+.12)],'e6dcc6')
        for e in (-1,1):   # 동서 계단 둘씩
            for yy in (0,-14.4):
                for i in range(6):t.box(e*(w/2+.17+i*.34),yy,z-H_WD+(H_WD*(1-(i+1)/7))/2,.35,2.9,H_WD*(1-(i+1)/7),mul(IV,U(.9,1)))
        for px,py,ro in [(-x,a0,-pi/4),(x,a0,pi/4),(-3.7,a0,0),(3.7,a0,0),(-x,a1,-pi*.75),(x,a1,pi*.75)]+[(e*x,yy,e*pi/2) for e in (-1,1) for yy in (-16,-12.8,-1.6,1.6)]:P.beast(a,px,py,z+1.12,.68,ro)
    for e in (-1,1):
        X,Y=e*16.6,-12.2;a.orb(X,Y,4.15,.75,.75,.62,'6b5a3c',16,10);a.beam((X,Y,4.5),(X,Y,4.75),.72,'7d6a48',18,.8)
        for k in range(3):v=k*tau/3;a.beam((X+.5*cos(v),Y+.5*sin(v),3),(X+.45*cos(v),Y+.45*sin(v),3.9),.12,'5a4b33',8)
        for k in (-1,1):a.beam((X+k*.6,Y,4.7),(X+k*.75,Y,5.15),.09,'7d6a48',8)
    t.done();a.done()
    f=B('근정전 기단','Granite',CP,(0,y,0));z=2*H_WD+.55;f.box(0,0,z-.28,34.3,25.2,.56,IV);[f.box(x,-13,2*H_WD+.14,4.2,.7,.28,STONE) for x in (-6.6,0,6.6)];f.done()
    b=B('근정전 전각','Dancheong',CP,(0,y,0));h1=GJ['eave1']-.45;lib.SOSEUL=True;lib.hall(b,z,15.09,10.51,h1,5,5,'lattice',.42,ex=GJ['ex'],ey=GJ['ey']);lib.SOSEUL=False;top=GJ['eave1']+GJ['rise1'];zu=top-.25;h2=GJ['eave2']-zu-.45
    ux,ud=GJ['ux'],GJ['ud'];b.box(0,0,z+(GJ['eave1']+zu)/2-.2,ux*2-.3,ud*2-.3,zu-GJ['eave1']+.9,'5a261c');lib.hall(b,z+zu,ux,ud,h2,5,5,'wall',.34,ex=[-ux,-9.8,-3.42,3.42,9.8,ux]);b.done()
    t=B('근정전 지붕','Blue tile',CP,(0,y,0));lib.roof(t,z+GJ['eave1'],GJ['W1'],GJ['D1'],ux,GJ['rise1'],15.09,10.51,False,.95,E=ud);lib.roof(t,z+GJ['eave2'],GJ['W2'],GJ['D2'],GJ['L'],GJ['ridge']-GJ['eave2']-.9,ux,ud,True,1.5,G=.65);t.done()
    P.plaque('殿政勤',(0,y-ud-1.7,z+zu+h2*.5),4.4,1.6)
def court():
    """근정전 일곽 행각. 1914년 평면도 척수: 바깥 폭 113.5m, 깊이 6.2m"""
    y=GJ['y'];X=53.6;S,Nn=200.0,y+39.6;c=B('행각 목조','Dancheong',CP);s=B('행각 기단','Granite',CP);r=B('행각 지붕','Blue tile',CP)
    runs=[(-X,S,-11,S,1),(11,S,X,S,1),(-X,S,-X,Nn,-1),(X,S,X,Nn,1),(-X,Nn,-5.6,Nn,-1),(5.6,Nn,X,Nn,-1),(-X,114,-11,114,1),(11,114,X,114,1),(-X,114,-X,S-5,-1),(X,114,X,S-5,1)]
    for q in runs:P.corridor(c,s,*q);lib.longroof(r,*q[:4],5.2,4.85,2.75)
    c.done();s.done();r.done()
    house('융문루',X+6.3,y-40.8,8.6,9.6,0,h=4.2);house('융무루',-X-6.3,y-40.8,8.6,9.6,0,h=4.2);house('사정문',0,327.6,11,10.1,0,h=4.3,doors='open')
    gate2('근정문',200,7.4,3.7,10.45,6.5,6.2,7.9,11.0,15.0,'門政勤');gate2('흥례문',114,7.75,4.65,10.9,7.1,6.4,8.2,11.4,15.6,'門禮興')
    g=B('마당 박석','Granite',CP);x0=49.6
    def slabs(ya,yb,rowh,skip):
        for j in range(int((yb-ya)/rowh)):
            x=-x0+U(0,.6);yy=ya+(j+.5)*rowh
            while x<x0-.5:
                w=U(.62,1.35);cx=x+w/2;x+=w
                if skip(cx,yy):continue
                hw,hd=w/2-.035,rowh/2-.03;k=[(cx+a*hw+U(-.06,.06),yy+e*hd+U(-.07,.07)) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))];zz=.12+U(0,.035);g.mesh([(*p,.09) for p in k]+[(*p,zz) for p in k],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mul(['d3cabb','cbbfae','dcd4c6'][int(U(0,3))],U(.86,1.07)))
    g.box(0,265.5,.06,99,121,.07,'9a9184');g.box(0,157,.06,99,78,.07,'9a9184')
    slabs(204.5,Nn-4,.88,lambda x,yy:abs(x)<4 and yy<y-34 or abs(x)<26.3 and y-34<yy<y+21.8)
    slabs(118.5,195.5,.88,lambda x,yy:abs(x)<4 or abs(yy-163)<4.6)
    yy=10
    while yy<y-37:   # 삼도
        if not(abs(yy-114)<8 or abs(yy-200)<7.5 or abs(yy-163)<4.8):
            for x,w,z in ((0,2.9,.24),(-2.5,2.0,.17),(2.5,2.0,.17)):g.box(x,yy,z/2+.03,w-.04,1.5,z,mul('d8d0c1',U(.92,1.05)))
        yy+=1.56
    # 영제교와 금천: 위치는 흥례문–근정문 사이 [추정]
    for e in (-1,1):g.box(0,163+e*3.2,.25,99,.7,.6,mul(STONE,1.02))
    g.box(0,163,.42,8.6,7.6,.5,IV);[g.box(e*27,163,-.02,45,5.6,.16,'3f5f5c') for e in (-1,1)];P.railing(g,[(-4.1,159.4),(-4.1,166.6),(4.1,159.4),(4.1,166.6)],.62);g.done()
    p=B('품계석','Granite',CP,bevel=.03)
    for i in range(12):
        for e in (-1,1):yy=213.5+i*3.32;p.box(e*9.5,yy,.55,.5,.3,.95,mul(IV,U(.92,1.02)));p.box(e*9.5,yy,.14,.85,.6,.18,STONE);p.box(e*9.5,yy-.16,.62,.2,.02,.5,'6d665c')
    p.done()
def pavilion():
    W={i:p for i,t,p in R.W};po=[q for r,q in W['r4005465'] if r=='outer'][0];X,Y,w,d,a=R.obb(po);g=B('연못 석축','Granite',CG);v=B('연못 물','Water',CG);x0,x1,y0,y1=X-w/2,X+w/2,Y-d/2,Y+d/2
    v.face([(x0,y0,.12),(x1,y0,.12),(x1,y1,.12),(x0,y1,.12)],'1f6f7c');v.done()
    for cx,cy,L,ax in [(X,y0,w,0),(X,y1,w,0),(x0,Y,d,1),(x1,Y,d,1)]:
        n=int(L/2)
        for i in range(n):
            u=-L/2+L*(i+.5)/n;g.box(cx+(u if ax==0 else 0),cy+(u if ax else 0),.33,L/n-.03 if ax==0 else 1.2,1.2 if ax==0 else L/n-.03,.75,mul(STONE,U(.88,1.08)))
    KX,KY=KH['x'],KH['y'];iw,id_,iy=39.1,46.5,417.4;g.box(KX,iy,.65,iw,id_,1.2,mul(STONE,.96));g.box(KX,iy,1.28,iw+.3,id_+.3,.16,IV);hx,hy=iw/2-.4,id_/2-.4
    br=(-15,0,15);P.railing(g,[(KX-hx,iy-hy),(KX+hx,iy-hy),(KX-hx,iy+hy),(KX+hx,iy+hy),(KX-hx,iy-hy),(KX-hx,iy+hy)]+[q for a_,b_ in ((-hy,-16.7),(-13.3,-1.7),(1.7,13.3),(16.7,hy)) for q in ((KX+hx,iy+a_),(KX+hx,iy+b_))],1.32)
    for yy in br:   # 동쪽 돌다리 셋
        L=x1-(KX+iw/2)+.8;g.box(KX+iw/2+L/2-.2,iy+yy,1.05,L,3.3,.45,IV);P.railing(g,[(KX+iw/2,iy+yy-1.5),(x1,iy+yy-1.5),(KX+iw/2,iy+yy+1.5),(x1,iy+yy+1.5)],1.25,1.6)
    ex,ey=KH['ex'],KH['ey'];z=1.35
    for i,px in enumerate(ex):
        for j,py in enumerate(ey):
            o=i in (0,7) or j in (0,5);g.beam((KX+px,KY+py,z),(KX+px,KY+py,z+4.9),.6 if o else .5,mul(IV,U(.93,1.02)),4 if o else 16,.46 if o else .42)
    for r,q in W['r4005465']:   # 네모 섬 둘 [지도]
        o=R.obb(q)
        if r=='inner' and o[2]<20:g.box(o[0],o[1],.45,o[2],o[3],1.1,STONE);g.box(o[0],o[1],.95,o[2]-.8,o[3]-.8,.1,'71913f')
    g.done()
    b=B('경회루 누각','Dancheong',CG,(KX,KY,0));z=6.3;b.box(0,0,z+.05,35.4,29.7,.5,'8b2f20');b.box(0,0,z-.2,34.9,29.2,.2,JADE)
    for px in ex:
        for py in ey:b.beam((px,py,z+.3),(px,py,z+5.1),.3,RED,10)
    lib.hall(b,z+.3,17,14.15,4.9,7,5,'rail',.34,ex=ex,ey=ey);b.box(0,0,z+5.15,34,28.3,.2,'1c6a5c');b.done()
    t=B('경회루 지붕','Blue tile',CG,(KX,KY,0));lib.roof(t,z+5.65,21.0,18.1,11.6,8.6,17,14.15,True,1.7,figs=11,G=.65);t.done()
def hyangwon():
    """향원정: 육모 2층, 높이 10.5m(위키백과). 연못과 섬은 [지도]"""
    W={i:p for i,t,p in R.W};po=W['r13407146'];g=B('향원지 물','Water',CG);o=po[0][1][:-1];g.face([(x,y,.12) for x,y in (o if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(o,o[1:]+o[:1]))>0 else o[::-1])],'1f6f7c');g.done()
    s=B('향원정 석축','Granite',CG);[s.box((a[0]+b[0])/2,(a[1]+b[1])/2,.25,math.dist(a,b)+.3,1.0,.6,mul(STONE,U(.9,1.05)),math.atan2(b[1]-a[1],b[0]-a[0])) for a,b in zip(po[0][1],po[0][1][1:])]
    x,y=-10.6,716.2;s.beam((x,y,-.1),(x,y,.75),13.6,STONE,28,13.2);s.beam((x,y,.75),(x,y,.95),12.8,'71913f',28,12);s.beam((x,y,.9),(x,y,1.5),4.9,IV,6);[s.beam((x+4.2*sin(tau*k/6),y+4.2*cos(tau*k/6),1.5),(x+4.2*sin(tau*k/6),y+4.2*cos(tau*k/6),2.2),.24,IV,8) for k in range(6)];s.done()
    b=B('향원정 목조','Dancheong',CG,(x,y,0));t=B('향원정 지붕','Blue tile',CG,(x,y,0))
    for z,rad,h in ((1.5,3.5,2.9),(5.5,3.1,2.5)):
        for k in range(6):
            a0,a1=tau*k/6,tau*(k+1)/6;p,q=Vector((rad*sin(a0),rad*cos(a0),0)),Vector((rad*sin(a1),rad*cos(a1),0));b.beam((p.x,p.y,z),(p.x,p.y,z+h),.16,RED,10);m=(p+q)/2;an=math.atan2(q.y-p.y,q.x-p.x);L=(q-p).length
            b.box(m.x*.97,m.y*.97,z+h*.45,L-.3,.08,h*.86,'efd6a2',an);[b.box(*(p.lerp(q,(i+.5)/9)*.985).xy,z+h*.45,.05,.1,h*.86,'2d7a69',an) for i in range(9)];[b.box(m.x*.985,m.y*.985,z+.3+i*.36,L-.3,.1,.05,'2d7a69',an) for i in range(int(h/.4))]
            for zz,co in ((h-.1,JADE),(h+.12,'a63a28'),(h+.3,GREEN)):b.box(m.x,m.y,z+zz,L,.35,.2,co,an)
        top=z+h+.45;E=rad+1.9;R1=rad*.86 if z<3 else .25;rise=.75 if z<3 else 2.5
        for k in range(6):
            a0,a1=tau*k/6,tau*(k+1)/6;c=lambda r_,f:Vector((r_*(sin(a0)*(1-f)+sin(a1)*f),r_*(cos(a0)*(1-f)+cos(a1)*f),0));n=14
            for i in range(n):
                f0,f1=i/n,(i+1)/n;ps=[]
                for j in range(6):
                    u=j/5;r_=E+(R1-E)*u;zz=top+rise*(.4*u+.6*u*u)
                    ps.append([c(r_,f)+Vector((0,0,zz+.55*abs(2*f-1)**3*(1-u))) for f in (f0,f1)])
                co=mul(TILE,U(.85,1.2))
                for j in range(5):t.face([ps[j][1],ps[j][0],ps[j+1][0],ps[j+1][1]],mul(co,1-.08*(j%2)))
                t.line([p[0]+Vector((0,0,.05)) for p in ps],.06,'4b5b70',5);t.face([ps[0][0],ps[0][1],ps[0][1]-Vector((0,0,.3)),ps[0][0]-Vector((0,0,.3))],'2c8272');q=(ps[0][0]-Vector((0,0,.3)),ps[0][1]-Vector((0,0,.3)));t.face([q[0],q[1],q[1]*.72+Vector((0,0,top*.28-.1)),q[0]*.72+Vector((0,0,top*.28-.1))],JADE)
            t.line([c(E+(R1-E)*u,0)+Vector((0,0,top+rise*(.4*u+.6*u*u)+.55*(1-u)+.1)) for u in seq(6)],.13,'56616c',7)
    t.orb(0,0,11.0,.35,.35,.45,IV,12,8);t.orb(0,0,11.6,.2,.2,.3,TILE,10,6);b.done();t.done()
    b=B('취향교','Dancheong',CG)   # 북쪽 나무다리. 위치 [추정], 흰 아치형
    for i in range(24):f=(i+.5)/24;b.box(x,y+13+f*30,.75+1.5*sin(pi*f),1.9,1.28,.16,'ece6da');[b.box(x+e*.95,y+13+f*30,1.3+1.5*sin(pi*f),.1,.1,1.1,'f2ede2') for e in (-1,1)]
    [b.line([(x+e*.95,y+13+f*30,1.8+1.5*sin(pi*f)) for f in seq(16)],.06,'f2ede2') for e in (-1,1)];b.done()
MAN={'170199428','279958876','1583598361','170199440','170199469','842192001','381956863'}
MODERN={'r2270998','r5501516','r5501521'}
def rest():
    """OSM 외곽선으로 나머지 전각·행각·문·담장을 모두 세운다"""
    n=0;bl=[(0,GJ['y']-10,58,62,0),(0,157,118,100,0),(0,265,118,142,0),(KH['x'],417,40,48,0),(-129,418.5,128,114,0),(-13,715.5,82,88,10.6),(0,0,56,20,0),(0,60,9,110,0)];seen=[]
    big=[p for i,t,p in R.W if i in ('279961015','279961010','279961012')]
    for i,t,p in R.W:
        bt=t.get('building')
        if not bt or i in MAN:continue
        if i[0]=='r':
            outs=[q for r,q in p if r=='outer' and len(q)>3];ins=[q for r,q in p if r=='inner'];
            if not outs:continue
            o=R.obb(outs[0]);rings=[outs[0]]+ins
        else:o=R.obb(p) if len(p)>3 else None;rings=[p]
        if not o or not R.inside(R.PAL,o[0],o[1]) or i in ('279961015','279961010','279961012') or bt=='roof':continue
        x,y,w,d,a=o;nm=t.get('name') or f'전각 {i}';fill=R.area(rings[0])/(w*d)
        if abs(x)<62 and 100<y<332:continue          # 근정전 일곽은 도면으로 이미 지음
        bl.append((x,y,w+1,d+1,a))
        if i in MODERN:
            if i=='r5501521' or lib.DETAIL:continue
            q=B(nm,'Dancheong',CP)
            for ring in (outs if i=='r5501516' else outs[:1]):
                ring=ring[:-1];ring=ring if sum(a_[0]*b_[1]-b_[0]*a_[1] for a_,b_ in zip(ring,ring[1:]+ring[:1]))>0 else ring[::-1];h=11 if len(ring)>9 else 7;q.face([(*v,h) for v in ring],'9aa39f');[q.face([(*u,0),(*v,0),(*v,h),(*u,h)],'d9d0c0') for u,v in zip(ring,ring[1:]+ring[:1])]
            q.done();n+=1;continue
        if min(w,d)<2.2:continue
        if fill>.93 and i[0]!='r' and min(w,d)<20:
            if min(w,d)<3.2:q=Set(nm,CP,(x,y,.06),math.radians(a));wing(q,(-w/2,-d/2,w/2,d/2));q.done()
            else:house(nm,x,y,w,d,a,ridge=nm not in('강녕전','교태전'),h=4.6 if nm in('강녕전','교태전','사정전','수정전') else None,doors='open' if nm.endswith('문') and nm!='수문장청' else 'lattice')
        else:complexb(nm,rings)
        n+=1
    k=0
    for i,t,p in R.W:
        ba=t.get('barrier')
        if i[0]=='r' or ba not in('city_wall','wall','retaining_wall'):continue
        c=np_mean(p)
        if ba!='city_wall' and not R.inside(R.PAL,*c):continue
        if abs(c[0])<30 and 250<c[1]<322:continue      # 월대 석축은 도면으로 이미 지음
        q=[v for v in p]
        if ba=='city_wall':wall(f'궁장 {i}',q,4.6,1.5)
        elif ba=='wall':wall(f'담장 {i}',q,2.5,.75)
        else:wall(f'석축 {i}',q,.9,.7,cap=False)
        k+=1
    print('전각',n,'담장',k);return bl
def np_mean(p):x,y=zip(*p);return sum(x)/len(x),sum(y)/len(y)
def grounds(lawns):
    g=B('궁 안 마사토','Granite',CP);g.face([(*v,.05) for v in R.PAL],'cdb891');g.done()
    g=B('궁 안 잔디','grass_path_2',CP);k=0
    for p in lawns:
        q=p[:-1] if p[0]==p[-1] else p
        if len(q)<3:continue
        if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
        k+=1;g.face([(*v,.075+.0004*k) for v in q],'78934a')
    ob=g.done();m=ob.modifiers.new('삼각분할','TRIANGULATE')
def roads():
    """궁 둘레와 동네 길: OSM 도로 중심선. 폭은 등급별 [추정]"""
    np=N.np;WD_={'trunk':24,'primary':24,'secondary':18,'tertiary':12,'unclassified':8,'residential':5.5,'living_street':5,'service':4};b=B('궁 밖 길','asphalt_02','14   궁 밖 동네  /  Neighborhood');n=0
    for i,t,p in R.W:
        w=WD_.get((t.get('highway') or '').replace('_link',''))
        if i[0]=='r' or not w or t.get('tunnel'):continue
        q=[]
        for a,c in zip(p,p[1:]):m=max(1,round(math.dist(a,c)/8));q+=[(a[0]+(c[0]-a[0])*k/m,a[1]+(c[1]-a[1])*k/m) for k in range(m)]
        q=np.array(q+[p[-1]]);
        if len(q)<2:continue
        out=(N.pdist(q[:,0],q[:,1])>1)&~((q[:,1]<25)&(np.abs(q[:,0])<225));d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;l=q+np.c_[-d[:,1],d[:,0]]*w/2;r=q-np.c_[-d[:,1],d[:,0]]*w/2;zl,zr=N.ground(l[:,0],l[:,1])+.16+w*.002,N.ground(r[:,0],r[:,1])+.16+w*.002
        for k in range(len(q)-1):
            if out[k] and out[k+1]:b.face([(*r[k],zr[k]),(*r[k+1],zr[k+1]),(*l[k+1],zl[k+1]),(*l[k],zl[k])],'6b6b68');n+=1
    b.done();print('길 조각',n)
def city():
    """궁 밖 서촌·삼청동·청와대 쪽: OSM 외곽선 + 산기슭의 채움 건물"""
    b=B('궁 밖 동네 · 지도 외곽선','Dancheong','14   궁 밖 동네  /  Neighborhood');random.seed(3);k=0
    for i,t,p in R.W:
        if not t.get('building') or i=='170199440':continue
        q=(p[0][1] if i[0]=='r' and p else p)[:-1];
        if len(q)<3:continue
        x,y=np_mean(q)
        if R.inside(R.PAL,x,y) or y<-20:continue
        if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
        A=R.area(q);lv=float((t.get('building:levels') or 0) or (1.4 if A<170 else 3 if A<600 else 4));h=lv*3.3+.8;z=float(N.ground(N.np.array([x]),N.np.array([y]))[0]);co=random.choice(['b5ada0','a3947f','946a50','a5a9aa','bdb6a8']);roofc=random.choice(['30343a','383b40','4a4d4e']) if A<220 else random.choice(['80817d','6f7a6a','8f8c85'])
        b.face([(*v,z+h) for v in q],roofc);[b.face([(*u,z-3),(*v,z-3),(*v,z+h),(*u,z+h)],co) for u,v in zip(q,q[1:]+q[:1])]
        for f in range(int(lv)):[b.face([(*(Vector(u).lerp(Vector(v),.12)+Vector((v[1]-u[1],u[0]-v[0])).normalized()*.05),z+1+f*3.3+dz) if e==0 else (*(Vector(u).lerp(Vector(v),.88)+Vector((v[1]-u[1],u[0]-v[0])).normalized()*.05),z+1+f*3.3+dz) for e,dz in ((0,0),(1,0),(1,1.4),(0,1.4))],'51606b') for u,v in zip(q,q[1:]+q[:1]) if math.dist(u,v)>3]
        k+=1
    b.done();np=N.np;n=26000;x=N.RG.uniform(-2300,2300,n);y=N.RG.uniform(-60,2600,n);z=N.ground(x,y);ok=(z<30+N.noise(x,y,140,3,9)*8)&(N.pdist(x,y)>38)&~((abs(x)<470)&(y<960))&(N.bluehouse(x,y)<.4);x,y,z=x[ok],y[ok],z[ok];b=B('궁 밖 동네 · 채움','Dancheong','14   궁 밖 동네  /  Neighborhood')
    for a,c,e in zip(x,y,z):w,d=U(7,15),U(7,14);h=U(4,11);r=U(-.3,.3);b.box(a,c,e+h/2-1.5,w,d,h+3,random.choice(['b5ada0','a3947f','946a50','a5a9aa','bdb6a8']),r);b.box(a,c,e+h+.2,w*1.02,d*1.02,.4,random.choice(['33373c','80817d','5d6b58','6e4638','4a4d4e']),r)
    b.done();print('동네',k,len(x))
