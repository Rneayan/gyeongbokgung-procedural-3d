"""SDF 시험 촬영. 세트는 읽기만 하고 저장하지 않는다.
깎기: blender -b --factory-startup -P japsang_test.py -- make sdf|pile|v02|v03 격자(.0015) 삼각형수 저장.blend   (이 파일은 소스 폴더에서 바로 실행된다)
찍기: blender -b ../경복궁_세트_v37.blend -P japsang_test.py -- shot 조각.blend|old 출력앞이름 크기% 샘플 시간대 near,front,row"""
import bpy,sys,os,time,math,numpy as np
from mathutils import Vector
S=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[S]+([os.environ['GBG']+'/소스'] if 'GBG' in os.environ else [])
a=sys.argv[sys.argv.index('--')+1:]
def make(kind,h,tri,out):
    T=__import__({'v02':'japsang_sdf2','v03':'japsang_sdf3'}.get(kind,'japsang_sdf'))
    t=time.time();b=T.daedang(float(h),T.Pile if kind=='pile' else T.V);t1=time.time();v,q,c=b.mesh(ao=.55,edge=.45);t2=time.time();full=2*len(q);tri=int(tri)
    m=bpy.data.meshes.new('원본');m.from_pydata(v.tolist(),[],q.tolist());at=m.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');at.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel());m.color_attributes.active_color=at
    x=bpy.data.objects.new('대당사부',m);bpy.context.scene.collection.objects.link(x);w=x.modifiers.new('d','DECIMATE');w.ratio=min(1,tri/full);w.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();n=bpy.data.meshes.new_from_object(x.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);x.modifiers.clear();x.data=n;n.name='잡상 대당사부 '+kind;n.polygons.foreach_set('use_smooth',[True]*len(n.polygons));bpy.data.libraries.write(out,{x},fake_user=True)
    print('T',kind,'격자',b.D.shape,'칸 %.1f백만'%(b.D.size/1e6),'빚기 %.1f초 메시 %.1f초 줄이기 %.1f초'%(t1-t,t2-t1,time.time()-t2),'삼각형',full,'→',len(n.polygons),flush=True)
def clay():
    """석상 재질을 복사해 흙 조각용으로: 물때 얼룩과 정 자국을 줄이고 조금 밝게"""
    z=bpy.data.materials['화강암 조각'].copy();z.name='흙 조각';L=z.node_tree.links;lin=lambda h:[(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4) for q in(int(h[i:i+2],16)/255 for i in(0,2,4))];C=[lin('c9a987'),lin('7f9455')];n=0
    for x in z.node_tree.nodes:
        if x.type=='MIX' and any(i.type=='RGBA' and not i.is_linked and any(max(abs(i.default_value[j]-w[j]) for j in range(3))<.004 for w in C) for i in x.inputs):[L.remove(k) for k in list(x.inputs[0].links)];x.inputs[0].default_value=.03;n+=1
        if x.type=='MATH' and x.operation=='MULTIPLY':
            for i in x.inputs:
                if not i.is_linked and min(abs(i.default_value-1.24),abs(i.default_value-1.70))<1e-3:i.default_value*=.38;n+=1
        if x.type=='HUE_SAT':x.inputs['Value'].default_value=.86;x.inputs['Saturation'].default_value=.72
    print('T 재질 고친 곳',n,flush=True);return z
def strip(P,d):
    """기와 메시에서 맨 앞 잡상의 조각만 지운다(저장하지 않음)"""
    import bmesh
    o=bpy.data.objects['근정전 기와'];m=o.data;n=len(m.vertices);v=np.empty(n*3);m.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];e=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',e);e=e.reshape(-1,2);p=np.arange(n)
    while 1:
        b=p.copy();q=np.minimum(p[e[:,0]],p[e[:,1]]);np.minimum.at(p,e[:,0],q);np.minimum.at(p,e[:,1],q);p=p[p]
        if (b==p).all():break
    r=v-np.array(P);f=r@np.array(d);s=r@np.array((d.y,-d.x,0.));i=(f>-.24)&(f<.33)&(np.abs(s)<.26)&(r[:,2]>-.06)&(r[:,2]<1.);i&=~np.isin(p,np.unique(p[~i]));b=bmesh.new();b.from_mesh(m);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[j] for j in np.where(i)[0]],context='VERTS');b.to_mesh(m);b.free();print('T 지운 옛 잡상 조각',len(np.unique(p[i])),flush=True)
def shot(fig,out,pct,smp,tm,cams):
    import toon,lib
    lib.V10=True;lib.DETAIL=True;sc=bpy.context.scene;toon.unkey();P=Vector((-20.403,275.834,12.910));d=Vector((-.437,-.381,0)).normalized()
    if fig!='old':
        strip(P,d)
        with bpy.data.libraries.load(fig) as (s,t):t.objects=s.objects[:]
        x=t.objects[0];sc.collection.objects.link(x);x.data.materials.clear();x.data.materials.append(clay());x.location=P+Vector((0,0,-.012));x.scale=(.77/.74,)*3;x.rotation_euler=(0,0,math.atan2(d.x,-d.y))
    def cam(n,g,ang,up,dist,lens,fs):w=Vector((d.x*math.cos(ang)-d.y*math.sin(ang),d.x*math.sin(ang)+d.y*math.cos(ang),up)).normalized();c=bpy.data.cameras.new(n);c.lens=lens;c.clip_start=.02;c.clip_end=20000;c.dof.use_dof=True;c.dof.focus_distance=dist-.1;c.dof.aperture_fstop=fs;q=bpy.data.objects.new(n,c);sc.collection.objects.link(q);q.location=g+w*dist;q.rotation_euler=(-w).to_track_quat('-Z','Y').to_euler();return n
    U=Vector((0,0,1));C={'near':(P+U*.42,.58,.10,2.1,48,5),'front':(P+U*.55,.25,.02,1.15,50,6),'row':(P-d*1.0+U*.40,.95,.12,4.4,42,6)};toon.settime(tm)
    for n in cams.split(','):t=time.time();cam('시험 '+n,*C[n]);bpy.context.view_layer.update();toon.render(f'{out}_{n}_{tm}.png','시험 '+n,int(pct),int(smp),tm);print('T 찍음',n,round(time.time()-t,1),'초',flush=True)
{'make':make,'shot':shot}[a[0]](*a[1:])
