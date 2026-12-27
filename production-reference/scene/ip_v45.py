"""v45 잎과 솔잎. 세트의 나무 메시에서 줄기와 가지는 그대로 두고 잎만 새로 만든다(numpy만 쓴다).
활엽수: 잔가지 하나에 잎이 좌우로 어긋나게 달린다. 잎은 끝이 뾰족한 긴 타원, 잎맥에서 접히고 끝이 처진다.
소나무: 바늘 두 개씩 한 묶음이 잔가지 끝에 모여 앞으로 비스듬히 퍼진다. 뭉치가 모여 납작한 층을 이룬다."""
import numpy as np
nrm=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
# 잎 본: (길이 방향 0~1, 옆 -1~1, 위) 와 면. 옆 점의 들쭉날쭉이 톱니다
def outline(prof,teeth=0.):
    """prof: (길이, 반폭) 목록. 가운데 잎맥 점을 함께 둔다"""
    n=len(prof);V=[(0,0,0)];F=[]
    for x,w in prof:V+=[(x,w,.0),(x-.02,0,.0),(x,-w,.0)]
    V.append((1,0,0));t=len(V)-1;F+=[(0,2,1),(0,3,2)]
    for i in range(n-1):a=1+3*i;F+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    a=1+3*(n-1);F+=[(a,a+1,t),(a+1,a+2,t)]
    V=np.array(V,float);V[:,2]=.22*np.abs(V[:,1])-.16*V[:,0]**2;return V,F
LEAF={'느티':outline([(.18,.66),(.45,1.),(.74,.66)]),'느티톱니':outline([(.10,.42),(.17,.72),(.24,.70),(.32,.95),(.40,.90),(.49,1.),(.58,.88),(.67,.80),(.76,.58),(.85,.40),(.92,.18)]),'버들':outline([(.22,.8),(.6,.9)])}
def fan():   # 은행잎: 부채꼴에 가운데가 갈라진다
    a=np.radians([-58,-34,-10,0,10,34,58]);r=np.array([.80,.97,1.,.72,1.,.97,.80]);V=[(0,0,0),(.38,0,0)]+[(q*np.cos(t),q*np.sin(t)*1.0,0) for t,q in zip(a,r)];V=np.array(V,float);V[:,2]=.10*np.sin(V[:,1]*9)*.5-.12*V[:,0]**2+.10*np.abs(V[:,1]);return V,[(0,1,2)]+[(1,i+1,i) for i in range(2,8)]+[(0,8,1)]
LEAF['은행']=fan()
def near(P,Q,step=1500):
    """P 각 점에서 가장 가까운 Q 번호와 거리"""
    P,Q=P.astype('f'),Q.astype('f');q2=(Q*Q).sum(1);I=np.empty(len(P),int);D=np.empty(len(P))
    for i in range(0,len(P),step):p=P[i:i+step];d=(p*p).sum(1)[:,None]+q2[None]-2*p@Q.T;I[i:i+step]=d.argmin(1);D[i:i+step]=np.sqrt(np.maximum(d.min(1),0))
    return I,D
def tint(c,h,s,v):
    """색조(0~1 한 바퀴 기준), 채도, 밝기를 조금 바꾼다. 초록·노랑 잎에서 색조가 +면 누런 쪽"""
    c=np.asarray(c,float);l=(c@[.30,.59,.11])[...,None];c=l+(c-l)*(1+s)[...,None];d=(c.max(-1)-c.min(-1))*6*h;c=np.stack([c[...,0]+d,c[...,1],c[...,2]],-1);return np.clip(c*(1+v)[...,None],0,1)
def wavy(p,k,seed=0):   # 잔가지 뭉치 크기의 느린 얼룩(-1~1)
    a=np.random.default_rng(900+seed).normal(0,1,(4,3));return sum(np.sin((p@(q/np.linalg.norm(q)))*k*(1+.3*i)+i*1.7+seed) for i,q in enumerate(a))/2.4
