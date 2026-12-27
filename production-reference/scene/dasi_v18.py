"""v17 박물관 다듬기: 돌벽 물자국과 줄눈 색, 고궁박물관 유리 로비, 민속박물관 무지개문 대문.
로비 안과 대문의 생김새는 확인된 자료가 없어 연출이다."""
import bpy,math,random
import numpy as np
from lib import rgb as _rgb,B
import nature as N
CN='21   박물관 다듬기  /  Museum details'
rgb=lambda h:np.array(_rgb(h)[:3],float)
def corners(me):
    n=len(me.loops);li=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',li);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);return li,co.reshape(-1,3)
def walls():
    """돌판마다 색을 조금씩 달리하고, 처마와 띠돌 밑으로 물이 흐른 자국, 밑동의 때를 넣는다"""
    for nm,base in(('민속박물관 석축','e3dac8'),('고궁박물관 외벽','dfd8ca')):
        o=bpy.data.objects.get(nm)
        if not o:print('없음',nm);continue
        me=o.data;li,co=corners(me);m=np.array(o.matrix_world);P=(co@m[:3,:3].T+m[:3,3])[li];at=me.color_attributes['Pigment'].data;c=np.empty(len(li)*4,'f');at.foreach_get('color',c);c=c.reshape(-1,4)
        ls=np.empty(len(me.polygons),np.int32);lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('loop_total',lt);nz=np.empty(len(me.polygons)*3,'f');me.polygons.foreach_get('normal',nz);nz=np.repeat(nz.reshape(-1,3),lt,0);pc=np.repeat(np.add.reduceat(P,ls,0)/lt[:,None],lt,0)
        q=np.round(pc/[1.6,1.6,.8]).astype(np.int64);h=((q[:,0]*73856093)^(q[:,1]*19349663)^(q[:,2]*83492791))&1023;h=h/1023.;g=((q[:,0]*2654435)^(q[:,1]*7919113)^(q[:,2]*104729))&1023;g=g/1023.
        k=np.where(g[:,None]<.33,rgb('d2c6b0')[None],np.where(g[:,None]<.66,rgb('c3c4bf')[None],rgb('e6dcc6')[None]))/rgb('d6cdbc');s=P[:,0]*.8+P[:,1]*.8;v=np.abs(nz[:,2])<.5
        run=np.clip(N.noise(s*1.9,P[:,2]*.10,1.,3,41)*1.7+.18,0,1);mo=np.clip(N.noise(P[:,0]*.35+P[:,2]*.5,P[:,1]*.35+P[:,2]*.3,1.,4,42)*1.4+.5,0,1);low=np.exp(-np.clip(P[:,2],0,30)/.75)
        w=(.90+.17*h)*(1-.20*run*v)*(1-.10*mo)*(1-.30*low*v);c[:,:3]=np.clip(c[:,:3]*(1+.75*(k-1))*w[:,None],0,1);gr=(np.clip(low*1.2-.25+.5*mo-.3,0,1)*v)[:,None]*.34;c[:,:3]=c[:,:3]*(1-gr)+rgb('6f7550')*gr
        at.foreach_set('color',c.ravel());me.update();print('돌벽',nm,len(ls))
def sink(nm,f):
    """겉만 까맣던 판을 땅 밑으로 내린다"""
    o=bpy.data.objects.get(nm)
    if not o:return 0
    _,co=corners(o.data);k=f(co);co[k,2]=-60;o.data.vertices.foreach_set('co',co.ravel());o.data.update();return int(k.sum())
def glass():
    m=bpy.data.materials.get('맑은 유리')
    if m:return m
    m=bpy.data.materials.new('맑은 유리');m.use_nodes=True;t=m.node_tree;t.nodes.clear();a=t.nodes.new('ShaderNodeBsdfTransparent');a.inputs[0].default_value=(.86,.93,.92,1);b=t.nodes.new('ShaderNodeBsdfGlossy');b.inputs['Roughness'].default_value=.03;f=t.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.45;x=t.nodes.new('ShaderNodeMixShader');o=t.nodes.new('ShaderNodeOutputMaterial')
    for p,q in((f.outputs[0],x.inputs[0]),(a.outputs[0],x.inputs[1]),(b.outputs[0],x.inputs[2]),(x.outputs[0],o.inputs[0])):t.links.new(p,q)
    return m
