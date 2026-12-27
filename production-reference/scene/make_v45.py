"""v44 세트를 열어 솔잎, 활엽수 잎, 놀잇배를 새로 바꾸고 v45로 저장한다. v44는 건드리지 않는다.
실행: blender -b 경복궁_세트_v44.blend -P make_v45.py -- 저장할.blend"""
import bpy,sys,pathlib,time,re,numpy as np
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));import ip_v45 as I,ip_mat_v45 as IM,bae_v45 as BA
out=sys.argv[sys.argv.index('--')+1];assert not pathlib.Path(out).exists(),'이미 있는 파일';t0=time.time();M=bpy.data.meshes;MT=bpy.data.materials
def haze(m):   # 멀수록 옅어지는 공기: 다른 재질과 같게
    g=bpy.data.node_groups.get('대기 v38');N,L=m.node_tree.nodes,m.node_tree.links;o=next(n for n in N if n.bl_idname=='ShaderNodeOutputMaterial');s=o.inputs[0].links[0].from_socket;a=N.new('ShaderNodeGroup');a.node_tree=g;a.name='대기';L.new(s,a.inputs[0]);L.new(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m
LF,ND=haze(IM.leaf('나뭇잎 활엽')),haze(IM.leaf('나뭇잎 솔',needle=True));BK=MT['나무 껍질'].copy();BK.name='나무 껍질 v45'
for x in BK.node_tree.nodes:   # 마른 껍질: 젖은 듯한 번들거림을 뺀다
    if x.bl_idname=='ShaderNodeBsdfPrincipled':
        for k,v in(('Roughness',.88),('Specular IOR Level',.14),('Coat Weight',0.)):
            for l in list(x.inputs[k].links):BK.node_tree.links.remove(l)
            x.inputs[k].default_value=v
def kit(m):
    N,L=m.node_tree.nodes,m.node_tree.links
    def nd(k,**a):
        x=N.new('ShaderNode'+k)
        for i,v in a.items():setattr(x,i,v)
        return x
    def ma(op,a,b=0.):
        x=nd('Math',operation=op)
        for s,v in zip(x.inputs,(a,b)):
            if isinstance(v,(int,float)):s.default_value=v
            else:L.new(v,s)
        return x.outputs[0]
    def rg(v,a,b,lo,hi):
        x=nd('MapRange',interpolation_type='SMOOTHSTEP');L.new(v,x.inputs[0])
        for i,q in enumerate((a,b,lo,hi)):x.inputs[i+1].default_value=q
        return x.outputs[0]
    return N,L,nd,ma,rg,next(n for n in N if n.bl_idname=='ShaderNodeBsdfPrincipled')
def bark(m):   # 나무마다 색조와 밝기가 조금 다르고, 밑동은 짙고 습하며 골은 어둡다. 그늘 쪽 밑동에 옅은 이끼
    N,L,nd,ma,rg,p=kit(m);c=p.inputs['Base Color'].links[0].from_socket;o=nd('ObjectInfo').outputs['Random'];z=nd('SeparateXYZ');L.new(nd('TexCoord').outputs['Object'],z.inputs[0]);z=z.outputs[2];q=next(n for n in N if n.bl_idname=='ShaderNodeTexImage' and n.image and '껍질_결' in n.image.name)
    v=ma('MULTIPLY',ma('MULTIPLY',ma('ADD',.92,ma('MULTIPLY',o,.16)),ma('MULTIPLY',rg(z,.0,1.7,.70,1.),rg(z,3.,8.,1.,1.08))),rg(q.outputs[1],.25,.75,.80,1.12));ns=nd('TexNoise');ns.inputs['Scale'].default_value=1.7;ns.inputs['Detail'].default_value=3;L.new(nd('NewGeometry').outputs['Position'],ns.inputs['Vector']);v=ma('MULTIPLY',v,rg(ns.outputs[0],.32,.68,.90,1.09))
    h=nd('HueSaturation');L.new(ma('ADD',.494,ma('MULTIPLY',ma('FRACT',ma('MULTIPLY',o,17.3)),.012)),h.inputs['Hue']);L.new(v,h.inputs['Value']);L.new(c,h.inputs['Color']);n=nd('SeparateXYZ');L.new(nd('NewGeometry').outputs['Normal'],n.inputs[0]);k=ma('MULTIPLY',ma('MULTIPLY',rg(n.outputs[1],.0,.8,0.,1.),rg(z,.3,1.8,1.,0.)),rg(ns.outputs[0],.45,.62,0.,.24));x=nd('Mix',data_type='RGBA');L.new(k,x.inputs[0]);L.new(h.outputs[0],x.inputs[6]);x.inputs[7].default_value=(.085,.105,.045,1);L.new(x.outputs[2],p.inputs['Base Color'])
def pillar(m):   # 전각 기둥과 목재: 부재마다의 밝기 차이는 이미 있다. 색조와 윤기만 아주 조금 다르게 한다
    N,L,nd,ma,rg,p=kit(m);g=nd('NewGeometry').outputs['Random Per Island'];c=p.inputs['Base Color'].links[0].from_socket;h=nd('HueSaturation');L.new(ma('ADD',.4965,ma('MULTIPLY',ma('FRACT',ma('MULTIPLY',g,23.7)),.007)),h.inputs['Hue']);L.new(c,h.inputs['Color']);L.new(h.outputs[0],p.inputs['Base Color']);r=p.inputs['Roughness']
    if r.links:s=r.links[0].from_socket;L.new(ma('ADD',s,ma('MULTIPLY',ma('SUBTRACT',ma('FRACT',ma('MULTIPLY',g,41.3)),.5),.07)),r)
bark(BK);pillar(MT['단청 나무'])
def rd(me):
    n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);k=len(me.polygons);lt=np.empty(k,'i');me.polygons.foreach_get('loop_total',lt);mi=np.empty(k,'i');me.polygons.foreach_get('material_index',mi);lv=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',lv);a=me.color_attributes['Pigment'];c=np.empty(len(a.data)*4,'f');a.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3]
    if a.domain=='CORNER':q=np.zeros((n,3),'f');q[lv]=c;c=q
    lf=np.array([bool(m and '나뭇잎' in m.name) for m in me.materials])[mi];return co.reshape(-1,3),lt,lv,c,lf
