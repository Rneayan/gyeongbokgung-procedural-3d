"""v09 자연: 경복궁에 실제로 있던 나무, 산 굴곡, 먼 산줄기.
나무 종류와 자리: 정재훈, 「경복궁 원유에 대하여」(1979). 그루 수와 정확한 위치는 연출"""
import bpy,math,random
import numpy as np
from mathutils import Vector
from lib import rgb,B
import nature as Na
CT='16   궁궐 나무  /  Trees'
def coll(n):
    c=bpy.data.collections.get(n)
    if not c:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
    return c
def relief(x,y,z):
    """산비탈에만 골과 능선을 더한다. 땅과 숲에 같은 값을 쓴다"""
    hi=np.clip((z-38)/110,0,1);n=Na.noise
    r=(1-2*np.abs(n(x,y,210,4,71)))*24+(1-2*np.abs(n(x+.4*y,y,78,4,72)))*8+n(x,y,30,3,73)*2.5
    return r*hi*(1-.35*np.clip((z-230)/80,0,1))-7*hi
def mountains():
    o=bpy.data.objects['북악산 · 실제 지형'];me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]+=relief(v[:,0],v[:,1],v[:,2]);me.vertices.foreach_set('co',v.ravel());me.update()
    for nm in('북악산 숲','청와대 숲','동네 나무'):
        q=bpy.data.objects.get(nm)
        if not q:continue
        m=q.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]+=relief(v[:,0],v[:,1],v[:,2]);m.vertices.foreach_set('co',v.ravel());m.update()
    # 먼 산줄기: 촘촘한 격자와 바위 능선
    old=bpy.data.objects['북한산 · 원경 지형'];old.hide_render=old.hide_viewport=True;st=22
    xs=np.arange(-6000,5200,st);ys=np.arange(3300,9600,st);X,Y=np.meshgrid(xs,ys);x,y=X.ravel(),Y.ravel();z=Na.ground(x,y);n=Na.noise;hi=np.clip((z-60)/260,0,1)
    rd=1-2*np.abs(n(x,y,620,6,81));z=z+hi*(rd*85+(1-2*np.abs(n(x,y,170,5,82)))*30+n(x,y,55,3,83)*7)+np.clip((z-330)/300,0,1)*np.maximum(rd,0)**2*90-3
    gx=np.gradient(z.reshape(X.shape),st,axis=1).ravel();gy=np.gradient(z.reshape(X.shape),st,axis=0).ravel();sl=np.hypot(gx,gy);rk=np.clip((sl-.72)*2.2+n(x,y,130,5,84)*1.3+np.clip((z-330)/260,0,1)*.8-.35,0,1)[:,None]
    a=n(x,y,90,5,85)[:,None]*.5+.5;b=n(x,y,34,4,86)[:,None]*.5+.5;c=(np.array(rgb('233f27'))*(1-a)+np.array(rgb('4a6b38'))*a)*(.55+.8*b);c=c*(1-rk)+(np.array(rgb('6b655c'))*(1-b)+np.array(rgb('c2b8a8'))*b)*rk
    w,h=len(xs),len(ys);i=np.arange((h-1)*w).reshape(h-1,w)[:,:-1].ravel();ob=Na.fast('북한산 · 원경 능선',np.c_[x,y,z],np.c_[i,i+1,i+1+w,i+w],c,'산 지면',Na.CN,True);print('먼 산',len(ob.data.polygons))
def mountain_mat():
    """바위 결과 숲 얼룩"""
    m=bpy.data.materials['산 지면'];N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket;g=N.new('ShaderNodeNewGeometry')
    def nz(t,sc,sq):
        q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=sq;L.new(g.outputs['Position'],q.inputs[0]);k=N.new(t);k.inputs['Scale'].default_value=sc;L.new(q.outputs[0],k.inputs['Vector']);return k
    a=nz('ShaderNodeTexNoise',.11,(1,1,.22));a.inputs['Detail'].default_value=8;a.inputs['Roughness'].default_value=.68;r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.34;r.inputs[2].default_value=.66;r.inputs[3].default_value=.42;r.inputs[4].default_value=1.4;L.new(a.outputs[0],r.inputs[0])
    v=nz('ShaderNodeTexVoronoi',.045,(1,1,.4));v.feature='DISTANCE_TO_EDGE';e=N.new('ShaderNodeMapRange');e.inputs[2].default_value=.07;e.inputs[3].default_value=.5;L.new(v.outputs['Distance'],e.inputs[0]);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';L.new(r.outputs[0],k.inputs[0]);L.new(e.outputs[0],k.inputs[1])
    x=N.new('ShaderNodeVectorMath');x.operation='SCALE';L.new(src,x.inputs[0]);L.new(k.outputs[0],x.inputs['Scale']);L.new(x.outputs[0],p.inputs['Base Color'])
