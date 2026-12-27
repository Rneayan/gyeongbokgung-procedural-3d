"""실제 자료 읽기: OSM 외곽선을 궁 축 좌표(광화문 중심 원점, +Y=궁 중심축 북쪽, m)로 바꾸고 고도 타일을 읽는다."""
import xml.etree.ElementTree as ET,math,pathlib,struct,zlib
D=pathlib.Path(__file__).resolve().parent.parent/'도면'
SX,SY=88335.83,110988.47
def load():
    r=ET.parse(D/'경복궁.osm').getroot()
    ns={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in r.findall('node')}
    W={w.get('id'):([ns[n.get('ref')] for n in w.findall('nd') if n.get('ref') in ns],{k.get('k'):k.get('v') for k in w.findall('tag')}) for w in r.findall('way')}
    def cen(i):
        p=W[i][0];x,y=zip(*p);return (min(x)+max(x))/2,(min(y)+max(y))/2
    O=cen('170199440');G=cen('170199428')          # 광화문, 근정전
    dx,dy=(G[0]-O[0])*SX,(G[1]-O[1])*SY;a=math.atan2(dx,dy)  # 북에서 동쪽으로 기운 각
    def L(p):
        x=(p[0]-O[0])*SX;y=(p[1]-O[1])*SY;return x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)
    out=[(i,t,[L(q) for q in p]) for i,(p,t) in W.items() if len(p)>1]
    for q in r.findall('relation'):
        t={k.get('k'):k.get('v') for k in q.findall('tag')}
        out.append(('r'+q.get('id'),t,[(m.get('role'),[L(z) for z in W[m.get('ref')][0]]) for m in q.findall('member') if m.get('ref') in W]))
    def inv(x,y):
        X=x*math.cos(a)+y*math.sin(a);Y=-x*math.sin(a)+y*math.cos(a);return O[0]+X/SX,O[1]+Y/SY
    return out,inv,math.degrees(a)
def png(p):
    b=open(p,'rb').read();i=8;z=b''
    while i<len(b):
        n,=struct.unpack('>I',b[i:i+4]);k=b[i+4:i+8]
        if k==b'IHDR':w,h,bd,ct=struct.unpack('>IIBB',b[i+8:i+18])
        if k==b'IDAT':z+=b[i+8:i+8+n]
        i+=12+n
    c={2:3,6:4}[ct];d=zlib.decompress(z);st=w*c;prev=bytearray(st);R=[]
    for y in range(h):
        f=d[y*(st+1)];l=bytearray(d[y*(st+1)+1:(y+1)*(st+1)])
        for x in range(st):
            A=l[x-c] if x>=c else 0;B=prev[x];C=prev[x-c] if x>=c else 0
            if f==1:l[x]=(l[x]+A)&255
            elif f==2:l[x]=(l[x]+B)&255
            elif f==3:l[x]=(l[x]+(A+B)//2)&255
            elif f==4:
                q=A+B-C;pa,pb,pc=abs(q-A),abs(q-B),abs(q-C);l[x]=(l[x]+(A if pa<=pb and pa<=pc else B if pb<=pc else C))&255
        R.append([l[x*c]*256+l[x*c+1]+l[x*c+2]/256-32768 for x in range(w)]);prev=l
    return R
_T={}
def elev(lon,lat,z=14):
    n=2**z;X=(lon+180)/360*n*256-.5;Y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n*256-.5
    def g(a,b):
        k=(a//256,b//256)
        if k not in _T:_T[k]=png(D/'지형'/f'{z}_{k[0]}_{k[1]}.png')
        return _T[k][b%256][a%256]
    i,j=math.floor(X),math.floor(Y);u,v=X-i,Y-j
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