def vary(R,p,c,K=1.,hue=1.,yel=.015,seed=0,cen=None):
    """잎마다 색조 1.5%·채도 6%·밝기 8% 안팎, 뭉치마다 그 절반. 바깥·위쪽은 조금 밝고 노랗게, 안쪽은 조금 짙게. 드물게 누런 잎. 점 색에 구워 두므로 렌더 부담도 깜박임도 없다"""
    n=len(p);u=lambda:np.clip(R.normal(0,.55,n),-1,1);w,w2=wavy(p,2.6,seed),wavy(p,3.7,seed+5);o=0.
    if cen is not None:q,e=cen;o=np.clip(np.linalg.norm((p-q)/e,axis=1)*.7+(p[:,2]-q[2])/e[2]*.5-.55,-1,1)
    c=tint(c,K*hue*(.015*u()+.007*w+.006*o),K*(.06*u()+.03*w2),K*(.08*u()+.045*w+.055*o));y=R.random(n)<yel;return np.where(y[:,None],np.clip(c*[1.9,1.18,.62],0,1),c)
def put(tpl,p,ax,nm,L,W,col,ej=None):
    """본 하나를 자리마다 놓는다. 돌려주는 값: 점, 면(칸 수별), 색, 잎 좌표"""
    T,F=tpl;ax=nrm(ax);nm=nrm(nm-ax*(nm*ax).sum(1)[:,None]);sd=np.cross(nm,ax);V=p[:,None]+ax[:,None]*(T[None,:,0:1]*L[:,None,None])+sd[:,None]*(T[None,:,1:2]*W[:,None,None])+nm[:,None]*(T[None,:,2:3]*W[:,None,None]*1.6)
    n,m=len(p),len(T);o=np.arange(n)[:,None]*m;fs=[]
    for k in(3,4):
        g=np.array([f for f in F if len(f)==k],int).reshape(-1,k)
        if len(g):fs.append((o[:,None]+g[None]).reshape(-1,k))
    sh=1+.10*(np.abs(T[:,1])-.4)+.06*(T[:,0]-.5);C=(col[:,None]*sh[None,:,None]).reshape(-1,3);U=np.c_[np.tile(T[:,:2],(n,1)),np.repeat(np.random.default_rng(n).random(n),m)];return V.reshape(-1,3),fs,C,U
def cat(parts):
    V,C,U,F3,F4=[],[],[],[],[];o=0
    for v,fs,c,u in parts:
        V.append(v);C.append(c);U.append(u if u.shape[1]==3 else np.c_[u,np.full(len(u),.5)])
        for f in fs:(F3 if f.shape[1]==3 else F4).append(f+o)
        o+=len(v)
    e3,e4=np.zeros((0,3),int),np.zeros((0,4),int);return np.concatenate(V),np.concatenate(F3+[e3]),np.concatenate(F4+[e4]),np.concatenate(C),np.concatenate(U)
def sticks(A,B,r0,r1,col):
    """세모 단면의 가는 가지"""
    d=nrm(B-A);u=nrm(np.cross(d,[.31,.93,.17]));v=np.cross(d,u);a=np.arange(3)*2*np.pi/3;q=u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None];V=np.concatenate([A[:,None]+q*r0,B[:,None]+q*r1],1);n=len(A);o=np.arange(n)[:,None,None]*6
    F=(o+np.array([[0,1,4,3],[1,2,5,4],[2,0,3,5]])[None]).reshape(-1,4);return V.reshape(-1,3),[F],np.repeat(col[None] if col.ndim==1 else col,n*6 if col.ndim==1 else 6,0),np.zeros((n*6,2))