def joined(ob,lf):
    # 원형 컬렉션은 화면 층에 없으므로 잎을 이 컬렉션에도 걸고 합친다
    coll(CT).objects.link(lf);bpy.context.view_layer.update();return Na.join(ob,lf)
def willow(i):
    """능수버들: 휘어 오른 가지에서 잎줄기가 늘어진다"""
    random.seed(900+i);R=np.random.default_rng(900+i);U=random.uniform;b=B(f'버들 {i}','Leaf',CT);tr=[Vector((0,0,0)),Vector((U(-.3,.3),U(-.3,.3),1.8)),Vector((U(-.5,.5),U(-.5,.5),3.4))]
    for k,(p,q) in enumerate(zip(tr,tr[1:])):b.beam(p,q,.46-.1*k,'54473a',12,.36-.06*k)
    arc=[]
    for k in range(11):
        a=k*2.4+U(-.3,.3);L=U(2.6,4.6);up=U(3.2,6.2);p=tr[-1]-Vector((0,0,U(0,.7)));pv=p
        for t in np.linspace(.12,1,9).tolist():
            q=p+Vector((math.cos(a)*L*t**1.15,math.sin(a)*L*t**1.15,up*(1-(1-t)**2)-1.0*t**3));b.beam(pv,q,.17*(1.12-t)+.02,'5d4f3f',7,.17*(1.0-t)+.016);pv=q
            if t>.3:arc.append(tuple(q))
    arc=np.array(arc);n=900;c=arc[R.integers(len(arc),size=n)]+R.normal(0,[.75,.75,.4],(n,3));ln=np.clip(R.normal(3.6,1.1,n),1.2,6);ln=np.minimum(ln,c[:,2]-1.1);m=34
    t=np.tile(np.linspace(0,1,m),(n,1));an=np.arctan2(c[:,1],c[:,0]);o=.55*(1-np.exp(-3*t));P=np.stack([c[:,0,None]+np.cos(an)[:,None]*o+.10*np.sin(4*t+an[:,None]*3),c[:,1,None]+np.sin(an)[:,None]*o+.10*np.cos(4*t+an[:,None]*5),c[:,2,None]+.25*np.sin(np.pi*np.minimum(t*3,1))-ln[:,None]*t],2).reshape(-1,3)
    k=len(P);d=R.normal(size=(k,3))*[1,1,.35]-[0,0,1.0];d/=np.linalg.norm(d,axis=1)[:,None];s=np.cross(d,R.normal(size=(k,3)));s/=np.linalg.norm(s,axis=1)[:,None];q=R.uniform(.11,.2,k)[:,None]
    V=np.stack([P,P+d*q*.5+s*q*.17,P+d*q,P+d*q*.5-s*q*.17],1).reshape(-1,3);w=np.clip(.25+.6*R.random(k)+.15*t.ravel(),0,1)[:,None];C=np.array(rgb('43602f'))*(1-w)+np.array(rgb('9fb469'))*w
    return joined(*Na.finish(b,[(V,np.arange(4*k).reshape(-1,4),np.repeat(C,4,0))],f'버들 {i}','나뭇잎'))
