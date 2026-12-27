"""창방 머리초 그림을 그린다. 실측 문양이 아니라 직휘·연화·물결휘 구성을 본뜬 그림이다. 실행: python3 draw_dancheong.py"""
from PIL import Image,ImageDraw
import math,pathlib
K=2;W,H=2048*K,256*K;im=Image.new('RGB',(W,H),'#2f7f68');d=ImageDraw.Draw(im);X=W//2;x=0
def disc(x,y,r,c):d.ellipse([x-r,y-r,x+r,y+r],fill=c)
for w,c in((.035,'#d8432b'),(.008,'#f3ead6'),(.03,'#1f4f86'),(.008,'#f3ead6'),(.03,'#e8963a'),(.008,'#1b1f22'),(.03,'#2b8a70'),(.008,'#f3ead6')):d.rectangle([x,0,x+w*X,H],fill=c);x+=w*X
base=x
for i,c in enumerate(('#f3ead6','#14504a','#2f9a7c','#8fd0a8','#f3ead6','#7a2417','#c93a25','#ef8a62','#f3ead6','#173b6b','#2c6fae','#8fbde0','#f3ead6','#2b8a70')):
    r=base+X*(.80-.033*i);d.polygon([(base,0)]+[(r-X*.075*abs(math.sin(math.pi*2*y/40)),y*H/40) for y in range(41)]+[(base,H)],fill=c)
cx,cy=base+X*.015,H/2
for r,n,c1,c2 in((H*.60,9,'#f6e3c6','#c93a25'),(H*.43,8,'#f7d9b0','#e8703f'),(H*.28,7,'#f3ead6','#2c6fae')):
    for k in range(n):
        a=-math.pi/2+math.pi*k/(n-1);px,py=cx+math.cos(a)*r*1.35,cy+math.sin(a)*r*.62;q=r*.30;disc(px,py,q*1.12,'#1b1f22');disc(px,py,q,c1);disc(px,py,q*.7,c2)
disc(cx,cy,H*.20,'#1b1f22');disc(cx,cy,H*.18,'#e9b13f');disc(cx,cy,H*.10,'#2b8a70')
for y0,y1,c in((0,.05,'#1b1f22'),(.05,.085,'#f3ead6'),(.915,.95,'#f3ead6'),(.95,1,'#1b1f22')):d.rectangle([0,y0*H,W,y1*H],fill=c)
im.resize((2048,256),Image.LANCZOS).save(pathlib.Path(__file__).resolve().parent.parent/'텍스처'/'단청 머리초.png')
