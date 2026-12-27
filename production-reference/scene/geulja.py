"""현판과 새긴 글자를 공개 글꼴(SIL OFL)로 바꾼다. 판·테두리·글자 색은 그대로 두고 글자 모양만 바꿔 끼운다.
쓰는 법: import geulja; geulja.apply()   글꼴은 ../글꼴/ 에 둔다."""
import bpy,bmesh,re,pathlib,numpy as np
D=pathlib.Path(__file__).resolve().parent.parent/'글꼴'
BRUSH,SUB,SANS=D/'YujiBoku-Regular.ttf',D/'Gungsuh-Regular.ttf',D/'Pretendard-Bold.otf'
LACK='歲'                       # BRUSH에 없는 글자는 SUB에서 가져와 획을 굵게 한다
SIGN={'근정전 현판':'殿政勤','광화문 현판':'門化光','흥례문 현판':'門禮興','근정문 현판':'門政勤','경회루 현판':'樓會慶','건춘문 현판':'門春建','영추문 현판':'門秋迎','신무문 현판':'門武神',
      '양의문 현판':'門儀兩','일화문 현판':'門華日','월화문 현판':'門華月','향원정 현판':'亭遠香','팔우정 현판':'亭隅八','집옥재 목조':'集玉齋'}
SIGNW,CUTW,SUBW=.013,.004,.018     # 획을 굵게 하는 정도: 현판, 새긴 글자, SUB에서 가져온 글자
FG={'f1e8d2','f2bd4a','14110f','f0c05a'}     # 현판마다 글자에만 쓴 색
def plan(o):
    """물체 → (글자, 세로쓰기, 글자 색 묶음). 글자가 없으면 None"""
    m=o.data.name
    if o.name in SIGN:return SIGN[o.name],o.name=='집옥재 목조',({'f2c766'} if o.name=='집옥재 목조' else FG)
    if (q:=re.match(r'현판 글자 (\S+?)(\.\d+)?$',o.name)):return q[1],False,None
    if (q:=re.match(r'글자 ([가-힣]+)$',m)):return q[1],False,None
    if (q:=re.match(r'글자 (\S)[\d.]*$',m)) or (q:=re.match(r'글자 (\S{5})$',m)) or (q:=re.match(r'품계 (\S{3})$',m)):return q[1],True,None
    if m=='샘 글자':return '源 眞 上 洌',False,None
_C={}
def glyph(c,bold=0.,res=5):
    """글자 하나를 가운데에 놓은 (점, 면). 큰 세트를 매번 다시 계산하지 않게 빈 장면에서 만든다"""
    if (c,bold) in _C:return _C[c,bold]
    f=SANS if '가'<=c<='힣' else SUB if c in LACK else BRUSH;sc=bpy.data.scenes.get('글자 틀') or bpy.data.scenes.new('글자 틀')
    cu=bpy.data.curves.new('tmp','FONT');cu.body=c;cu.font=bpy.data.fonts.load(str(f),check_existing=True);cu.size=1;cu.extrude=.5;cu.resolution_u=res;cu.offset=SUBW if c in LACK else 0 if '가'<=c<='힣' else bold
    o=bpy.data.objects.new('tmp',cu);sc.collection.objects.link(o)
    with bpy.context.temp_override(scene=sc,view_layer=sc.view_layers[0]):dg=bpy.context.evaluated_depsgraph_get();dg.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    v=np.array([q.co[:] for q in me.vertices]);assert len(v)>=8,f'글꼴에 없는 글자: {c}';F=[tuple(q.vertices) for q in me.polygons]
    v[:,0]-=(v[:,0].max()+v[:,0].min())/2
    if not '가'<=c<='힣':v[:,1]-=(v[:,1].max()+v[:,1].min())/2
    v[:,2]+=.5;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.curves.remove(cu);_C[c,bold]=v,F;return v,F
def glyphs(txt,vert,box,bold=0.):
    """글자를 새 글꼴로 짠 평면 메시. 앞을 보는 (가로, 세로, 두께 0~1) 좌표와 면"""
    G=[glyph(c,bold) for c in txt if c!=' '];em=max(np.ptp(v[:,:2],axis=0).max() for v,_ in G);han='가'<=txt[0]<='힣';gap=(1.55 if ' ' in txt else 1.06)*em;m=len(G)
    if vert and m>1:e=min(box[0]*1.25,box[1]/m*.97);gap=em*(box[1]-e)/(m-1)/e     # 세로 글자: 예전 줄 길이를 지키고 글자만 조금 키운다
    P,F,n,x=[],[],0,0.
    for i,(v,f) in enumerate(G):
        v=v.copy();w=np.ptp(v[:,0])
        if vert:v[:,1]-=i*gap
        elif han:v[:,0]+=x+w/2;x+=w+.07*em
        else:v[:,0]+=i*gap
        P.append(v);F+=[tuple(n+k for k in q) for q in f];n+=len(v)
    P=np.concatenate(P);P[:,:2]-=(P[:,:2].max(0)+P[:,:2].min(0))/2
    return P,F
