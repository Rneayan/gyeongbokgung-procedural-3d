"""Build a self-contained EEVEE scene and share its meshes with viewer.html.
Coordinates in metres. +Y looks into the palace. No network, add-ons or external assets.
"""
import bpy, sys, math, pathlib, json, random, time, struct, zlib, base64, array, os
from math import sin, cos, pi, sqrt, atan2, exp
from mathutils import Vector
DIR=pathlib.Path(__file__).resolve().parent
OUT=DIR.parent
cfg=json.loads((DIR/'settings.json').read_text())
random.seed(cfg['seed'])
U=random.uniform
P=random.choice
tau=2*pi
def seq(n,a=0,b=1):return [a+(b-a)*i/n for i in range(n+1)]
def norm(a):return Vector(a).normalized()
def rgb(h):
 if type(h)!=str:return h
 return tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in bytes.fromhex(h))
def mul(c,a):return tuple(v*a for v in rgb(c))
def mix(c,d,f):return tuple(v*(1-f)+w*f for v,w in zip(rgb(c),rgb(d)))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=cfg['width'];scene.render.resolution_y=cfg['height']
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.fps=cfg['fps'];scene.frame_end=cfg['fps']*cfg['duration_seconds']
scene.eevee.taa_samples=6;scene.eevee.taa_render_samples=24
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except:pass
world=bpy.data.worlds.new('한낮의 반사광');world.use_nodes=True;scene.world=world
back=world.node_tree.nodes.get('Background')
back.inputs[0].default_value=(.52,.712,1,1);back.inputs[1].default_value=.5
def material(name,emission,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.roughness=rough
 nt=m.node_tree;nt.nodes.clear()
 out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(420,0)
 sh=nt.nodes.new('ShaderNodeEmission' if emission else 'ShaderNodeBsdfPrincipled');sh.location=(90,0)
 col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name='Pigment';col.location=(-400,80)
 if not emission:
  sh.inputs['Roughness'].default_value=rough
  sh.inputs['Specular IOR Level'].default_value=.27
  if name=='Granite':
   noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-670,-100)
   noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=3
   tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-900,-100)
   nt.links.new(tc.outputs['Object'],noise.inputs['Vector'])
   bump=nt.nodes.new('ShaderNodeBump');bump.location=(-200,-150)
   bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.036
   nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],sh.inputs['Normal'])
 else:sh.inputs['Strength'].default_value=1
 src=col.outputs['Color']
 def multiply(a,b,f):
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=f;mix.location=(-135,185)
  nt.links.new(a,mix.inputs[1]);nt.links.new(b,mix.inputs[2]);return mix.outputs[0]
 if name=='Granite':
  src=multiply(src,noise.outputs[0],.335)
 if not emission:
  geo=nt.nodes.new('ShaderNodeNewGeometry');geo.location=(-862,460)
  wear=nt.nodes.new('ShaderNodeTexNoise');wear.location=(-682,540)
  wear.inputs['Scale'].default_value=1.76 if name=='Granite' else 4.82
  wear.inputs['Roughness'].default_value=.68;wear.inputs['Detail'].default_value=5
  nt.links.new(geo.outputs['Position'],wear.inputs[0])
  ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-412,570)
  ramp.color_ramp.elements[0].position=.31;ramp.color_ramp.elements[1].position=.68
  ramp.color_ramp.elements[0].color=(.51,.54,.61,1);ramp.color_ramp.elements[1].color=(1.21,1.176,1.14,1)
  nt.links.new(wear.outputs[0],ramp.inputs[0])
  src=multiply(src,ramp.outputs[0],.65 if name=='Granite' else .52)
  ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=1.94;ao.samples=4;ao.location=(-440,335)
  src=multiply(src,ao.outputs['Color'],.77)
 nt.links.new(src,sh.inputs[0]);nt.links.new(sh.outputs[0],out.inputs[0])
 return m
materials=[material('Dancheong',False,.57),material('Granite',False,.76),material('Sky & light',True,.7),material('Blue tile',False,.36)]
groups={};batches=[];cur=None;chunks=[];meta=[]
def group(name,item,mat=0):
 global cur
 if name not in groups:
  groups[name]=bpy.data.collections.new(name);scene.collection.children.link(groups[name])
 cur=(name,item,mat,[],[],[])
 batches.append(cur)
def mesh(v,f,c):
 V,F,C=cur[3:]
 k=len(V); V.extend(v);F.extend(tuple(k+j for j in t) for t in f)
 C.extend([rgb(c)]*len(f))
