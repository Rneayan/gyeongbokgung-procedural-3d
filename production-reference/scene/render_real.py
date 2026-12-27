"""v05 세트 렌더. 실행: blender -b ../경복궁_세트_v05.blend -P render_real.py -- 출력.png 크기% 샘플 카메라 [설정]"""
import bpy,sys,math,time
a=sys.argv[sys.argv.index('--')+1:];OUT,PCT,SMP,CAMN=a[0],int(a[1]),int(a[2]),a[3];KEY=a[4] if len(a)>4 else '오후'
# ===== 설정: 해 높이·방위(음수=서쪽)·세기·색, 하늘, 안개 최대·시작·끝·색, 노출, 채도 =====
LOOK={'오후':dict(elev=34,az=-.85,sun=7.5,col=(1,.87,.70),sky=.95,haze=.52,h0=350,h1=7500,hc=(.50,.60,.72),expo=-.42,sat=1.06),
      '노을':dict(elev=15,az=-1.05,sun=11,col=(1,.68,.42),sky=.7,haze=.62,h0=300,h1=6500,hc=(.70,.60,.58),expo=-.35,sat=1.03),
      '평면':dict(elev=60,az=-.6,sun=5,col=(1,1,1),sky=1,haze=0,h0=1e4,h1=2e4,hc=(1,1,1),expo=-.3,sat=1)}
L=LOOK[KEY];S=bpy.context.scene;S.camera=bpy.data.objects[CAMN]
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
S.render.engine='CYCLES';c=S.cycles;c.device='GPU';c.samples=SMP;c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.transparent_max_bounces=8;c.sample_clamp_indirect=6
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=(1920,1080,PCT) if S.camera.data.type!='ORTHO' else ((1400,2000,PCT) if CAMN[:2]=='20' else (1440,1080,PCT))
if CAMN[:2]=='20':S.camera.data.sensor_fit='VERTICAL'
s=bpy.data.objects['해 · 직사광'];s.rotation_mode='XYZ';s.rotation_euler=(math.radians(90-L['elev']),0,L['az']);s.data.energy=L['sun'];s.data.color=L['col'];s.data.angle=math.radians(.7)
S.world.node_tree.nodes['Background'].inputs['Strength'].default_value=L['sky'];S.view_settings.exposure=L['expo']
if L['haze']:
    for mt in bpy.data.materials:
        if not mt.node_tree:continue
        n=mt.node_tree.nodes;l=mt.node_tree.links
        for ou in [x for x in n if x.bl_idname=='ShaderNodeOutputMaterial' and x.inputs['Surface'].is_linked]:
            src=ou.inputs['Surface'].links[0].from_socket;cd=n.new('ShaderNodeCameraData');lp=n.new('ShaderNodeLightPath');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(*L['hc'],1);mr=n.new('ShaderNodeMapRange');mr.interpolation_type='LINEAR';mr.inputs['From Min'].default_value=L['h0'];mr.inputs['From Max'].default_value=L['h1'];mr.inputs['To Max'].default_value=1
            pw=n.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=.75;m0=n.new('ShaderNodeMath');m0.operation='MULTIPLY';m0.inputs[1].default_value=L['haze'];mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mx=n.new('ShaderNodeMixShader')
            l.new(cd.outputs['View Distance'],mr.inputs['Value']);l.new(mr.outputs[0],pw.inputs[0]);l.new(pw.outputs[0],m0.inputs[0]);l.new(m0.outputs[0],mu.inputs[0]);l.new(lp.outputs['Is Camera Ray'],mu.inputs[1]);l.new(mu.outputs[0],mx.inputs[0]);l.new(src,mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],ou.inputs['Surface'])
g=bpy.data.node_groups.new('후반','CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N=g.nodes;r=N.new('CompositorNodeRLayers');o=N.new('NodeGroupOutput');h=N.new('CompositorNodeHueSat');h.inputs['Saturation'].default_value=L['sat'];g.links.new(r.outputs['Image'],h.inputs['Image']);g.links.new(h.outputs[0],o.inputs[0]);S.compositing_node_group=g;S.render.use_compositing=True
S.render.image_settings.file_format='PNG';S.render.filepath=OUT;t=time.time();bpy.ops.render.render(write_still=True);print('DONE',CAMN,KEY,round(time.time()-t),'s')
