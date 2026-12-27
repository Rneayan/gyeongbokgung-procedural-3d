"""v48 집옥재 용마루의 용과 용마루 기와. make_v48.py가 읽는다.
실물(집옥재 용마루 양 끝의 푸른 청동 용 두 마리)은 아랫몸과 턱을 기와 위에 바로 붙이고 마구리를 강회로 메웠다. 그래서 두 번 휘는 몸의 낮은 곳을 용마루에 내려앉히고,
발은 용마루 위를 딛고 바깥 발톱이 모서리를 움켜쥐게 했다. 강회 받침은 bed(), 켜켜이 쌓은 적새와 수마루장은 ridge()가 만든다. 앞(머리)은 -y, z=0이 적새 맨 윗면"""
import bpy
import numpy as np
from math import sin,cos,pi,tau
import jogak as J,sopum_mat_v46 as S,real_v38 as V38,buttumak_v47 as K
from jogak import V,el,cp,bx,sy
A=np.asarray;rgb_=J.rgb
def catm(P_,n=6):
    """점 사이를 부드럽게 잇는다"""
    P_=A(P_,float);Q=np.r_[P_[:1]*2-P_[1:2],P_,P_[-1:]*2-P_[-2:-1]];o=[]
    for a,b,c,d in zip(Q[:-3],Q[1:-2],Q[2:-1],Q[3:]):
        for t in np.arange(n)/n:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.r_[o,P_[-1:]]
def pathscales(b,Q,d,amp,D,lim=2.25,y0=.0,y1=1.,k0=.24):
    """몸통 곡선을 따라 비늘을 겹쳐 새기고 배에는 가로 마디를 판다. Q는 머리에서 꼬리로 가는 곡선(yz 평면)"""
    X,Y,Z=np.meshgrid(*b.ax,indexing='ij');k=(np.abs(b.D)<4*b.h);p=np.c_[X[k],Y[k],Z[k]];a,c=Q[:-1],Q[1:];v=c-a;L=np.linalg.norm(v,axis=1);S=np.r_[0,np.cumsum(L)];best=np.full(len(p),9.);s=np.zeros(len(p));ph=np.zeros(len(p))
    for i in range(len(v)):
        w=p-a[i];t=np.clip(w@v[i]/L[i]**2,0,1);r=w-t[:,None]*v[i];e=np.linalg.norm(r,axis=1);m=e<best;tn=v[i]/L[i];n=np.array([0,-tn[2],tn[1]]);n=n if n[2]>0 or abs(n[2])<.3 and n[1]>0 else -n;best[m]=e[m];s[m]=S[i]+t[m]*L[i];ph[m]=np.arctan2(r[m,0],r[m]@n)
    T=S[-1];f=np.clip((s/T-y0)/.03,0,1)*np.clip((y1-s/T)/.06,0,1)*(best<k0+.06);u=ph*.20;H=np.zeros(len(p));got=np.zeros(len(p),bool)
    for r in range(int(T/d)+2):
        off=(r%2)*.5;c_=(np.round(u/d-off)+off)*d;e=np.sqrt(((u-c_)/(d*.60))**2+((s-r*d)/(d*1.05))**2);m=(e<1)&~got&(s>r*d-d*.4);H[m]=.15+.85*e[m]**2;got|=m
    top_=np.clip((lim-np.abs(ph))/.15,0,1);bel=np.clip((np.abs(ph)-lim)/.15,0,1);b.D[k]-=(amp*H*f*top_-amp*.8*np.clip(np.cos(s/d*tau*.8)-.2,0,1)*f*bel).astype('f');q=((1-H)*.6*f*top_+np.clip(np.cos(s/d*tau*.8),0,1)*.5*f*bel)[:,None];C=b.C[k];g=(bel*f)[:,None]*.75;C=C*(1-g)+rgb_('d8d2bd')*g;b.C[k]=C*(1-q)+rgb_(D)*q
