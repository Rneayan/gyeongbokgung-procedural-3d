"""v36 가볍게 하기: 화면에 보이는 모양은 그대로 두고 데이터만 줄인다. 저장하기 직전에 한 번 돌린다.
1. 꼭 같은 메시를 하나로 나눠 쓴다(언리얼에서는 인스턴스). 2. 꼭짓점 색을 32비트 실수에서 8비트로, 한 꼭짓점의 색이 모두 같으면 꼭짓점마다 하나로.
3. 쓰지 않는 메시·재질·그림을 버린다."""
import bpy,time
import numpy as np
def get(m,a,k,n,t='f'):x=np.empty(len(a)*n,t);a.foreach_get(k,x);return x
def share():
    """꼭짓점·면·재질·색이 모두 같은 메시는 하나만 남긴다"""
    h={};n=f=0
    for m in list(bpy.data.meshes):
        if not m.users or len(m.vertices)<8:continue
        co=np.round(get(m,m.vertices,'co',3),4);a=m.attributes.get('Pigment');c=get(m,a.data,'color',4) if a else np.zeros(1);ix=get(m,m.polygons,'material_index',1,'i') if len(m.polygons) else np.zeros(1,'i')
        k=(len(m.vertices),len(m.polygons),hash(co.tobytes()),hash(np.round(c,3).tobytes()),hash(ix.tobytes()),tuple(x.name if x else '' for x in m.materials),tuple(sorted(x.name for x in m.attributes if not x.name.startswith('.'))))
        if k in h:n+=1;f+=len(m.polygons);m.user_remap(h[k])
        else:h[k]=m
    print('  나눠 쓴 메시',n,'줄어든 면',f);return n,f
def paint8():
    """꼭짓점 색을 8비트로"""
    n=p=0;b0=b1=0
    for m in bpy.data.meshes:
        a=m.attributes.get('Pigment')
        if not m.users or not a or a.data_type!='FLOAT_COLOR' or not len(a.data):continue
        c=get(m,a.data,'color',4).reshape(-1,4);d=a.domain;b0+=16*len(c)
        if d=='CORNER' and len(m.loops):
            v=get(m,m.loops,'vertex_index',1,'i');q=np.zeros((len(m.vertices),4),'f');q[v]=c
            if np.abs(q[v]-c).max()<.002:c,d=q,'POINT';p+=1
        m.attributes.remove(a);a=m.attributes.new('Pigment','BYTE_COLOR',d);a.data.foreach_set('color',c.ravel());m.color_attributes.active_color=m.color_attributes['Pigment'];m.color_attributes.render_color_index=m.color_attributes.find('Pigment');n+=1;b1+=4*len(c)
    print('  8비트 색',n,'그중 꼭짓점마다 하나로',p,'%.0fMB → %.0fMB'%(b0/1e6,b1/1e6));return b0,b1
def purge():
    n=0
    for o in [o for o in bpy.data.objects if not o.users_scene and not o.users_collection]:bpy.data.objects.remove(o);n+=1
    for S in(bpy.data.meshes,bpy.data.materials,bpy.data.images):
        for x in [x for x in S if x.users==0]:S.remove(x);n+=1
    print('  버린 것',n)
def slim():t=time.time();share();paint8();purge();print('가볍게 함',round(time.time()-t,1),'s',flush=True)
def build():slim()
