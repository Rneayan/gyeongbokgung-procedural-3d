"""Poly Haven(CC0) 텍스처 받기: 색·노말(OpenGL)·거칠기·높이. 실행: python3 get_tex.py"""
import json,urllib.request,pathlib,hashlib
from concurrent.futures import ThreadPoolExecutor as T
D=pathlib.Path(__file__).resolve().parent.parent/'텍스처';UA={'User-Agent':'generic-client/1.0'}
SET={'돌':('granular_concrete','2k'),'거친돌':('rough_concrete','2k'),'나무벗김':('wood_peeling_paint_weathered','2k'),'마사토':('park_sand','2k'),'회벽':('white_plaster_rough_01','2k'),'콘크리트':('concrete_wall_008','2k'),'전돌':('floor_bricks_02','2k')}
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def one(kv):
    k,(a,r)=kv;j=json.loads(get(f'https://api.polyhaven.com/files/{a}'));o=[]
    for tag,keys in(('색',('Diffuse','diff','Color')),('노말',('nor_gl',)),('거칠기',('Rough',)),('높이',('Displacement',))):
        m=next((j[x] for x in keys if x in j),None)
        if not m:o.append(tag+' 없음');continue
        f=m[r]['jpg'];p=D/f'{k}_{tag}.jpg'
        if not p.exists():
            b=get(f['url']);assert hashlib.md5(b).hexdigest()==f['md5'];p.write_bytes(b)
        o.append(f'{tag} {p.stat().st_size//1024}KB')
    return k,a,o
if __name__=='__main__':
    R=list(T(6).map(one,SET.items()));[print(*r) for r in R]
    json.dump([dict(이름=k,원본=f'https://polyhaven.com/a/{a}',라이선스='CC0 1.0') for k,a,_ in R],open(D/'출처.json','w'),ensure_ascii=False,indent=1)