def broad(wood,old_p,old_c,kind,nleaf,size,seed=1,per=9,aspect=.46,twig=.34,fresh=1.):
    """wood: 가지 점, old_p·old_c: 옛 잎의 자리와 색(수관 모양과 계절색을 그대로 잇는다)"""
    R=np.random.default_rng(seed);ns=nleaf//per;k=R.choice(len(old_p),ns,replace=ns>len(old_p));tp=old_p[k].astype(float);c0=old_c[k].astype(float);I,D=near(tp,wood);w=wood[I].astype(float);cen=old_p.mean(0);ex=np.abs(old_p-cen).max(0)+1e-6;out=nrm((tp-cen)/ex)
    a=nrm(nrm(tp-w)*.8+out*.75+R.normal(0,.28,(ns,3))+[0,0,.10]);L=twig*R.uniform(.7,1.25,ns);b=tp-a*(L*.45)[:,None];nm=nrm(np.array([0,0,1.])+out*.45+R.normal(0,.30,(ns,3)));nm=nrm(nm-a*(nm*a).sum(1)[:,None]);sd=np.cross(nm,a);tw=np.array([.075,.055,.038])
    far=D>.05
    # 잔가지는 세 단계로 갈라진다: 큰 가지 → 갈래 → 잔갈래 → 잎 달린 잔가지. 한 점에서 우산살처럼 퍼지지 않게 한다
    h1=tp[R.choice(ns,max(4,ns//70),replace=False)]-[0,0,.10];i1,_=near(h1,wood);h2=tp[R.choice(ns,max(8,ns//5),replace=False)]-[0,0,.05];i2,_=near(h2,h1);m2=(h2+h1[i2])/2-[0,0,.04]+R.normal(0,.04,h2.shape);ib,db=near(b,h2);ok=far&(db<.9)
    parts=[sticks(wood[i1].astype(float),h1,.012,.007,tw),sticks(h1[i2],m2,.0055,.0042,tw),sticks(m2,h2,.0042,.003,tw),sticks(h2[ib][ok],b[ok],.0022,.0017,tw),sticks(b,b+a*(L*.96)[:,None]-[0,0,1]*(L*.10)[:,None],.0024,.0014,tw)]
    j=np.arange(per);t=.12+.88*j/(per-1);sg=np.where(j%2,1.,-1.);sg[-1]=0;P=b[:,None]+a[:,None]*(L[:,None]*t)[...,None]-np.array([0,0,1.])*(L[:,None]*.10*t**2)[...,None];an=np.radians(R.uniform(42,66,(ns,per)))*np.abs(sg)
    ax=a[:,None]*np.cos(an)[...,None]+sd[:,None]*(np.sin(an)*sg)[...,None]+R.normal(0,.13,(ns,per,3))-[0,0,.16];N=nm[:,None]+R.normal(0,.30,(ns,per,3));s=size*R.uniform(.70,1.18,(ns,per))*(.72+.42*np.sin(np.pi*(.12+.70*t)))
    o=np.clip(np.linalg.norm((tp-cen)/ex,axis=1),0,1.2);c=c0*(.80+.30*o)[:,None];c=vary(R,P.reshape(-1,3),(c[:,None]*np.where(t>.8,1.05,1.)[None,:,None]).reshape(-1,3),hue=.6 if kind=='단풍' else 1.,seed=seed,cen=(cen,ex)).reshape(ns,per,3)*fresh
    q=lambda x:x.reshape(-1,3);parts.append(put(LEAF[kind],q(P),q(ax),q(N),s.ravel(),s.ravel()*aspect*.5*R.uniform(.88,1.12,ns*per),np.clip(q(c),0,1)));return cat(parts)
def pine(wood,old_p,old_c,nshoot,seed=1,pairs=26,ln=.10,wd=.0021,shoot=.13,fam=4,up=.75):
    """nshoot: 새순 수. fam개씩 한 잔가지에서 갈라진다. 바늘 둘이 한 묶음(20~30도 벌어짐)"""
    R=np.random.default_rng(seed);nb=nshoot//fam;k=R.choice(len(old_p),nb,replace=nb>len(old_p));tp=old_p[k].astype(float);I,D=near(tp,wood);w=wood[I].astype(float);h=tp-w;h[:,2]*=.4;h=nrm(h+R.normal(0,.05,h.shape));tw=np.array([.15,.080,.045])
    base=tp-h*.10-[0,0,.05];parts=[sticks(w,base,.010,.006,tw)]
    f=np.arange(fam);an=(f-(fam-1)/2)*np.radians(38)+R.normal(0,.22,(nb,fam));sd=nrm(np.cross(h,[0,0,1.]));a=h[:,None]*np.cos(an)[...,None]+sd[:,None]*np.sin(an)[...,None]+np.array([0,0,1.])*(up*R.uniform(.55,1.25,(nb,fam)))[...,None];a=nrm(a).reshape(-1,3);n=len(a)
    b=np.repeat(base,fam,0);Ls=shoot*R.uniform(.75,1.35,n);e=b+a*(Ls+.05)[:,None];parts.append(sticks(b,e,.0055,.0035,tw*1.15))
    u=nrm(np.cross(a,[.31,.93,.17]));v=np.cross(a,u);j=np.arange(pairs);t=(j+.5)/pairs;ph=j[None]*2.39996+R.uniform(0,6.28,(n,1));op=np.radians(62-34*t)[None]+R.normal(0,.10,(n,pairs));rad=u[:,None]*np.cos(ph)[...,None]+v[:,None]*np.sin(ph)[...,None]
    P=(e-a*Ls[:,None])[:,None]+a[:,None]*(Ls[:,None]*t)[...,None];d=a[:,None]*np.cos(op)[...,None]+rad*np.sin(op)[...,None];tg=np.cross(a[:,None],rad);l=ln*R.uniform(.82,1.15,(n,1))*R.uniform(.9,1.08,(n,pairs))*(1-.18*t)[None]
    cz=old_p[:,2].mean();ez=np.ptp(old_p[:,2])/2+1e-6;br=.78+.22*np.clip((tp[:,2]-cz)/ez,-1,1);g=np.repeat(br,fam)*R.normal(1,.09,n);c=np.array([.060,.115,.040])*g[:,None];c=c[:,None]*(.72+.55*t)[None,:,None]*R.normal(1,.07,(n,pairs,1));brn=R.random((n,pairs))<np.where(t<.18,.22,.012)[None];c=np.where(brn[...,None],np.array([.20,.105,.040]),c)
    for s in(-1,1):   # 바늘 하나 = 끝이 뾰족하고 살짝 휜 가는 띠
        x=nrm(d+tg*(s*.21)+R.normal(0,.03,d.shape));q=lambda z:z.reshape(-1,3);X,P0,LL=q(x),q(P),l.ravel()[:,None];side=nrm(np.cross(X,q(tg)+q(rad)*.3+R.normal(0,.4,X.shape)));dn=np.array([0,0,-1.])*LL*.05;A=np.stack([P0-side*wd*.5,P0+side*wd*.5,P0+X*LL*.58+side*wd*.42+dn*.3,P0+X*LL*.58-side*wd*.42+dn*.3,P0+X*LL+dn],1);m=len(A);o=np.arange(m)[:,None]*5
        parts.append((A.reshape(-1,3),[o+np.array([[0,1,2,3]]),o+np.array([[3,2,4]])],np.repeat(q(c),5,0)*np.tile(np.array([.72,.72,1.,1.,1.28]),m)[:,None],np.tile([[0,-1],[0,1],[.6,1],[.6,-1],[1,0]],(m,1)).astype(float)))
    return cat(parts)
def tube(P,r,k,col,rough=0.,R=None,flat=1.):
    """꺾은선을 관으로. col: 마디마다의 색"""
    P=np.asarray(P,float);m=len(P);r=np.broadcast_to(r,(m,)).astype(float);d=nrm(np.gradient(P,axis=0));u=np.cross(d,[.31,.93,.17]);u=nrm(u);v=np.cross(d,u);a=np.arange(k)*2*np.pi/k;w=np.repeat(r[:,None],k,1)
    if rough:s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];w=w*(1+rough*(np.abs(np.sin(a[None]*4+np.sin(s*3.1)[:,None]*1.2))-.5)+rough*.6*np.sin(s[:,None]*9+a[None]*3)+R.normal(0,rough*.22,w.shape))
    X=P[:,None]+u[:,None]*(np.cos(a)[None]*w)[...,None]+v[:,None]*(np.sin(a)[None]*w)[...,None];q=np.arange(m*k).reshape(m,k);j=np.roll(q,-1,1);F=np.stack([q[:-1],j[:-1],j[1:],q[1:]],-1).reshape(-1,4);C=np.repeat(np.broadcast_to(col,(m,3))[:,None],k,1).reshape(-1,3);return X.reshape(-1,3),[F],C,np.zeros((m*k,2))
def curve(P,n):
    P=np.asarray(P,float);t=np.arange(len(P));Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]];x=np.linspace(0,len(P)-1,n);i=np.clip(x.astype(int),0,len(P)-2);f=(x-i)[:,None];a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def pinetree(co,seed=1,shoots=330,pairs=26,ln=.095,wd=.0030):
    """옛 소나무의 줄기 고리(18점씩 8마디)와 가지(12점씩 17개) 자리를 읽어 굽은 줄기, 가지, 층, 잔가지, 바늘 뭉치로 다시 만든다"""
    R=np.random.default_rng(seed);b=co[:144].reshape(8,2,9,3).mean(2);T=np.r_[b[:,0],b[-1:,1]];br=co[144:348].reshape(17,2,6,3).mean(2);top=T[-1]
    n=90;tp=curve(T,n);h=np.linspace(0,1,n);rr=.27*(1-h)**.75*.96+.035;rr+=.10*np.exp(-h/.035);lo,hi=np.array([.105,.062,.043]),np.array([.300,.128,.068]);bc=lo+(hi-lo)*np.clip((h-.28)/.35,0,1)[:,None];WD=[tube(tp,rr,20,bc,.13,R)];PAD=[]
    for i,(s,e) in enumerate(br):
        L=np.linalg.norm(e-s);d=nrm(e-s);sd=nrm(np.cross(d,[0,0,1.]));w=R.normal(0,.10,3)*L;m1=s+(e-s)*.33+sd*w[0]-[0,0,.05*L];m2=s+(e-s)*.68+sd*w[1]+[0,0,.02*L];c=curve([s,m1,m2,e],18);WD.append(tube(c,np.linspace(.075,.024,18)*(.8+.25*min(L,2.6)/2),9,hi*.86,.16,R));r=R.uniform(.80,1.12)
        PAD+=[(e+[0,0,.04],r,d,c[-5:]),(c[10]+sd*R.uniform(-.35,.35)+[0,0,.12],r*.82,d,c[8:13])]
    PAD.append((top+[0,0,.15],.95,np.array([0,0,1.]),tp[-6:]));A=[];Bs=[];tw=np.array([.120,.066,.040])
    for cen,r,d,seg in PAD:   # 한 층: 가지에서 방사로 갈라지고, 갈래마다 새순이 위와 밖을 본다
        m=R.integers(11,15);k0=seg[R.integers(0,len(seg),m)];an=np.arange(m)*2*np.pi/m+R.normal(0,.22,m);l=r*R.uniform(.66,.98,m);per=int(round(shoots*r*r/m))
        for q in range(m):
            o=np.array([np.cos(an[q]),np.sin(an[q]),0]);p=np.array([k0[q],k0[q]*.45+(cen+o*l[q]*.45)*.55+[0,0,-.02],cen+o*l[q]+[0,0,R.uniform(-.10,.06)]]);c=curve(p,7);WD.append(tube(c,np.linspace(.014,.004,7),5,tw));t=np.sqrt(R.random(per))*.92+.08;s=np.stack([np.interp(t*6,range(7),c[:,j]) for j in range(3)],1)
            x=nrm(np.cross(o,[0,0,1.]))*(R.uniform(-1,1,per)*.30*r*(.35+.65*t))[:,None]+[0,0,1.]*(R.uniform(.0,.24,per)*(1.15-.6*t))[:,None]+o*(R.uniform(0,.14,per))[:,None];e=s+x;g=nrm(nrm(x)*.45+o*(.30+.55*t)[:,None]+[0,0,.78]+R.normal(0,.20,(per,3)));A.append(np.c_[s,e]);Bs.append(np.c_[e,g,np.clip((e[:,2]-cen[2])/.25,-1,1)[:,None]])
    A,Bs=np.concatenate(A),np.concatenate(Bs);parts=[sticks(A[:,:3]*.55+A[:,3:]*.45,A[:,3:],.0032,.0030,tw)];e,a,up=Bs[:,:3],Bs[:,3:6],Bs[:,6];return cat(WD+parts),cat(needles(R,e,a,up,pairs,ln,wd))