def swap(o):
    r=plan(o)
    if not r:return
    txt,vert,fg=r;m=o.data;bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    ca=m.color_attributes.active_color;pt=ca.domain=='POINT';b=np.zeros(len(ca.data)*4,np.float32);ca.data.foreach_get('color_srgb',b);b=(b.reshape(-1,4)[:,:3]*255+.5).astype(int);code=(b[:,0]<<16)|(b[:,1]<<8)|b[:,2]
    P=np.array([v.co[:] for v in bm.verts])
    if fg is None:old=np.ones(len(P),bool)
    else:
        k=np.isin(code,[int(c,16) for c in fg])
        if pt:old=k
        else:vi=np.zeros(len(m.loops),int);m.loops.foreach_get('vertex_index',vi);old=np.zeros(len(P),bool);old[vi[k]]=True
        if o.name=='집옥재 목조' and old.any():old&=(abs(P[:,0])<.31)&(P[:,1]<P[old][:,1].min()+3)&zone(P,old)
    if old.sum()<8:bm.free();print('글자 없음',o.name);return          # 옛 판의 집옥재에는 현판 글자가 없다
    Q=P[old];lo,hi=Q.min(0),Q.max(0)
    # 글자가 놓인 평면: 가장 얇은 방향이 앞뒤, 나머지에서 위쪽이 세로
    c=(lo+hi)/2;w,V=np.linalg.eigh(np.cov((Q-Q.mean(0)).T));n=V[:,0]
    if n[1]>0:n=-n               # 글자는 모두 물체의 -y 쪽을 본다
    up=np.array([0,0,1.])-n[2]*n;up/=np.linalg.norm(up);rt=np.cross(up,n)
    a,h,d=(Q-c)@rt,(Q-c)@up,(Q-c)@n;W,H=np.ptp(a),np.ptp(h);T,F=glyphs(txt,vert,(W,H),SIGNW if fg is not None or o.name.startswith('현판 글자') else CUTW);s=H/np.ptp(T[:,1]) if vert and len(txt)>1 else min(W/np.ptp(T[:,0]),H/np.ptp(T[:,1]))
    if fg is not None and not vert:s*=1.04
    N=c+np.outer(T[:,0]*s+(a.max()+a.min())/2,rt)+np.outer(T[:,1]*s+(h.max()+h.min())/2,up)+np.outer(d.min()+T[:,2]*np.ptp(d),n)
    ids=np.flatnonzero(old);v0=bm.verts[int(ids[0])];f0=v0.link_faces[0];keep=(f0.material_index,f0.smooth)
    VC=[(l,v0[l].copy()) for l in (*bm.verts.layers.color.values(),*bm.verts.layers.float_color.values())];LC=[(l,f0.loops[0][l].copy()) for l in (*bm.loops.layers.color.values(),*bm.loops.layers.float_color.values(),*bm.loops.layers.float_vector.values())];FL=[(l,f0[l]) for l in bm.faces.layers.float.values()]
    nb=len(ids);bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in ids],context='VERTS')
    nv=[bm.verts.new(p) for p in N]
    for l,x in VC:
        for v in nv:v[l]=x
    for f in F:
        try:q=bm.faces.new([nv[i] for i in f])
        except ValueError:continue
        q.material_index,q.smooth=keep
        for l,x in FL:q[l]=x
        for l,x in LC:
            for p in q.loops:p[l]=x
    nf=[f for v in nv for f in v.link_faces];bmesh.ops.recalc_face_normals(bm,faces=list(set(nf)))
    for v in nv:
        for e in v.link_edges:e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<.5
    bm.to_mesh(m);bm.free();m.update();print('글자',o.name,m.name,txt,'점',nb,'→',len(nv),'크기',[round(float(x),2) for x in(W,H,np.ptp(d))],'→',[round(float(np.ptp(T[:,i])*s),2) for i in(0,1)],flush=True);return True
def zone(P,old):
    """집옥재: 같은 금색 가운데 세로 현판 위 글자만 고른다"""
    q=P[old&(abs(P[:,0])<.31)];y=q[:,1].min();return P[:,1]<y+.06
def apply():
    done=set();n=0
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.data.name not in done and plan(o):done.add(o.data.name);n+=bool(swap(o))
    if (t:=bpy.data.scenes.get('글자 틀')):bpy.data.scenes.remove(t)
    for f in list(bpy.data.fonts):          # 글자는 모두 메시이므로 글꼴은 세트에 남기지 않는다
        if D.name in f.filepath:bpy.data.fonts.remove(f)
    print('바꾼 글자 묶음',n);return n