def face(v,c):mesh(v,[tuple(range(len(v)))],c)
def box(x,y,z,w,d,h,c,rot=0):
 ca,sa=cos(rot),sin(rot)
 vs=[(x+ca*u-sa*v,y+sa*u+ca*v,z+k) for k in (-h/2,h/2) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
 mesh(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def beam(a,b,r,c,n=6,r2=None):
 a,b=Vector(a),Vector(b);t=(b-a).normalized()
 u=t.cross(Vector((0,0,1) if abs(t.z)<.9 else (1,0,0))).normalized();v=t.cross(u)
 if r2 is None:r2=r
 ring=[cos(tau*i/n+pi/n)*u+sin(tau*i/n+pi/n)*v for i in range(n)]
 vs=[tuple(p+R*d) for p,R in [(a,r),(b,r2)] for d in ring]
 mesh(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],c)
def orb(x,y,z,w,d,h,c,n=7,m=4,var=0):
 vs=[(x,y,z-h)];fs=[]
 for j in range(1,m):
  v=pi*(j/m-.5)
  for i in range(n):
   t=tau*(i+.35*(j%2))/n;r=1+U(-var,var)
   vs.append((x+r*w*cos(v)*cos(t),y+r*d*cos(v)*sin(t),z+r*h*sin(v)))
 end=len(vs);vs.append((x,y,z+h))
 for i in range(n):
  a=1+i;b=1+(i+1)%n;fs.append((0,b,a))
  for j in range(m-2):
   fs.extend([(a,b,a+n),(a+n,b,b+n)]);a+=n;b+=n
  fs.append((a,b,end))
 mesh(vs,fs,c)
def line(ps,r,c,n=6):
 for a,b in zip(ps,ps[1:]):beam(a,b,r,c,n)
def polyY(pts,y,d,c):
 # extrude convex polygon on X,Z plane
 n=len(pts);v=[(x,a,z) for a in (y-d/2,y+d/2) for x,z in pts]
 mesh(v,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],c)
stone=cfg['stone'];tile=cfg['tile'];red=cfg['red'];jade=cfg['jade']
gold='ebb864';dk='192936';iv='ebd9b9';green='428968';cobalt='265477'
S='01   광화문  /  Gate'
R='02   지붕과 단청  /  Eaves'
M='03   월대와 해치  /  Woldae'
T='04   초여름 정원  /  Garden'
C='05   세종대로  /  City'
H='06   북악산과 하늘  /  Horizon'
# Granite base and three vaulted passages. All three holes are real openings.
group(S,'육축 · 장대석',1)
box(0,0,.32,33,12,.64,stone)
arches=[(-8.45,1.81,3.1),(0,2.32,3.35),(8.45,1.81,3.1)]
for side in (1,-1):
 for j in range(10):
  z0=.64+j*.64;z1=z0+.64;left=-16.4+j*.037
  def brick(l,r):
   if r-l<.01:return
   count=max(1,round((r-l)/1.62))
   for k in range(count):
    w=(r-l)/count
    box(l+(k+.5)*w,side*(3-j*.014),z0+.32,w-.011,6-j*.028,.632,mul(stone,U(.9,1.08)))
  for x,r,b in arches:
   if z0>=b+r:continue
   rad=sqrt(max(0,r*r-max(0,z0-b)**2))
   brick(left,x-rad);left=x+rad
  brick(left,16.4-j*.037)
 for x,r,b in arches:
  for j in range(18):
   a0=j*pi/18;a1=(j+1)*pi/18
   p=[(x+q*cos(a),b+q*sin(a)) for q,a in [(r,a0),(r+.75,a0),(r+.75,a1),(r,a1)]]
   polyY(p,side*2.96,5.94,mul('d3c2a7',U(.93,1.046)))
   polyY(p,side*5.955,.17,mul('e7d5bd',U(.83,1.1)))
  for a in (-1,1):
   for j in range(5):box(x+a*(r+.35),side*5.975,.64+(j+.5)*(b-.64)/5,.7,.23,(b-.64)/5-.015,mul('dac7ae',U(.88,1.12)))
   box(x+a*(r+.38),side*5.99,b-.09,.93,.36,.22,iv)
  # lit threshold leading into a shaded courtyard
  box(x,side*5.99,b+r+.39,.34,.34,.42,'b9a289')
for a in [-1,1,0]:
 if a!=0:
  for j in range(26):box(a*8.45,-2.1,.72+j*.164,3.62 if j<15 else 3.59*sqrt(max(0,1-((j-15)/11)**2)),.25,.159,'72251d')
  for sx in (-1,1):
   for sz in range(6):
    for i in range(4):orb(a*8.45+sx*(.18+i*.38),-2.264,1+sz*.48,.053,.042,.053,gold,5,3)
  box(a*8.45,-2.246,2.65,.059,.04,3.86,dk)
for k in range(32):box((k-15.5)*1.025,0,7.16,1.018,12.07,.25,mul(iv,U(.84,1.01)))
for a in [-1,1]:
 for i in range(33):
  x=i-16
  box(x,a*5.58,7.68,.99,.46,.81,'b79974')
  box(x,a*5.58,8.125,1,.61,.1,dk)
  box(x,a*5.58,8.22,1,.42,.13,tile)
  for j in [-.27,0,.27]:box(x+j,a*5.818,7.71,.105,.04,.21,'4b413a')
