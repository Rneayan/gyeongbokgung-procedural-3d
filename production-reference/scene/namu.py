"""v17 나무: 가지가 빈 곳을 찾아 자라는 방식(공간 채우기)으로 큰 나무를 만들고, 잎은 가운데가 접힌 잎 모양으로 단다.
느티·회화·은행의 자리와 이름은 v09 그대로 두고 메시만 바꾼다. 나무마다의 모양은 연출이다."""
import math
import numpy as np
from lib import rgb as _rgb
import nature as Na
tau=2*math.pi
rgb=lambda h:np.array(_rgb(h)[:3],float)
def grow(R,lobes,trunk,n=1100,D=.27,di=2.6,dk=.62,it=170,up=.10):
    """lobes: (중심xyz, 반지름xyz) 목록. trunk: 줄기 꺾은선. 돌려주는 값은 마디 좌표와 부모 번호"""
    L=np.array(lobes,float);w=np.prod(L[:,3:],1)**.7;k=R.choice(len(L),n,p=w/w.sum());d=R.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None]
    A=L[k,:3]+d*(R.random(n)**.42)[:,None]*L[k,3:];A=A[A[:,2]>L[k,2].min()-L[:,5].max()*.75]
    T=np.array(trunk,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T,axis=0),axis=1))];t=np.arange(0,s[-1],D);P=[np.array([np.interp(q,s,T[:,i]) for i in range(3)]) for q in t];par=[-1]+list(range(len(P)-1))
    P=np.array(P);par=list(par);tr=len(P);near=np.zeros(len(A),int);dist=np.full(len(A),1e9)
    def upd(a,b):
        nonlocal near,dist
        q=np.linalg.norm(A[:,None]-P[None,a:b],axis=2);j=q.argmin(1);m=q[np.arange(len(A)),j];c=m<dist;dist=np.where(c,m,dist);near=np.where(c,j+a,near)
    upd(tr//2,tr)
    for _ in range(it):
        g=dist>dk;A,dist,near=A[g],dist[g],near[g]
        if len(A)<12:break
        a=dist<max(di,dist.min()*1.05);ids=np.unique(near[a]);v=A[a]-P[near[a]];v/=np.linalg.norm(v,axis=1)[:,None];S=np.zeros((len(P),3));np.add.at(S,near[a],v);v=S[ids]+[0,0,up]+R.normal(0,.16,(len(ids),3));v/=np.linalg.norm(v,axis=1)[:,None]+1e-9
        q=P[ids]+v*D;ok=np.array([np.min(np.linalg.norm(P-x,axis=1))>D*.45 for x in q])
        if not ok.any():break
        o=len(P);P=np.r_[P,q[ok]];par+=list(ids[ok]);upd(o,len(P))
    return P,np.array(par),tr
def radii(P,par,r0,rt,e=2.35):
    n=len(P);s=np.zeros(n);ch=np.bincount(par[par>=0],minlength=n)
    for i in range(n-1,-1,-1):
        if ch[i]==0:s[i]=r0**e
        if par[i]>=0:s[par[i]]+=s[i]
    r=s**(1/e);return r*(1+(rt/r[0]-1)*np.clip((r-r0)/(r[0]-r0),0,1)**.8),ch
def limbs(P,par,r,R,tr,bark,flare=1.):
    """이어진 가지를 하나씩 관으로 만든다. 굵은 줄기에는 세로 골과 뿌리목을 준다"""
    n=len(P);best=np.full(n,-1)
    for i in range(1,n):
        p=par[i]
        if best[p]<0 or r[i]>r[best[p]]:best[p]=i
    st=[0]+[i for i in range(1,n) if best[par[i]]!=i];V=[];F=[];C=[];o=0;b0,b1=(rgb(c) for c in bark)
    for a in st:
        c=[] if a==0 else [par[a]];i=a
        while i>=0:c.append(i);i=best[i]
        if len(c)<2:continue
        q=P[c].copy();w=r[c].copy()
        if a:w[0]=min(w[0]*.8,w[1]*1.25)
        for _ in range(2):q[1:-1]=.5*q[1:-1]+.25*(q[2:]+q[:-2])
        w[-1]*=.45;big=w[0]>.13;m=(len(c)-1)*(4 if big else 1)+1;t=np.linspace(0,len(c)-1,m);q=np.stack([np.interp(t,range(len(c)),q[:,k]) for k in range(3)],1);w=np.interp(t,range(len(c)),w)
        d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;u=np.cross(d,[.31,.93,.17]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(d,u);k=36 if w[0]>.25 else 16 if big else 7 if w[0]>.04 else 4
        an=np.arange(k)*tau/k;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];W=np.repeat(w[:,None],k,1);dk=np.zeros_like(W)
        if big:
            tw=an[None]+s[:,None]*.22+a;rg=np.abs(np.sin(tw*3.5+.8*np.sin(s[:,None]*1.3)))**.6*.6+np.abs(np.sin(tw*8+1.7*np.sin(s[:,None]*2.1+a)))**.7*.4;W=W*(.84+.26*rg);dk=1.25*(1-rg)
            if a==0:f=np.exp(-s/.42)[:,None]*flare;W=W*(1+f*(.45+.75*np.clip(np.cos(an*5+1.1*np.sin(an*2)),0,1)**1.4))
            if a==0:W=W*(1+.14*np.exp(-((s[:,None]-1.5)/.28)**2)*np.clip(np.cos(an-2),0,1)**3)
        X=q[:,None]+u[:,None]*(np.cos(an)[None]*W)[...,None]+v[:,None]*(np.sin(an)[None]*W)[...,None];g=np.arange(m*k).reshape(m,k);j=np.roll(g,-1,1)
        F.append(np.stack([g[:-1],j[:-1],j[1:],g[1:]],-1).reshape(-1,4)+o);V.append(X.reshape(-1,3));h=np.clip(.62-.55*dk+.16*np.sin(s*2.3+a)[:,None]+R.normal(0,.05,W.shape),0,1)[...,None];cc=b0*(1-h)+b1*h
        if a==0:ms=np.clip(1-s/1.3,0,1)[:,None]*np.clip(np.cos(an-1.2)*.9+.15,0,1);cc=cc*(1-.6*ms[...,None])+rgb('5f7a3a')*.6*ms[...,None]
        C.append(cc.reshape(-1,3));o+=m*k
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
def foliage(P,par,r,ch,R,n,size,lo,hi,thin=.030,spread=.34,aspect=.44,droop=.25,pal=None):
    """가는 가지 둘레에 잎을 단다. 잎 하나는 가운데 잎맥에서 접힌 네모 둘"""
    lo,hi=(rgb(lo),rgb(hi)) if pal is None else pal;mi=(lo+hi)/2;t=np.where(r<thin)[0];cen=P[t].mean(0);ex=np.abs(P[t]-cen).max(0)
    k=t[R.integers(0,len(t),n)];p=P[k]+R.normal(0,1,(n,3))*[spread,spread,spread*.72];o=(p-cen)/ex;ol=np.linalg.norm(o,axis=1)
    b=P[k]-P[np.maximum(par[k],0)];b/=np.linalg.norm(b,axis=1)[:,None]+1e-9
    ax=b*.6+o/(ol[:,None]+1e-6)*.7+R.normal(0,.55,(n,3))-[0,0,droop];ax/=np.linalg.norm(ax,axis=1)[:,None];nm=np.array([0,0,1.])+o*.55+R.normal(0,.42,(n,3));nm-=ax*(nm*ax).sum(1)[:,None];nm/=np.linalg.norm(nm,axis=1)[:,None]+1e-9;sd=np.cross(ax,nm)
    s=(size*R.uniform(.62,1.3,n))[:,None];w=s*aspect*R.uniform(.8,1.15,n)[:,None];f=R.uniform(.10,.36,n)[:,None]*w
    A,B=p-ax*s*.5,p+ax*s*.62-nm*s*.16;l=lambda e,a,q:p+ax*s*a+sd*w*e*q+nm*f
    V=np.stack([A,l(-1,-.18,.48),l(-1,.22,.40),B,l(1,.22,.40),l(1,-.18,.48)],1).reshape(-1,3);g=np.arange(n)[:,None]*6;F=np.concatenate([g+[0,1,2,3],g+[0,3,4,5]])
    h=np.clip((p[:,2]-cen[2])/ex[2]*.5+.5,0,1);c1=R.normal(0,.16,len(P))[k];q=np.clip(.06+.42*h+.34*np.clip(ol,0,1.1)**2+c1+R.normal(0,.13,n),0,1)[:,None]
    C=np.where(q<.5,lo+(mi-lo)*q*2,mi+(hi-mi)*(q*2-1));e=np.array([.90,.98,1.02,1.10,1.02,.98]);return V,F,(C[:,None]*e[None,:,None]).reshape(-1,3)
SPEC={   # 이름: (줄기 높이, 줄기 굵기, 수관 폭, 수관 높이, 덩어리 수, 잎 수, 잎 크기, 어두운 잎, 밝은 잎, 납작함)
 '큰 느티 0':(1.9,.36,5.6,3.9,12,72000,.125,'355a2a','a3c05c',11),'큰 느티 1':(2.2,.40,6.0,4.1,14,76000,.125,'385c2b','9bba58',23),
 '큰 회화 5':(2.4,.31,4.7,4.0,11,64000,.115,'3a6030','abc46a',35),'큰 은행 8':(2.6,.30,3.5,4.9,11,60000,.115,'44682a','b9cb5e',47)}
def tree(key,pal=None):
    H,rt,W,Hc,m,n,sz,lo,hi,seed=SPEC[key];R=np.random.default_rng(1700+seed);cz=H+Hc*.92;L=[(0,0,cz-.2,W*.52,W*.52,Hc*.60)]
    for i in range(m):   # 크기가 다른 덩어리를 어긋나게 둘러 구름 같은 윤곽을 만든다
        a=i*2.399+R.uniform(-.35,.35);q=(i+.6)/m;z=cz+Hc*(.92*(q-.42)+R.uniform(-.10,.10));w=W*(.80*math.sqrt(max(.04,1-(1.30*q-.38)**2)));k=R.uniform(.27,.42)*W*(1.05-.35*q);L.append((math.cos(a)*w,math.sin(a)*w,z,k,k,k*R.uniform(.52,.68)))
    b=R.uniform(-.35,.35,2);T=[(0,0,-.25),(0,0,.0),(b[0]*.5,b[1]*.5,H*.45),(b[0]*-.2,b[1]*.9,H)]
    P,par,tr=grow(R,L,T,n=1250);r,ch=radii(P,par,.011,rt);bv,bf,bc=limbs(P,par,r,R,tr,('4a3a2e','a08a72'));lv,lf,lc=foliage(P,par,r,ch,R,n,sz,lo,hi,pal=pal)
    return (bv,bf,bc),(lv,lf,lc)
def rebuild():
    """v09 원형 이름을 그대로 두고 메시 안의 내용만 새 나무로 바꾼다"""
    import bpy;out=[]
    for k in SPEC:
        o=bpy.data.objects.get(k);old=o.data if o else bpy.data.meshes.get(k)
        if not old:print('없음',k);continue
        z0=old.vertices and max(v.co.z for v in old.vertices);(bv,bf,bc),(lv,lf,lc)=tree(k);s=z0/max(lv[:,2].max(),.1);nb=len(bv);V=np.r_[bv,lv]*[1.0,1.0,1.0]*min(max(s,.86),1.18)
        t=Na.fast(k+' 새',V,np.r_[bf,lf+nb],np.r_[bc,lc],'Leaf','나무 원형');me=t.data;me.materials.append(bpy.data.materials['나뭇잎']);mi=np.r_[np.zeros(len(bf),'i'),np.ones(len(lf),'i')];me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',mi==0);me.update()
        nm=old.name;old.name=nm+' 옛';old.user_remap(me);me.name=nm;bpy.data.objects.remove(t);me.use_fake_user=True;out.append((k,len(bf),len(lf),round(float(V[:,2].max()),1),round(float(np.ptp(V[:,0])),1)))
    g=bpy.data.collections.get('원형 활엽');m=0   # 궁 안의 젊은 활엽수
    for j,o in enumerate(list(g.objects) if g else []):
        old=o.data;co=np.empty(len(old.vertices)*3,'f');old.vertices.foreach_get('co',co);co=co.reshape(-1,3);z0=co[:,2].max();w0=np.ptp(co[:,0])/2;kind=('느티','회화','은행')[j%3]
        c=np.empty(len(old.vertices)*4,'f');at=old.color_attributes.get('Pigment');pk=None
        if at and at.domain=='POINT' and len(at.data)==len(old.vertices):at.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];q=c[co[:,2]>z0*.6];pk=np.quantile(q,[.12,.92],axis=0)
        SPEC['_']=(z0*.27,z0*.030+.02,w0*.98,z0*.37,8,24000,.105,'2c4a24','8fae52',60+j)
        (bv,bf,bc),(lv,lf,lc)=tree('_',pk);nb=len(bv);V=np.r_[bv,lv]*(z0/lv[:,2].max());t=Na.fast('젊은 활엽 새',V,np.r_[bf,lf+nb],np.r_[bc,lc],'Leaf','나무 원형');me=t.data;me.materials.append(bpy.data.materials['나뭇잎']);mi=np.r_[np.zeros(len(bf),'i'),np.ones(len(lf),'i')];me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',mi==0);me.update()
        nm=old.name;old.name=nm+' 옛';old.user_remap(me);me.name=nm;bpy.data.objects.remove(t);me.use_fake_user=True;m+=1
    SPEC.pop('_',None);print('새 큰 나무',out,'젊은 활엽수 원형',m)
