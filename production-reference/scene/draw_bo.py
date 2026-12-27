"""행각 들보의 머리초 그림을 그린다(v14: 구름머리 꽃과 물결 띠). 국가유산청 경복궁 이미지에서 본 구성을 굵고 단순하게 새로 그린 것으로, 실측 문양이 아니다.
왼쪽 0~HEAD가 기둥 쪽 끝머리, 나머지가 가운데 뇌록 바탕. 실행: python3 draw_bo.py"""
from PIL import Image,ImageDraw
import math,pathlib
HEAD=.40   # haenggak.py도 이 비율을 쓴다
K=2;W,H=2048*K,512*K;X=int(W*HEAD);BG='#2f8a6c';im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);sin,cos,pi=math.sin,math.cos,math.pi
WH,BK,RD,OR,LO,YE='#f6efdd','#1a2024','#c5371f','#e9713a','#f6b98c','#efb73e';NV,BL,LB='#1d3f7a','#2f72b8','#93c3e6';DG,GR,LG='#12493f','#2b9474','#93d3ad'
def poly(p,c):d.polygon([(float(a),float(b)) for a,b in p],fill=c)
def disc(x,y,r,c,ry=None):ry=ry or r;d.ellipse([x-r,y-ry,x+r,y+ry],fill=c)
# 물결 띠: 안쪽이 볼록한 둥근 물결. 바깥부터 덮어 그린다
def wave(r,amp):return [(r-amp*1.7*abs(2*t-1)**2.6+amp*.34*cos(2*pi*3*t),H*t) for t in(i/160 for i in range(161))]
r=X*.985;amp=X*.075
for c,w in((BK,.016),(LG,.036),(GR,.036),(DG,.020),(WH,.012),(LB,.030),(BL,.032),(NV,.020),(WH,.012),(LO,.028),(OR,.032),(RD,.022),(WH,.012)):
    poly([(0,0)]+wave(r,amp)+[(0,H)],c);r-=X*w
# 꽃자리: 먹줄과 초록 테를 두른 둥근 바탕
for c,w in((BK,.014),(LG,.022),(GR,.030)):poly([(0,0)]+wave(r,amp)+[(0,H)],c);r-=X*w
poly([(0,0)]+wave(r,amp)+[(0,H)],DG)
cx,cy=H*.15,H*.5
def fan(a,D,R,cs):
    """세 볼록 꽃잎: 밑이 좁고 끝이 구름처럼 둥글다"""
    ux,uy=cos(a),sin(a);P=lambda t,v:(cx+(ux*t-uy*v)*1.36,cy+uy*t+ux*v)
    for c,k in cs:
        g=R*(1-k);poly([P(D-R*1.75+g*1.6,0),P(D-R*.1,-R*.98*k),P(D+R*.5*k,0),P(D-R*.1,R*.98*k)],c)
        for t,v,q in((D-R*.12,-R*.52,.52),(D-R*.12,R*.52,.52),(D+R*.34,0,.60)):
            x,y=P(t,v);disc(x,y,max(1,R*q-g*.62)*1.2,c,max(1,R*q-g*.62))
BLU=((WH,1.),(NV,.86),(BL,.72),(LB,.38));ORA=((WH,1.),(RD,.84),(OR,.68),(LO,.34))
for a in(-1.36,1.36,-.68,.68,0):fan(a,H*.375,H*.135,BLU)
for a in(-1.02,1.02,-.34,.34):fan(a,H*.225,H*.088,ORA)
for r_,c in((.118,WH),(.103,DG),(.088,YE),(.050,WH),(.038,RD)):disc(cx+H*.01,cy,H*r_,c)
# 기둥 쪽 곧은 띠
x=0
for c,w in((DG,.030),(WH,.012),(RD,.024),(WH,.012)):d.rectangle([x,0,x+w*X,H],fill=c);x+=w*X
# 위아래 긋기: 먹줄, 흰 줄, 아래쪽은 삼청과 붉은 줄까지
for y0,y1,c in((0,.022,BK),(.022,.042,WH)):d.rectangle([0,y0*H,W,y1*H],fill=c)
for y0,y1,c in((.876,.892,BK),(.892,.930,LB),(.930,.958,BL),(.958,.976,WH),(.976,1,RD)):d.rectangle([X*.955,y0*H,W,y1*H],fill=c)
for y0,y1,c in((.965,.982,WH),(.982,1,BK)):d.rectangle([0,y0*H,X*.955,y1*H],fill=c)
d.rectangle([X*1.0,.085*H,W,.098*H],fill=DG)
if __name__=='__main__':im.resize((2048,512),Image.LANCZOS).save(pathlib.Path(__file__).resolve().parent.parent/'텍스처'/'보 머리초.png')