group(S,'궁장 · 기와 담장',1)
for sign in [-1,1]:
 for k in range(42):
  x=sign*(17.23+k*2.32)
  box(x,0,1.82,2.315,1.36,3.64,mul('bcafa0',U(.85,1.02)))
  box(x,0,3.89,2.318,1.44,.5,'aea28d')
  for z in (.38,2.97,3.27,3.69):box(x,-.695,z,2.315,.09,.08,iv)
  for d,z in [(2.05,4.21),(1.48,4.37),(.72,4.51)]:
   box(x,0,z,2.321,d,.16,tile)
  for i in range(8):beam((x-.99+i*.286,-1,4.26),(x-.99+i*.286,0,4.6),.065,'344154',5)
# upper hall
def hall(z,wx,dy,h,tier):
 group(S,'문루 · '+str(tier)+'층')
 box(0,0,z+h*.48,wx*2-.05,dy*2-.12,h*.96,'572a23')
 for f in (-1,1):
  y=f*dy
  for j in range(-3,4):
   x=wx*j/3
   beam((x,y,z),(x,y,z+h),.32,red,12,.27)
   for dh,r,col in [(0,.39,iv),(.24,.32,'892d22'),(h-.9,.34,green),(h-.77,.34,'ca6834'),(h-.62,.4,jade)]:
    beam((x,y,z+dh),(x,y,z+dh+.135),r,col,10)
  for j in range(-3,3):
   x=wx*(j+.5)/3;w=wx/3-.59
   box(x,y,z+1.05,w,.22,1.93,'952e20')
   for k in range(10):box(x-w*.45+k*w/10,y+f*.13,z+1.21,.06,.07,2.16,'bf5032')
   for u in [.43,1.83,2.32]:
    box(x,y+f*.17,z+u,w,.12,.12,red)
    box(x,y+f*.21,z+u+.045,w,.058,.027,gold)
  for dz,c,d,w in [(h-.53,jade,.27,.4),(h-.36,gold,.048,.43),(h-.16,'983827',.32,.53),(h+.04,'277259',.13,.61)]:
   box(0,y,z+dz,wx*2+1,w,d,c)
  for j in range(37):
   x=(j-18)*wx/18;y0=y+f*.23
   for k in range(3):
    col=[jade,'277060','448a68'][k]
    box(x,y0+f*k*.205,z+h-.53+k*.238,.25+k*.14,.63+k*.24,.19,col)
    box(x,y0+f*(.32+k*.325),z+h-.53+k*.238,.19+k*.09,.055,.125,[gold,cobalt,red][k])
   if j%2==0:
    beam((x,y0,z+h-.71),(x,y0+f*1.08,z+h+.13),.12,green,6)
    beam((x,y0+f*1.1,z+h+.11),(x,y0+f*1.175,z+h+.11),.107,iv,8)
  for j in range(-11,12):
   x=wx*j/11
   for k in range(7):
    a=k*tau/7;orb(x+.069*cos(a),y+f*.334,z+h-.281+.064*sin(a),.038,.025,.041,'f4cb80' if k%2 else '75b0a6',5,3)
   orb(x,y+f*.341,z+h-.281,.043,.04,.043,'c93920',6,3)
  for j in range(-3,4):
   yy=dy*j/3
   beam((f*wx,yy,z),(f*wx,yy,z+h),.24,red,9)
   box((f*wx),yy,z+h-.04,.7,1.65,.36,jade)
