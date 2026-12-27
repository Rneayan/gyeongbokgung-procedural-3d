"""거리장(SDF) 조형기. 외부 모델 없이 numpy로 부피를 합치고 OpenVDB로 메시를 만든다."""
import bpy, numpy as np, openvdb, math, random
from mathutils import Vector, Matrix, Quaternion
from lib import rgb,mix,mul
N=np
def lin(c): return np.array(rgb(c),dtype='f')
class F:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,'f');s.h=h;n=np.ceil((np.array(hi)-lo)/h).astype(int)+1;s.n=n
        s.d=np.full(n,1.0,'f');s.c=np.zeros(n,'u2');s.pal=[(0.5,.5,.5)]
        s.ax=[s.lo[i]+h*np.arange(n[i],dtype='f') for i in range(3)]
    def sl(s,lo,hi):
        a=np.clip(np.floor((np.array(lo)-s.lo)/s.h).astype(int),0,s.n);b=np.clip(np.ceil((np.array(hi)-s.lo)/s.h).astype(int)+1,0,s.n)
        return tuple(slice(i,max(i,j)) for i,j in zip(a,b))
    def P(s,q): return np.meshgrid(*[s.ax[i][q[i]] for i in range(3)],indexing='ij')
    def col(s,c):
        c=tuple(rgb(c))
        if c not in s.pal: s.pal.append(c)
        return s.pal.index(c)
    def add(s,fn,lo,hi,k=.01,c=None,mode='u'):
        q=s.sl(np.array(lo)-k*1.5-.012,np.array(hi)+k*1.5+.012); 
        if any(t.start>=t.stop for t in q): return s
        X,Y,Z=s.P(q);b=fn(X,Y,Z);a=s.d[q]
        if mode=='u':
            h=np.clip(.5+.5*(b-a)/k,0,1);near=b<a;s.d[q]=b*(1-h)+a*h-k*h*(1-h)
            if c is not None: s.c[q]=np.where(near,s.col(c),s.c[q])
        else:
            h=np.clip(.5-.5*(a+b)/k,0,1);s.d[q]=a*(1-h)-b*h+k*h*(1-h)
        return s
    def ell(s,p,r,k=.01,c=None,mode='u',rot=None):
        p=np.array(p,'f');r=np.array(r if hasattr(r,'__len__') else (r,)*3,'f');R=None if rot is None else np.array(rot.to_matrix().transposed() if hasattr(rot,'to_matrix') else rot)
        def fn(X,Y,Z):
            x,y,z=X-p[0],Y-p[1],Z-p[2]
            if R is not None: x,y,z=[R[i,0]*x+R[i,1]*y+R[i,2]*z for i in range(3)]
            k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-9
            return k0*(k0-1)/k1
        m=max(r);return s.add(fn,p-(m if R is not None else r),p+(m if R is not None else r),k,c,mode)
    def cone(s,a,b,ra,rb,k=.01,c=None,mode='u',flat=None):
        """굵기가 변하는 캡슐. flat=(축벡터,배율)로 납작하게."""
        a=np.array(a,'f');b=np.array(b,'f');v=b-a;L=float(v@v)+1e-12;m=max(ra,rb)
        def fn(X,Y,Z):
            x,y,z=X-a[0],Y-a[1],Z-a[2];t=np.clip((x*v[0]+y*v[1]+z*v[2])/L,0,1)
            dx,dy,dz=x-t*v[0],y-t*v[1],z-t*v[2]
            if flat is not None:
                f=np.array(flat[0],'f');f/=np.linalg.norm(f);w=dx*f[0]+dy*f[1]+dz*f[2];e=(1/flat[1]-1)*w;return (np.sqrt((dx+e*f[0])**2+(dy+e*f[1])**2+(dz+e*f[2])**2)-(ra+(rb-ra)*t))*max(flat[1],.45)
            return np.sqrt(dx*dx+dy*dy+dz*dz)-(ra+(rb-ra)*t)
        return s.add(fn,np.minimum(a,b)-m,np.maximum(a,b)+m,k,c,mode)
    def path(s,ps,rs,k=.01,c=None,flat=None,groove=0,gn=5):
        """이어진 관 하나. groove>0이면 길이 방향 결을 판다."""
        P=[np.array(p,'f') for p in ps];m=max(rs);fl=None
        if flat is not None: fl=np.array(flat[0],'f');fl/=np.linalg.norm(fl)
        def fn(X,Y,Z):
            D=np.full(X.shape,1.,'f');A=np.zeros(X.shape,'f') if groove else None
            for a,b,ra,rb in zip(P,P[1:],rs,rs[1:]):
                v=b-a;L=float(v@v)+1e-12;x,y,z=X-a[0],Y-a[1],Z-a[2];t=np.clip((x*v[0]+y*v[1]+z*v[2])/L,0,1);dx,dy,dz=x-t*v[0],y-t*v[1],z-t*v[2];R=ra+(rb-ra)*t
                if fl is not None:
                    w=dx*fl[0]+dy*fl[1]+dz*fl[2];e=(1/flat[1]-1)*w;d=(np.sqrt((dx+e*fl[0])**2+(dy+e*fl[1])**2+(dz+e*fl[2])**2)-R)*max(flat[1],.45)
                else: d=np.sqrt(dx*dx+dy*dy+dz*dz)-R
                if groove:
                    u=v/L**.5;p=np.cross(u,(0,1,0) if abs(u[1])<.9 else (1,0,0));p=p/np.linalg.norm(p);q=np.cross(u,p);an=np.arctan2(dx*q[0]+dy*q[1]+dz*q[2],dx*p[0]+dy*p[1]+dz*p[2]);A=np.where(d<D,np.cos(an*gn)*R*groove,A)
                D=np.minimum(D,d)
            return D+A if groove else D
        P0=np.array(P);return s.add(fn,P0.min(0)-m*1.2,P0.max(0)+m*1.2,k,c)
    def folds(s,p,ax,amp,wl,rad,seed=0,side=None,tw=.6):
        """옷 주름: p 근처에서 축(ax)을 따라 접히는 골. side 방향이 더 깊다."""
        p=np.array(p,'f');ax=np.array(ax,'f');ax/=np.linalg.norm(ax);q=s.sl(p-rad*2.2,p+rad*2.2);X,Y,Z=s.P(q);x,y,z=X-p[0],Y-p[1],Z-p[2];h=x*ax[0]+y*ax[1]+z*ax[2];rx,ry,rz=x-h*ax[0],y-h*ax[1],z-h*ax[2];n=np.sqrt(rx**2+ry**2+rz**2)+1e-6
        u=np.cross(ax,(0,1,0));u/=np.linalg.norm(u)+1e-6;w=np.cross(ax,u);a=np.arctan2(rx*w[0]+ry*w[1]+rz*w[2],rx*u[0]+ry*u[1]+rz*u[2])
        g=np.exp(-(h/rad)**2);ph=h/wl*2*np.pi+tw*np.sin(a*2+seed)*2.2+.9*np.sin(a*3+seed*1.7)+.6*np.sin(h/wl*2.1+seed)
        f=np.sin(ph);f=np.where(f>0,f**.8,f*.55) if False else np.sign(f)*np.abs(f)**1.4
        if side is not None: sd=np.array(side,'f');sd/=np.linalg.norm(sd);g=g*np.clip(.45+.75*(rx*sd[0]+ry*sd[1]+rz*sd[2])/n,.1,1.2)
        s.d[q]=s.d[q]-amp*g*f;return s
    def drape(s,amp,seed=0,fx=26,fz=5,lo=None,hi=None):
        """완만한 세로 천 흐름"""
        q=s.sl(s.lo if lo is None else lo,s.lo+s.h*s.n if hi is None else hi);X,Y,Z=s.P(q)
        f=np.sin(X*fx+1.7*np.sin(Z*fz+seed)+seed)*np.sin(Y*fx*.8+1.3*np.sin(Z*fz*1.3+seed*2))+.5*np.sin(X*fx*1.9-Z*fz*2+seed*3)*np.sin(Z*fz*2.4+Y*fx)
        s.d[q]=s.d[q]+amp*f;return s
    def rbox(s,p,h,r,k=.01,c=None,mode='u',rot=None):
        p=np.array(p,'f');h=np.array(h,'f')-r;R=None if rot is None else np.array(rot.to_matrix().transposed())
        def fn(X,Y,Z):
            x,y,z=X-p[0],Y-p[1],Z-p[2]
            if R is not None: x,y,z=[R[i,0]*x+R[i,1]*y+R[i,2]*z for i in range(3)]
            x,y,z=np.abs(x)-h[0],np.abs(y)-h[1],np.abs(z)-h[2]
            return np.sqrt(np.maximum(x,0)**2+np.maximum(y,0)**2+np.maximum(z,0)**2)+np.minimum(np.maximum(x,np.maximum(y,z)),0)-r
        m=float(np.linalg.norm(h+r)) if R is not None else h+r
        return s.add(fn,p-m,p+m,k,c,mode)
    def cut(s,fn,k=.004): return s.add(fn,s.lo,s.lo+s.h*s.n,k,None,'s')
    def front(s,x,z):
        """정면(-Y)에서 만나는 표면의 y"""
        i=int(round((x-s.lo[0])/s.h));j=int(round((z-s.lo[2])/s.h));v=s.d[i,:,j];t=np.where(v<0)[0]
        if len(t)==0: return 0.
        t=t[0];a,b=v[t-1],v[t];return float(s.ax[1][t-1]+s.h*a/(a-b))
    def mesh(s,name,mat,paint=None,origin=(0,0,0),adapt=0.0):
        g=openvdb.FloatGrid(1.0);g.copyFromArray(np.ascontiguousarray(s.d));v,t,q=g.convertToPolygons(0.0,adapt)
        co=v*s.h+s.lo;ix=np.clip(np.rint(v).astype(int),0,s.n-1);col=np.array(s.pal,'f')[s.c[ix[:,0],ix[:,1],ix[:,2]]]
        me=bpy.data.meshes.new(name);me.from_pydata(co.tolist(),[],[tuple(r[::-1]) for r in q.tolist()]+[tuple(r[::-1]) for r in t.tolist()]);me.update()
        # 색 경계를 두 번 부드럽게
        e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
        for _ in range(2):
            ac=col.copy();n=np.ones(len(co),'f');np.add.at(ac,e[:,0],col[e[:,1]]);np.add.at(ac,e[:,1],col[e[:,0]]);np.add.at(n,e[:,0],1);np.add.at(n,e[:,1],1);col=ac/n[:,None]
        if paint is not None: col=paint(co,col)
        return finish(me,name,mat,col)