def needles(R,b,a,up,pairs,ln,wd,shoot=.115):
    n=len(b);Ls=shoot*R.uniform(.75,1.4,n);u=nrm(np.cross(a,[.31,.93,.17]));v=np.cross(a,u);j=np.arange(pairs);t=(j+.5)/pairs;ph=j[None]*2.39996+R.uniform(0,6.28,(n,1));op=np.radians(64-38*t)[None]+R.normal(0,.09,(n,pairs));rad=u[:,None]*np.cos(ph)[...,None]+v[:,None]*np.sin(ph)[...,None];P=b[:,None]+a[:,None]*(Ls[:,None]*(.12+.88*t))[...,None];d=a[:,None]*np.cos(op)[...,None]+rad*np.sin(op)[...,None];tg=np.cross(a[:,None],rad);l=ln*R.uniform(.80,1.15,(n,1))*R.uniform(.9,1.08,(n,pairs))*(1-.15*t)[None]
    g=(.82+.20*up)*R.normal(1,.09,n);c=np.array([.052,.112,.036])*g[:,None];c=c[:,None]*(.66+.62*t)[None,:,None]*R.normal(1,.07,(n,pairs,1));c=vary(R,b,g[:,None]*np.array([.052,.112,.036]),K=.7,yel=0.)[:,None]*(.66+.62*t)[None,:,None]*R.normal(1,.05,(n,pairs,1));brn=R.random((n,pairs))<np.where(t<.16,.20,.010)[None];c=np.where(brn[...,None],np.array([.20,.105,.040]),c);out=[sticks(b,b+a*Ls[:,None],.0042,.0032,np.array([.17,.095,.045]))];q=lambda z:z.reshape(-1,3)
    for s in(-1,1):   # 바늘 하나 = 끝이 뾰족하고 살짝 휜 가는 띠. 둘이 한 묶음
        X,P0,LL=q(nrm(d+tg*(s*.20)+R.normal(0,.03,d.shape))),q(P),l.ravel()[:,None];side=nrm(np.cross(X,R.normal(0,1,X.shape)));dn=np.array([0,0,-1.])*LL*.06;V=np.stack([P0-side*wd*.5,P0+side*wd*.5,P0+X*LL+dn],1);m=len(V);o=np.arange(m)[:,None]*3
        out.append((V.reshape(-1,3),[o+np.array([[0,1,2]])],np.repeat(q(c),3,0)*np.tile(np.array([.78,.78,1.30]),m)[:,None],np.tile([[0,-1],[0,1],[1,0]],(m,1)).astype(float)))
    return out