hall(7.32,11.95,3.66,3.63,1)
hall(13,10.15,2.88,3.18,2)
# tiled swept hip + gable roofs. Interpolate every tile along the curve.
def roof(base,W,D,L,rise,upper):
 group(R,'상층 기와' if upper else '하층 기와',3)
 def point(f,t,u,side=False):
  z=base+rise*(.32*u+.68*u*u)+(.94 if upper else 1.04)*(abs(t)**3.5)*(1-.76*u)
  w=W+(L-W)*u; d=D*(1-u)
  if side:return (f*w,t*d,z+.95*(1-abs(t)**3.5)*(1-.76*u))
  return(t*w,f*d,z)
 for side in (False,True):
  for f in [-1,1]:
   n=int((D if side else W)*6.6)
   top=.64 if side and upper else (1 if upper else .88)
   for i in range(n):
    a=-1+2*i/n;b=a+2/n
    path=lambda t,u:point(f,t,u,side)
    c=mul(tile,U(.79,1.32))
    for j in range(7):
     u=top*j/7;v=u+top/7
     vs=[path(a,u),path(b,u),path(b,v),path(a,v)]
     if (f>0 and not side) or (f<0 and side):vs.reverse()
     face(vs,mul(c,1-.09*(j%2)))
     # round-edged rolled roof tiles
     p0=Vector(path(a,u));p1=Vector(path(a,v))
     axis=Vector((0,1,0) if side else (1,0,0))
     for e in [-1,1]:
      lip=axis*(.066*e);c0=Vector((0,0,.075))
      face([p0+lip,p1+lip,p1+c0,p0+c0],mul('475766',1 if e==1 else .75))
    p=Vector(path(a,0));q=Vector(path(b,0))
    for lo,hi,co in [(0,.13,'1b2b35'),(.13,.21,'e0c596'),(.21,.32,'ad4929'),(.32,.45,'327768')]:
     v=Vector((0,0,lo));w=Vector((0,0,hi))
     face([p-v,q-v,q-w,p-w],co)
    rear=Vector((p.x*.756,p.y*.49,base-.57))
    if side:rear=Vector((p.x*.726,p.y*.74,base-.5))
    face([p-Vector((0,0,.45)),q-Vector((0,0,.45)),rear+q-p,rear],jade)
    beam(p-Vector((0,0,.36)),rear,.087,green if i%2 else '9c4934',5)
    orb(*p,.103,.106,.105,'38485a',6,3)
   if side and upper:
    # painted gable at the ends
    a=path(-1,top);b=path(1,top);c=path(0,top)
    d=(f*(L+.35),0,base+rise)
    face([a,b,d],'eee3ca')
    for ysign in [-1,1]:
     line([path(ysign,t) for t in seq(7,top,1)],.143,iv)
   if not side:
    for s in [-1,1]:
     ps=[Vector(path(s,t))+Vector((0,0,.13)) for t in seq(12,0,top)]
     line(ps,.138,'4d5862',7)
     # small figurines on the ascending ridges
     for j in range(1,9):
      x,y,z=path(s,.02+j*.05)
      beam((x,y,z+.17),(x+.06*s,y+.05*f,z+.49),.112,dk,6,.085)
      orb(x+.08*s,y+.085*f,z+.49,.125,.127,.097,'242c37',6,3)
     orb(*ps[0],.214,.21,.19,dk)
     beam(ps[0],ps[0]+Vector((.14*s,f*.23,.45)),.14,'28394b',6,.052)
 if upper:
  for dh,r,co in [(0,.255,tile),(.26,.21,iv),(.47,.137,tile)]:
   line([(t*(L+.62),0,base+rise+dh+.265*t**4) for t in seq(18,-1,1)],r,co,8)
  for s in [-1,1]:
   beam((s*(L+.45),0,base+rise+.2),(s*(L+.86),0,base+rise+1.14),.305,dk,8,.175)
   orb(s*(L+.78),0,base+rise+.91,.34,.28,.31,tile)
roof(11.72,15.02,6.35,9.55,2.18,False)
roof(16.89,13.57,5.74,8.82,3.89,True)
group(S,'금자 현판')
box(0,-4.21,14.983,5.49,.23,1.895,'161d24')
for a in [-1,1]:
 for e in [0,.09]:
  box(a*(2.72-e),-4.356,14.983,.042,.055,1.86-2*e,gold)
  box(0,-4.356,14.983+a*(.934-e),5.48-2*e,.055,.043,gold)
font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/AppleMyungjo.ttf')
bpy.context.view_layer.update()
def glyph(char,x):
 cu=bpy.data.curves.new(char,'FONT');cu.body=char;cu.font=font
 cu.align_x='CENTER';cu.align_y='CENTER';cu.size=1.7;cu.extrude=.014;cu.resolution_u=4
 ob=bpy.data.objects.new(char,cu);groups[S].objects.link(ob)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();geo=ob.evaluated_get(dg).to_mesh()
 vs=[v.co.copy() for v in geo.vertices]
 if not vs:raise ValueError('Missing Hanja')
 mx=(max(v.x for v in vs)+min(v.x for v in vs))/2;my=(max(v.y for v in vs)+min(v.y for v in vs))/2
 scale=1.29/(max(v.y for v in vs)-min(v.y for v in vs))
 mesh([(x+(v.x-mx)*scale,-4.365-v.z,14.98+(v.y-my)*scale) for v in vs],[tuple(p.vertices) for p in geo.polygons],mul('ffba4c',2.25))
 ob.evaluated_get(dg).to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu)
for j,ch in enumerate(cfg['inscription']):glyph(ch,(j-1)*1.58)
bpy.data.fonts.remove(font)
# Paved forecourt and raised processional road
group(M,'화강석 기단과 어도',1)
box(0,-28.4,.266,29.7,44.8,.536,'978874')
for i in range(24):
 for j in range(35):
  x=(i-11.5)*1.23;y=-6.67-j*1.26
  z=.588 if abs(x)>3.64 else .636
  box(x,y,z-.04,1.22,1.249,.08,mul('c9c0b5' if abs(x)<3.69 else 'ada79e',U(.93,1.046)))