def finish(me,name,mat,col):
    a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype('f').ravel());me.color_attributes.active_color=a
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(bpy.data.materials[mat]);ob=bpy.data.objects.new(name,me);return ob
def grid(name,mat,fn,nu,nv,col):
    """매개변수 곡면. fn(u,v)->xyz, col(u,v)->색"""
    v=[];c=[]
    for i in range(nu+1):
        for j in range(nv+1): v.append(tuple(fn(i/nu,j/nv)));c.append(rgb(col(i/nu,j/nv)))
    f=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();return finish(me,name,mat,np.array(c,'f'))
def tube(name,mat,ps,rs,col,n=8,flat=1.0):
    ps=[Vector(p) for p in ps];v=[];f=[];c=[]
    for i,p in enumerate(ps):
        t=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized();u=t.cross(Vector((0,1,0)));u=u.normalized() if u.length>.05 else Vector((1,0,0));w=t.cross(u).normalized()
        r=rs[i] if hasattr(rs,'__len__') else rs
        for k in range(n): a=2*math.pi*k/n;v.append(tuple(p+u*math.cos(a)*r+w*math.sin(a)*r*flat));c.append(rgb(col))
    for i in range(len(ps)-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f+=[tuple(range(n))[::-1],tuple(range((len(ps)-1)*n,len(ps)*n))]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();return finish(me,name,mat,np.array(c,'f'))
def cap(name,mat,r,ang,col,yaw=0,pitch=0,nr=8,na=32,sx=1.0,sy=1.0):
    """-Y를 바라보는 구면 조각(홍채·동공·반사광). 원점=안구 중심"""
    M=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(pitch,3,'X')
    def fn(u,v):
        a=ang*u;t=2*math.pi*v;x=math.sin(a)*math.cos(t)*sx;z=math.sin(a)*math.sin(t)*sy;y=-math.sqrt(max(0,1-x*x-z*z));return M@Vector((x*r,y*r,z*r))
    return grid(name,mat,fn,nr,na,lambda u,v:col(u,v) if callable(col) else col)
def materials():
    def mk(n,rough,metal=0,sss=0,sheen=0,coat=0,emit=0,bump=0,trans=0,alpha=1):
        m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
        o=nt.nodes.new('ShaderNodeOutputMaterial');b=nt.nodes.new('ShaderNodeBsdfPrincipled');a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Pigment'
        nt.links.new(a.outputs[0],b.inputs['Base Color']);nt.links.new(b.outputs[0],o.inputs[0]);I=b.inputs
        I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1,.35,.2);I['Subsurface Scale'].default_value=.012
        I['Sheen Weight'].default_value=sheen;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12
        if emit: nt.links.new(a.outputs[0],I['Emission Color']);I['Emission Strength'].default_value=emit
        if bump:
            t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump;t.inputs['Detail'].default_value=3;c=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(c.outputs['Object'],t.inputs['Vector'])
            q=nt.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=.22;q.inputs['Distance'].default_value=.004;nt.links.new(t.outputs[0],q.inputs['Height']);nt.links.new(q.outputs[0],I['Normal'])
        if alpha<1: I['Alpha'].default_value=alpha;m.surface_render_method='BLENDED'
        return m
    mk('C 피부',.46,sss=.28,coat=.05);mk('C 머리',.55,coat=.0,sheen=.12);mk('C 옷감',.82,sheen=.07,bump=260);mk('C 새틴',.24,coat=.3);mk('C 가죽',.3,coat=.4);mk('C 은',.2,metal=1);mk('C 눈흰자',.12,coat=.6);mk('C 홍채',.1,coat=1,emit=.18);mk('C 빛',.3,emit=2.2);mk('C 털',.85,sss=.04,sheen=.12);mk('C 입술',.3,sss=.2,coat=.35);mk('C 먹선',.55);mk('C 렌즈',.03,coat=.5,alpha=.05);mk('C 뿔테',.08,coat=.6,alpha=.5);mk('C 악기',.18,coat=.9)
