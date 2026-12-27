"""v49 천: 명주(염색 천, 저고리, 방석), 청사초롱의 깁, 놀잇배 차일, 볕에 말리는 글씨. make_v49.py가 읽는다."""
import bpy,math,pathlib,random
import numpy as np
import real_v38 as V,sopum_mat_v46 as S
D=pathlib.Path(__file__).resolve().parent.parent;A=np.asarray;tau=math.tau;C4=S.C4
def sep(k,v):q=k['nd']('ShaderNodeSeparateXYZ');k['L'].new(v,q.inputs[0]);return q.outputs
def attr(k,n):return k['nd']('ShaderNodeAttribute',attribute_name=n).outputs['Vector']
def weave(k,u,tx,ty):
    """씨실과 날실이 하나씩 엇갈리는 평직. tx, ty는 1m에 실 몇 가닥. 돌려주는 값: 실 높이 0~1, 실마다 다른 굵기"""
    ma,ns=k['ma'],k['ns'];x,y,_=sep(k,u);pi=math.pi;X,Y=ma('MULTIPLY',x,tx*pi),ma('MULTIPLY',y,ty*pi);a,b=ma('ABSOLUTE',ma('SINE',X)),ma('ABSOLUTE',ma('SINE',Y))
    over=lambda p,q,s:ma('ADD',.72,ma('MULTIPLY',s,ma('SINE',ma('ADD',p,ma('MULTIPLY',ma('FLOOR',ma('DIVIDE',q,pi)),pi)))))   # 실이 위로 올라오는 자리와 밑으로 들어가는 자리
    h=ma('MAXIMUM',ma('MULTIPLY',a,over(Y,X,.28)),ma('MULTIPLY',b,over(X,Y,-.28)))
    s1,s2=ns(u,(3.,ty*.55,1.),3),ns(u,(tx*.55,3.,1.),3);return h,s1,s2
def silk(name='명주 v49'):
    """명주: 고르지 않은 실, 물이 얼룩지게 든 색, 걸어 말리며 생긴 잔주름(결46 G가 클수록 깊다), 볕이 비치는 두께(결46 B)"""
    k=S.start(name);nd,ma,mx,rg,ns,vm,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','L'));u=k['uv']();R,G,B,Al=k['at']();h,s1,s2=weave(k,u,900.,900.);dy,d2=ns(u,1.7,4,.5),ns(u,7.,4);slub=ma('MULTIPLY',rg(s1,.60,.78,0,1),rg(ns(u,(9.,60.,1.),2),.5,.7,0,1))
    crs=ns(u,(34.,2.6,1.),4,.35);cr2=ns(u,(13.,1.3,1.),3,.6);fine=ns(u,(70.,38.,1.),3,1.1);rid=ma('SUBTRACT',1.,ma('MULTIPLY',ma('ABSOLUTE',ma('SUBTRACT',cr2,.5)),7.,cl=True))
    col=vm('SCALE',k['pg'](),ma('MULTIPLY',ma('MULTIPLY',rg(dy,.3,.7,.80,1.15),rg(d2,.3,.7,.92,1.07)),ma('MULTIPLY',ma('MULTIPLY',rg(s1,.3,.7,.88,1.08),rg(s2,.3,.7,.90,1.08)),ma('MULTIPLY',rg(h,0,1,.80,1.05),ma('ADD',1.,ma('MULTIPLY',slub,.10))))))
    k['set']('Base Color',col);k['set']('Roughness',ma('SUBTRACT',ma('ADD',.70,ma('MULTIPLY',ma('SUBTRACT',s1,.5),.25)),ma('MULTIPLY',R,.24)));k['set']('Specular IOR Level',.32);k['set']('Sheen Weight',.30);k['set']('Sheen Roughness',.32);k['set']('Anisotropic',.35)
    n=k['bump'](ma('ADD',ma('ADD',ma('MULTIPLY',crs,.55),ma('MULTIPLY',rid,.42)),ma('MULTIPLY',fine,.16)),ma('MULTIPLY',G,.95),.016);n=k['bump'](ma('ADD',ma('ADD',ma('MULTIPLY',s1,.6),ma('MULTIPLY',s2,.6)),ma('MULTIPLY',slub,.7)),.55,.0011,n);n=k['bump'](h,.35,.0004,n);k['set']('Normal',n)
    t=nd('ShaderNodeBsdfTranslucent');L.new(vm('SCALE',col,1.35),t.inputs['Color']);L.new(n,t.inputs['Normal']);x=nd('ShaderNodeMixShader');L.new(ma('MULTIPLY',B,1.25,cl=True),x.inputs[0]);L.new(k['p'].outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);V.finish(k['m'],x.outputs[0]);return k['m']