def wood(co,lt,lv,c,lf):   # 가지 면만
    st=np.r_[0,np.cumsum(lt)[:-1]];w=np.flatnonzero(~lf)
    if not len(w):return (np.zeros((0,3)),np.zeros(0,int),np.zeros(0,int),np.zeros((0,3)),np.zeros(0,int))
    lw=np.concatenate([lv[st[i]:st[i]+lt[i]] for i in w]);u,j=np.unique(lw,return_inverse=True);return co[u],lt[w],j,c[u],np.zeros(len(w),int)
def swap(old,new,a=None,b=None):
    n=0
    for k,x in(('먼1',a),('먼2',b)):
        if x is not None:x.use_fake_user=True;new[k]=x.name
        elif k in old:new[k]=old[k]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data==old:o.data=new;n+=1
    print(old.name,len(old.vertices),'→',len(new.vertices),'쓰는 곳',n,flush=True)
E0=(np.zeros((0,3)),np.zeros(0,int),np.zeros(0,int),np.zeros((0,3)),np.zeros(0,int))
def asw(w):   # ip의 가지 묶음 → 줄기 칸
    V,F3,F4,C,_=w;return V,np.r_[np.full(len(F4),4),np.full(len(F3),3)],np.r_[F4.ravel(),F3.ravel()],C,np.zeros(len(F4)+len(F3),int)
for i,n in enumerate(('소나무','소나무.001','소나무.002','소나무.003')):
    me=M[n];co=rd(me)[0];w,l=I.pinetree(co,seed=40+i);w1,l1=I.pinetree(co,seed=40+i,shoots=130,pairs=11,wd=.0068);w2,l2=I.pinetree(co,seed=40+i,shoots=60,pairs=5,wd=.017,ln=.12)
    swap(me,*(IM.mesh(f'솔 v45 {i}{s}',asw(a),b,[BK],ND) for s,a,b in(('',w,l),(' ·먼1',w1,l1),(' ·먼2',w2,l2))))