def yong(h=.0125):
    c0,L,D='5e8f80','a9c9b8','22302b';b=V((-.62,-1.72,-.20),(.62,1.92,2.10),h,c0,60);S_=lambda c,r,**k:sy(el(c,r,**k));Q=catm([(0,-.92,1.16),(0,-.92,.78),(0,-.70,.38),(0,-.32,.215),(0,.04,.36),(0,.32,.66),(0,.62,.64),(0,.88,.34),(0,1.16,.205),(0,1.50,.46),(0,1.68,.96),(0,1.56,1.46)],6);n=len(Q);RT=np.linspace(0,1,12);RR=[.19,.22,.25,.255,.25,.245,.245,.245,.225,.18,.12,.05]
    b.add(cp(Q,RR),None,.03);b.add(cp([(.0,1.56,1.46),(0,1.40,1.68),(0,1.20,1.66)],[.055,.045,.012]),L,.02)
    for x,y,z in((-.24,1.70,1.76),(-.12,1.62,1.88),(0,1.52,1.94),(.12,1.62,1.88),(.24,1.70,1.76)):b.add(cp(catm([(0,1.60,1.36),(x*.6,1.70,1.58),(x,y,z)],4),[.060,.046,.010]),L,.02)      # 갈래 진 꼬리털
    pathscales(b,Q,.118,.030,D)
    b.add(el((0,-1.04,1.26),(.250,.28,.225)),None,.05).add(el((0,-1.32,1.23),(.175,.21,.110),rx=-.10),None,.04).add(el((0,-1.24,1.005),(.150,.21,.062),rx=.24),None,.02);b.cut(bx((0,-1.40,1.110),(.22,.22,.042),.01,rx=.08),.008,'3a2a22');b.add(cp([(0,-1.16,1.06),(0,-1.42,1.06),(0,-1.56,1.13)],[.05,.045,.012],(1.3,1,.5)),'6c5a48',.004)
    b.add(S_((.066,-1.48,1.305),(.060,.055,.050)),L,.012).add(S_((.135,-1.17,1.40),(.085,.080,.085)),'b8713c',.006).add(S_((.150,-1.235,1.405),(.036,.026,.045)),'14181d',.002).add(sy(el((.143,-1.17,1.40),(.093,.05,.093))),c0,.004)
    b.add(sy(cp([(.06,-1.26,1.48),(.18,-1.16,1.545),(.32,-1.00,1.51)],[.034,.056,.018])),L,.012).add(sy(cp(catm([(.10,-.96,1.44),(.19,-.76,1.68),(.14,-.58,1.86),(.24,-.44,2.00)],4),[.062,.052,.040,.010])),L,.010).add(sy(cp([(.17,-.73,1.71),(.31,-.72,1.86)],[.036,.010])),L,.008)
    t=np.linspace(0,1,14);wh=np.c_[.30+.10*np.sin(t*3.0),-1.44-.17*np.sin(t*2.4)+.02*t,1.16-.10*np.sin(t*2.2)+.30*t**2];cu=np.linspace(0,1.5*pi,10);wh=np.r_[[(.14,-1.44,1.18)],wh,np.c_[np.full(10,wh[-1,0]),wh[-1,1]+.055*np.sin(cu)*(1-.05*cu),wh[-1,2]+.055*(1-np.cos(cu))*(1-.05*cu)]];b.add(sy(cp(wh,np.linspace(.026,.012,len(wh)))),L,.004)      # 끝이 말린 긴 수염
    [b.add(sy(cp([(x,-1.45-.03*k,1.15),(x,-1.47-.03*k,1.06)],[.024,.006])),'d9d6c4',.002) for k,x in enumerate((.125,.050))]
    for (y,z),(dy,dz),r in(((-.98,1.42),(.46,.26),.085),((-.96,1.30),(.52,.10),.090),((-.98,1.16),(.50,-.06),.088),((-1.02,1.04),(.44,-.22),.078),((-1.10,.95),(.30,-.34),.062)):
        b.add(sy(cp(catm([(.19,y,z),(.30,y+dy*.40,z+dz*.55),(.30,y+dy*.75,z+dz*.75),(.38,y+dy,z+dz*1.5)],4),[r,r*.85,r*.55,r*.12])),L,.008)
    b.add(cp([(0,-1.24,.96),(0,-1.20,.82),(0,-1.28,.66)],[.055,.042,.010]),L,.01)
    for y,zz in((-.42,-1),(1.06,1)):   # 다리: 어깨에서 나와 바깥으로 굽고, 발은 용마루 위를 딛는다
        fy=y-.16;b.add(sy(el((.20,y,.34),(.12,.20,.16))),None,.03).add(sy(cp(catm([(.22,y,.36),(.355,y+.12*zz,.300),(.300,y-.02,.150),(.150,fy,.052)],4),[.110,.088,.066,.058])),None,.02).add(sy(el((.128,fy-.01,.040),(.062,.075,.044))),None,.014)
        for a in(-.35,.35,1.05,1.75):   # 발톱 넷. 바깥쪽일수록 용마루 모서리를 넘어 옆면을 움켜쥔다
            d=A([sin(a),-cos(a),0]);o=max(0,sin(a));c=A([.125,fy-.015,.045]);b.add(sy(cp(catm([tuple(c),tuple(c+d*.085+(0,0,.026)),tuple(c+d*(.135-.035*o)+(0,0,-.030-.035*o)),tuple(c+d*(.150-.062*o)+(0,0,-.056-.090*o))],4),[.036,.034,.022,.006])),L,.006)
        b.add(sy(cp([(.35,y+.12*zz,.31),(.43,y+.30,.46)],[.05,.008])),L,.008)
    for i in range(3,n-4,2):   # 등지느러미
        t=Q[i+1]-Q[i-1];t/=np.linalg.norm(t);m=A([0,-t[2],t[1]]);m=m if m[2]>0 or abs(m[2])<.3 and m[1]>0 else -m;r=float(np.interp(i/(n-1),RT,RR));p=Q[i]+m*(r-.05);b.add(cp([p,p+m*.13+t*.03,p+m*.25+t*.12],[.085,.055,.010],(.42,1,1)),L,.012)
    return b.wob(.12,.0015).wob(.030,.0009)
