"""v13 꽃 피는 떨기나무와 풀. 도깨비 영상처럼 화면 앞과 돌계단 가장자리를 채운다. 종류는 아미산에 심는 철쭉·진달래·모란 무리를 본떴고 자리는 연출이다."""
import bpy,math,random
import numpy as np
from math import tau
from lib import rgb
import nature as N
RG=np.random.default_rng(1307);KINDS={'철쭉':('d8327e','ff8fc0',300,.060,'2f5a28','86ad4a'),'진달래':('e0609f','ffc4dc',260,.055,'3c6a2e','9aba58'),'영산홍':('d23a2a','ff8a5c',300,.055,'2c5426','7fa646'),'모란':('c22f5f','ffd0dc',46,.150,'2a5a33','6fa055'),'들꽃':('f0b429','fff0a0',120,.034,'4f7a30','a4bf5a')}
def proto(k,i):
    n=f'원형 {k} {i}';o=bpy.data.objects.get(n)
    if o:return o.data
    c0,c1,nf,sz,lo,hi=KINDS[k];low=k=='들꽃';m=5 if low else 8;P=RG.uniform(-.52,.52,(m,3))*[1,1,.42]+[0,0,.22 if low else .52];r=RG.uniform(.20,.32,m) if low else RG.uniform(.36,.54,m)
    v,f,c=N.leaves(P,r,700 if low else 1500,.055 if low else .068,lo,hi,.9);j=RG.integers(0,m,nf);d=RG.normal(size=(nf,3));d[:,2]=np.abs(d[:,2])*.9+.15;d/=np.linalg.norm(d,axis=1)[:,None];p=P[j]+d*r[j][:,None]*np.array([1,1,.9])*1.03
    a=np.cross(d,RG.normal(size=(nf,3)));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(d,a);s=sz*RG.uniform(.75,1.3,nf);V=[];C=[]
    g=RG.random(nf)[:,None];base=np.array(rgb(c0))*(1-g)+np.array(rgb(c1))*g;dark=np.array(rgb(c0))*.62;big=k=='모란';Z=np.random.default_rng(77)
    LY=((6,1.08,.10,.50,.62),(6,.86,.52,.48,.60),(5,.60,.92,.42,.52),(4,.36,1.05,.30,.34)) if big else ((5,1.10,.30,.40,.30),)   # (장수, 길이, 세움, 너비, 끝 너비)
    sg=np.array([0,.34,.72,1.]) if big else np.array([0,.55,1.]);nr=len(sg)
    for q,(np_,ln,up,wd,we) in enumerate(LY):   # 꽃잎 한 장은 가운데가 오목한 둥근 판
        for t in range(np_):
            w=tau*(t+.5*(q%2)+.2*q)/np_;u=a*math.cos(w)+b*math.sin(w);e=-a*math.sin(w)+b*math.cos(w);S=s[:,None];rr=[]
            for si,x in enumerate(sg):
                wi=np.interp(x,[0,.55,.85,1],[.12,wd*1.15,wd*1.1,we*(.75 if big else .5)])
                for h in(-1,0,1):
                    lift=up*x+(.16*x if h else 0)+(.10*x*(1-x))-(.30*x**3*(1-up) if big else .22*x**3);j_=Z.normal(0,.045*x if big else .02*x,(nf,1));rr.append(p+u*S*ln*(x*(1-.10*abs(h)*(x>.9)))+e*S*ln*wi*h+d*S*(lift+j_))
            R_=np.stack(rr,1);col_=np.stack([(dark*(1-m)+base*m)*(1.08 if h==0 else .98)*(1-.06*q) for x in sg for h in(-1,0,1) for m in(min(1,.25+1.1*x),)],1)
            for y in range(nr-1):
                for h in range(2):ix=[y*3+h,(y+1)*3+h,(y+1)*3+h+1,y*3+h+1];V.append(R_[:,ix]);C.append(col_[:,ix])
    for t in range(6 if big else 3):   # 꽃술
        w=tau*t/(6 if big else 3);u=a*math.cos(w)+b*math.sin(w);e=-a*math.sin(w)+b*math.cos(w);S=s[:,None]*(.20 if big else .17);z0=.30 if big else .16;o_=p+d*s[:,None]*z0;V.append(np.stack([o_+d*S*.8,o_+u*S-e*S*.55,o_+u*S*1.15,o_+u*S+e*S*.55],1));y_=np.array(rgb('f2c23c'));C.append(np.broadcast_to(np.stack([y_*1.1,y_*.82,y_*.9,y_*.82])[None],(nf,4,3)).copy())
    V=np.concatenate(V).reshape(-1,3);C=np.concatenate(C).reshape(-1,3);F=np.arange(len(V)).reshape(-1,4)+len(v);o=N.fast(n,np.concatenate([v,V]),np.concatenate([f,F]),np.concatenate([c,C]),'나뭇잎','원형 꽃');g=bpy.data.collections['원형 꽃'];g.use_fake_user=True
    for q in [bpy.context.scene.collection]+list(bpy.data.collections):
        if g.name in q.children:q.children.unlink(g)
    return o.data
def bush(k,x,y,z,s,coll,R=random):
    o=bpy.data.objects.new('꽃 '+k,proto(k,R.randrange(3)));o.location=(x,y,z);t=s*R.uniform(.9,1.1);o.scale=(t,t*R.uniform(.9,1.1),s*R.uniform(.82,1.05));o.rotation_euler[2]=R.uniform(0,tau);N.coll(coll).objects.link(o);return o
def green(x,y,z,s,coll,R=random):
    sh=list(bpy.data.collections['원형 떨기'].objects);o=bpy.data.objects.new('꽃밭 떨기',sh[R.randrange(len(sh))].data);o.location=(x,y,z);o.scale=(s,s,s*.8);o.rotation_euler[2]=R.uniform(0,tau);N.coll(coll).objects.link(o);return o