for s in (-1,1):
 box(3.68*s,-28.35,.604,.115,44.74,.095,iv)
 for i in range(25):
  y=-6.73-1.786*i
  box(14.55*s,y,.674,.69,1.781,.246,mul(iv,U(.78,.97)))
  box(14.55*s,y,1.42,.222,1.79,.178,stone)
  box(14.55*s,y,1.06,.135,1.76,.11,stone)
  box(14.55*s,y+.86,1.147,.335,.337,1.01,mul(stone,U(.82,1.06)))
  orb(14.55*s,y+.86,1.722,.236,.236,.21,stone,8,4)
  box(14.55*s,y-.04,.991,.16,.16,.81,stone)
 for i in range(5):
  y=-50.23-i*.841;h=.575-i*.109
  box(s*8.47,y,h*.5,10.58,.845,h,stone)
  for j in range(10):box(s*(3.66+j*1.063),y,h,1.056,.826,.044,mul('cebda5',U(.81,1.05)))
 for x in (s*3.28,s*14.26):
  beam((x,-49.71,.67),(x,-54.4,.15),.386,stone,4)
  beam((x,-49.71,1.38),(x,-54.4,.86),.118,stone,8)
  for j in range(4):
   y=-49.91-j*1.42;z=.64-j*.158
   box(x,y,z+.353,.347,.346,1.01,stone)
   orb(x,y,z+.899,.204,.204,.221,iv)
face([(-3.2,-54.7,.045),(3.2,-54.7,.045),(3.2,-50.05,.646),(-3.2,-50.05,.646)],'d3c6b2')
# Haechi: squat seated bodies, rounded muzzles, bells, curls and ram horns
group(M,'해치 한 쌍과 서수',1)
def guard(x,y,o,k,t):
 col='bdb09c'
 def ell(a,b,z,w,d,h,co=col,ns=10):
  orb(x+k*a,y+k*b,o+z*k,w*k,d*k,h*k,co,ns,6,.025)
 for s in [-1,1]:
  ell(.34*s,.37,.56,.329,.482,.513)
  ell(.29*s,-.235,.55,.228,.233,.565)
  ell(.32*s,-.346,.159,.278,.391,.156)
  for j in (-1,0,1):ell(.32*s+j*.129,-.657,.115,.083,.116,.088,stone,6)
 ell(0,.131,.917,.61,.905,.635)
 ell(0,-.275,1.186,.584,.612,.604)
 ell(0,-.603,1.616,.594,.553,.542,'ccbfa9',13)
 ell(0,-1.039,1.43,.412,.272,.182)
 ell(0,-1.122,1.493,.356,.184,.048,'615443')
 ell(0,-1.131,1.581,.409,.218,.146,stone)
 ell(0,-1.249,1.699,.225,.139,.11,'a1957e')
 for s in (-1,1):
  ell(s*.227,-1.066,1.796,.14,.071,.099,'574d41')
  ell(s*.219,-1.109,1.807,.071,.059,.073,'baa98f')
  ell(s*.23,-1.037,1.908,.192,.116,.073)
  ell(s*.528,-.376,1.894,.157,.09,.211)
  for j in range(6):
   a=.2+j*.49
   ell(s*(.484+.105*sin(a)),-.577+.365*cos(a),1.711+.384*cos(a+.73),.125,.124,.129,stone,7)
 for j in range(5):ell((j-2)*.163,-.525,2.084-abs(2-j)*.036,.101,.149,.122)
 ell(0,-.686,1.094,.157,.151,.173,'978773')
 ell(t*.33,.84,1.083,.26,.24,.45)
 ell(t*.305,.67,1.422,.242,.308,.209)
for s in [-1,1]:
 x=s*11.45;y=-52.43
 for o,w,d,h in [(0,2.696,3.55,.49),(.49,2.38,3.26,.15),(.64,2.239,3.087,1.08),(1.72,2.484,3.38,.235),(1.955,2.125,3.11,.116)]:
  box(x,y,o+h*.5,w,d,h,stone)
 guard(x,y+.198,2.07,1.327,s)
 guard(s*3.33,-53.81,.913,.428,s)
# real paving + roadway, lamps and commercial facades
group(C,'광장 바닥과 차선',1)
box(0,-2,-.31,390,340,.54,'918f8a')
for i in range(-32,33):
 for j in range(15):
  box(i*1.75,-55.13-j*1.154,-.045,1.734,1.138,.089,mul('ad9f90',U(.91,1.055)))