def awning(name='차일 베 v49'):
    """놀잇배 차일: 굵은 베. 폭을 이어 박은 솔기와 팽팽하게 당겨 생긴 주름, 옅은 물때"""
    k=S.start(name);nd,ma,mx,rg,ns,vm,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','L'));P=k['nd']('ShaderNodeTexCoord').outputs['Object'];h=ns(P,(520.,60.,520.),3);h2=ns(P,(60.,520.,520.),3);a=ns(P,1.4,5,.5);b=ns(P,(5.,5.,1.2),4,.7);x,y,z=sep(k,P);cr=ns(P,(9.,9.,2.2),4,1.2);rid=ma('SUBTRACT',1.,ma('MULTIPLY',ma('ABSOLUTE',ma('SUBTRACT',cr,.5)),8.,cl=True))
    col=vm('SCALE',k['pg'](),ma('MULTIPLY',ma('MULTIPLY',rg(a,.3,.7,.84,1.06),rg(b,.3,.7,.90,1.05)),ma('MULTIPLY',rg(h,.3,.7,.86,1.08),rg(h2,.3,.7,.88,1.08))));k['set']('Base Color',col);k['set']('Roughness',.90);k['set']('Specular IOR Level',.18);k['set']('Sheen Weight',.25);k['set']('Sheen Roughness',.5)
    n=k['bump'](ma('ADD',ma('MULTIPLY',rid,.5),ma('MULTIPLY',b,.8)),.75,.020);n=k['bump'](ma('ADD',h,h2),.65,.0016,n);k['set']('Normal',n);t=nd('ShaderNodeBsdfTranslucent');L.new(col,t.inputs['Color']);L.new(n,t.inputs['Normal']);x=nd('ShaderNodeMixShader');x.inputs[0].default_value=.30;L.new(k['p'].outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);V.finish(k['m'],x.outputs[0]);return k['m']
def picture(n):
    """서화 한 장: 그림 텍스처 + 모시 올. 볕을 등지면 비친다"""
    k=S.start(f'서화 {n} v49');nd,ma,mx,rg,ns,vm,L=(k[i] for i in('nd','ma','mx','rg','ns','vm','L'));u=k['uv']();im=nd('ShaderNodeTexImage');im.image=bpy.data.images.load(str(D/'텍스처'/'서화49'/f'{n}.png'),check_existing=True);im.image.filepath=f'//텍스처/서화49/{n}.png';im.extension='EXTEND';q=nd('ShaderNodeUVMap');q.uv_map='UV서화';L.new(q.outputs[0],im.inputs[0]);h,s1,s2=weave(k,u,700.,700.);cr=ns(u,(11.,2.2,1.),4,.8);fi=ns(u,(40.,26.,1.),3,1.)
    col=vm('SCALE',im.outputs[0],ma('MULTIPLY',ma('MULTIPLY',rg(s1,.3,.7,.90,1.05),rg(s2,.3,.7,.91,1.05)),rg(cr,.3,.7,.94,1.04)));k['set']('Base Color',col);k['set']('Roughness',.88);k['set']('Specular IOR Level',.2);n_=k['bump'](ma('ADD',ma('MULTIPLY',cr,.8),ma('MULTIPLY',fi,.12)),.55,.012);n_=k['bump'](ma('ADD',s1,s2),.5,.0009,n_);k['set']('Normal',n_)
    t=nd('ShaderNodeBsdfTranslucent');L.new(col,t.inputs['Color']);L.new(n_,t.inputs['Normal']);x=nd('ShaderNodeMixShader');x.inputs[0].default_value=.34;L.new(k['p'].outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);V.finish(k['m'],x.outputs[0]);return k['m']
