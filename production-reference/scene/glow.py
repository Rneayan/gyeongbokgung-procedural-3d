"""빛 번짐과 디퓨전 (v11)
밝은 부분만 뽑아 좁은 핵 → 중간 후광 → 넓은 빛무리로 겹쳐 더하고(가운데는 노랗게, 바깥은 붉게),
전체를 흐린 그림을 밝은 쪽으로만 살짝 섞어 디퓨전 필터처럼 퍼뜨린다. 크기는 화면 비율이라 해상도가 달라도 같다.
값은 toon.TIME 의 gl(번짐 세기)·gt(번지기 시작하는 밝기)·df(디퓨전)·mi(검은 부분을 띄우는 정도)로 시간대마다 바꾼다."""
import bpy
NAME='후반 v11';KEYS=('gl','gt','df','mi')
LAYERS=(('핵',.0035,.22,(1,.86,.66)),('중간',.013,.26,(1,.80,.50)),('후광',.045,.22,(1,.68,.36)),('빛무리',.13,.15,(1,.58,.30)))   # 이름, 흐림(화면 너비 비율), 세기, 물드는 색
def graph(g,src,sat):
    N=g.nodes;L=g.links
    def nd(t,name=None,**k):
        n=N.new(t);n.name=name or n.name
        for a,v in k.items():setattr(n,a,v)
        return n
    def val(k,v):n=nd('ShaderNodeValue','번짐 '+k);n.outputs[0].default_value=v;return n.outputs[0]
    V={'gl':val('gl',1.),'gt':val('gt',1.),'df':val('df',.2),'mi':val('mi',.03)}
    def vm(op,a,b=None,s=None):
        n=nd('ShaderNodeVectorMath',operation=op)
        for i,x in((0,a),(1,b)):
            if x is None:continue
            if hasattr(x,'links'):L.new(x,n.inputs[i])
            else:n.inputs[i].default_value=x
        if s is not None:
            if hasattr(s,'links'):L.new(s,n.inputs['Scale'])
            else:n.inputs['Scale'].default_value=s
        return n.outputs[0]
    def blur(x,r):
        b=nd('CompositorNodeBlur');b.inputs['Type'].default_value='Gaussian' if r<.03 else 'Fast Gaussian';L.new(x,b.inputs[0]);S=bpy.context.scene
        for i in(0,1):   # 흐림 크기 = 렌더 너비 × 비율. Blender 5.3.1의 Relative To Pixel 노드는 0만 내보내서 쓰지 않는다
            d=b.inputs['Size'].driver_add('default_value',i).driver;d.type='SCRIPTED'
            for k,p in(('w','render.resolution_x'),('p','render.resolution_percentage')):v=d.variables.new();v.name=k;v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=S;v.targets[0].data_path=p
            d.expression=f'w*p*{r/100:.7f}'
        return b.outputs[0]
    h=nd('CompositorNodeGlare','밝은 부분');h.inputs['Type'].default_value='Bloom';h.inputs['Quality'].default_value='High';h.inputs['Smoothness'].default_value=.5;h.inputs['Clamp'].default_value=True;h.inputs['Maximum'].default_value=14.;L.new(V['gt'],h.inputs['Threshold']);L.new(src,h.inputs[0]);hi=h.outputs['Highlights']
    tot=None
    for name,r,k,c in LAYERS:b=vm('MULTIPLY',blur(hi,r),tuple(k*x for x in c));tot=b if tot is None else vm('ADD',tot,b)
    x=vm('ADD',src,vm('SCALE',tot,s=V['gl']))
    # 디퓨전: 흐린 그림을 밝은 쪽으로만(max) 섞고, 넓게 흐린 빛을 아주 조금 깔아 그늘을 띄운다
    soft=vm('MAXIMUM',x,blur(x,.011));d=vm('ADD',vm('SCALE',x,s=(lambda m:(L.new(V['df'],m.inputs[1]),m.outputs[0])[1])(nd('ShaderNodeMath',operation='SUBTRACT'))),vm('SCALE',soft,s=V['df']))
    [setattr(n.inputs[0],'default_value',1.) for n in N if n.bl_idname=='ShaderNodeMath' and n.operation=='SUBTRACT']
    d=vm('ADD',d,vm('SCALE',blur(x,.07),s=V['mi']))
    hs=nd('CompositorNodeHueSat');hs.inputs['Saturation'].default_value=sat;L.new(d,hs.inputs['Image']);return hs.outputs[0]
def build(sat,source=None):
    g=bpy.data.node_groups.new(NAME,'CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');r=source(g) if source else g.nodes.new('CompositorNodeRLayers');o=g.nodes.new('NodeGroupOutput');g.links.new(graph(g,r.outputs[0],sat),o.inputs[0]);S=bpy.context.scene;S.compositing_node_group=g;S.render.use_compositing=True;return g
def setvals(T,key=None):
    g=bpy.data.node_groups.get(NAME)
    if not g:return
    for k in KEYS:
        s=g.nodes['번짐 '+k].outputs[0];s.default_value=T[k]
        if key:s.keyframe_insert('default_value',frame=key)
def unkey():
    g=bpy.data.node_groups.get(NAME)
    if g and g.animation_data and g.animation_data.action:g.animation_data.action=None   # 흐림 크기 드라이버는 남긴다
