"""실제 배치 정리: 중심축 전각으로 축을 다시 맞추고, 건물 외곽선을 (중심, 폭, 깊이, 각도)로 바꾼다. blender 없이도 돈다."""
from real_data import load,elev
import math
AXIS=['170199428','279958876','1583598361','170199423','170199477','279961704']
o,inv0,az0=load()
def bb(p):
    x,y=zip(*p);return (min(x)+max(x))/2,(min(y)+max(y))/2
C=dict((i,bb(p)) for i,t,p in o if i in AXIS)
ys=[c[1] for c in C.values()];xs=[c[0] for c in C.values()];my=sum(ys)/6;mx=sum(xs)/6
k=sum((y-my)*(x-mx) for x,y in zip(xs,ys))/sum((y-my)**2 for y in ys);b=math.atan(k)   # 축의 남은 기울기
GX=mx-k*my
def F(p): x,y=p[0]-GX,p[1];return x*math.cos(b)-y*math.sin(b),x*math.sin(b)+y*math.cos(b)
def inv(x,y): X=x*math.cos(b)+y*math.sin(b)+GX;Y=-x*math.sin(b)+y*math.cos(b);return inv0(X,Y)
AZ=az0+math.degrees(b)
W=[(i,t,[F(q) for q in p]) if i[0]!='r' else (i,t,[(r,[F(q) for q in s]) for r,s in p]) for i,t,p in o]
def obb(p):
    """최소 면적 사각형: 중심, 폭(x쪽), 깊이, 각도(-45~45도)"""
    best=None
    for (x0,y0),(x1,y1) in zip(p,p[1:]):
        if math.hypot(x1-x0,y1-y0)<1.5:continue
        a=math.atan2(y1-y0,x1-x0);c,s=math.cos(a),math.sin(a);u=[x*c+y*s for x,y in p];v=[-x*s+y*c for x,y in p]
        w,d=max(u)-min(u),max(v)-min(v)
        if best is None or w*d<best[0]:
            cu,cv=(max(u)+min(u))/2,(max(v)+min(v))/2;best=(w*d,cu*c-cv*s,cu*s+cv*c,w,d,a)
    if best is None:return None
    _,x,y,w,d,a=best;a=math.degrees(a)
    while a>45:a-=90;w,d=d,w
    while a<-45:a+=90;w,d=d,w
    return x,y,w,d,a
def area(p): return abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1])))/2
def inside(p,x,y):
    r=False
    for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1]):
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0:r=not r
    return r
_P=[(-210,6),(-197,-1.5),(-24,-1),(24,2),(180,19),(217,71),(212,234),(209,462),(230,462),(252,581),(248,707),(238,755),(220,791),(175,827),(-55,857),(-110,851),(-167,836),(-281,796),(-295,796),(-295,770),(-311,760),(-302,657),(-291,521),(-265,310),(-251,230),(-230,110)]
PAL=[F(p) for p in _P]
if __name__=='__main__':
    print('궁 축 방위(진북 기준 동쪽)',round(AZ,2),'도, 외곽선 축 보정',round(math.degrees(b),2))
    for i,t,p in W:
        if i[0]=='r':
            if t.get('name') and t.get('building') or t.get('natural'):print(i,t.get('name'),[(r,[round(v,1) for v in obb(q)]) for r,q in p if len(q)>3])
            continue
        if t.get('building') and t.get('name'):
            q=obb(p)
            if q and inside(PAL,q[0],q[1]) or i=='170199440':print(i,t['name'],[round(v,1) for v in q],'채움',round(area(p)/(q[2]*q[3]),2))
