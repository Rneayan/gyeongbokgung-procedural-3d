"""경복궁 사진 모아보기: 현재 기준 판의 본 렌더를 장소별로 묶어 보여 준다. 폴더가 여럿이면 앞 폴더의 사진을 먼저 쓴다. 작은 사진은 `렌더/모아보기/판/`에 둔다.
실행: 이 폴더에서 `python3 moabogi.py` (Pillow 필요). 판이 바뀌면 SRC와 V만 고친다. v36만 모은 판은 `moabogi_v36.py`, v09~v35 사진 전체는 `moabogi_v35.py`로 따로 만든다."""
import os,re,json,unicodedata as u
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
V=37;SRC=[(37,'v37 아침 점심 저녁'),(36,'v36 아침 점심 저녁')]   # v37은 글자만 바뀌어, 글자가 보이지 않는 장면은 v36 사진을 그대로 쓴다
T=('아침','점심','저녁')
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=os.path.join(W,'렌더');OUT=os.path.join(W,'경복궁 사진 모아보기.html');n=lambda s:u.normalize('NFC',s)
G=[('궁 전경',[38]),('광화문 앞',[107,106]),('흥례문 앞길',[139]),('영제교',[92]),('근정전',[120,230,233]),('경회루',[122]),('서쪽 각사',[221]),('내전',[62]),('흠경각',[226]),('춘방 터',[208]),('소주방',[183]),('향원지',[47]),('집옥재',[99]),('장고',[177]),('건춘문',[193]),('민속박물관 앞',[84]),('동쪽 숲길',[213])]
D={}
for ver,src in SRC:
    for f in os.listdir(os.path.join(R,src)):
        k=re.match(rf'v{ver}_(\d+)_(.+?)_({"|".join(T)})\.png$',n(f))
        if k:D.setdefault(int(k[1]),{'name':k[2],'t':{}})['t'].setdefault(k[3],(ver,src,f))
Q=os.path.join(R,'모아보기',f'v{V}');os.makedirs(Q,exist_ok=True)
def thumb(q):
    c,t=q;p=os.path.join(R,*D[c]['t'][t][1:]);f=os.path.join(Q,f'{c}_{t}.jpg')
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(p):im=Image.open(p).convert('RGB');im.thumbnail((960,540),Image.LANCZOS);im.save(f,'JPEG',quality=82,optimize=True,progressive=True)
    return quote(f'렌더/모아보기/v{V}/{c}_{t}.jpg')+f'?t={int(os.path.getmtime(f))}'
J=[(c,t) for c in D for t in D[c]['t']]
with ThreadPoolExecutor(8) as ex:TH=dict(zip(J,ex.map(thumb,J)))
S=[{'g':g,'c':[{'id':c,'n':D[c]['name'],'t':[{'k':t,'v':D[c]['t'][t][0],'s':quote('렌더/'+D[c]['t'][t][1]+'/'+n(D[c]['t'][t][2])),'i':TH[c,t]} for t in T if t in D[c]['t']]} for c in cs if c in D]} for g,cs in G];S=[s for s in S if s['c']]
N=len(J);miss=[(c,t) for _,cs in G for c in cs for t in T if (c,t) not in TH];rest=sorted(set(D)-{c for _,cs in G for c in cs})
NEW=sum(x['t'][t][0]==V for x in D.values() for t in x['t']);NOTE=f'현판과 새긴 글씨를 바꾼 v{V}에서 글씨가 보이는 {NEW}장을 다시 찍었고, 나머지는 모습이 같은 v{SRC[-1][0]} 사진입니다.'
H=open(os.path.join(W,'소스','moabogi.html')).read().replace('/*DATA*/',json.dumps(S,ensure_ascii=False,separators=(',',':'))).replace('{{판}}',f'v{V}').replace('{{장면}}',str(len(D))).replace('{{장}}',str(N)).replace('{{설명}}',NOTE)
open(OUT,'w').write(H);print('장소',len(S),'장면',len(D),'사진',N,'빠진 사진',miss,'목록에 없는 장면',rest,f'{len(H)/1e3:.0f}KB')
# 한눈에 보는 판: 장면마다 아침·점심·저녁을 나란히, 두 줄기로 놓는다
if not miss:
    F='/System/Library/Fonts/AppleSDGothicNeo.ttc';L=[c for _,cs in G for c in cs];h=(len(L)+1)//2;w,ht,g,tt=480,270,8,40;bw=3*w+2*g;im=Image.new('RGB',(2*bw+3*28,h*(ht+tt+14)+28),'#15161a');d=ImageDraw.Draw(im);f1,f2=ImageFont.truetype(F,25,index=4),ImageFont.truetype(F,20)
    for i,c in enumerate(L):
        x,y=28+(i//h)*(bw+28),20+(i%h)*(ht+tt+14);d.text((x,y+2),D[c]['name'],font=f1,fill='#f1efe9')
        for j,t in enumerate(T):im.paste(Image.open(os.path.join(Q,f'{c}_{t}.jpg')).resize((w,ht),Image.LANCZOS),(x+j*(w+g),y+tt));d.text((x+j*(w+g)+10,y+tt+6),t,font=f2,fill='white',stroke_width=2,stroke_fill='#15161a')
    im.save(os.path.join(R,'모아보기',f'00_v{V} 장면 {N}장 한눈에.jpg'),quality=88);print('한눈에',im.size)
