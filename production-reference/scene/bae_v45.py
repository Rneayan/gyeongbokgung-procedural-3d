"""v45 놀잇배: 판재를 하나씩 겹쳐 짠 나무배. 판마다 결과 색이 다르고, 틈·갈비뼈·바닥 널이 있으며 물 닿는 자리는 젖어 어둡다."""
import bpy,numpy as np
from math import cos,sin,pi
A=np.array
class Wood:
    """면을 모은다. 점마다 결 좌표(길이 m, 폭 m, 판 번호)와 가장자리 값(가운데 0, 모서리 1), 칠 값을 적는다"""
    def __init__(s):s.V,s.F,s.K,s.E,s.n,s.id=[],[],[],[],0,0
    def sweep(s,C,Wd,Td,w,t,bev=.006,paint=0.,u0=0.):
        """C: 가운데 선(m,3), Wd·Td: 폭과 두께 방향(m,3), w·t: 폭과 두께"""
        C,Wd,Td=(A(x,float) for x in(C,Wd,Td));m=len(C);w=np.broadcast_to(w,(m,)).astype(float);h=t/2;W=w/2;g=np.minimum(bev,W*.4)
        sec=[(-W,-h+bev),(-W+g,-h),(W-g,-h),(W,-h+bev),(W,h-bev),(W-g,h),(0*W,0*W+h*1.0),(-W+g,h),(-W,h-bev)];k=len(sec);P=np.stack([C+Wd*np.broadcast_to(a,(m,))[:,None]+Td*np.broadcast_to(b,(m,))[:,None] for a,b in sec],1)
        u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]+u0;v=np.stack([np.broadcast_to(a,(m,))+(0 if b is None else np.sign(np.broadcast_to(b,(m,)))*.5*t) for a,b in sec],1);e=np.stack([np.abs(np.broadcast_to(a,(m,)))/np.maximum(W,1e-6) for a,b in sec],1);s.id+=1
        q=np.arange(m*k).reshape(m,k);j=np.roll(q,-1,1);F=np.stack([q[:-1],q[1:],j[1:],j[:-1]],-1).reshape(-1,4)+s.n;s.F+=F.tolist()+[(q[0]+s.n).tolist(),(q[-1][::-1]+s.n).tolist()];s.V.append(P.reshape(-1,3));s.n+=m*k
        s.K.append(np.stack([np.repeat(u[:,None],k,1),v,np.full((m,k),float(s.id))],-1).reshape(-1,3));s.E.append(np.stack([e,np.full((m,k),paint),0*e],-1).reshape(-1,3))
