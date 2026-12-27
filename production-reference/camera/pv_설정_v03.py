"""경복궁 산책 PV v03(아리랑, 96컷) 설정. 카메라 움직임, 밝기, 색은 여기서 고친다.
컷 시각·하루 시각·구도는 pv_편집예시_v02_컷표.py, 확정한 컷 프레임은 pv_v03_컷시각.json, 바탕 컷의 카메라는 pv_설정_v02.py에 있다."""
import json,math,pathlib
import pv_설정_v02 as B
from pv_설정_v02 import *
import pv_편집예시_v02_컷표 as T
D_=pathlib.Path(__file__).resolve().parent;PLAN=json.load(open(D_/'pv_v03_컷시각.json'));END=PLAN['end']
CUTS=[dict(id=c['id'],base=c['base'],hr=c['hr'],tr=c['tr'],mv=c['mv'],f0=c['f'],n=(PLAN['cuts'][i+1]['f'] if i+1<len(PLAN['cuts']) else END)-c['f']) for i,c in enumerate(PLAN['cuts'])]
# ── 카메라 움직임 ──
# 컷 안에서는 등속이고 흔들림이 없다. 값은 1초에 움직이는 양이다
#   안: 대상까지 거리가 줄어드는 비율(+ 다가감, - 물러남)   옆·위: 화면 폭의 몇 배(+ 오른쪽, 위)   돎: 대상을 가운데 두고 도는 각도(+ 오른쪽으로)
# 적지 않은 컷은 컷표의 in/out/L/R/U/D와 길이로 정한다. 짧은 컷일수록 빠르다
def 빠르기(s):return (.24,.19) if s<.6 else (.14,.12) if s<1.3 else (.08,.07) if s<2.2 else (.045,.04)   # (안, 옆)
움직임={
 '01':dict(길=((0,-300,136),(0,-246,122)),고개=(0,-9)),            # 드론: 앞으로 내려간다
 '02':dict(길=((0,-74,1.9),(0,-68.5,3.2)),고개=(0,4)),              # 돌리와 크레인: 앞으로 가며 오른다
 '05':dict(길=((0,-8.9,1.7),(0,-7.4,1.7)),고개=(0,38),고개끝=(0,8),눕힘=1),   # 천장의 주작에서 문밖 흥례문으로
 '06':dict(원=(0,112,43,-15,-7,7.6),고개=(0,-.6)),                  # 정면 왼쪽에서 가운데로 돈다
 '09':dict(길=((0,208.5,4.4),(0,215,4.4)),고개=(0,4.6)),            # 가운데 길을 따라 앞으로
 '15':dict(길=((-10.6,257,3.6),(-8.3,257,3.6)),고개=(0,11.5)),       # 처마를 따라 옆으로
 '17':dict(길=((-52.2,222.4,1.7),(-52.2,227.6,1.7)),고개=(0,3)),     # 기둥 사이로 앞으로
 '19':dict(길=((-95,357.5,1.4),(-95,363,5.4)),고개=(0,5)),            # 물 위에서 위로
 '37':dict(길=((146.4,321,3.0),(146.7,325.4,3.0)),고개=(5.3,0)),    # 숲길 위로 낮게 앞으로
 '48':dict(길=((0,209,1.7),(0,213.5,5.0)),고개=(0,6)),              # 앞으로 가며 오른다
 '03':dict(옆=.06,돎=3),'11':dict(돎=5),'12':dict(돎=-5),'14':dict(돎=2.4),'13':dict(안=.07,돎=3),'07b':dict(돎=-5),
 '25':dict(안=.17),'20_안':dict(옆=.19,거리=9),'17_낮게':dict(안=.24,거리=14),
 '47':dict(안=.02,옆=.012),'35_가까이':dict(옆=-.19,거리=10),
 '16':dict(옆=.055),'22':dict(돎=4),'26':dict(돎=7,안=.05),
}
# ── 하루의 빛 ──
def 섞기(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*t
def interp(h,X,Y):
    if h<=X[0]:return Y[0]
    for a,b,p,q in zip(X,X[1:],Y,Y[1:]):
        if h<=b:return 섞기(p,q,(h-a)/(b-a))
    return Y[-1]
def 빛(h,TIME):   # 그 시각의 해·하늘·등불 값
    d=[(k,{**TIME[b],**(NIGHT if b=='저녁' else {}),**v}) for k,b,v in T.빛];r={k:interp(h,[x[0] for x in d],[x[1][k] for x in d]) for k in d[0][1]};r['pt']=0. if r['pt']<.12 else r['pt'];return r
def 비율(h):   # 아침, 점심, 노을, 저녁 하늘과 색보정을 섞는 비율
    w=[round(v*12)/12 for v in interp(h,[s[0] for s in T.하늘],[s[1] for s in T.하늘])];return [v/sum(w) for v in w]
def 고른값(h,F):
    q=[F[k] for k in('아침','점심','노을','저녁')];w=interp(h,[s[0] for s in T.하늘],[s[1] for s in T.하늘])
    f=lambda v:tuple(sum(a*x[i] for a,x in zip(w,v)) for i in range(len(v[0]))) if isinstance(v[0],tuple) else sum(a*x for a,x in zip(w,v));return {k:f([x[k] for x in q]) for k in q[0]} if isinstance(q[0],dict) else f(q)
# ── 컷 만들기 ──
BASE={s[0]:s for s in B.SHOTS};SHOTS=[]
구도={c[1]:(c[4],c[5]) for c in T.컷}
for c in CUTS:
    k,b=c['id'],c['base']
    if k=='-':continue
    s=list(BASE[b]);ex={a:v for a,v in s[9].items() if a not in('mix','hold','swing','ramp','mid')};dev,lens=구도[k];s[0],s[2]=k,float(c['hr']);sec=c['n']/FPS
    if lens:s[4]=(lens,lens)
    if dev=='현판':ex.update(path=((0,214,4.4),(0,214,4.4)),yp=(0,11.3),level=0);s[4]=(80,80);s[5]=5.6
    elif dev=='천장':ex.pop('yp2',None);ex.update(path=((0,-4.2,1.6),(0,-4.2,1.6)),yp=(0,51),level=0);s[4]=(16,16)
    elif dev=='뒤로':ex.pop('path',None);ex.update(pull=T.뒤로,ramp=T.뒤로['ramp']);s[4]=(30,30)
    elif dev:ex['dev']=dev
    m=움직임.get(k)
    if m and ('길' in m or '원' in m):
        for a,z in(('길','path'),('원','arc'),('고개','yp'),('고개끝','yp2')):
            if a in m:ex[z]=m[a]
        if '고개끝' not in m:ex.pop('yp2',None)
        if '원' in m:ex.pop('path',None)
        if '눕힘' in m:ex['level']=0
    elif dev!='뒤로':
        a,o=빠르기(sec);z=c['mv'];m=m or {'in':dict(안=a),'out':dict(안=-a),'L':dict(옆=-o),'R':dict(옆=o),'U':dict(위=o),'D':dict(위=-o)}[z];ex['go']={q:v*sec for q,v in m.items() if q!='거리'}
        if '거리' in m:ex['거리']=m['거리']
    if k in T.밝기:ex['expo']=T.밝기[k]
    s[8]=None;s[9]=ex;SHOTS.append(tuple(s))
SEC={c['id']:c for c in CUTS}
QUAL=lambda h:(128,.02) if h>=19 else (64,.03)   # (최대 샘플, 멈추는 노이즈 기준)
잔상=lambda k:SEC[k]['n']/FPS<1.3 or k in('01','02','49')   # 카메라 움직임 잔상(셔터 180도)은 빠른 컷에만 넣는다. 한 장에 3초쯤 더 든다
EXR=True
GRAIN=.0055   # 필름 입자. 완성본 v02는 .011, v03은 그 절반(12/26 사용자 결정). 0이면 입자 없음. 후반(pv_후반_v03.py)만 다시 돌리면 된다
