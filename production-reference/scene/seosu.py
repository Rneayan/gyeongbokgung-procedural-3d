"""v13 난간 돌짐승과 바위. 십이지 열두 마리를 거리장으로 빚고, 같은 메시를 여러 자리에 나눠 쓴다.
근거: 한국민족문화대백과 '경복궁 경회루'(난간 기둥에 십이지 동물상). 근정전 월대에도 십이지와 네 방위 짐승이 있다. 자리는 방위로 맞춘 추정이고 생김새는 둥글고 큰 머리로 과장했다."""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau
from mathutils import Vector
from lib import B,mul
KM='화강암 조각';KIND=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'];_S={};U=random.uniform
def curl_(f,s,x,y,z,r,w,turn=1.4,n=16,dx=0.):
    for i in range(n):q=i/(n-1);a=turn*tau*q;R=r*(1-.85*q);f.ell((s*(x+dx*q),y+R*cos(a),z+R*sin(a)),(w*(1.15-.5*q),)*3,.012)
def shape(k):
    """y+가 앞, z=0이 바닥, 앉은 키 약 1.3"""
    if k in _S:return _S[k]
    import openvdb;from sculpt import F
    f=F((-.52,-.66,-.06),(.52,.78,1.78),.0165);f.rbox((0,.02,.04),(.36,.42,.06),.03);S=(-1,1)
    if k=='뱀':
        for r,z,w in((.27,.17,.115),(.22,.35,.105),(.16,.51,.095)):f.path([(r*cos(tau*i/20),r*sin(tau*i/20),z+.10*i/20) for i in range(21)],[w]*21,.03)
        f.path([(.05,-.10,.60),(-.02,-.05,.80),(.0,.05,.96),(0,.18,1.04)],[.10,.10,.105,.12],.05);f.ell((0,.28,1.06),(.19,.24,.115),.05)
        for s in S:f.ell((s*.12,.36,1.13),(.05,.055,.045),.01)
    else:
        fat=1.12 if k in('돼지','소','호랑이') else 1.;f.ell((0,-.12,.31),(.27*fat,.30,.27),.05);f.path([(0,-.10,.42),(0,.05,.64),(0,.12,.80)],[.25*fat,.225*fat,.17],.07)
        for s in S:f.path([(s*.14,.12,.64),(s*.155,.27,.38),(s*.155,.29,.17)],[.10,.082,.085],.03).ell((s*.155,.37,.14),(.09,.12,.06),.02).ell((s*.235,-.10,.25),(.13,.25,.18),.05).ell((s*.25,.12,.13),(.09,.13,.06),.03)
        H=(0,.20,1.06)
        if k=='말':f.path([(0,.06,.80),(0,.12,1.04),(0,.24,1.20)],[.17,.15,.15],.05);f.path([(0,.18,1.22),(0,.40,1.08),(0,.56,.96)],[.165,.13,.115],.05)
        elif k=='닭':f.ell((0,.12,1.05),(.16,.17,.18),.06)
        else:f.ell(H,{'쥐':(.21,.23,.195),'소':(.23,.23,.21),'호랑이':(.27,.235,.235),'토끼':(.205,.215,.20),'용':(.235,.25,.21),'양':(.21,.22,.20),'원숭이':(.23,.21,.22),'개':(.225,.22,.21),'돼지':(.25,.235,.225)}[k],.06)
        ey=(.115,.375,1.12) if k not in('말','닭') else (.125,.33,1.20) if k=='말' else (.10,.23,1.10)
        for s in S:f.ell((s*ey[0],ey[1],ey[2]),(.052,.046,.056),.008).ell((s*ey[0]*.95,ey[1]-.02,ey[2]+.065),(.075,.05,.026),.02)   # 불거진 눈과 눈두덩
        if k=='쥐':
            f.path([(0,.34,1.02),(0,.50,.97),(0,.60,.955)],[.13,.075,.035],.03);f.ell((0,.63,.965),(.035,.03,.03),.01);f.path([(.05,-.38,.12),(.26,-.44,.12),(.36,-.20,.12),(.38,.05,.11)],[.05,.045,.035,.02],.02)
            for s in S:f.ell((s*.20,.12,1.26),(.125,.045,.13),.02).ell((s*.20,.165,1.26),(.08,.035,.085),.01,None,'s')
        elif k=='소':
            f.ell((0,.42,.97),(.165,.11,.115),.04)
            for s in S:f.path([(s*.13,.14,1.22),(s*.30,.13,1.27),(s*.37,.18,1.42),(s*.31,.22,1.53)],[.07,.062,.045,.018],.02).ell((s*.30,.12,1.08),(.11,.045,.055),.03).ell((s*.06,.525,.99),(.025,.02,.022),.006,None,'s')
            f.ell((0,.525,.915),(.09,.03,.010),.006,None,'s')
        elif k=='호랑이':
            f.ell((0,.40,.99),(.155,.095,.095),.04).ell((0,.485,1.04),(.055,.03,.035),.01);f.path([(.10,-.36,.20),(.20,-.48,.42),(.10,-.46,.70),(.16,-.40,.88)],[.06,.06,.055,.05],.02)
            for s in S:
                f.ell((s*.205,.10,1.27),(.085,.05,.085),.02).ell((s*.205,.145,1.265),(.045,.03,.045),.01,None,'s')
                for i in range(3):f.path([(s*(.235-.01*i),.20-.03*i,1.16-.10*i),(s*(.285-.01*i),.10-.03*i,1.14-.10*i)],[.016,.010],.004)
            [f.ell((0,.33-.03*i,1.245+.03*i),(.075-.012*i,.02,.010),.006) for i in range(3)];f.ell((0,.475,.945),(.10,.03,.010),.006,None,'s')
        elif k=='토끼':
            f.ell((0,.385,1.0),(.105,.075,.07),.03).ell((0,.455,1.03),(.028,.02,.022),.008).ell((0,-.42,.26),(.10,.09,.10),.03)
            for s in S:f.path([(s*.09,.14,1.20),(s*.115,.06,1.42),(s*.125,-.04,1.60),(s*.13,-.10,1.68)],[.062,.078,.070,.030],.03).path([(s*.10,.17,1.28),(s*.122,.105,1.46),(s*.128,.01,1.60)],[.018,.032,.018],.01)
        elif k=='용':
            f.ell((0,.46,1.0),(.15,.19,.085),.05).ell((0,.62,1.055),(.085,.05,.05),.02).ell((0,.56,.935),(.13,.10,.012),.008,None,'s')
            for s in S:f.path([(s*.09,.12,1.24),(s*.14,-.02,1.40),(s*.13,-.12,1.56)],[.045,.038,.016],.02).path([(s*.13,.0,1.38),(s*.20,.05,1.46)],[.03,.014],.01).path([(s*.10,.62,1.0),(s*.22,.60,.96),(s*.26,.48,.86),(s*.31,.42,.90)],[.018,.017,.014,.008],.006);[curl_(f,s,.225,y,z,.085,.026) for y,z in((.12,1.12),(.02,.98),(.10,.86))]
            for i in range(8):a=i/7;f.ell((0,-.02-.34*a,1.22-.95*a),(.028,.055,.05),.02)
        elif k=='말':
            f.ell((0,.56,.93),(.115,.075,.085),.03)
            for s in S:f.path([(s*.09,.12,1.33),(s*.105,.10,1.47)],[.045,.014],.015).ell((s*.05,.635,.955),(.022,.02,.024),.006,None,'s')
            for i in range(8):a=i/7;f.ell((0,.16-.26*a,1.40-.62*a),(.05,.075,.06),.03)
        elif k=='양':
            f.path([(0,.34,1.02),(0,.48,.94)],[.13,.09],.04);f.cone((0,.40,.86),(0,.40,.70),.045,.012,.02)
            for s in S:curl_(f,s,.24,.12,1.12,.155,.052,1.25,18,.05);[f.ell((s*(.20+.02*(i%2)),-.05-.09*(i%3),.42+.12*(i//3)),(.07,.07,.07),.02) for i in range(9)]
        elif k=='원숭이':
            f.ell((0,.36,1.02),(.165,.085,.15),.03).ell((0,.44,.96),(.12,.055,.07),.03).ell((0,.495,.945),(.075,.02,.009),.005,None,'s')
            for s in S:f.ell((s*.25,.16,1.07),(.045,.07,.09),.02)
            f.path([(.08,-.38,.16),(.30,-.44,.22),(.36,-.38,.48),(.27,-.36,.62)],[.045,.04,.035,.03],.02)
        elif k=='닭':
            f.cone((0,.26,1.05),(0,.42,1.01),.055,.012,.015);[f.ell((0,.20-.075*i,1.255+.02*(1-(i-1)**2)),(.03,.05,.065),.02) for i in range(4)]
            for s in S:f.ell((s*.035,.28,.94),(.03,.03,.055),.01).ell((s*.225,-.02,.56),(.06,.24,.17),.03);[f.path([(s*(.25),.12-.02*i,.62-.09*i),(s*.27,-.18-.02*i,.58-.09*i)],[.022,.014],.006) for i in range(3)]
            for i in range(5):a=(i-2)*.20;f.path([(.03*(i-2),-.30,.42),(.07*(i-2),-.48,.80+.05*cos(a*3)),(.10*(i-2),-.60,.86-.06*abs(i-2))],[.055,.050,.028],.02)
        elif k=='개':
            f.ell((0,.42,.98),(.115,.12,.085),.04).ell((0,.53,1.02),(.04,.03,.032),.01);f.path([(0,-.38,.20),(.03,-.50,.44),(.05,-.40,.58)],[.055,.05,.035],.02)
            for s in S:f.path([(s*.17,.14,1.20),(s*.27,.17,1.10),(s*.275,.20,.92)],[.05,.062,.040],.02)
        elif k=='돼지':
            f.path([(0,.36,1.0),(0,.50,1.0)],[.12,.105],.03);curl_(f,1,.02,-.44,.36,.06,.022)
            for s in S:f.path([(s*.14,.17,1.26),(s*.20,.26,1.27),(s*.21,.33,1.19)],[.05,.055,.018],.02).ell((s*.04,.605,1.0),(.022,.02,.03),.006,None,'s')
    g=openvdb.FloatGrid(1.0);g.copyFromArray(np.ascontiguousarray(f.d));v,t,q=g.convertToPolygons(0.,.25);_S[k]=(v*f.h+f.lo,[tuple(int(x) for x in r) for r in q.tolist()]+[tuple(int(x) for x in r) for r in t.tolist()]);return _S[k]
def rock(seed,hole=0):
    """바위와 괴석. 반지름 약 1"""
    k=('바위',seed,hole)
    if k in _S:return _S[k]
    import openvdb;from sculpt import F
    R=random.Random(seed);hi=2.3 if hole else 1.3;f=F((-1.25,-1.25,-.35),(1.25,1.25,hi),.034)
    if hole:
        for i in range(6):   # 봉우리
            a=tau*i/6+R.uniform(-.4,.4);r=0 if i==0 else R.uniform(.22,.46);h=2.05 if i==0 else R.uniform(.75,1.65);t=R.uniform(-.18,.18);w=R.uniform(.24,.34);f.path([(r*cos(a)*1.15,r*sin(a)*.8,0),(r*cos(a)+t,r*sin(a)*.8-t*.5,h*.38),(r*cos(a)*.8-t,r*sin(a)*.7,h*.70),(r*cos(a)*.65+t*.6,r*sin(a)*.6+t,h)],[w*1.35,w*1.05,w*.88,w*.42],.03)
        for i in range(hole):   # 뚫린 구멍: 작은 공을 이어 판다
            a=R.uniform(0,tau);z=R.uniform(.3,1.02);q=R.uniform(.08,.145);u=Vector((cos(a),sin(a),R.uniform(-.3,.5)))
            for t in np.linspace(-.75 if i%3==0 else .16,.80,12):p=Vector((0,0,z))+u*float(t);f.ell(tuple(p),(q,q,q*1.35),.03,None,'s')
    else:
        for i in range(5):a=R.uniform(0,tau);r=R.uniform(.0,.5);z=R.uniform(.05,.35);w=R.uniform(.5,.75);f.ell((r*cos(a),r*sin(a),z),(w,w*R.uniform(.65,1.),w*R.uniform(.55,.95)),.05)
    X,Y,Z=np.meshgrid(*f.ax,indexing='ij')
    for i in range(6 if hole else 13):   # 깨진 면
        a=R.uniform(0,tau);e=R.uniform(-.15,.35) if hole else R.uniform(-.1,1.35);f.d=np.maximum(f.d,(X*cos(a)*cos(e)+Y*sin(a)*cos(e)+Z*sin(e)-(R.uniform(.50,.68) if hole else R.uniform(.50,.74))).astype('f'))
    a,b,c=(R.uniform(0,9) for _ in range(3));f.d+=(.055*np.sin(X*5.1+2*np.sin(Y*3.+a)+a)*np.sin(Y*4.7+b+1.6*np.sin(Z*3.3))*np.sin(Z*5.3+c)+(.045 if hole else .022)*np.sin(X*13+a*2+Z*5)*np.sin(Y*12+b)*np.sin(Z*(9 if hole else 14)+c)).astype('f')
    g=openvdb.FloatGrid(1.0);g.copyFromArray(np.ascontiguousarray(f.d));v,t,q=g.convertToPolygons(0.,.2);_S[k]=(v*f.h+f.lo,[tuple(int(x) for x in r) for r in q.tolist()]+[tuple(int(x) for x in r) for r in t.tolist()]);return _S[k]
def mesh(name,sh,c):
    """모양 하나를 메시로 올려 두고 다시 쓴다"""
    n='원형 '+name;o=bpy.data.objects.get(n)
    if o:return o.data
    if KM not in bpy.data.materials:bpy.data.materials.new(KM).use_nodes=True
    b=B(n,KM,'원형 돌짐승',smooth=True);b.mesh(sh[0].tolist(),sh[1],c);o=b.done();me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));g=bpy.data.collections['원형 돌짐승'];g.use_fake_user=True
    for p in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g.name in p.children:p.children.unlink(g)
    return me
def put(name,me,x,y,z,yaw,k,coll):
    """yaw=0이면 앞이 -y"""
    o=bpy.data.objects.new(name,me);o.location=(x,y,z);o.rotation_euler[2]=yaw+pi;o.scale=(k,)*3 if not hasattr(k,'__len__') else k;bpy.data.collections[coll].objects.link(o);return o
def animal(k,x,y,z,yaw,s,coll):return put('돌짐승 '+k,mesh('돌짐승 '+k,shape(k),'c9c1b2'),x,y,z,yaw,s,coll)
def stone(i,x,y,z,yaw,s,coll,hole=0,c='b9b3a6'):return put('괴석' if hole else '바위',mesh(('괴석 ' if hole else '바위 ')+str(i),rock(i,hole),c),x,y,z,yaw,s,coll)
def cauldron(b,x,y,z,k=1.):
    """향로(정): 근정전 앞 좌우의 세발솥"""
    c0,c1='6b5a3c','7d6a48'
    for a,q,r0,r1 in((.78,.98,.40,.62),(.98,1.28,.62,.76),(1.28,1.52,.76,.72),(1.52,1.60,.72,.66),(1.60,1.72,.66,.70),(1.72,1.80,.78,.78)):b.beam((x,y,z+a*k),(x,y,z+q*k),r0*k,c1 if a>1.5 else c0,28,r1*k)
    for i in range(3):v=i*tau/3+pi/2;b.line([Vector((x+r*k*cos(v),y+r*k*sin(v),z+h*k)) for r,h in((.42,.98),(.58,.72),(.56,.42),(.50,.16),(.58,.0))],.095*k,'5a4b33',10);b.orb(x+.56*k*cos(v),y+.56*k*sin(v),z+.80*k,.15*k,.15*k,.17*k,c1,10,6)
    for e in(-1,1):b.line([Vector((x+e*r*k,y,z+h*k)) for r,h in((.66,1.70),(.84,1.80),(.92,2.02),(.84,2.20))],.075*k,c1,8)
    for i in range(24):v=i*tau/24;b.orb(x+.765*k*cos(v),y+.765*k*sin(v),z+1.34*k,.035*k,.035*k,.035*k,'8d7a55',6,4)