for s in [-1,1]:
 box(24.2*s,-27,-.042,12.6,54,.099,'4e5259')
 for j in range(13):box(24.8*s,-4-j*4,.014,.124,1.936,.014,'e1cdaa')
 for j in range(12):box(s*(18.76+j*.986),-50,.02,.557,4,.012,'dfdbc2')
 box(30.6*s,-25,.081,.55,58,.21,stone)
 box(s*17.66,-27,.06,.33,54,.151,stone)
 for j in range(7):
  x=s*29.43;y=-53+j*9
  beam((x,y,.14),(x,y,6.6),.093,dk,8,.065)
  beam((x,y,6.25),(x-2.351*s,y,6.871),.068,dk,6)
  box(x-2.143*s,y,6.84,.936,.397,.142,dk)
group(C,'도심 · 커튼월')
for s in [-1,1]:
 for i in range(7):
  x=s*(50+U(0,11));y=-49+i*24
  h=U(18,40) if i<4 else U(12,23)
  base=P(['8395a1','ad9f8b','a29786','929699'])
  box(x,y,h/2,19,20,h,base);box(x,y,h+.45,16,12,.9,'777b80')
  for z in seq(int(h/2.95),2,h-.94):
   box(x-s*9.54,y,z,.13,19,1.77,'536575')
   box(x,y-10.048,z,18,.1,1.77,mix('35495a','9fbdd2',z/h*.713))
   for k in [-5,-3,0,3,4]:
    box(x+k*1.441+.718,y-10.112,z,1.3,.071,1.77,mix('324357','a6c4da',.35+.26*sin(k*z)+.14*cos(3*z)))
  for j in range(13):
   box(x-s*9.754,y+(j-6)*1.51,h*.49,.323,.19,h*.98,base)
   box(x+(j-6)*1.441,y-10.116,h*.49,.225,.36,h*.98,base)
# surrounding groves. Polygons rather than alpha cards for breeze-free 3D parallax.
def tree(x,y,z,h,autumn):
 col=P(['478235','7a9a2b','739438','377235','50823d']) if autumn else P(['144e3b','2d652e','255b39'])
 lean=U(-.118,.118)*h;gray='553a2b'
 beam((x,y,z),(x+lean,y,z+h*.66),h*.028,gray,7,h*.012)
 for j in range(7):
  a=j*2.399;r=U(.159,.254)*h*(1-j/11);p=x+lean+cos(a)*r;q=y+sin(a)*r;b=z+h*(.475+.071*j)
  beam((x+lean*.6,y,z+h*(.237+.064*j)),(p,q,b),h*.013,gray,5,h*.005)
  rad=U(.129,.205)*h
  orb(p,q,b,rad,rad*.95,rad*(.72 if autumn else .418),mul(col,U(.51,.99)),7,4,.24)
  for k in range(3):
   t=a+k*2.08
   orb(p+cos(t)*rad*.66,q+sin(t)*rad*.66,b+rad*.21,rad*.583,rad*.57,rad*(.46 if autumn else .249),mul(col,U(.73,1.48)),6,3,.29)
  # Small foliage sprays that break up the silhouette
  for k in range(355 if abs(y)<50 and abs(x)<35 else 64):
   a=U(0,tau);v=U(-.85,1);rr=U(.72,1.32)*rad
   dx=cos(a)*sqrt(1-v*v);dy=sin(a)*sqrt(1-v*v)
   center=Vector((p+dx*rr,q+dy*rr,b+v*rr*(.68 if autumn else .372)))
   w=U(.031,.093)*rad;u=Vector((-dy*w,dx*w,U(-.74,.74)*w))
   e=Vector((dx*w,dy*w,w*U(.11,.87)))
   face([center-u,center+e*1.58,center+u,center-e],mul(mix(col,'92b736',U(.04,.51)),U(.7,1.44)*(.98+v*.4)))
group(T,'궁궐 소나무와 은행나무')
for s in [-1,1]:
 for j in range(10):
  tree(s*U(32,40),-49+j*5.84,0,U(7,14),j%5!=0)
 for j in range(19):
  tree(s*U(15,68),U(5,20),0,U(6.55,13.25),j%4==1)
 for j in [0,2,4]:tree(s*U(16.1,16.9),-5-j*8,0,U(5.31,7.86),j==2)
for i in range(13):tree(P([-1,1])*U(7,17),U(23,34),0,U(7,12),i%3==1)
group(T,'바닥의 꽃잎')
for _ in range(660):
 x=U(-25,25);y=U(-69,-7);z=.024
 if abs(x)<15:
  if y>-50:z=.666
  elif y>-55:continue
 if abs(x)<5 and U(0,1)<.85:continue
 a=U(-pi,pi);r=U(.032,.082)
 face([(x+r*cos(t+a),y+.688*r*sin(t+a),z+(.019 if k==2 else 0)) for k,t in enumerate([0,1.72,3.14,4.31])],P(['db7973','e5ae3e','aacf4f','668e31']))