def palm():   # 단풍잎: 다섯 갈래로 깊게 갈라진 손바닥 모양
    a=np.radians([-128,-98,-72,-50,-34,-17,0,17,34,50,72,98,128]);r=np.array([.50,.26,.82,.34,.93,.40,1.,.40,.93,.34,.82,.26,.50]);V=np.array([(.22,0,0)]+[(.22+q*.78*np.cos(t),q*.92*np.sin(t),0) for t,q in zip(a,r)],float);V[:,2]=.14*np.abs(V[:,1])-.16*np.clip(V[:,0],0,1)**2;return V,[(0,i+1,i) for i in range(1,13)]+[(0,1,13)]
LEAF['단풍']=palm()
def refit(co,lt,lv,c,leaf,kind,grow=1.,aspect=None,seed=1):
    """옛 네모 잎 하나마다 잎 본 하나를 같은 자리·방향·크기로 놓는다(버들, 담쟁이, 떨어진 잎). leaf: 잎 면의 표시"""
    R=np.random.default_rng(seed);st=np.r_[0,np.cumsum(lt)[:-1]][leaf&(lt==4)];q=lv[st[:,None]+np.arange(4)];P=co[q].astype(float);d1,d2=P[:,2]-P[:,0],P[:,3]-P[:,1];s1=np.linalg.norm(d1,axis=1)>=np.linalg.norm(d2,axis=1);ax=np.where(s1[:,None],d1,d2);b=np.where(s1[:,None],P[:,0],P[:,1]);o=np.where(s1[:,None],d2,d1);L=np.linalg.norm(ax,axis=1)*grow;nm=np.cross(ax,o)+1e-7;W=np.linalg.norm(o,axis=1)*.5*grow if aspect is None else L*aspect*.5
    nm=nrm(nm);nm*=np.where(nm[:,2:]<0,-1,1);n=len(L);return cat([put(LEAF[kind],b,ax,nm+R.normal(0,.18,(n,3)),L*R.uniform(.85,1.15,n),W*R.uniform(.85,1.15,n),vary(R,b,c[q].mean(1),K=.8,seed=seed))])