def lamp(x,y,z,en,night,r=.25,col=(1,.70,.42)):
    d=bpy.data.lights.new('박물관 빛','POINT');d.energy=en;d.color=col;d.shadow_soft_size=r
    if night:d['밤 세기']=float(night)
    o=bpy.data.objects.new('박물관 빛',d);o.location=(x,y,z);o.visible_glossy=False;bpy.data.collections[CN].objects.link(o)
def lobby():
    A=3.7;c,sn=math.cos(math.radians(A)),math.sin(math.radians(A));O=(-168.1,66.2);an=math.radians(A);G=lambda u,v:(O[0]+c*u-sn*v,O[1]+sn*u+c*v);ex,ey=G(45.5,-1);T=lambda u,v:(ex+c*u-sn*v,ey+sn*u+c*v)
    inv=lambda co:((co[:,0]-ex)*c+(co[:,1]-ey)*sn,-(co[:,0]-ex)*sn+(co[:,1]-ey)*c)
    def black(co):u,v=inv(co);return (np.abs(u+3.4)<.12)&(np.abs(v)<11.4)&(co[:,2]>1.9)&(co[:,2]<6.3)
    import bmesh
    for nm in('고궁박물관 외벽','고궁박물관 창'):   # 로비 앞을 막던 벽을 열고 기둥은 아래에서 다시 세운다
        o=bpy.data.objects.get(nm)
        if not o:continue
        bm=bmesh.new();bm.from_mesh(o.data);q=[f for f in bm.faces if 2.13<(z:=(k:=f.calc_center_median()).z)<6.25 and -5.6<(k.x-ex)*c+(k.y-ey)*sn<1.4 and abs(-(k.x-ex)*sn+(k.y-ey)*c)<11.6];print('로비 자리',nm,len(q));bmesh.ops.delete(bm,geom=q,context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    R=random.Random(1717);w=B('로비 나무','단청 나무',CN);s=B('로비 돌','화강암 v06',CN);gl=B('로비 유리','맑은 유리',CN);y0,y1=-11.25,11.25;bk=-5.25
    s.box(*T((bk-2.9)/2,0),2.13,-2.9-bk,22.5,.06,'b9ad99',an);w.box(*T((bk-2.9)/2,0),6.12,-2.9-bk,22.5,.08,'5b4634',an)   # 바닥과 천장
    for k in range(90):w.box(*T(bk+.05+.03*(k%2),y0+.125+k*.25),4.12,.09,.20,3.95,('8a5c38','7d5132','96683f')[R.randrange(3)],an)   # 뒷벽 나무 살
    for v,fr,cv in((-8.4,'3d5f86','22385e'),(-4.2,'b8862f','efe5cc'),(0,'2f5a86','d9c08a'),(4.2,'3d7a5c','f1ead8'),(8.4,'8c3a34','cfd8c4')):w.box(*T(bk+.16,v),4.35,.06,2.3,2.5,'2f2a26',an);w.box(*T(bk+.20,v),4.35,.05,2.06,2.26,fr,an);w.box(*T(bk+.235,v),4.35,.03,1.66,1.86,cv,an)
    ov=lambda v,z,a,b,col,q=0:w.orb(*T(bk+.25+.012*q,v),z,.04,a,b,col,18,8)
    ov(-8.1,4.85,.34,.34,'f3ead0');[ov(-8.4+d,z,.34,.10,'8fa6c4',1) for d,z in((-.3,4.45),(.2,4.55),(.0,4.3))];[ov(-8.4+d,3.72,.34,.26,'3f6a58',1) for d in(-.45,0,.45)]   # 달밤과 구름
    [ov(-4.2+d,3.95+h,.36,.62,c_,i) for i,(d,h,c_) in enumerate(((-.45,.0,'4f7f9c'),(.45,.02,'4f7f9c'),(0,.18,'2f5f7a')))];ov(-4.2,3.62,.8,.16,'3f7a5a',3)   # 푸른 산
    [ov(0+.30*math.cos(t),4.35+.30*math.sin(t),.20,.20,'c55a78',1) for t in np.arange(6)*math.pi/3];ov(0,4.35,.17,.17,'f0cf6a',2);[ov(e*.42,3.75,.30,.12,'4a7a4a') for e in(-1,1)]   # 모란
    [ov(4.2+.22*math.sin(k*1.1),3.6+k*.17,.07,.13,'5a4334') for k in range(9)];[ov(4.2+d,z,.42,.16,'2f6248',1) for d,z in((-.35,4.55),(.35,4.75),(0,5.05),(-.2,4.9))]   # 소나무
    ov(8.4,4.1,.40,.46,'eef0ea',1);ov(8.4,4.6,.16,.12,'eef0ea',1);ov(8.4,3.60,.22,.08,'b9beb4',0);[ov(8.4+d,4.1+h,.10,.10,'4a6f9c',2) for d,h in((-.12,.05),(.1,-.05),(.0,.2))]   # 청화 항아리
    for v in(-10.5,-6.3,-2.1,2.1,6.3,10.5):   # 돌기둥: 네모 받침, 배흘림, 머리돌
        s.box(*T(-.6,v),2.24,1.30,1.30,.26,'a9a091',an);s.box(*T(-.6,v),2.42,1.12,1.12,.12,'b7ae9e',an);zs=[2.46,3.4,4.4,5.4,5.86];rs=[.47,.49,.48,.44,.40]
        for i in range(4):s.beam((*T(-.6,v),zs[i]),(*T(-.6,v),zs[i+1]),rs[i],'c9c0b0',28,rs[i+1])
        s.box(*T(-.6,v),5.94,1.0,1.0,.16,'b7ae9e',an);s.box(*T(-.6,v),6.09,1.24,1.24,.16,'a9a091',an)
    for e in(-1,1):s.box(*T(-3.0,e*11.62),4.15,5.0,.7,4.1,'c4bbab',an)   # 양옆 벽 마구리
    w.box(*T(-4.2,5.6),2.66,.75,3.4,1.05,'6a4a34',an);s.box(*T(-4.2,5.6),3.22,.9,3.6,.08,'d8cfbf',an)   # 안내대
    for v in(-7.4,-5.6,-1.6,1.6):s.box(*T(-4.35,v),2.62,.62,.62,.96,'cfc6b6',an);w.orb(*T(-4.35,v),3.42,.24,.24,.34,('dfe6e3','7fa391','b98a55','dfe6e3')[int(v+7.4)//3%4],20,12);w.orb(*T(-4.35,v),3.76,.11,.11,.10,('dfe6e3','7fa391','b98a55','dfe6e3')[int(v+7.4)//3%4],16,8)
    n=15
    for k in range(n+1):v=y0+k*1.5;w.box(*T(-2.86,v),4.12,.16,.10 if k%5 else .22,4.05,'3d342c',an)
    for z,h in((2.2,.16),(4.75,.10),(6.06,.16)):w.box(*T(-2.86,0),z,.16,22.6,h,'3d342c',an)
    for k in range(n):gl.box(*T(-2.86,y0+.75+k*1.5),4.1,.012,1.40,3.9,'ffffff',an)
    for k in(2,3,7,11,12):[w.box(*T(-2.74,y0+.75+k*1.5+e*.09),3.35,.05,.035,.85,'c9a15a',an) for e in(-1,1)]   # 문 손잡이
    for o in(w,s,gl):o.done()
    for v in(-9,-4.5,0,4.5,9):lamp(*T(-3.7,v),5.75,26,240,.18)
def spandrel(X,yf=567.95):
    """무지개문 위 벽: 층마다 쌓은 돌을 홍예 바깥 선에 맞춰 잘라 낸다"""
    s=B('무지개문 벽돌','화강암 v06',CN);R=np.random.default_rng(90);pal=['d9d4c8','cfc8ba','e0dbd0','c8c1b2','d4cdbd'];low=lambda x:2.0+math.sqrt(3.08**2-x*x) if abs(x)<3.08 else 0.
    xs=np.linspace(-3.24,3.24,82)
    for a,b in zip(xs[:-1],xs[1:]):s.mesh([(X+a,yf+.02,low(a)),(X+b,yf+.02,low(b)),(X+b,yf+.02,6.22),(X+a,yf+.02,6.22)],[(0,1,2,3)],'8c8576')
    for j,z in enumerate(np.arange(0,6.2,.5167)):
        x=-3.24-(j%2)*.45
        while x<3.24:
            L=R.uniform(.8,1.25);c=pal[R.integers(5)];q=np.linspace(max(x+.008,-3.24),min(x+L-.008,3.24),9)
            for a,b in zip(q[:-1],q[1:]):
                za,zb=max(z+.008,low(a)+.005),max(z+.008,low(b)+.005);t=z+.509
                if b<=a or min(za,zb)>=t:continue
                za,zb=min(za,t),min(zb,t);s.mesh([(X+a,yf,za),(X+b,yf,zb),(X+b,yf,t),(X+a,yf,t)],[(0,1,2,3)],c)
            x+=L
        for e in(-1,1):   # 옆벽
            y=yf-(j%2)*.5
            while y<580:L=R.uniform(.9,1.4);a,b=max(y+.008,yf),min(y+L-.008,580.);xx=X+e*3.235;v=[(xx,a,z+.008),(xx,b,z+.008),(xx,b,z+.509),(xx,a,z+.509)];s.mesh(v,[(0,1,2,3) if e>0 else (3,2,1,0)],pal[R.integers(5)]);y+=L
    s.done()
def gate():
    X=159.6;print('무지개문 안 판',sink('민속박물관 창',lambda co:(np.abs(co[:,0]-X)<2.5)&(np.abs(co[:,1]-579.6)<.2)&(co[:,2]<4.5)));w=B('무지개문 대문','단청 나무',CN);s=B('무지개문 돌','화강암 v06',CN);gl=B('무지개문 등불','등불 빛',CN);Y=577.2;m=28
    pr=lambda x:2.0+math.sqrt(max(0,2.38**2-x*x)) if abs(x)<2.38 else 2.0
    for i in range(m):   # 반원 위쪽까지 채우는 세로 널
        x=-2.35+4.7*(i+.5)/m;h=pr(x);col=('8f2a20','9a3024','85261e')[i%3];w.box(X+x,Y+.02*(i%2),h/2+.02,4.7/m-.012,.12,h,col,0)
    for z in(.35,1.45,2.55):w.box(X,Y-.09,z,4.6,.07,.17,'5e1c17',0);[w.orb(X-2.1+k*.35,Y-.15,z,.055,.05,.055,'d0a24e',10,6) for k in range(13)]
    w.box(X,Y-.06,1.9,.07,.10,3.9,'3a1512',0)
    for e in(-1,1):
        w.orb(X+e*.42,Y-.17,1.75,.13,.06,.13,'c99a48',16,8);[w.orb(X+e*.42+.12*math.cos(t),Y-.24,1.66+.12*math.sin(t),.022,.022,.022,'e0b45c',8,6) for t in np.arange(18)*2*math.pi/18]
    for k in range(16):   # 안쪽 홍예 둘레 단청 띠
        a=math.pi*(k+.5)/16;w.box(X+2.24*math.cos(a),Y-.10,2.0+2.24*math.sin(a),.40,.07,.17,('2d7a55','d8a83e','2f5f9a','c8402f')[k%4],0) if k in() else w.beam((X+2.24*math.cos(a-.09),Y-.12,2.0+2.24*math.sin(a-.09)),(X+2.24*math.cos(a+.09),Y-.12,2.0+2.24*math.sin(a+.09)),.13,('2d7a55','d8a83e','2f5f9a','c8402f')[k%4],8)
    s.box(X,Y-.35,.07,4.7,.5,.14,'a39a8b',0)
    for e in(-1,1):   # 굴 안 벽등
        for y in(570.5,574.6):   # 쇠 걸이에 단 사각등
            x=X+e*2.10;w.box(X+e*2.36,y,2.62,.05,.13,.36,'3a2c22',0);w.beam((X+e*2.36,y,2.74),(x,y,2.74),.018,'3a2c22',8);w.beam((x,y,2.74),(x,y,2.60),.010,'3a2c22',6)
            w.box(x,y,2.585,.25,.25,.035,'6e2a1e',0);w.box(x,y,2.20,.22,.22,.03,'6e2a1e',0);[w.box(x+i*.095,y+j*.095,2.39,.022,.022,.36,'7a2f22',0) for i in(-1,1) for j in(-1,1)];w.box(x,y,2.12,.02,.02,.12,'c8402f',0);gl.box(x,y,2.39,.165,.165,.33,'ffdf9f',0)
    for o in(w,s,gl):o.done()
    spandrel(X)
    for y in(570.5,574.6):lamp(X,y,2.9,16,150,.2)
def build():
    if CN in bpy.data.collections:return
    N.coll(CN);glass();walls();lobby();gate()
