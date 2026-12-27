"""장소별 대표 18장을 한 판으로 모은다. moabogi.py를 먼저 실행한 뒤 이 폴더에서 `python3 moabogi_board.py`"""
from PIL import Image,ImageDraw,ImageFont
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F='/System/Library/Fonts/AppleSDGothicNeo.ttc'
L=[('궁 전경','10_점심'),('광화문 앞','109_노을'),('흥례문 앞길','136_아침'),('영제교','92_점심'),('근정전','114_저녁'),('경회루','122_노을'),('서쪽 각사','221_점심'),('내전','129_저녁'),('자경전 옆뜰','228_점심'),('춘방 터','208_노을'),('소주방','187_점심'),('흥복전','141_아침'),('향원지','157_저녁'),('집옥재','99_점심'),('장고','178_점심'),('동십자각','203_저녁'),('민속박물관 앞','86_노을'),('동쪽 숲길','213_아침')]
w,h,g,t=640,360,16,40;im=Image.new('RGB',(3*w+4*g,6*(h+t)+7*g),'#15161a');d=ImageDraw.Draw(im);f=ImageFont.truetype(F,24,index=4);f2=ImageFont.truetype(F,20)
for i,(n,k) in enumerate(L):
    x,y=g+(i%3)*(w+g),g+(i//3)*(h+t+g);p='렌더/모아보기/'+k+'.jpg';im.paste(Image.open(p).resize((w,h),Image.LANCZOS),(x,y));d.text((x+2,y+h+7),n,font=f,fill='#f1efe9');d.text((x+10+d.textlength(n,font=f),y+h+10),k.replace('_',' '),font=f2,fill='#a3a49f')
im.save('렌더/모아보기/00_장소별 대표 18장.jpg',quality=88);print(im.size)