def fur(ob,n,length,width=.0016,seed=1,skip=None):
    """표면에 실제 털 가닥(삼각형)을 심는다. 같은 메시에 붙여 뼈대 가중치를 함께 받는다."""
    me=ob.data;g=np.random.default_rng(seed);nv=len(me.vertices);co=np.empty(nv*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);no=np.empty(nv*3,'f');me.vertex_normals.foreach_get('vector',no);no=no.reshape(-1,3)
    col=np.empty(nv*4,'f');me.color_attributes['Pigment'].data.foreach_get('color',col);col=col.reshape(-1,4)[:,:3];pf=[tuple(p.vertices) for p in me.polygons]
    i=g.integers(0,nv,n);p=co[i]+g.normal(0,.0012,(n,3));N=no[i];L=length(p,N)*g.uniform(.65,1.25,n)
    if skip is not None: k=~skip(p,N);p,N,L,i=p[k],N[k],L[k],i[k]
    m=len(p);d=np.array([0,.12,-1.],'f')-N*(N@np.array([0,.12,-1.],'f'))[:,None];d+=g.normal(0,.28,(m,3));d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;t=np.cross(N,d);t/=np.linalg.norm(t,axis=1)[:,None]+1e-6
    w=width*g.uniform(.7,1.3,m)[:,None];a=p-t*w;b=p+t*w;tip=p+(N*.42+d*.9)*L[:,None];V=np.stack([a,b,tip],1).reshape(-1,3);sh=g.uniform(.86,1.1,m)[:,None];c=col[i]*sh;C=np.stack([c*.9,c*.9,np.minimum(c*1.16,1)],1).reshape(-1,3)
    F_=[(nv+3*q+1,nv+3*q,nv+3*q+2) for q in range(m)];me2=bpy.data.meshes.new(me.name);me2.from_pydata(np.concatenate([co,V]).tolist(),[],pf+F_);me2.update();mat=me.materials[0].name
    o2=finish(me2,ob.name,mat,np.concatenate([col,C]));me2.normals_split_custom_set_from_vertices(np.concatenate([no,np.repeat(N,3,0)]).tolist());bpy.data.objects.remove(ob);return o2