def bed(h=.0125):
    """용을 앉히고 메운 강회: 몸이 닿는 두 곳은 도톰하게, 용마루 마구리는 둥글게 덮는다"""
    b=V((-.34,-1.10,-.46),(.34,1.95,.16),h,'cfc6b4',61);b.add(bx((0,.42,-.012),(.118,1.16,.030),.022));b.add(el((0,-.33,.004),(.185,.42,.062)),None,.05).add(el((0,1.14,.004),(.185,.40,.062)),None,.05)
    b.add(el((0,1.665,-.10),(.165,.105,.150)),None,.05).add(el((0,1.655,-.27),(.185,.090,.120)),None,.05).add(el((.03,1.700,.0),(.115,.080,.075)),None,.04)
    return b.wob(.16,.010).wob(.05,.0035)
def bronze(name='용 청동 v48'):
    """비바람 맞은 청동: 옅은 옥빛 녹이 고르게 앉고, 등과 그늘에 검은 때가 얼룩지고, 골에는 묵은 때가 낀다"""
    k=S.start(name);ma,mx,rg,ns,P_=(k[i] for i in('ma','mx','rg','ns','P'));C4=S.C4;q=k['nd']('ShaderNodeAttribute',attribute_name='결47');s=k['nd']('ShaderNodeSeparateColor');k['L'].new(q.outputs['Color'],s.inputs[0]);cav,ed,up=s.outputs;a,b,c,g=ns(P_,1.7,5,.4),ns(P_,8.,6,.3),ns(P_,38.,5),ns(P_,190.,3);dr=ns(P_,(15.,15.,1.6),4)
    col=k['vm']('SCALE',k['pg'](),ma('MULTIPLY',rg(b,.3,.7,.76,1.18),rg(c,.3,.7,.86,1.12)));dk=rg(ma('ADD',ma('ADD',ma('MULTIPLY',a,.62),ma('MULTIPLY',b,.38)),ma('ADD',ma('MULTIPLY',up,.07),ma('MULTIPLY',ma('SUBTRACT',c,.5),.16))),.515,.625,0,.80);col=mx('MIX',dk,col,C4((.060,.056,.048)));col=mx('MIX',ma('MULTIPLY',rg(dr,.56,.70,0,1),.34),col,C4((.44,.60,.52)));col=mx('MIX',ma('MULTIPLY',cav,.78),col,C4((.022,.026,.023)));col=mx('MIX',ma('MULTIPLY',ma('MULTIPLY',ed,rg(c,.35,.65,.3,1.)),.42),col,C4((.36,.47,.40)));col=mx('MIX',ma('MULTIPLY',rg(b,.66,.74,0,1),.35),col,C4((.25,.13,.065)))
    k['set']('Base Color',col);k['set']('Metallic',ma('MULTIPLY',dk,.45));k['set']('Roughness',ma('SUBTRACT',rg(c,.3,.7,.62,.80),ma('MULTIPLY',dk,.16)));k['set']('Specular IOR Level',.36);k['set']('Normal',k['bump'](ma('ADD',ma('MULTIPLY',g,.30),c),.50,.0032,k['bump'](b,.20,.006)));V38.finish(k['m'],k['p'].outputs[0]);return k['m']