# Wide stepped ridgelines and layered atmospheric perspective
group(H,'북악산 · 능선',2)
for l in range(3):
 phase=l*6.45
 def peak(x):
  return 7+10*l+(20+l*3)*exp(-((x+28+34*l)/(42+29*l))**2)+13*exp(-((x-68-36*l)/(35+22*l))**2)+sum(a*math.sin(x/k+phase) for a,k in [(1.62,6.5),(1.2,4.2),(.48,1.7),(.26,.51)])
 N=235;lines=[]
 for j in range(14):
  row=[]
  for k in range(N+1):
   x=(k/N-.5)*(340+l*210);f=j/13
   y=72+l*66+f*27+6*cos(x/7+phase)+U(-1,1)
   row.append((x,y,peak(x)*f-2.6+U(-.62,.62)))
  lines.append(row)
 for j in range(13):
  for i in range(N):
   b=lines[j];d=lines[j+1]
   color=mix(['36594d','4a6d77','90a8bb'][l],['4c7660','7b949a','a1b8c4'][l],.5+.34*sin(i*.3)+.12*cos(i*.96))
   color=mix('acc7d4',color,.51+.46*j/13)
   for tri in [(b[i],b[i+1],d[i]),(b[i+1],d[i+1],d[i])]:
    face(tri,mul(color,U(.926,1.061)))
 for i in range(len(lines[-1])-1):
  x,y,z=lines[-1][i]
  for j in range(2):
   r=U(.22,.895)
   face([(x-r,y,z-1.46),(x+r,y,z-1.46),(x,y,z+r)],['476951','678282','96b0b6'][l])
group(H,'하늘 · 청명',2)
sky=cfg['sky']
def skycolor(e):
 t=max(0,min(3.999,e*7.48))
 return mul(mix(sky[int(t)],sky[int(t)+1],t-int(t)),1.63)
def sphere(a,e,r=510):return (r*sin(a)*cos(e),r*cos(a)*cos(e),r*sin(e))
# Gradients subdivided on curved backdrop
for j in range(104):
 e=-.19+j*.0098
 for a in seq(55,-1.68,1.68)[:-1]:
  b=a+3.36/55
  face([sphere(a,e),sphere(b,e),sphere(b,e+.0098),sphere(a,e+.0098)],skycolor(e))
group(H,'제비',2)
for j in range(10):
 a=U(-.4,-.195);e=U(.243,.364)
 for s in [-1,1]:
  face([sphere(a,e,98),sphere(a+.0038*s,e+.00079,98),sphere(a+.0075*s,e+.0031,98)],'343d51')
exec((DIR/'street.py').read_text())
# Freeze separate semantic meshes and a compact little-endian indexed buffer for the viewer
def push(vals,fmt):
 a=array.array(fmt,vals);chunks.append(a.tobytes())
triangles=0
for gi,(gn,name,mi,vs,fs,cs) in enumerate(batches):
 if not vs:continue
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
 ob=bpy.data.objects.new(name,m);groups[gn].objects.link(ob);m.materials.append(materials[mi])
 if mi==2:ob.visible_shadow=False
 if '청명' in name:
  skyMat=materials[2].copy();skyMat.name='구름이 흐르는 하늘';m.materials[0]=skyMat
  nt=skyMat.node_tree
  tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-1050,20)
  coord=nt.nodes.new('ShaderNodeVectorMath');coord.operation='MULTIPLY';coord.inputs[1].default_value=(.012,.013,.023);coord.location=(-882,-220)
  nt.links.new(tex.outputs['Object'],coord.inputs[0])
  ns=nt.nodes.new('ShaderNodeTexNoise');ns.location=(-618,-290)
  ns.inputs['Scale'].default_value=1.36;ns.inputs['Detail'].default_value=8;ns.inputs['Roughness'].default_value=.592;ns.inputs['Distortion'].default_value=.21
  nt.links.new(coord.outputs[0],ns.inputs[0])
  cr=nt.nodes.new('ShaderNodeValToRGB');cr.location=(-392,-268)
  cr.color_ramp.elements[0].position=.509;cr.color_ramp.elements[1].position=.633
  nt.links.new(ns.outputs[0],cr.inputs[0])
  mz=nt.nodes.new('ShaderNodeSeparateXYZ');mz.location=(-857,251)
  nt.links.new(tex.outputs['Generated'],mz.inputs[0])
  grad=nt.nodes.new('ShaderNodeValToRGB');grad.location=(-588,203)
  nt.links.new(mz.outputs['Z'],grad.inputs[0])
  gr=grad.color_ramp;gr.elements.remove(gr.elements[1]);gr.elements[0].position=.21
  gr.elements[0].color=(*mul('f9f8f3',1.84),1)
  for f,c in [(.32,'a3d5f6'),(.53,'4d9eea'),(.85,'1864b1')]:gr.elements.new(f).color=(*mul(c,1.63),1)
  cm=nt.nodes.new('ShaderNodeMixRGB');cm.location=(-156,0)
  nt.links.new(cr.outputs[0],cm.inputs[0]);nt.links.new(grad.outputs[0],cm.inputs[1])
  cm.inputs[2].default_value=(3.48,3.38,3.25,1)
  nt.links.new(cm.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs[0])
 if name in ['택시','승용차'] or '간선버스' in name or '기단' in name or '육축' in name or '안내 시설' in name:
  bev=ob.modifiers.new('모서리 빛','BEVEL');bev.width=.057 if mi==0 else .016;bev.segments=3 if mi==0 else 1;bev.limit_method='ANGLE';bev.use_clamp_overlap=False
  bev.width=.014 if '안내' in name else (.033 if '간선버스' in name else (.015 if name in ['승용차','택시'] else .009))
  bev.harden_normals=True
 if mi in (0,1) and ('해치' in name or '소나무' in name or '철쭉' in name):
  for poly in m.polygons:poly.use_smooth=True
 colors=m.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
 colbuff=array.array('f')
 for c,f in zip(cs,fs):colbuff.extend((*c,1)*len(f))
 colors.data.foreach_set('color',colbuff)
 m.color_attributes.active_color=colors
 m.calc_loop_triangles()
 n=len(m.loop_triangles);triangles+=n
 print(gn[:2],name,len(vs),n,flush=True)
 # One colour per triangle; vertices shared where possible
 meta.append([gn[:2],mi,len(vs),n])
 push((p for v in vs for p in v),'f');push((i for tr in m.loop_triangles for i in tr.vertices),'I')
 push((int(min(255,round(110*sqrt(max(0,p))))) for tr in m.loop_triangles for p in cs[tr.polygon_index]),'B')