def gauze(name='등 깁 v49'):
    """청사초롱의 깁: 옛 '등 비단'의 빛나는 방식은 그대로 두고, 가로 물결무늬를 실 결과 솔기로 바꾼다"""
    m=bpy.data.materials['등 비단'].copy();m.name=name;t=m.node_tree;N,L,nd,ma,vm,mx,rg=V.kit(t);w=N['Wave Texture'];k=dict(N=N,L=L,nd=nd,ma=ma,vm=vm,mx=mx,rg=rg)
    def ns(v,sc,det=3,dist=0.):q=nd('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=det;q.inputs['Distortion'].default_value=dist;L.new(vm('MULTIPLY',v,sc),q.inputs['Vector']);return q.outputs[0]
    k['ns']=ns;u=attr(k,'자리49');h,s1,s2=weave(k,u,520.,520.);x,y,z=sep(k,u);mott=ns(u,(6.,3.,1.),4,.6);v=ma('MULTIPLY',ma('MULTIPLY',ma('ADD',.55,ma('MULTIPLY',h,.45)),ma('ADD',.62,ma('MULTIPLY',ma('ADD',s1,s2),.38))),ma('ADD',.72,ma('MULTIPLY',mott,.56)));v=ma('MULTIPLY',v,ma('SUBTRACT',1.,ma('MULTIPLY',z,.55)))   # z = 겹쳐 박은 단
    for l in list(w.outputs[0].links)+list(w.outputs[1].links):s=l.to_socket;L.remove(l);L.new(v,s)
    N.remove(w);p=N['Principled BSDF'];b=nd('ShaderNodeBump');b.inputs['Distance'].default_value=.0008;b.inputs['Strength'].default_value=.6;L.new(ma('ADD',h,ma('ADD',s1,s2)),b.inputs['Height']);c=nd('ShaderNodeBump');c.inputs['Distance'].default_value=.007;c.inputs['Strength'].default_value=.6;L.new(ns(u,(30.,2.2,1.),4,.4),c.inputs['Height']);L.new(b.outputs[0],c.inputs['Normal']);L.new(c.outputs[0],p.inputs['Normal'])
    v2=[l for l in p.inputs['Emission Strength'].links]
    if v2:s=v2[0].from_socket;L.remove(v2[0]);L.new(ma('MULTIPLY',s,ma('ADD',.35,ma('MULTIPLY',v,.95))),p.inputs['Emission Strength'])
    return m
def lamp(x,y,top,seed,h=.95,r=.135,n=96):
    """초롱 하나: 윗단을 오므려 잡은 잔주름, 둥근 어깨, 아래로 갈수록 벌어지는 자락. (점, 면, 색, 자리)"""
    R=random.Random(seed);ph=R.uniform(0,6.28);sh=.050   # 어깨 높이(전체의 비율)
    q=np.linspace(0,math.pi/2,12)[1:];us=np.r_[sh*(1-np.cos(q)),sh+np.linspace(0,1,64)[1:]**.96*(1-sh)];rs=np.r_[.40+.60*np.sin(q),np.ones(63)];us=np.r_[0,0,us];rs=np.r_[.10,.40,rs];g=np.linspace(0,tau,n+1)[None];u=us[:,None];q_=np.clip((rs-.1)/.9,0,1)[:,None]
    flare=1+np.clip(u-.30,0,1)*.115+.012*np.sin(9*u);w=np.clip((u-.02)/.5,0,1);f=1+(.022+.10*u)*w*np.sin(5*g+ph+.5*u)+(.012+.055*u)*w*np.sin(11*g+2*ph+.4*u)+.010*u*np.sin(23*g+3*ph+1.2*u);ga=np.exp(-((u-.012)/.030)**2)*q_;f=f+.022*ga*np.sin(34*g+ph)+.010*ga*np.sin(55*g+2*ph)
    lip=.010*np.exp(-((u-.995)/.012)**2);seam=.012*np.exp(-((u-.300)/.006)**2);rr=r*rs[:,None]*flare*(f+lip+seam);z=top+.006*(1-q_)-h*u-.014*u*np.sin(3*g+ph)-.004*ga*np.abs(np.sin(17*g+ph/2));X=np.stack([x+rr*np.cos(g),y+rr*np.sin(g),z*np.ones_like(g)],-1)
    gl=np.exp(-((u-.42)/.26)**2);lin=S.lin;s_=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));red=lin('a3281d')*(1-gl*.8)[...,None]+lin('e2583a')*(gl*.8)[...,None];blu=lin('262f5e')*(1-gl*.9)[...,None]+lin('5f72a8')*(gl*.9)[...,None];k=s_(u,.2985,.3015)[...,None];C=np.broadcast_to(red*(1-k)+blu*k,X.shape)
    dan=np.maximum(np.maximum((np.abs(u-.300)<.010)*1.,(u>.978)*1.),np.exp(-((u-.030)/.020)**2)*.7)*np.ones_like(g);U=np.stack([g/tau*(tau*r)*np.ones_like(u)+seed*.37,-h*u*np.ones_like(g),dan],-1);a,b=X.shape[:2];i=np.arange(a*b).reshape(a,b);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);return X.reshape(-1,3),F,C.reshape(-1,3),U.reshape(-1,3)