def oldtree(nm,i,L,r,n,sz,rr,fl,lo,hi,sp):
    """오래된 큰 나무. nature의 가지 치기를 크게 쓴다"""
    random.seed(700+i);b=B(nm,'Leaf',CT);t=[];Na.wood(b,Vector((0,0,-.1)),Vector((.03*(i%3-1),.04,1)).normalized(),L,r,4,t,'54463a',sp)
    for k in range(7):a=math.tau*k/7+i;b.beam((math.cos(a)*r*1.9,math.sin(a)*r*1.9,-.15),(math.cos(a)*r*.4,math.sin(a)*r*.4,L*.28),r*.34,'54463a',6,r*.2)
    P=np.array([tuple(q) for q in t]);R=Na.RG.uniform(.75,1.25,len(P))*rr;return joined(*Na.finish(b,[Na.leaves(P,R,n,sz,lo,hi,fl)],f'{nm} {i}','나뭇잎'))
def occupancy():
    """건물과 담장이 선 칸(1m)"""
    G=np.zeros((620,960),bool)
    for o in bpy.data.objects:
        if o.type!='MESH' or not len(o.data.vertices) or not o.users_collection or not o.users_collection[0].name.startswith(('10','11','13   박물관','14')):continue
        v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3];v=v[(v[:,2]>.7)&(abs(v[:,0])<309)&(v[:,1]>-50)&(v[:,1]<909)];G[(v[:,0]+310).astype(int),(v[:,1]+50).astype(int)]=True
    for _ in range(3):
        K=G.copy();K[1:]|=G[:-1];K[:-1]|=G[1:];K[:,1:]|=G[:,:-1];K[:,:-1]|=G[:,1:];G=K
    return G