chunks=b''.join(chunks)
print('SCENE',triangles,'triangles',len(chunks))
def sun(name,d,co,power,angle):
 l=bpy.data.lights.new(name,'SUN');l.energy=power;l.color=co;l.angle=angle
 o=bpy.data.objects.new(name,l);scene.collection.objects.link(o)
 o.location=Vector(d)*40;o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
 return l
sun('해 · 직사광',cfg['sun'],(1,.886,.735),cfg['sun_energy'],.028)
fill=sun('푸른 하늘 · 반사광',(.6,1,.6),(.53,.761,1),.56,.32);fill.use_shadow=False
def pose(cam,loc,aim):
 cam.location=loc;cam.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
cams=[]
for i,(nm,pos,aim,lens) in enumerate(cfg['views']):
 data=bpy.data.cameras.new(nm);data.lens=lens;data.clip_end=750;data.clip_start=.12
 cam=bpy.data.objects.new('CAM '+str(i+1)+' · '+nm,data);scene.collection.objects.link(cam);pose(cam,pos,aim)
 cams.append(cam)
scene.camera=cams[0]
for fr,pos,aim in [(1,cfg['views'][0][1],cfg['views'][0][2]),(scene.frame_end,(-5,-40,2.63),(0,0,10.54))]:
 pose(cams[0],pos,aim)
 for dp in ['location','rotation_euler']:cams[0].keyframe_insert(data_path=dp,frame=fr)
scene.frame_set(1)
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.clip_end=900;sp.overlay.show_overlays=False
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10
   sp.shading.color_type='VERTEX';sp.shading.light='STUDIO'
   if screen.name.startswith('Layout'):sp.shading.type='RENDERED'
scene.render.filepath='//광화문_'
scene['Guide']='카메라 1번 · 12초 전진. 카메라를 선택하고 Ctrl + Numpad 0으로 다른 구도 확인. 카메라 뷰는 Numpad 0.'
scene['Units']='m | 월대 29.7 x 48.7, 주변은 연출을 위한 재구성'
if bpy.app.background: bpy.context.preferences.filepaths.save_version=0
scene.render.use_file_extension=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.save_as_mainfile(filepath=str((OUT/'광화문_v01.blend') if 'final' in args else (OUT/'gw_trial.blend')),compress=True)
data={'cfg':cfg,'batches':meta,'tri':triangles}
payload=base64.b64encode(zlib.compress(chunks,6)).decode('ascii')
path=DIR/'viewer.html'
if path.exists():(OUT/'광화문_실시간.html').write_text(path.read_text().replace('/*SCENE*/',json.dumps(data,ensure_ascii=False)).replace('/*BIN*/',payload))
else:(OUT/'gw_model.json').write_text(json.dumps([data,payload]))
if 'model' in args:sys.exit(0)
if 'final' not in args:
 scene.render.resolution_percentage=52;scene.eevee.taa_render_samples=10
for i in (range(len(cams)) if 'final' in args else [4,5,6]):
 scene.camera=cams[i]
 scene.render.filepath=str((OUT if 'final' in args else OUT)/('Gwanghwamun_%02d.png'%(i+1)))
 t=time.time();bpy.ops.render.render(write_still=True);print('IMAGE',i,time.time()-t,flush=True)
