"""경복궁 사진 모아보기: `렌더/`의 본 렌더에서 장면·시간대마다 가장 최신 판만 골라 장소별로 묶어 보여 준다. 목록용 작은 사진은 `렌더/모아보기/`에 둔다.
실행: 이 폴더에서 `python3 moabogi_v35.py` (Pillow 필요). v09~v35 사진 전체를 다시 보고 싶을 때만 쓴다."""
import os,re,json,unicodedata as u
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=os.path.join(W,'렌더');OUT=os.path.join(W,'경복궁 사진 모아보기 v35까지.html');n=lambda s:u.normalize('NFC',s)
T=('아침','점심','노을','저녁');SAME={38:10}   # 구도가 같은 카메라
MINV=9   # v08까지는 지금과 화풍이 다르다
def r(*a):return [x for p in a for x in (range(p[0],p[1]+1) if isinstance(p,tuple) else (p,))]
G=[('궁 전경과 북악산',r(10,41,42,43,44)),('광화문 앞',r((105,110),(51,54),59)),('흥례문과 앞길',r((136,140),45,58,(78,80))),('영제교와 근정문',r((92,98),(55,57))),('근정전',r((111,121),30,31,50,60,61,66,83,84,32,65,69,39,40)),
('경회루',r((122,128),33,49,64,70,71)),('서쪽 각사와 수정전',r((219,223),164,165,168,169)),('내전',r((129,135),34,(62,63),67,68,77,35,76)),('자경전과 흠경각',r((224,229),72,73,74)),('동궁과 춘방 터',r((207,212),(160,163),166,167)),('소주방과 생물방',r((182,191))),
('북쪽 안뜰',r((141,149))),('향원지와 건청궁',r((150,159),46,47,48)),('집옥재',r((99,104))),('태원전과 장고',r((170,181),75)),('세 성문과 동십자각',r((192,206))),('두 박물관 앞',r(36,37,81,82,(85,91))),('숲길과 잔디밭',r((213,218)))]
D={}
for d in os.listdir(R):
    p=os.path.join(R,d)
    if not os.path.isdir(p):continue
    for f in os.listdir(p):
        k=re.match(r'v(\d+)_(\d+)_(.+?)_(아침|점심|노을|저녁)\.png$',n(f))
        if k and MINV<=int(k[1])<=35:
            c=D.setdefault(SAME.get(int(k[2]),int(k[2])),{'name':k[3],'t':{}});o=c['t'].get(k[4])
            if not o or o[0]<int(k[1]):c['t'][k[4]]=(int(k[1]),os.path.join(p,f),'렌더/'+n(d)+'/'+n(f))
Q=os.path.join(R,'모아보기');os.makedirs(Q,exist_ok=True)
def thumb(q):
    c,t=q;v,p,_=D[c]['t'][t];f=os.path.join(Q,f'{c}_{t}.jpg')
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(p):im=Image.open(p).convert('RGB');im.thumbnail((960,540),Image.LANCZOS);im.save(f,'JPEG',quality=80,optimize=True,progressive=True)
    return quote(f'렌더/모아보기/{c}_{t}.jpg')+f'?v={v}'
J=[(c,t) for c in D for t in D[c]['t']]
with ThreadPoolExecutor(8) as ex:TH=dict(zip(J,ex.map(thumb,J)))
S=[];used=set()
for g,cs in G:
    L=[]
    for c in cs:
        if c not in D or c in used:continue
        used.add(c);L.append({'id':c,'n':D[c]['name'].replace(' v06',''),'t':[{'k':t,'v':D[c]['t'][t][0],'s':quote(D[c]['t'][t][2]),'i':TH[c,t]} for t in T if t in D[c]['t']]})
    if L:S.append({'g':g,'c':L})
rest=sorted(set(D)-used);last=max(v[0] for c in D.values() for v in c['t'].values());N=sum(len(c['t']) for s in S for c in s['c'])
H=open(os.path.join(W,'소스','moabogi_v35.html')).read().replace('/*DATA*/',json.dumps(S,ensure_ascii=False,separators=(',',':'))).replace('{{판}}',f'v{last}').replace('{{장면}}',str(sum(len(s['c']) for s in S))).replace('{{장}}',str(N))
open(OUT,'w').write(H);print('장소',len(S),'장면',len(used),'사진',N,'빠진 카메라',rest,f'{len(H)/1e3:.0f}KB')