def lamps(name,L,mat):
    P=[lamp(*l) for l in L];o=np.cumsum([0]+[len(p[0]) for p in P]);v,f,c,u=np.concatenate([p[0] for p in P]),np.concatenate([p[1]+k for p,k in zip(P,o)]),np.concatenate([p[2] for p in P]),np.concatenate([p[3] for p in P]);return mesh(name,v,f,c,u,mat)
def mesh(name,v,f,c,u,mat,key='자리49'):
    me=bpy.data.meshes.new(name);n=len(f);me.vertices.add(len(v));me.vertices.foreach_set('co',A(v,'f').ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',A(f,'i').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype='i')*4);me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(n,bool));q=me.color_attributes.new('Pigment','FLOAT_COLOR','POINT');q.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel());me.color_attributes.active_color=q;me.attributes.new(key,'FLOAT_VECTOR','POINT').data.foreach_set('vector',A(u,'f').ravel());me.materials.append(mat);me.update();return me
def folds(p,seed,wn):
    """펼쳐 놓은 옷의 주름: 겨드랑이와 어깨에서 부챗살로 퍼지는 골, 개켜 두었던 자리, 잔구김"""
    x,y=p[...,0],p[...,1];o=0.
    for i,(cx,cy,a0,m,l) in enumerate(((.19,-.055,.0,7.,.17),(-.19,-.055,2.0,7.,.17),(.16,.20,1.1,5.,.13),(-.16,.20,.4,5.,.13),(.62,.02,.7,6.,.12),(-.62,.02,1.7,6.,.12))):
        dx,dy=x-cx,y-cy;d=np.hypot(dx,dy);t=np.arctan2(dy,dx);w=np.sin(t*m+a0+seed+1.1*wn(p,seed+i,2.2)+d*5);o=o+(1-np.abs(w))**2.2*np.exp(-(d/l)**1.6)*np.clip(d/.03,0,1)
    k=.55*wn(p*(1.,.5,1),seed+31,2.4)+.30*wn(p*(.5,1.,1),seed+32,7.);cr=np.abs(np.sin(9.*(x*math.cos(.5+seed)+y*math.sin(.5+seed))+1.6*wn(p,seed+33,1.6)));k=k+.55*(1-cr)**5;f=np.exp(-(np.abs(np.abs(x)-.34)/.0035)**2)*.55;return k+1.35*o-f*.8-.35