for i,n in enumerate(('느티','느티.001','느티.002','단풍','단풍.001')):
    me=M[n];r=rd(me);w=wood(*r);co,lt,lv,c,lf=r;st=np.r_[0,np.cumsum(lt)[:-1]];f=np.flatnonzero(lf);v=lv[st[f]];L,K=co[v],c[v];sl='단풍' in n;k='단풍' if sl else '느티';z=dict(aspect=1.05 if sl else .46)
    a=I.broad(w[0],L,K,k,70000 if sl else 96000,.075 if sl else .088,seed=60+i,**z);b=I.broad(w[0],L,K,'느티',60000,.108,seed=60+i,aspect=.52);swap(me,IM.mesh(f'{n} v45',w,a,[BK],LF),IM.mesh(f'{n} v45 ·먼1',w,b,[BK],LF))
for n in('버들 0','버들 1','못가 버들 0','못가 버들 1'):
    me=M[n];r=rd(me);w=wood(*r);swap(me,IM.mesh(f'{n} v45',w,I.refit(*r,'버들',1.12,.20),[BK],LF))
for n in('떨기 0','떨기 1','떨기 2'):
    me=M[n];co,lt,lv,c,lf=rd(me);st=np.r_[0,np.cumsum(lt)[:-1]];v=lv[st];l=I.broad(np.array([[0,0,co[:,2].min()]]),co[v],c[v],'느티',9900,.052,seed=7,aspect=.55,twig=.16);s=sum(1 for _ in l);swap(me,IM.mesh(f'{n} v45',E0,l,[BK],LF))
for n,k in(('담쟁이','단풍'),('담 밑 마른 잎','느티'),('마당 낙엽','느티'),('앞마당 낙엽','느티')):
    if n in M:me=M[n];r=rd(me);swap(me,IM.mesh(f'{n} v45',E0,I.refit(*r,k,1.05),[BK],LF))
# 놀잇배
z=.13;w=[o for o in bpy.data.objects if o.type=='MESH' and '경회루' in o.name and ('물' in o.name or '못' in o.name)];print('못',[(o.name,round(max((o.matrix_world@__import__('mathutils').Vector(b)).z for b in o.bound_box),3)) for o in w][:8])
o=bpy.data.objects['놀잇배'];co=rd(o.data)[0];i=[p.vertices[0] for p in o.data.polygons];BO=[dict(cx=float(sys.argv[-1].split(',')[0]),cy=float(sys.argv[-1].split(',')[1]),a=float(sys.argv[-1].split(',')[2])),dict(cx=-163.5,cy=377.5,a=.5,L=4.6,W=.78,D=.50)]
print('옛 배',co.min(0),co.max(0));cloth=[k for k,m in enumerate(o.data.materials) if m and '비단' in m.name];old=o.data
new=BA.make(BO,z,o);import bmesh;b=bmesh.new();b.from_mesh(new);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(new);b.free();nv=np.empty(len(new.vertices)*3,'f');new.vertices.foreach_get('co',nv);nv=nv.reshape(-1,3);print('새 배',nv.min(0),nv.max(0));haze(MT['배 나무'])
if cloth:   # 차일 천은 옛 메시에서 천만 남겨 따로 둔다
    k=old.copy();b=bmesh.new();b.from_mesh(k);bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index not in cloth],context='FACES');b.to_mesh(k);b.free();c=bpy.data.objects.new('놀잇배 차일',k);o.users_collection[0].objects.link(c);c.matrix_world=o.matrix_world.copy()
o.data=new;p=bpy.data.objects['놀잇배 기둥'];p.data.materials.clear();p.data.materials.append(haze(BA.material('배 기둥 나무',z,post=True)))
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True);print('저장',out,round(time.time()-t0),'초',flush=True)
