"""창방 머리초 그림을 그린다(v13: 연꽃과 겹친 물결 띠). 국가유산청 경복궁 이미지에서 본 구성을 굵고 단순하게 새로 그린 것으로, 실측 문양이 아니다.
왼쪽 절반이 끝머리(높이의 4.4배 길이), 오른쪽 절반이 가운데 뇌록 바탕. 실행: python3 draw_dancheong.py"""
from PIL import Image,ImageDraw
import math,pathlib
K=3;H=256*K;W=2048*K;X=W//2;im=Image.new('RGB',(W,H),'#2f8a6c');d=ImageDraw.Draw(im);sin,cos,pi=math.sin,math.cos,math.pi
WH,BK,RD,OR,LO,YE='#f6efdd','#1a2024','#c5371f','#e9713a','#f6b98c','#efb73e';NV,BL,LB='#1d3f7a','#2f72b8','#93c3e6';DG,GR,LG='#12493f','#2b9474','#93d3ad'
def poly(p,c):d.polygon([(float(a),float(b)) for a,b in p],fill=c)
def disc(x,y,r,c,ry=None):ry=ry or r;d.ellipse([x-r,y-ry,x+r,y+ry],fill=c)
# 물결 띠(휘): 세 겹씩 짙음·중간·옅음, 사이마다 흰 줄. 바깥부터 안쪽으로 덮어 그린다
def wave(r,amp,n=2.5):return [(r+amp*abs(cos(pi*n*i/80))**.8,H*i/80) for i in range(81)]
r=X*.925;amp=X*.075
for g in((WH,.018),(DG,.036),(GR,.034),(LG,.028),(WH,.018),(RD,.036),(OR,.034),(LO,.028),(WH,.018),(NV,.036),(BL,.034),(LB,.028),(WH,.018),(BK,.012)):
    poly([(0,0)]+wave(r-amp,amp)+[(0,H)],g[0]);r-=X*g[1]
poly([(0,0)]+wave(r-amp,amp)+[(0,H)],DG);end=r-amp
# 끝의 곧은 띠
x=0
for c,w in((RD,.030),(WH,.012),(NV,.030),(LB,.018),(WH,.012),(GR,.026),(WH,.012)):d.rectangle([x,0,x+w*X,H],fill=c);x+=w*X
# 귀퉁이를 채운 말린 덩굴
def curl(cx,cy,R,s,c,w,a0=0.,turn=1.35):
    p=[(cx+s*R*(1-.80*t/40)*cos(a0+2*pi*turn*t/40),cy+R*(1-.80*t/40)*sin(a0+2*pi*turn*t/40)) for t in range(41)]
    for q,e in zip(p,p[1:]):d.line([q,e],fill=c,width=int(w))
    for q in p:disc(*q,w/2,c)
cx,cy=x+(end-x)*.50,H*.5;R=H*.40
for e in(-1,1):
    for sx,k in((-1,.62),(1,.62)):
        qx=cx+sx*R*1.12;qy=cy+e*H*.33;curl(qx,qy,H*.105,sx,WH,H*.055,-e*pi/2);curl(qx,qy,H*.105,sx,LG,H*.030,-e*pi/2)
# 연꽃: 바깥 꽃잎 여덟, 안 꽃잎 여덟, 씨방
def petal(a,r0,r1,w,c):
    ux,uy=cos(a),sin(a);S=[(0,.0),(.18,.62),(.45,1.),(.70,.92),(.88,.52),(1.,0)];P=[(r0+(r1-r0)*t,w*v) for t,v in S];Q=[(t,v) for t,v in P]+[(t,-v) for t,v in P[::-1]];poly([(cx+ux*t-uy*v,cy+uy*t+ux*v) for t,v in Q],c)
for off,r1,w,cs in((0,1.16,.33,((WH,1.),(RD,.86),(OR,.68),(LO,.42))),(pi/8,.84,.25,((WH,1.),(NV,.84),(BL,.64),(LB,.36)))):
    for i in range(8):
        for c,g in cs:petal(off+i*pi/4,R*.10,R*r1*(1-.10*(1-g)*1.2),R*w*g,c)
for r_,c in((.40,WH),(.36,DG),(.31,YE),(.17,WH),(.13,RD)):disc(cx,cy,R*r_,c)
for i in range(8):disc(cx+R*.245*cos(i*pi/4),cy+R*.245*sin(i*pi/4),R*.035,RD)
# 위아래 테두리: 먹줄과 흰 줄
for y0,y1,c in((0,.045,BK),(.045,.085,WH),(.915,.955,WH),(.955,1,BK)):d.rectangle([0,y0*H,W,y1*H],fill=c)
# 가운데 바탕의 얇은 두 줄
for y0,y1,c in((.12,.135,DG),(.865,.88,DG)):d.rectangle([X*1.0,y0*H,W,y1*H],fill=c)
if __name__=='__main__':im.resize((2048,256),Image.LANCZOS).save(pathlib.Path(__file__).resolve().parent.parent/'텍스처'/'단청 머리초.png')