def trees():
    if bpy.data.collections.get(CT):return
    coll(CT)
    pr={'버들':[willow(i) for i in range(2)],'느티':[oldtree('큰 느티',i,3.7,.52,24000,.21,1.75,.78,'263f1e','789848',.66) for i in range(2)],'회화':[oldtree('큰 회화',5+i,3.5,.44,21000,.16,1.55,.7,'2c4824','87a257',.6) for i in range(1)],'은행':[oldtree('큰 은행',8,3.9,.42,20000,.17,1.3,1.,'335423','96ab4c',.4)],'노송':list(bpy.data.collections['원형 소나무'].objects)}
    rootc=bpy.data.collections[CT]
    for k,l in pr.items():
        if k!='노송':
            for o in l:
                for c in list(o.users_collection):c.objects.unlink(o)
                o.use_fake_user=True;print(o.name,[round(d,1) for d in o.dimensions],len(o.data.polygons))
    G=occupancy();R=random.Random(31);put=[];wat=((-194,-64,360,477),(-54,35,666,753))
    # 카메라 앞은 비운다: (카메라 xy, 바라보는 xy, 깊이, 폭 비율)
    eye=((-186,352,-97,424,75,.42),(8,663,-12,716,40,.5),(-46,34,-12,112,62,.10),(6,352,-14,420,30,.6))
    def seen(x,y):
        for a,b,c,d,L,w in eye:
            u,v=c-a,d-b;n=math.hypot(u,v);u/=n;v/=n;t=(x-a)*u+(y-b)*v
            if -7<t<L and abs((x-a)*v-(y-b)*u)<6+w*max(t,0):return True
        return False
    def ok(x,y,sp):
        if seen(x,y):return False
        if G[int(x+310),int(y+50)] or any(a<x<b and c<y<d for a,b,c,d in wat) or (abs(x)<6.5 and y<460):return False
        return all((x-a)**2+(y-b)**2>sp*sp for a,b,_ in put)
    def plant(k,x,y,s):
        q=pr[k][R.randrange(len(pr[k]))];o=bpy.data.objects.new(f'{k} {len(put):03d}',q.data);o.location=(x,y,.03);o.scale=(s,s,s*R.uniform(.94,1.08));o.rotation_euler[2]=R.uniform(0,6.28);rootc.objects.link(o);put.append((x,y,k))
    Z=[((-262,-198,345,500),dict(노송=11,느티=9,회화=7,버들=5),7.5),((-190,-70,350,359),dict(버들=4,느티=2),13),((-190,-68,479,505),dict(버들=4,느티=5,회화=4,노송=5),7.5),((-100,-16,30,99),dict(느티=11,회화=9,버들=3),9),((16,122,30,99),dict(느티=11,회화=9,버들=3),9),
       ((-44,-13,150,157),dict(버들=2,느티=1),8),((13,44,150,157),dict(버들=2,회화=1),8),((-44,-13,170,177),dict(느티=1,회화=1),8),((13,44,170,177),dict(느티=1,버들=1),8),((-75,55,645,665),dict(버들=3,느티=3,회화=2,노송=3),8),((-75,55,754,775),dict(느티=6,회화=5,노송=6,버들=2),7),((-80,-55,665,755),dict(느티=2,회화=2,버들=1),8),((36,60,665,755),dict(느티=2,회화=2,버들=1),8),((-24,26,455,482),dict(느티=4,회화=2),7),((60,175,120,520),dict(느티=9,은행=5,회화=5),13),((-112,-62,120,340),dict(은행=3,느티=4,노송=4),12)]
    for (a,b,c,d),S,sp in Z:
        for k,n in S.items():
            for _ in range(n):
                for _ in range(60):
                    x,y=R.uniform(a,b),R.uniform(c,d);near=[q for q in put if a<q[0]<b and c<q[1]<d]
                    if near and R.random()<.65:q=R.choice(near);t,r=R.uniform(0,6.28),R.uniform(.62,.95)*sp;x,y=min(b,max(a,q[0]+r*math.cos(t))),min(d,max(c,q[1]+r*math.sin(t)))   # 숲처럼 무리 짓는다
                    if ok(x,y,sp*.6):plant(k,x,y,{'노송':R.uniform(1.15,1.6),'버들':R.uniform(.95,1.3),'느티':R.uniform(.72,1.05),'회화':R.uniform(.75,1.05),'은행':R.uniform(.8,1.05)}[k]);break
    # 향원정 섬에는 옛 사진처럼 낮은 꽃나무류만 둔다
    sh=list(bpy.data.collections['원형 떨기'].objects);n=0
    for i in range(200):
        t,r=R.uniform(0,6.28),R.uniform(6.2,10.5);x,y=-10.6+r*math.cos(t),716.3+r*math.sin(t)
        if n>=26 or G[int(x+310),int(y+50)]:continue
        hit=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),(x,y,4),(0,0,-1))
        if not hit[0] or not .3<hit[1].z<1.6:continue
        o=bpy.data.objects.new(f'섬 떨기 {n}',sh[n%len(sh)].data);s=R.uniform(.45,.8);o.location=(*hit[1][:2],hit[1].z-.03);o.scale=(s,s,s*.8);o.rotation_euler[2]=t;rootc.objects.link(o);n+=1
    print('섬 떨기나무',n)
    cnt={};[cnt.__setitem__(k,cnt.get(k,0)+1) for *_,k in put];print('새로 심은 나무',cnt)
    # 큰 나무와 겹치는 기존 나무는 뺀다
    T=np.array([(x,y) for x,y,_ in put])
    for nm in('궁 안 활엽수','궁 안 소나무'):
        m=bpy.data.objects[nm].data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=np.min(np.hypot(v[:,None,0]-T[None,:,0],v[:,None,1]-T[None,:,1]),1)<4.5;v[k,2]=-60;m.vertices.foreach_set('co',v.ravel());m.update()
def shrubs():
    # 경회루 못가 카메라 앞에 하나만 남던 떨기나무를 뺀다
    m=bpy.data.objects['궁 안 떨기나무'].data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=(np.hypot(v[:,0]+186,v[:,1]-352)<60);v[k,2]=-60;m.vertices.foreach_set('co',v.ravel());m.update();print('뺀 떨기나무',int(k.sum()))
def courtgrass(cast):
    """근정전 마당 박석 틈의 풀. 옛 사진에 보인다"""
    R=random.Random(5);pr=list(bpy.data.collections['원형 풀'].objects);c=coll(CT);n=0
    for i in range(1500):
        x,y=R.uniform(-38,38),R.uniform(205,262)
        if abs(x)<4.4:continue
        p=cast(x,y,5,(0,0,-1))
        if not p or p.z>.3:continue
        o=bpy.data.objects.new('박석 틈 풀',pr[i%3].data);k=R.uniform(.3,.8);o.location=(x,y,p.z-.02);o.scale=(k*R.uniform(.5,1.6),k*R.uniform(.3,.7),k);o.rotation_euler[2]=R.uniform(0,6.28);c.objects.link(o);n+=1
    print('박석 틈 풀',n)