PROF=A([(0,0),(.35,0),(.70,.035),(.86,.22),(.95,.52),(.985,.80),(1.,1.)])
def hull(q,cx,cy,a,L=6.6,W=1.0,D=.62,z0=-.10):
    s=np.linspace(-1,1,45);w=W*(1-.62*np.abs(s)**3.2);sh=.40*np.abs(s)**2.6;bt=.34*np.abs(s)**3.0;ca,sa=cos(a),sin(a)
    T=lambda X,Y,Z:np.stack(np.broadcast_arrays(cx+X*ca-Y*sa,cy+X*sa+Y*ca,z0+Z),-1);R=lambda v:np.stack([v[:,0]*ca-v[:,1]*sa,v[:,0]*sa+v[:,1]*ca,v[:,2]],-1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PROF*[W,D],axis=0),axis=1))]
    def at(d):   # 옆면을 따라 잰 자리 d의 단면 점
        y,z=np.interp(d,arc,PROF[:,0]),np.interp(d,arc,PROF[:,1]);return np.stack([s*L/2,w*y,bt+z*(D+sh-bt)],-1)
    lo=arc[2]
    for e in(-1,1):   # 옆판 네 장: 아래 판 위에 윗판이 조금 겹쳐 턱이 진다
        cut=np.linspace(lo,arc[-1],5)
        for i in range(4):
            p,r=at(cut[i]-.012),at(cut[i+1]);p[:,1]*=e;r[:,1]*=e;c=(p+r)/2;wd=r-p;ww=np.linalg.norm(wd,axis=1);wd/=ww[:,None];ta=np.gradient(c,axis=0);n=np.cross(ta,wd);n/=np.linalg.norm(n,axis=1)[:,None];n*=np.sign((n[:,1]*e)[len(n)//2]);c=c+n*(.006+.005*(i%2));q.sweep(T(*c.T),R(wd),R(n),ww-.004,.030,paint=1.,u0=3.1*i+e)
    for i,y in enumerate(np.linspace(-.56,.56,5)):   # 바닥 널
        c=np.stack([s*L/2,w*y,bt+.0*s],-1);q.sweep(T(*c.T),R(np.tile([0,1.,0],(45,1))),R(np.tile([0,0,1.],(45,1))),w*.272,.034,u0=i*2.3)
    for e in(-1,1):   # 이물과 고물을 막는 널
        k=-1 if e>0 else 0;wz=w[k]
        for j in range(5):
            z=bt[k]+(D+sh[k]-bt[k])*(j+.5)/5;y=np.linspace(-1,1,5)*wz*np.interp((j+.5)/5,PROF[:,1],PROF[:,0]);c=np.stack([np.full(5,e*(L/2-.03)),y,np.full(5,z)],-1);q.sweep(T(*c.T),R(np.tile([0,0,1.],(5,1))),R(np.tile([1.,0,0],(5,1))),(D+sh[k]-bt[k])/5-.004,.034,paint=1.)
    for e in(-1,1):   # 뱃전
        c=np.stack([s*L/2,e*w*1.0,D+sh+.018],-1);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.cross(t,[0,0,1.]);n/=np.linalg.norm(n,axis=1)[:,None];q.sweep(T(*c.T),R(n),R(np.cross(n,t)),.105,.052,.012,paint=1.)
    f=lambda x,v:float(np.interp(x/(L/2),s,v))
    for x in np.arange(-L/2+.55,L/2-.5,.62):   # 안쪽 갈비뼈
        y=np.linspace(-.985,.985,25);z=np.interp(np.abs(y),PROF[:,0],PROF[:,1]);c=np.stack([np.full(25,x),y*(f(x,w)-.04),f(x,bt)+.035+z*(D+f(x,sh)-f(x,bt)-.06)],-1);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];b=np.tile([1.,0,0],(25,1));q.sweep(T(*c.T),R(b),R(np.cross(b,t)),.055,.045,paint=1.)
    x=-L/2+.75;i=0
    while x<L/2-.75:   # 발판 널: 폭이 조금씩 다르다
        g=.135+.04*((i*37)%7)/7;x+=g/2;y=np.linspace(-1,1,9)*(f(x,w)*.80);c=np.stack([np.full(9,x),y,np.full(9,f(x,bt)+.125+.004*((i*13)%5-2))],-1);q.sweep(T(*c.T),R(np.tile([1.,0,0],(9,1))),R(np.tile([0,0,1.],(9,1))),g-.007,.026,u0=i*1.7);x+=g/2;i+=1
    for x in(-.38*L,-.167*L,.167*L,.38*L):   # 가로대
        y=np.linspace(-1,1,9)*(f(x,w)-.03);c=np.stack([np.full(9,x),y,np.full(9,D+f(x,sh)-.05)],-1);q.sweep(T(*c.T),R(np.tile([1.,0,0],(9,1))),R(np.tile([0,0,1.],(9,1))),.17,.040,.008,paint=1.)
def material(name,z,post=False):
    """z: 물 높이. post=True면 결 좌표 대신 자리로 결을 만든다(기둥)"""
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N,L=t.nodes,t.links
    def nd(k,**a):
        x=N.new('ShaderNode'+k)
        for i,v in a.items():setattr(x,i,v)
        return x
    def put(s,x):
        if isinstance(x,bpy.types.NodeSocket):L.new(x,s)
        else:s.default_value=x
    def ma(op,a,b=0.,c=None):
        x=nd('Math',operation=op);put(x.inputs[0],a);put(x.inputs[1],b)
        if c is not None:put(x.inputs[2],c)
        return x.outputs[0]
    def rg(v,a,b,lo=0.,hi=1.):x=nd('MapRange',interpolation_type='SMOOTHSTEP');[put(x.inputs[i],q) for i,q in enumerate((v,a,b,lo,hi))];return x.outputs[0]
    def mix(f,a,b,bl='MIX'):x=nd('Mix',data_type='RGBA',blend_type=bl);put(x.inputs[0],f);put(x.inputs[6],(*a,1) if isinstance(a,tuple) else a);put(x.inputs[7],(*b,1) if isinstance(b,tuple) else b);return x.outputs[2]
    def vec(a,b,c):x=nd('CombineXYZ');[put(x.inputs[i],q) for i,q in enumerate((a,b,c))];return x.outputs[0]
    def noise(v,d=5,r=.55,ds=0.):x=nd('TexNoise');put(x.inputs['Vector'],v);x.inputs['Scale'].default_value=1;x.inputs['Detail'].default_value=d;x.inputs['Roughness'].default_value=r;x.inputs['Distortion'].default_value=ds;return x.outputs[0]
    g=nd('NewGeometry');ps=nd('SeparateXYZ');L.new(g.outputs['Position'],ps.inputs[0]);X,Y,Z=ps.outputs;nz=nd('SeparateXYZ');L.new(g.outputs['Normal'],nz.inputs[0])
    if post:u,v,i,e,pt=Z,ma('ADD',X,Y),1.,0.,1.;v2=ma('SUBTRACT',X,Y)
    else:
        k=nd('SeparateXYZ');L.new(nd('Attribute',attribute_name='결').outputs['Vector'],k.inputs[0]);u,v,i=k.outputs;v2=0.;q=nd('SeparateXYZ');L.new(nd('Attribute',attribute_name='모서리').outputs['Vector'],q.inputs[0]);e,pt=q.outputs[0],q.outputs[1]
    wn=nd('TexWhiteNoise',noise_dimensions='1D');put(wn.inputs['W'],i);r1=wn.outputs['Value'];id=ma('MULTIPLY',i,7.31)
    wob=ma('MULTIPLY',noise(vec(ma('MULTIPLY',u,1.1),ma('MULTIPLY',v,3.),id),2),.10);vv=ma('ADD',v,wob)
    ring=noise(vec(ma('MULTIPLY',u,.55),ma('MULTIPLY',vv,46.),ma('ADD',ma('MULTIPLY',v2,46.),id)),4,.6);fib=noise(vec(ma('MULTIPLY',u,5.),ma('MULTIPLY',v,300.),ma('ADD',ma('MULTIPLY',v2,300.),id)),3,.6);blot=noise(vec(ma('MULTIPLY',X,2.2),ma('MULTIPLY',Y,2.2),ma('MULTIPLY',Z,2.2)),6,.62)
    c=mix(rg(ring,.36,.64),(.285,.190,.112),(.118,.070,.040));c=mix(ma('MULTIPLY',rg(fib,.45,.72),.45),c,(.075,.043,.025))
    ts=ma('ADD',.62,ma('MULTIPLY',r1,.62));c=mix(1.,c,vec(ts,ma('MULTIPLY',ts,ma('ADD',.95,ma('MULTIPLY',r1,.07))),ts),'MULTIPLY')
    up=rg(nz.outputs[2],.2,.95);gray=ma('MULTIPLY',ma('ADD',.36,ma('MULTIPLY',up,.40)),rg(blot,.35,.65,.35,1.));c=mix(gray,c,(.225,.195,.160))
    kv=nd('TexVoronoi');put(kv.inputs['Vector'],vec(ma('MULTIPLY',u,1.3),ma('MULTIPLY',v,6.5),ma('MULTIPLY',i,3.7)));kv.inputs['Scale'].default_value=1;kn=rg(kv.outputs['Distance'],.05,.13,1.,0.);c=mix(ma('MULTIPLY',kn,0. if post else .7),c,(.055,.028,.014))
    # 칠은 온전하다(맨나무가 드러나는 곳 없음). 가늘고 얕은 긁힌 자국만 드문드문 넣는다
    sn=noise(vec(ma('MULTIPLY',u,1.6),ma('ADD',ma('MULTIPLY',v,26.),ma('MULTIPLY',u,2.2)),ma('ADD',id,3.3)),2,.5);line=rg(ma('ABSOLUTE',ma('SUBTRACT',sn,.5)),.004,.013,1.,0.);few=rg(noise(vec(ma('MULTIPLY',u,2.4),ma('MULTIPLY',v,7.),ma('ADD',id,8.1)),2),.54,.63);scr=ma('MULTIPLY',ma('MULTIPLY',line,few),pt);pk=pt
    red=mix(rg(blot,.3,.7),(.235,.046,.027),(.205,.040,.025));rv=ma('ADD',.93,ma('MULTIPLY',r1,.14));gr=ma('SUBTRACT',rv,ma('MULTIPLY',rg(ring,.36,.64),.16));red=mix(1.,red,vec(gr,gr,gr),'MULTIPLY')
    if post:red=mix(1.,nd('Attribute',attribute_name='Pigment').outputs['Color'],vec(*[ma('MULTIPLY',ma('ADD',.40,ma('MULTIPLY',blot,.25)),ma('SUBTRACT',1.08,ma('MULTIPLY',rg(ring,.36,.64),.24)))]*3),'MULTIPLY')   # 기둥과 도리는 원래 칠 색(붉은색, 뇌록)을 바랜 만큼 낮춰 쓴다
    hv=nd('HueSaturation');put(hv.inputs['Hue'],ma('ADD',.496,ma('MULTIPLY',ma('FRACT',ma('MULTIPLY',r1,13.7)),.008)));put(hv.inputs['Color'],red);red=mix(ma('MULTIPLY',scr,.55),hv.outputs[0],(.34,.13,.09))
    c=mix(pk,c,red)
    seam=0. if post else rg(e,.90,.995);c=mix(ma('MULTIPLY',seam,.85),c,(.022,.014,.009))
    # 물 닿는 자리: 젖은 띠, 초록 물때, 마른 물자국
    ln=ma('ADD',ma('SUBTRACT',Z,z),ma('MULTIPLY',ma('SUBTRACT',blot,.5),.10));wet=rg(ln,.05,.11,1.,0.);alg=rg(ln,-.02,.07,1.,0.);tide=ma('MULTIPLY',rg(ln,.10,.12),rg(ln,.13,.19,1.,0.));c=mix(ma('MULTIPLY',tide,.14),c,(.36,.32,.25));c=mix(ma('MULTIPLY',wet,.32),c,(.030,.022,.015));c=mix(ma('MULTIPLY',alg,.22),c,(.040,.055,.020))
    p=nd('BsdfPrincipled');L.new(c,p.inputs['Base Color']);ro=ma('ADD',.80,ma('MULTIPLY',ma('SUBTRACT',blot,.5),.35));ro=ma('ADD',ro,ma('MULTIPLY',rg(ring,.35,.65),.12));rp=ma('ADD',ma('ADD',.40,ma('MULTIPLY',ma('SUBTRACT',blot,.5),.22)),ma('MULTIPLY',rg(ring,.35,.65),.10));ro=ma('ADD',ma('MULTIPLY',ro,ma('SUBTRACT',1.,pk)),ma('MULTIPLY',rp,pk));ro=ma('ADD',ma('SUBTRACT',ro,ma('MULTIPLY',wet,.12)),ma('MULTIPLY',scr,.12));L.new(ro,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.20
    h=ma('ADD',ma('ADD',ma('MULTIPLY',ring,-.9),ma('MULTIPLY',fib,-.45)),ma('MULTIPLY',scr,-.25));b=nd('Bump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=.004;L.new(h,b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);o=nd('OutputMaterial');L.new(p.outputs[0],o.inputs[0]);k=nd('Math',operation='ADD');put(k.inputs[0],scr);put(k.inputs[1],0.);k.name='긁힘';k=nd('Math',operation='ADD');put(k.inputs[0],pt);put(k.inputs[1],0.);k.name='칠';return m
def make(boats,z,to=None):
    """boats: hull에 넘길 값 목록. to: 메시를 바꿔 끼울 물체(자리는 그대로)"""
    q=Wood()
    for b in boats:hull(q,**b)
    V=np.concatenate(q.V);me=bpy.data.meshes.new('놀잇배 v45')
    if to:M=np.linalg.inv(np.array(to.matrix_world));V=V@M[:3,:3].T+M[:3,3]
    me.from_pydata(V.tolist(),[],q.F);me.validate()
    for n,x in(('결',q.K),('모서리',q.E)):a=me.attributes.new(n,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.concatenate(x).astype('f').ravel())
    me.materials.append(material('배 나무',z));me.update();return me