def ridge(i,top=True,w0=.225,w1=.192,L=.328,n=10,dz=.063):
    """용마루 한 도막: 적새를 켜켜이 어긋나게 쌓고(맨 위가 z=0) 수마루장을 덮는다. 길이는 x"""
    m=K.Mesh();g=np.random.default_rng(480+i);wn=K.wn
    v,f,_,_=K.block((-L/2-.004,-w1+.030,-n*dz),(L/2+.004,w1-.030,-.004),.004,.05);m.add(v,f,S.lin('8d8578'))
    for j in range(n):
        z=-j*dz-.014;w=w1+(w0-w1)*j/(n-1);C=S.lin(('474f59','3f4750','525a63','465059')[g.integers(4)])*g.uniform(.86,1.10);cut=[-L/2,L/2] if j%2 else [-L/2,0,L/2]
        for a,b_ in zip(cut[:-1],cut[1:]):
            ww=w+g.uniform(-.006,.006);v,f,N,e=K.block((a+.0018,-ww,z-.013),(b_-.0018,ww,z+.013),.005,.020);v=v+N*(.0012*wn(v,g.integers(9999),9.))[:,None];v[:,2]+=.012-.034*(v[:,1]/w)**2+g.uniform(-.002,.002);m.add(v,f,C*g.uniform(.93,1.07))
    if top:
        t=np.linspace(-.12*pi,1.12*pi,33);x=np.r_[-L/2+.002,np.linspace(-L/2+.006,-L/2+.040,5),np.linspace(-L/2+.044,L/2,18)];r=np.r_[.090,np.full(5,.0965),np.linspace(.0895,.0870,18)];X,T=np.meshgrid(x,t,indexing='ij');R=r[:,None]+.0012*wn(np.stack([X,np.cos(T)*.1,np.sin(T)*.1],-1),90+i,8.);v=np.stack([X,R*np.cos(T),R*np.sin(T)*1.02+.010],-1);ix=np.arange(X.size).reshape(X.shape);f=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],-1).reshape(-1,4);m.add(v.reshape(-1,3),f,S.lin('464e57')*g.uniform(.88,1.08))
    return m
def paint(me,b):   # 조각할 때 정한 색을 그대로 입힌다
    n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);c=b.at(b.C,v.reshape(-1,3));a=np.ones((n,4),'f');a[:,:3]=np.clip(c,0,1);me.color_attributes['Pigment'].data.foreach_set('color',a.ravel())