# ---------- 뼈대 ----------
class Rig:
    def __init__(s,name,bones,coll):
        """bones: {이름:(부모,머리,꼬리,반지름)}"""
        s.name=name;s.b=bones;s.coll=coll;d=bpy.data.armatures.new(name);s.o=bpy.data.objects.new(name,d);coll.objects.link(s.o)
        bpy.context.view_layer.objects.active=s.o;s.o.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
        for n,(p,h,t,r) in bones.items():
            e=d.edit_bones.new(n);e.head=h;e.tail=t
            if p: e.parent=d.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT');s.o.select_set(False);d.display_type='STICK';bpy.context.view_layer.update()
        s.R={n:d.bones[n].matrix_local.to_quaternion() for n in bones}
        for p in s.o.pose.bones: p.rotation_mode='QUATERNION'
        s.o['캐릭터']=name
    def skin(s,ob,allow=None,sig=.022):
        me=ob.data;co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);names=[n for n in s.b if allow is None or n in allow];D=[]
        for n in names:
            p,h,t,r=s.b[n];h=np.array(h,'f');v=np.array(t,'f')-h;u=np.clip(((co-h)@v)/(v@v),0,1);d=np.linalg.norm(co-h-u[:,None]*v,axis=1)-r
            if n.endswith('.L'): d=d+np.maximum(0,-co[:,0])*4
            if n.endswith('.R'): d=d+np.maximum(0,co[:,0])*4
            D.append(d)
        D=np.array(D);W=np.exp(-((D-D.min(0))/sig)**2/2);W/=W.sum(0)
        for i,n in enumerate(names):
            g=ob.vertex_groups.new(name=n);w=W[i];idx=np.where(w>.01)[0];q=np.rint(w[idx]*40).astype(int)
            for lv in np.unique(q):
                if lv: g.add(idx[q==lv].tolist(),lv/40,'REPLACE')
        s.link(ob);m=ob.modifiers.new('뼈대','ARMATURE');m.object=s.o;ob.parent=s.o;return ob
    def link(s,ob):
        ob.name=s.name+' · '+ob.name
        if not ob.users_collection: s.coll.objects.link(ob)
    def stick(s,ob,bone,M=None):
        """뼈에 고정. M: 뼈대 공간 배치 행렬"""
        s.link(ob);ob.parent=s.o;ob.parent_type='BONE';ob.parent_bone=bone;b=s.o.data.bones[bone]
        ob.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted();ob.matrix_basis=M or Matrix();return ob
    def key(s,fr,D,hips=(0,0,0),loc=None,yaw=None):
        """D: 뼈별 회전 변화(뼈대 공간 쿼터니언). 없는 뼈는 부모를 따른다."""
        G={}
        for n,(p,*_) in s.b.items():
            G[n]=D.get(n,G[p] if p else Quaternion());pb=s.o.pose.bones[n];pr=G[p] if p else Quaternion();q=s.R[n].inverted()@pr.inverted()@G[n]@s.R[n]
            if fr is not None and pb.get('_q'): 
                if q.dot(Quaternion(pb['_q']))<0:q.negate()
            pb['_q']=list(q);pb.rotation_quaternion=q
            if fr is not None: pb.keyframe_insert('rotation_quaternion',frame=fr)
        h=s.o.pose.bones['hips'];h.location=s.R['hips'].inverted()@Vector(hips)
        if fr is not None:h.keyframe_insert('location',frame=fr)
        if loc is not None:
            s.o.location=loc
            if fr is not None:s.o.keyframe_insert('location',frame=fr)
        if yaw is not None:
            s.o.rotation_euler.z=yaw
            if fr is not None:s.o.keyframe_insert('rotation_euler',frame=fr)
    def dir(s,n): p,h,t,r=s.b[n];return (Vector(t)-Vector(h)).normalized()
    def aim(s,n,d): return s.dir(n).rotation_difference(Vector(d).normalized())
