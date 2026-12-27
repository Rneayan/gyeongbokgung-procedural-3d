"""옛 판 비교 사진을 글자만 바꿔 다시 찍는다. 세트는 읽기만 하고 저장하지 않는다.
실행: blender -b ../90_이전버전/경복궁_세트_v07.blend -P yetpan.py -- 렌더코드.py 렌더코드에 넘길 인자…"""
import sys,pathlib,runpy
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));a=sys.argv[sys.argv.index('--')+1:]
import os,geulja
if os.environ.get('GLYPH_DIR'):P=pathlib.Path(os.environ['GLYPH_DIR']);geulja.BRUSH,geulja.SUB,geulja.SANS=(P/x.name for x in(geulja.BRUSH,geulja.SUB,geulja.SANS))
assert geulja.apply()>0;sys.argv=[a[0],'--',*a[1:]];runpy.run_path(str(D/a[0]),run_name='__main__')
