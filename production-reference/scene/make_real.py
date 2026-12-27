"""v04 세트를 읽어 실제 배치·치수의 v05 세트로 저장한다. v04 파일은 바꾸지 않는다.
실행: blender -b ../경복궁_세트_v04.blend -P make_real.py"""
import bpy,sys,pathlib,time,math
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import lib;from lib import *;import plan_real as R,nature as N,palace_real as Q
S=bpy.context.scene;t=time.time();GY=Q.GJ['y']
for c in list(bpy.data.collections):
    if c.name[:2] in('06','10','11','12'):
        for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
        if c.name[:2] in('06','12'):bpy.data.collections.remove(c)
for n in('궁장 · 기와 담장',):bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
# 광장·도심은 궁 축과 방위가 다르다: 실제 각도만큼 돌린다(광장 축 방위 = -1.2217도)
M=Matrix.Rotation(math.radians(R.AZ+1.2217),4,'Z')
for c in bpy.data.collections:
    if c.name[:2] in('04','05','07','08','09'):
        for o in list(c.objects):
            w=(M@o.matrix_world).translation
            if o.name.startswith('가로수') and w.y>-6:bpy.data.objects.remove(o,do_unlink=True)
            else:o.matrix_world=M@o.matrix_world
N.materials();N.terrain();N.protos();N.forest();print('자연',round(time.time()-t))
Q.throne();Q.court();Q.pavilion();Q.hyangwon();bl=Q.rest();lawns=N.garden(bl);Q.grounds(lawns);Q.city();Q.roads();print('궁',round(time.time()-t))
for n in('연못 물','향원지 물'):bpy.data.objects[n].data.materials[0]=bpy.data.materials['연못 반사']
for n in('근정전 월대','근정전 기단','근정문 기단','흥례문 기단','행각 기단','연못 석축'):
    q=bpy.data.objects[n].modifiers.new('모서리 마모','BEVEL');q.width=.025;q.segments=2;q.limit_method='ANGLE'
# 기와 색: v04의 푸른 기와를 실제 한식 기와의 짙은 회색으로 낮춘다
m=bpy.data.materials['Blue tile'];nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');h=nt.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.33;h.inputs['Value'].default_value=.92;nt.links.new(p.inputs['Base Color'].links[0].from_socket,h.inputs['Color']);nt.links.new(h.outputs[0],p.inputs['Base Color'])
CAM={'10_궁 전경':((8,-300,135),(0,360,34),33),'11_근정전 정면':((-13,214,2.6),(1.5,290,10.5),26),'12_경회루':((-186,352,4.2),(-97,424,8.5),30),'13_북악산과 근정전':((0,122,17),(0,420,24),33),'14_강녕전·교태전':((-60,345,48),(4,425,2),30),'15_향원정':((38,664,4),(-14,722,8),34),'16_광화문':((-26,-92,3.2),(4,20,13),30)}
for n,(l,g,f) in CAM.items():
    d=bpy.data.cameras.new(n);d.lens=f;d.clip_end=20000;d.clip_start=.3;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(g)-Vector(l)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('20_평면 대조');d.type='ORTHO';d.ortho_scale=1000;d.clip_end=5000;o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=(-30,425,900)
d=bpy.data.cameras.new('21_근정전 정면도 대조');d.type='ORTHO';d.ortho_scale=48;d.clip_end=60;o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=(0,GY-30,12);o.rotation_euler=(pi/2,0,0)
S.camera=bpy.data.objects['10_궁 전경'];bpy.context.preferences.filepaths.save_version=0
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else str(D.parent/'경복궁_세트_v05.blend')
if not lib.DETAIL:bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=OUT.endswith('v05.blend'));print('저장',OUT,round(time.time()-t),'s')
