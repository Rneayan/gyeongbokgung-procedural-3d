"""완성본 v04를 저장하지 않고 열어 Cycles + 낮은 해·윤곽광·안개·색보정으로 단체 장면을 렌더한다.
실행: blender -b ../경복궁_완성_v04.blend -P cycles_look.py -- 출력.png [크기%] [샘플] [설정 이름] [카메라 이름] [배경만]"""
import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];OUT=a[0];PCT=int(a[1]) if len(a)>1 else 100;SMP=int(a[2]) if len(a)>2 else 256;KEY=a[3] if len(a)>3 else '기본';CAMN=a[4] if len(a)>4 else '01_단체';BG=len(a)>5 and a[5]=='배경만'
# ===== 설정: 해 높이(도), 해 방위(라디안, 음수=서쪽), 해 세기·색, 하늘 세기, 윤곽광 W, 안개 최대, 노출 =====
LOOK={'cycles만':None,
 '기본':dict(elev=16,az=-1.0,sun=12,col=(1,.69,.42),sky=.7,rim=45,haze=.5,expo=-.28),
 '전경':dict(elev=16,az=-1.0,sun=12,col=(1,.69,.42),sky=.7,rim=45,haze=.72,expo=-.28,sat=.88)}
L=LOOK[KEY]
S=bpy.context.scene;S.camera=bpy.data.objects[CAMN]
if BG:  # 출연진(뼈대와 그 아래 전부)을 렌더에서 뺀다. 초점은 건물이므로 심도도 끈다
    n=0
    for r in [o for o in S.objects if o.type=='ARMATURE']:
        for o in [r]+list(r.children_recursive):o.hide_render=True;n+=1
    S.camera.data.dof.use_dof=False;print('HIDE',n,[o.name for o in S.objects if o.type=='ARMATURE'])
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
S.render.engine='CYCLES';c=S.cycles;c.device='GPU';c.samples=SMP;c.use_adaptive_sampling=True;c.adaptive_threshold=.01;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=12;c.sample_clamp_indirect=8
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1920,1080,PCT
if L:
    s=bpy.data.objects['해 · 직사광'];s.rotation_mode='XYZ';s.rotation_euler=(math.radians(90-L['elev']),0,L['az']);s.data.energy=L['sun'];s.data.color=L['col'];s.data.angle=math.radians(.8)
    S.world.node_tree.nodes['Background'].inputs['Strength'].default_value=L['sky']
    for i,(x,pw) in () if BG else enumerate(((3.4,1),(-3.4,.5))):
        d=bpy.data.lights.new(f'윤곽광{i}','AREA');d.energy=L['rim']*pw;d.size=2.2;d.color=(1,.86,.68);o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o)
        o.location=(x,210.6,3.4);o.rotation_euler=(Vector((0,206.6,1.2))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
    S.view_settings.exposure=L['expo']
    # 안개: 모든 재질 끝에 카메라 거리만큼 안개색을 섞는다. 후반에서 얹으면 지붕·하늘 경계에 흰 테두리가 생긴다
    for mt in bpy.data.materials:
        if not mt.node_tree:continue
        n=mt.node_tree.nodes;l=mt.node_tree.links
        for ou in [x for x in n if x.bl_idname=='ShaderNodeOutputMaterial' and x.inputs['Surface'].is_linked]:
            src=ou.inputs['Surface'].links[0].from_socket
            cd=n.new('ShaderNodeCameraData');lp=n.new('ShaderNodeLightPath');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.80,.68,.60,1)
            mr=n.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHERSTEP';mr.inputs['From Min'].default_value=70;mr.inputs['From Max'].default_value=1800;mr.inputs['To Max'].default_value=L['haze']
            mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mx=n.new('ShaderNodeMixShader')
            l.new(cd.outputs['View Distance'],mr.inputs['Value']);l.new(mr.outputs[0],mu.inputs[0]);l.new(lp.outputs['Is Camera Ray'],mu.inputs[1]);l.new(mu.outputs[0],mx.inputs[0]);l.new(src,mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],ou.inputs['Surface'])
    g=bpy.data.node_groups.new('후반','CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N=g.nodes;K=g.links
    r=N.new('CompositorNodeRLayers');o=N.new('NodeGroupOutput')
    b=N.new('CompositorNodeGlare');
    K.new(r.outputs['Image'],b.inputs['Image'])
    for n,val in (('Type','Bloom'),('Threshold',1.2),('Strength',.12),('Size',.5)):
        if n in b.inputs:b.inputs[n].default_value=val
    h=N.new('CompositorNodeHueSat');h.inputs['Saturation'].default_value=L.get('sat',1.12);K.new(b.outputs['Image'],h.inputs['Image']);K.new(h.outputs[0],o.inputs[0]);S.compositing_node_group=g;S.render.use_compositing=True
S.render.image_settings.file_format='PNG';S.render.filepath=OUT
import time;t=time.time();bpy.ops.render.render(write_still=True);print('DONE',KEY,round(time.time()-t),'s')
