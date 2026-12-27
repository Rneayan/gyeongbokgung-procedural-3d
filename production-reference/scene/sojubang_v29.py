"""v29 소주방과 생물방: 외소주방의 한데 부뚜막과 우물, 채소 바구니, 내소주방의 수라상, 생물방의 고임상, 앞마당의 곶감 걸이.
자료로 확인한 것: 소주방은 내소주방, 외소주방, 생물방으로 나뉘고 내소주방은 임금의 수라, 외소주방은 잔치와 고사 음식, 생물방은 간식류를 맡았다. 2011년 시작한 복원으로 되살아나 2015년 5월에 열었다(서울시, 세계일보).
마당의 부뚜막과 우물, 상차림의 가짓수와 자리, 음식 꼴과 색, 장작, 곶감, 돌길과 등불은 연출이다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
import nature as N,kkotdam as K,apmadang as AP,naejeon as NJ,apgil as AG,bukjeong as BJ,madang as M,deungrong as DR,jojeong as JJ,jogak as J,kkot
from jogak import V,bx,el,cp
from lib import B
A=np.asarray;RG=np.random.default_rng(2929);CN='34   소주방과 생물방  /  Royal kitchen';G=.05;rgb=AP.rgb
IRON='2b2e33';BRASS='c79a3c'
def lathe(q,x,y,z,P,c,s=1.,n=24,lobe=0,amp=0.,tilt=0.,az=0.):
    """돌려 깎은 꼴. P=[(반지름,높이)] 아래에서 위로. lobe=골 수"""
    P=A(P,float)*s;t=np.linspace(0,tau,n+1);R=P[:,:1]*(1-amp*np.abs(np.sin(t*lobe/2))**.6 if lobe else np.ones(n+1));X=np.stack([R*np.cos(t),R*np.sin(t),np.broadcast_to(P[:,1:],R.shape)],-1)
    if tilt:c_,s_=cos(tilt),sin(tilt);ca,sa=cos(az),sin(az);u=X[...,0]*ca+X[...,1]*sa;v=-X[...,0]*sa+X[...,1]*ca;w=X[...,2];u,w=u*c_+w*s_,-u*s_+w*c_;X=np.stack([u*ca-v*sa,u*sa+v*ca,w],-1)
    C=A([rgb(k) for k in c]) if isinstance(c,(list,tuple)) else A([rgb(c)]*len(P));q.grid((X+A([x,y,z]))[None],np.broadcast_to(C[:,None],X.shape)[None])
BALL=[(0,-.5),(.24,-.44),(.42,-.26),(.5,0),(.43,.25),(.25,.42),(.07,.45),(0,.42)]
def fruit(q,x,y,z,k,r):
    c={'감':['c4561a']*3+['e0711f']*4+['5d6b32'],'사과':['c8a040','c23a2a','b82a22','b8241f','c23a2a','d0803a','7a5a30','5a4428'],'배':['b98a48']*7+['6a4a2c'],'밤':['6a3820']*7+['b08a5a'],'대추':['7a2018']*8,'호박':['c87a24']*3+['dc9030']*4+['5a6a30'],'귤':['e08a1c']*7+['5d6b32']}[k]
    lathe(q,x,y,z,BALL,c,2*r,12 if r<.04 else 40 if k=='호박' else 20,8 if k=='호박' else 0,.24)
def bowl(q,qb,x,y,z,r,lid=True,fill=None):
    """놋그릇: 굽 달린 바리와 뚜껑"""
    lathe(qb,x,y,z,[(.0,0),(.55,0),(.52,.12),(.86,.34),(1.,.72),(1.,.80),(.94,.80),(.90,.66)],BRASS,r);lathe(q,x,y,z,[(.92,.68),(.6,.75),(0,.79)],[fill or 'e8d9b0']*3,r)
    if lid:lathe(qb,x,y,z,[(1.03,.80),(1.03,.86),(.80,1.06),(.36,1.17),(.20,1.18),(.18,1.26),(.24,1.30),(0,1.32)],BRASS,r)
def soban(w,x,y,R,h,c='7c2a1c',n=12,z=G,rot=0.):
    """소반: 둥근 판, 운두, 휜 다리"""
    w.beam((x,y,z+h-.035),(x,y,z+h),R,c,n,R);t=np.linspace(0,tau,n+1)+rot;w.line([(x+R*.985*cos(a),y+R*.985*sin(a),z+h+.012) for a in t],.018,c,6)
    for i in range(4):
        a=rot+pi/4+i*pi/2;P=[(x+R*k*cos(a),y+R*k*sin(a),z+v*h) for k,v in((.62,.90),(.80,.66),(.70,.34),(.78,.04))];[w.beam(p,q_,r1,c,7,r2) for p,q_,r1,r2 in zip(P,P[1:],(.040,.036,.024),(.036,.024,.034))]
    w.line([(x+R*.66*cos(rot+pi/4+i*pi/2),y+R*.66*sin(rot+pi/4+i*pi/2),z+h*.22) for i in range(5)],.016,c,6)
def goim(p,q,qb,x,y,z,k,h=.36,r=.125):
    """고임: 한과와 과일을 높이 괴어 올린 접시"""
    lathe(qb,x,y,z,[(.0,0),(.62,0),(.50,.10),(.30,.30),(.34,.44),(1.12,.60),(1.16,.68),(0,.66)],BRASS,r);z+=.67*r;n=max(3,int(h/.034));PAL={'오색':('f6f0e2','ef9aa8','f0cf52','9cc06a','b98ac8'),'약과':('8a4a1e','9c5826','7a3e18'),'다식':('f3dc8a','5a7a48','2f2a2a','e8a0a8','f4ecd8'),'떡':('fbf6ea','b8d08a','f3b8c0')}
    if k in PAL:
        c=PAL[k];m=11
        for j in range(n):
            zz=z+(j+.5)*.034;p.beam((x,y,zz-.017),(x,y,zz+.017),r*.84,c[j%len(c)],14,r*.84)
            for i in range(m):a=tau*(i+.5*(j%2))/m;p.box(x+r*.90*cos(a),y+r*.90*sin(a),zz,.050,.052,.029,c[(i+j)%len(c)] if k!='떡' else c[j//2%3],a)
        z+=n*.034
        for i in range(5):a=i*tau/5;p.box(x+.045*cos(a),y+.045*sin(a),z+.012,.05,.045,.026,c[i%len(c)],a)
    else:
        e={'감':.043,'사과':.052,'배':.056,'밤':.026,'대추':.022,'귤':.042}[k];j=0;zz=z
        while zz<z+h:
            m=max(1,int(tau*(r-.006*j)/(2.05*e)));p.beam((x,y,zz),(x,y,zz+e*1.7),max(.01,r-.006*j-e*1.1),'5a4030',10)
            for i in range(m):a=tau*(i+.5*(j%2))/m;R=r-.006*j-e*.35;fruit(q,x+R*cos(a),y+R*sin(a),zz+e,k,e)
            zz+=e*1.62;j+=1
        for i in range(3):a=i*tau/3;fruit(q,x+e*.9*cos(a),y+e*.9*sin(a),zz+e*.8,k,e)
        z=zz+e*1.4
    w=.010;p.beam((x,y,z),(x,y,z+.10),.005,'5f7a3c',5)   # 상화
    for i in range(6):a=i*tau/6;p.orb(x+.022*cos(a),y+.022*sin(a),z+.11,.018,.018,.009,('f05a78','fbe0e6','f3c23c')[int(abs(x*31+y*17))%3],6,4)
    p.orb(x,y,z+.115,.010,.010,.010,'f3c23c',6,4)
def stove():
    """한데 부뚜막: 황토 몸통에 솥 자리 셋과 아궁이 셋"""
    b=V((-2.05,-.72,-.03),(2.05,.72,.74),.020,'b39c80',2901);b.add(bx((0,.02,.32),(1.92,.58,.34),.07)).add(bx((0,-.02,.05),(1.99,.66,.09),.03),'a8a094',.03)
    for i in(-1,0,1):b.add(bx((i*1.24,-.52,.24),(.34,.10,.26),.05),'9a9084',.03).cut(bx((i*1.24,-.60,.20),(.19,.46,.17),.10),.02,'2a1c16').cut(el((i*1.24,.04,.70),(.43,.43,.30)),.02,'3a2a20')
    return b.wob(.05,.006).floor(0)
def steam(x,y,z,r,h):
    """김: 위로 퍼지는 옅은 부피"""
    m=bpy.data.materials.get('김')
    if not m:
        m=bpy.data.materials.new('김');m.use_nodes=True;T=m.node_tree;Nn,L=T.nodes,T.links;Nn.clear();o=Nn.new('ShaderNodeOutputMaterial');v=Nn.new('ShaderNodeVolumeScatter');v.inputs['Color'].default_value=(.96,.95,.93,1);v.inputs['Anisotropy'].default_value=.35;tc=Nn.new('ShaderNodeTexCoord');s=Nn.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],s.inputs[0])
        def ma(op,a,b_=None,cl=False):
            q=Nn.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
            for i,k in enumerate((a,b_)):
                if k is None:continue
                if isinstance(k,(int,float)):q.inputs[i].default_value=k
                else:L.new(k,q.inputs[i])
            return q.outputs[0]
        mp=Nn.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.6,2.6,1.15);L.new(tc.outputs['Object'],mp.inputs[0]);ns=Nn.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.5;ns.inputs['Detail'].default_value=3.;ns.inputs['Distortion'].default_value=1.1;L.new(mp.outputs[0],ns.inputs['Vector']);X,Y,Z=s.outputs
        rr=ma('SQRT',ma('ADD',ma('MULTIPLY',X,X),ma('MULTIPLY',Y,Y)));edge=ma('SUBTRACT',1.,ma('DIVIDE',rr,ma('ADD',.42,ma('MULTIPLY',Z,.50))),True);fade=ma('MULTIPLY',ma('SUBTRACT',1.,Z,True),ma('MULTIPLY',Z,9.,True));d=ma('MULTIPLY',ma('SUBTRACT',ns.outputs[0],.44,True),ma('MULTIPLY',edge,fade));L.new(ma('MULTIPLY',d,70.),v.inputs['Density']);L.new(v.outputs[0],o.inputs['Volume'])
    me=bpy.data.meshes.get('원형 김')
    if not me:
        t=np.linspace(0,tau,17)[:-1];vs=[(R*cos(a),R*sin(a),zz) for R,zz in((.46,0),(.96,1)) for a in t];me=bpy.data.meshes.new('원형 김');me.from_pydata(vs,[],[(i,(i+1)%16,16+(i+1)%16,16+i) for i in range(16)]+[tuple(range(15,-1,-1)),tuple(range(16,32))]);me.materials.append(m)
    o=bpy.data.objects.new('김',me);o.location=(x,y,z);o.scale=(r/.46,r/.46,h);o.visible_shadow=False;N.coll(CN).objects.link(o)
def basket(w,x,y,R,z=G,h=.20):
    w.beam((x,y,z),(x,y,z+h),R*.78,'b88a4e',22,R*.97);t=np.linspace(0,tau,23)
    for v in(.25,.6,1.):w.line([(x+R*(.80+.19*v)*cos(a),y+R*(.80+.19*v)*sin(a),z+h*v) for a in t],.017 if v<1 else .024,('a67a40','c39a5c')[v<1],6)
    w.beam((x,y,z+h-.01),(x,y,z+h+.005),R*.90,'8a6436',20)
def cabbage(q,x,y,z,s,a):
    for j,(n,r,h,c) in enumerate(((6,.105,.17,('dfe6b8','5f8f3a')),(5,.075,.20,('eef0cc','86ae4c')),(4,.045,.21,('f4f2d2','b8cc74')))):
        for i in range(n):
            t=a+tau*(i+.5*j)/n;d,e=A([cos(t),sin(t)]),A([-sin(t),cos(t)]);u=np.linspace(0,1,5);g=np.linspace(-1,1,5);rr=r*(.35+.75*np.sin(u*2.0))[:,None]*(1-.10*g[None]**2);wd=(.055+.050*np.sin(u*2.2))[:,None]*g[None];zz=h*u[:,None]*(1-.10*g[None]**2)+.008*np.sin(g[None]*7+i)*u[:,None]
            X=np.stack([x+s*(d[0]*rr+e[0]*wd),y+s*(d[1]*rr+e[1]*wd),z+s*zz],-1);C=(A(rgb(c[0]))*(1-u[:,None]**1.4)+A(rgb(c[1]))*u[:,None]**1.4)[:,None]*np.ones((1,5,1));q.grid(X[None,:,::-1],C[None,:,::-1])
def radish(p,x,y,z,a,L):
    d=A([cos(a),sin(a),0.]);o=A([x,y,z]);p.beam(tuple(o),tuple(o+d*L*.12),.030,'9cb868',9,.052);p.beam(tuple(o+d*L*.12),tuple(o+d*L*.75),.052,'f4f0e2',9,.046);p.beam(tuple(o+d*L*.75),tuple(o+d*L*1.05),.046,'ece4d0',9,.006)
    for i in range(5):t=a+pi+(i-2)*.28;e=o+A([cos(t),sin(t),.35+.1*(i%2)])*.20;p.beam(tuple(o),tuple(e),.009,'5d8a38',5,.022)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);st=random.getstate();random.seed(2929);rs=random.Random(2929);AP.turfproto();s,soil,q,gs,qb=(K.Q() for _ in range(5));w,p,Qs,b,r=B('소주방 나무','단청 나무',CN),B('소주방 음식','회벽',CN),B('소주방 받침돌','화강암 v06',CN),B('소주방 등 비단','등 비단',CN,smooth=True),B('소주방 짚','회벽',CN,smooth=True);g=[];dl={}
    bk=B('소주방 속돌','화강암 v06',CN);NJ.bases(s,bk,['생물방 몸채 기단']);bk.done()
    def put(nm,me,x,y,z,a=0.,k=1.):o=bpy.data.objects.new(nm,me);o.location=(x,y,z);o.rotation_euler[2]=a;o.scale=(k,)*3;N.coll(CN).objects.link(o)
    def light(x,y,z,en,rr=.2,c=(1,.62,.30),nm='소주방 등 빛',day=0.):
        k=(en,rr,c,day)
        if k not in dl:d=dl[k]=bpy.data.lights.new(nm,'POINT');d.color=c;d.shadow_soft_size=rr;d['밤 세기']=float(en)
        o=bpy.data.objects.new(nm,dl[k]);o.visible_glossy=False;o.location=(x,y,z);N.coll(CN).objects.link(o)
    flag=lambda nm,box,f,sp=.70:g.append(M.flags(nm,box,f,sp,q=s,und=soil))
    flag('외소주방 박석',(109,127,395,402),lambda x,y:np.maximum(NJ.path(110.,125.4,396.4,398.2)(x,y),NJ.path(116.4,119.6,395.,400.6)(x,y)));flag('내소주방 박석',(70,91,395,402),lambda x,y:np.maximum(NJ.path(71.,89.6,395.8,397.4)(x,y),NJ.path(83.6,86.4,395.6,400.6)(x,y)));flag('생물방 박석',(99,121,416.5,427),lambda x,y:np.maximum(NJ.path(100.4,119.6,420.6,422.6)(x,y),NJ.path(116.,119.4,417.6,425.6)(x,y)))
    flag('소주방 앞 박석',(66,138,384.5,390),lambda x,y:np.maximum(NJ.path(97.6,136.4,386.2,388.0)(x,y),NJ.path(68.,94.,386.6,388.2)(x,y)),.74)
    # ----- 외소주방: 부뚜막, 굴뚝, 장작, 우물, 채소
    sx,sy=113.4,400.0;put('부뚜막',AP.proto('부뚜막',stove,'회벽'),sx,sy,G)
    for i in(-1,0,1):
        x,y=sx+i*1.24,sy+.04;lathe(q,x,y,G+.70,[(0,-.30),(.24,-.26),(.37,-.10),(.41,.02),(.50,.035),(.50,.062),(.415,.075),(.405,.13),(.41,.15)],IRON,1.,32)
        if i==0:lathe(q,x,y,G+.70,[(.40,.10),(.38,.115),(0,.12)],['3a3a3a','f0e8d4','f6f0e0'],1.,28);[p.orb(x+rs.uniform(-.27,.27),y+rs.uniform(-.27,.27),G+.822,.045,.036,.014,rs.choice(('f7f2e4','b8cc74','e8a84a','fbf6ea')),7,4) for _ in range(34)]
        else:lathe(q,x,y,G+.70,[(.43,.145),(.42,.17),(.36,.215),(.22,.262),(.07,.285),(.045,.285),(.04,.315),(.06,.345),(.035,.365),(0,.367)],'34373d',1.,32)
        steam(x,y,G+(.83 if i==0 else .95),.30 if i==0 else .22,1.75 if i==0 else 1.2);light(x,sy-.50,G+.17,26.,.08,(1,.38,.10),'아궁이 불빛')
        for k in range(5):a=-pi/2+rs.uniform(-.5,.5);w.beam((x+rs.uniform(-.12,.12),sy-.86+rs.uniform(-.05,.05),G+.06+.03*k),(x+rs.uniform(-.08,.08),sy-.28,G+.10+.03*k),.030,rs.choice(('5a3c26','6b4a30','4a3020')),7)
        for k in range(9):b.orb(x+rs.uniform(-.13,.13),sy-.40+rs.uniform(-.10,.10),G+.09+rs.uniform(0,.09),.045,.045,.040,rs.choice(('ff7a28','ff5a18','ffb040','e8401a')),6,4)
    cx,cy=sx-2.42,sy+.10   # 굴뚝
    for j in range(12):
        for k in range(4):a=k*pi/2+(j%2)*.0;Qs.box(cx+.165*cos(a),cy+.165*sin(a),G+.07+j*.135,.16 if k%2==0 else .49,.49 if k%2==0 else .16,.120,rs.choice(('a8654a','b5754e','9c5a42','b98260')))
    Qs.box(cx,cy,G+1.70,.62,.62,.07,'8a8478');[Qs.box(cx+.2*cos(k*pi/2+pi/4),cy+.2*sin(k*pi/2+pi/4),G+1.80,.10,.10,.14,'a8654a') for k in range(4)];Qs.box(cx,cy,G+1.90,.66,.66,.06,'4c5560');Qs.box(cx,cy,G+1.96,.46,.46,.06,'566070');steam(cx,cy,G+1.98,.22,1.5)
    for j in range(6):   # 장작더미
        for i in range(9-j%2):x=117.0+.17*i+.085*(j%2);z=G+.09+j*.150;rr=.076+rs.uniform(-.008,.006);w.beam((x,400.0+rs.uniform(-.03,.03),z),(x,400.86,z),rr,rs.choice(('6b4a30','7a5538','5c4029')),8);p.beam((x,399.955,z),(x,400.02,z),rr*.92,rs.choice(('dcb886','d0a874','e4c698')),8)
    wx,wy=122.8,398.5    # 우물
    for i in range(4):
        a=i*pi/2;e=A([cos(a),sin(a)]);AP.stones(s,wx+e[0]*.66,wy+e[1]*.66,1.86 if i%2 else .30,.30 if i%2 else 1.32,0,0,.58+.13*(i%2),AP.col(JJ.PAL,1),.05)
    AP.stones(s,wx,wy,2.9,2.9,0,-.05,.13,AP.col(JJ.PAL,1),.05);lathe(q,wx,wy,G+.20,[(.62,0),(.3,.004),(0,.005)],['1f3f4a','2a5866','2f6674'],1.,24)
    for e in(-1,1):w.beam((wx+e*1.02,wy,G),(wx+e*1.02,wy,2.36),.065,'7a5230',9);w.beam((wx+e*1.02,wy,1.8),(wx+e*.62,wy,2.28),.038,'7a5230',7)
    w.beam((wx-1.3,wy,2.36),(wx+1.3,wy,2.36),.070,'8a6038',9);w.beam((wx,wy-.05,2.13),(wx,wy+.05,2.13),.125,'5c4029',16);w.beam((wx,wy,2.13),(wx,wy,2.36),.02,'3a2a20',6);r.beam((wx+.12,wy,2.13),(wx+.12,wy,1.16),.014,'d9c48a',6);r.beam((wx-.12,wy,2.13),(wx-.62,wy-.42,.86),.014,'d9c48a',6)
    def pail(x,y,z,k=1.,water=True):
        w.beam((x,y,z),(x,y,z+.30*k),.135*k,'a87848',14,.175*k);t=np.linspace(0,tau,17);[w.line([(x+(.135+.04*h/.3)*k*1.03*cos(i),y+(.135+.04*h/.3)*k*1.03*sin(i),z+h*k) for i in t],.011,'4a3524',5) for h in(.07,.24)];w.line([(x+.17*k*cos(i),y,z+(.30+.22*sin(i))*k) for i in np.linspace(0,pi,9)],.012,'6a4a2c',6)
        if water:lathe(q,x,y,z+.265*k,[(.162,.03),(0,.032)],'4a8494',k,16)
    pail(wx+.12,wy,.74);pail(wx-1.5,wy-.9,G,1.15);pail(wx-1.15,wy-1.25,G,1.05);pail(wx+1.45,wy+.7,G,1.1)
    for x,y,R,k in((110.4,396.9,.44,'배추'),(111.5,396.2,.42,'무'),(110.5,398.0,.36,'감'),(112.5,396.9,.36,'호박'),(120.6,400.2,.40,'배추'),(119.7,399.7,.34,'밤')):
        basket(w,x,y,R);z=G+.20
        if k=='배추':[cabbage(gs,x+u*R,y+v*R,z-.02,1.35,rs.uniform(0,6)) for u,v in((-.42,-.3),(.42,-.32),(0,.42),(0,-.02))]
        elif k=='무':[radish(p,x-.20+rs.uniform(-.04,.04),y-.24+.085*i,z+.05+.05*(i%2),rs.uniform(-.15,.15),.40) for i in range(7)]
        else:
            e={'감':.052,'호박':.115,'밤':.024}[k];n={'감':22,'호박':6,'밤':90}[k]
            for i in range(n):t=i*2.4;u=R*.80*math.sqrt((i+.5)/n);fruit(q,x+u*cos(t),y+u*sin(t),z+e*.75+(1-u/R)*e*1.5,k,e*rs.uniform(.9,1.08))
    # ----- 내소주방: 수라상
    def deck(x,y,W,D):
        for u in(-1,1):
            for v in(-1,1):w.box(x+u*(W/2-.12),y+v*(D/2-.12),G+.16,.12,.12,.32,'6e452a')
        n=int(W/.26);[w.box(x-W/2+W*(i+.5)/n,y,G+.34,W/n-.012,D,.05,rs.choice(('a8764a','b18052','9c6c42','b88a5c'))) for i in range(n)];[w.box(x,y+v*D/2,G+.31,W+.05,.06,.12,'8a5834') for v in(-1,1)];return G+.365
    x,y=78.4,398.7;z=deck(x,y,4.2,2.3);p.box(x-.1,y,z+.008,3.3,1.75,.016,'e8dcc0');soban(w,x-.45,y+.05,.62,.34,'8a2418',16,z+.016);zt=z+.016+.345
    FC=('fbf6ea','c8a060','8fae58','c2452e','e8c870','7a4a2c','e8a84a','5f7a3c')
    for i in range(9):a=i*tau/9;bowl(q,qb,x-.45+.46*cos(a),y+.05+.46*sin(a),zt,.082,i%3!=0,FC[i%8])
    bowl(q,qb,x-.52,y-.12,zt,.105,False,'fdfaf2');bowl(q,qb,x-.30,y-.10,zt,.10,False,'8a5a30')
    for i in range(4):a=i*tau/4+.4;bowl(q,qb,x-.45+.21*cos(a),y+.17+.13*sin(a),zt,.058,False,FC[(i*3+1)%8])
    p.box(x-.12,y-.36,zt+.012,.012,.23,.010,BRASS,.2);p.box(x-.09,y-.36,zt+.012,.012,.23,.010,BRASS,.2)
    soban(w,x+.72,y+.30,.36,.32,'8a2418',12,z+.016);[bowl(q,qb,x+.72+.19*cos(i*tau/4),y+.30+.19*sin(i*tau/4),z+.345,.074,i%2==0,FC[i+2]) for i in range(4)]
    w.box(x+.66,y-.52,z+.016+.29,.72,.46,.035,'8a2418');[w.box(x+.66+u*.31,y-.52+v*.18,z+.016+.14,.035,.035,.28,'7c2a1c') for u in(-1,1) for v in(-1,1)];[bowl(q,qb,x+.66+u,y-.52+v,z+.325,.070,(i%2)==1,FC[i+1]) for i,(u,v) in enumerate(((-.24,-.10),(0,-.10),(.24,-.10),(-.12,.11),(.14,.11)))]
    p.box(x-.45,y-.86,z+.045,.66,.50,.06,'c8323a',.0);p.box(x-.45,y-.86,z+.080,.54,.40,.012,'e0b84a')
    for i,(x,y,R) in enumerate(((73.2,399.6,.30),(73.9,400.3,.26),(88.6,399.9,.30))):[soban(w,x+rs.uniform(-.02,.02),y+rs.uniform(-.02,.02),R,.26,('6a2a1c','7c3422','5c3220')[k%3],12,G+.29*k,rs.uniform(0,1)) for k in range(3-i%2)]
    for x,y,k in((71.4,400.2,3),(72.2,400.7,0),(89.7,400.4,5),(89.4,398.9,3)):
        me=bpy.data.meshes.get(f'원형 독 {k}') or next(q_ for q_ in bpy.data.meshes if '독' in q_.name and len(q_.vertices)>1000);put('소주방 독',me,x,y,G,rs.uniform(0,6))
    # ----- 생물방: 고임상과 차
    x,y=109.6,424.2;z=deck(x,y,5.6,2.2);w.box(x,y+.12,z+.40,4.3,1.05,.05,'8a2418');w.box(x,y+.12,z+.33,4.1,.92,.09,'7c2a1c');[w.box(x+u*1.98,y+.12+v*.40,z+.17,.09,.09,.34,'7c2a1c') for u in(-1,0,1) for v in(-1,1)];p.box(x,y+.12,z+.428,4.0,.82,.006,'2f5a8a');zt=z+.432
    KD=('오색','대추','약과','감','다식','사과','떡','밤','오색','배');[goim(p,q,qb,x-1.80+.40*i,y+.36,zt,KD[i],.42-.05*(i%2)) for i in range(10)];[goim(p,q,qb,x-1.60+.46*i,y-.06,zt,('약과','귤','다식','대추','오색','밤','떡','감')[i],.22,.112) for i in range(8)]
    lathe(qb,x-2.05,y-.72,z,[(0,0),(.13,0),(.17,.05),(.185,.12),(.15,.20),(.09,.235),(.085,.25),(.06,.27),(.02,.285),(.025,.31),(0,.315)],BRASS,1.,24);w.line([(x-2.05+.15*cos(t),y-.72,z+.19+.20*sin(t)) for t in np.linspace(0,pi,10)],.012,'5a3a24',6);q_=[(x-1.89,y-.72,z+.10),(x-1.80,y-.72,z+.16),(x-1.74,y-.72,z+.25)];p.line(q_,.020,BRASS,7);steam(x-2.05,y-.72,z+.28,.09,.55)
    soban(w,x-1.35,y-.72,.26,.22,'5c3220',8,z);[lathe(q,x-1.35+.12*cos(i*tau/5),y-.72+.12*sin(i*tau/5),z+.225,[(0,0),(.025,0),(.03,.02),(.042,.055),(.038,.055),(0,.045)],['e6efe6']*5+['b8c070'],1.,14) for i in range(5)]
    for i in range(3):p.box(x+.2+i*.62,y-.76,z+.045,.54,.52,.06,('c8323a','2f6a4a','3d6f9c')[i]);p.box(x+.2+i*.62,y-.76,z+.080,.43,.41,.012,('e0b84a','f3dc8a','f0c0c8')[i])
    P,c=BJ.rrect(100.6,106.4,417.4,420.0,1.1);T_,E_=[],[];gt=K.Q();m=AG.lawn(s,gt,P,c,lambda X,Y:np.ones(np.shape(X),bool),rs,T_,E_);P,c=BJ.rrect(107.4,114.6,417.4,420.0,1.1);m+=AG.lawn(s,gt,P,c,lambda X,Y:np.ones(np.shape(X),bool),rs,T_,E_);BJ.pine(101.8,418.5,4.4,rs)
    for x,y in((104.6,418.5),(109.4,418.6),(112.6,418.8),(101.4,425.4),(102.4,426.0),(118.8,425.8)):kkot.bush(rs.choice(('모란','들꽃','영산홍')),x,y,G+.05,rs.uniform(.7,.95),CN,rs)
    # ----- 앞마당: 곶감 걸이와 메주
    for X0 in(101.4,105.2,124.0,127.8,72.6,76.4):
        W=1.5;Y=388.9;[w.beam((X0+e*W,Y+v*.38,G),(X0+e*W,Y,2.32),.045,'7a5230',7) for e in(-1,1) for v in(-1,1)];w.beam((X0-W-.25,Y,2.30),(X0+W+.25,Y,2.30),.050,'8a6238',8);w.beam((X0-W,Y,1.36),(X0+W,Y,1.36),.028,'8a6238',7)
        for i in range(9):
            x=X0-W+.30+i*(2*W-.6)/8;n=6 if i%2 else 7;r.beam((x,Y,2.30),(x,Y,2.18-n*.128),.008,'d9c48a',5)
            for k in range(n):z=2.10-k*.128;lathe(q,x+rs.uniform(-.012,.012),Y+rs.uniform(-.012,.012),z,[(0,-.056),(.022,-.050),(.040,-.022),(.044,.005),(.036,.030),(.018,.042),(0,.044)],[rs.choice(('8e3410','a4430f','b45414'))]*5+['6a5a30','5a4a28'],rs.uniform(.92,1.12),12)
    for x,y,k in((98.4,388.6,3),(99.1,388.9,4),(130.6,388.7,3),(131.4,388.9,2),(69.0,388.8,2),(79.6,388.8,3)):
        me=bpy.data.meshes.get(f'원형 독 {k}')
        if me:put('소주방 독',me,x,y,G,rs.uniform(0,6))
    L=[(110.2,399.0,1),(117.4,395.7,-1),(125.3,396.1,-1),(75.4,400.8,1),(82.2,400.6,1),(88.6,396.4,-1),(106.4,421.2,1),(114.0,422.9,-1),(119.4,424.4,-1),(100.6,422.9,1),(109.4,386.0,1),(120.6,386.0,-1),(97.8,386.0,1),(133.4,386.0,-1),(70.2,386.4,1),(84.4,386.4,-1)]
    for i,(x,y,e) in enumerate(L):DR.stand(w,Qs,b,x,y,G-.01,e,3000+i);light(x-e*.27,y,1.2,165.)
    for x,y,z,e in((113.4,397.8,2.3,70.),(122.2,397.4,2.4,60.),(78.2,397.4,2.3,95.),(109.6,422.6,2.4,110.),(103.4,419.,1.6,60.),(103.2,387.2,2.0,80.),(126.,387.2,2.0,80.),(74.6,387.2,2.0,70.)):light(x,y,z,e,.6,(1,.66,.36))
    DR.nolight([DR.soft(b.done())]);[k.done() for k in(w,p,r,Qs)]
    T_=np.concatenate(T_);N.scatter('생물방 잔디결',T_[:,:3],T_[:,3],'잔디결',CN);e=np.concatenate(E_);g=np.concatenate([A(k)[:,:2] for k in g if len(k)]);g=g[RG.random(len(g))<.5];k=np.r_[np.c_[e,np.full(len(e),G)],np.c_[g,np.full(len(g),G+.02)]];N.scatter('소주방 풀',k,RG.uniform(.35,.9,len(k)),'풀',CN)
    K.make('소주방 돌',[(s,'화강암 v06')],CN);K.make('소주방 흙',[(soil,'마사토')],CN);K.make('소주방 그릇과 과일',[(q,'옹기')],CN);ot=bpy.data.materials.get('놋') or bpy.data.materials['옹기'].copy();ot.name='놋';pb=next(n for n in ot.node_tree.nodes if n.type=='BSDF_PRINCIPLED');[ot.node_tree.links.remove(l) for k_ in('Metallic','Roughness') for l in list(pb.inputs[k_].links)];pb.inputs['Metallic'].default_value=.82;pb.inputs['Roughness'].default_value=.27;K.make('소주방 놋그릇',[(qb,'놋')],CN);K.make('소주방 채소',[(gs,'회벽')],CN);K.make('생물방 잔디 땅',[(gt,'grass_path_2')],CN);random.setstate(st);print('소주방: 꽃',m,'등',len(L))
