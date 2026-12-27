"""볕에 말리는 글씨와 그림(춘방): 붓으로 쓴 글씨, 난초, 매화를 한 장씩 그려 텍스처/서화49/에 저장한다. 블렌더 없이 python3로 돌린다.
글귀는 용비어천가 2장을 요즘 말로 옮긴 것(세종 때 글, 저작권 없음). 글꼴은 글꼴/Gungsuh-Regular.ttf(OFL)"""
import numpy as np,math,pathlib,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=pathlib.Path(__file__).resolve().parent.parent;O=D/'텍스처'/'서화49';O.mkdir(parents=True,exist_ok=True)
W,H=1024,2560;K=2;F=str(D/'글꼴/Gungsuh-Regular.ttf')
LINES=[['뿌리 깊은 나무는','바람에 아니 흔들려','꽃 좋고 열매 많고'],['샘이 깊은 물은','가뭄에도 아니 그쳐','내를 이뤄 바다로']]
def noise(h,w,s,seed):
    r=np.random.default_rng(seed);a=Image.fromarray((r.random((max(2,int(h/s))+2,max(2,int(w/s))+2))*255).astype('uint8'));return np.asarray(a.resize((w,h),3),'f')/255
def stroke(ink,P,R,seed,dry=.0,k=1.):
    """붓질 하나: 점 P(화소)와 반지름 R을 따라 붓을 끈다. 털 결과 마른 끝이 남는다"""
    P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(int(s[-1]/1.5),2);t=np.linspace(0,s[-1],n);x,y,r=(np.interp(t,s,q) for q in(P[:,0],P[:,1],np.asarray(R,float)));rs=np.random.default_rng(seed);nb=26;h0=rs.uniform(.55,1.,nb);cut=rs.uniform(.35,1.25,nb);dx,dy=np.gradient(x),np.gradient(y);l=np.hypot(dx,dy)+1e-6;nx,ny=-dy/l,dx/l
    lay=Image.new('L',ink.size,0);d=ImageDraw.Draw(lay)
    for b in range(nb):
        o=(b+.5)/nb*2-1;m=(t/s[-1]<cut[b]) if dry else np.ones(n,bool);v=int(255*k*h0[b]);X=x+nx*o*r;Y=y+ny*o*r;w_=np.maximum(r*2/nb*1.9,1.6)
        for i in range(0,n-1,2):
            if m[i]:d.line((X[i],Y[i],X[min(i+2,n-1)],Y[min(i+2,n-1)]),fill=v,width=int(round(w_[i])))
    return Image.fromarray(np.maximum(np.asarray(ink),np.asarray(lay.filter(ImageFilter.GaussianBlur(1.4)))))
def paper(seed):
    a=noise(H,W,260,seed)*.5+noise(H,W,60,seed+1)*.3+noise(H,W,9,seed+2)*.2;c=np.array([236,226,203],'f');q=c*(1+.075*(a-.5))[...,None];e=np.minimum(np.minimum(np.arange(W),W-1-np.arange(W))[None]/70.,np.minimum(np.arange(H),H-1-np.arange(H))[:,None]/110.);q*=(1-.07*np.exp(-e))[...,None]*np.array([1,.995,.98]);return q
def lay(base,ink,col,seed,soak=2.2):
    m=np.asarray(ink,'f')/255;s=np.asarray(ink.filter(ImageFilter.GaussianBlur(soak*4)),'f')/255;g=.80+.34*noise(H,W,46,seed+7);a=np.clip(m*g,0,1);a=np.maximum(a,.16*s)[...,None];return base*(1-a)+np.array(col,'f')*a
def seal(q,x,y,s=62):
    im=Image.fromarray(np.clip(q,0,255).astype('uint8'));m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);d.rounded_rectangle((x,y,x+s,y+s),7,fill=225);f=ImageFont.truetype(F,int(s*.52))
    for i,c in enumerate('춘방'):d.text((x+s*.26,y+s*(-.02+.46*i)),c,font=f,fill=0)
    return lay(np.asarray(im,'f'),m.filter(ImageFilter.GaussianBlur(.9)),(168,38,28),3,.4)
def script(n):
    q=paper(11+n);ink=Image.new('L',(W,H),0);rs=random.Random(n);sz=236;f=ImageFont.truetype(F,sz)
    for c,line in enumerate(LINES[n]):
        x=W*.805-c*W*.292;y=H*.085
        for ch in line:
            if ch==' ':y+=70;continue
            g=Image.new('L',(420,420),0);ImageDraw.Draw(g).text((210,210),ch,font=f,fill=255,anchor='mm',stroke_width=3,stroke_fill=255);g=g.rotate(rs.uniform(-2.2,2.2),3);a=np.asarray(g,'f');e=(noise(420,420,7,rs.randrange(9999))-.5)*150;a=np.clip((np.asarray(g.filter(ImageFilter.GaussianBlur(2.6)),'f')-118+e*.55)*5,0,255);fly=noise(420,60,3,rs.randrange(9999));a*=1-.55*(np.asarray(Image.fromarray((fly*255).astype('uint8')).resize((420,420)),'f')/255>.80)*rs.random();b=Image.fromarray(a.astype('uint8'));bb=b.getbbox();h=bb[3]-bb[1];p=Image.new('L',(W,H),0);p.paste(b,(int(x-210+rs.uniform(-6,6)),int(y-bb[1])));ink=Image.fromarray(np.maximum(np.asarray(ink),np.asarray(p)));y+=h+(26 if c else 30)
    q=lay(q,ink,(30,26,24),n+40);return seal(q,int(W*.075),int(H*.90))
def curve(a,b,c,n=40):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c),t[:,0]
def orchid(seed):
    q=paper(30+seed);rs=random.Random(seed);ink=Image.new('L',(W,H),0);cx,cy=W*(.40+.1*rs.random()),H*.80
    for i,(ex,ey,bd) in enumerate(((-.36,-.40,.10),(.46,-.36,.12),(-.18,-.56,-.06),(.22,-.60,.05),(.52,-.17,.20),(-.46,-.16,.18),(.05,-.44,-.1),(.33,-.47,.02),(-.30,-.27,.04))):
        ex+=rs.uniform(-.04,.04);P,t=curve((cx+rs.uniform(-22,22),cy),(cx+ex*W*(.18+bd),cy+ey*H*(.72+bd*.8)),(cx+ex*W,cy+ey*H*(.86 if bd>.09 else 1.)));r=13.*np.sin(np.pi*np.clip(t*.93+.07,0,1))**.65*(1+.45*np.sin(5.5*t+i))*(1-t**5)+1.6;ink=stroke(ink,P,r,seed*50+i,.8,.80 if i%3==2 else 1.)
    q=lay(q,ink,(38,40,38),seed+60);fl=Image.new('L',(W,H),0);st=Image.new('L',(W,H),0)
    for j,(fx,fy) in enumerate(((.16,-.50),(-.10,-.43))):
        x,y=cx+fx*W,cy+fy*H;P,t=curve((cx,cy-10),(cx+fx*W*.2,cy+fy*H*.6),(x,y));st=stroke(st,P,4.5+0*t,j+7,0,.7)
        for a in(-2.75,-2.1,-1.45,-.75,-.15):l=78*rs.uniform(.8,1.1);P,t=curve((x,y),(x+math.cos(a-.25)*l*.6,y+math.sin(a-.25)*l*.6),(x+math.cos(a)*l,y+math.sin(a)*l),16);fl=stroke(fl,P,10*np.sin(np.pi*np.clip(t*.9+.1,0,1))**.7+1.5,int(a*100)%997,.0,.72)
    q=lay(q,st,(70,74,62),5);q=lay(q,fl,(150,72,84),6);d=Image.new('L',(W,H),0)
    for fx,fy in((.16,-.50),(-.10,-.43)):
        x,y=cx+fx*W,cy+fy*H
        for a in(-1.9,-1.4,-1.):d=stroke(d,((x+math.cos(a)*8,y+math.sin(a)*8),(x+math.cos(a)*24,y+math.sin(a)*24)),(5,3),3)
    q=lay(q,d,(28,24,24),8);return q if seed>1 else seal(q,int(W*.80),int(H*.86))
def plum(seed):
    q=paper(50+seed);rs=random.Random(seed+5);ink=Image.new('L',(W,H),0);B=[]
    def br(p,a,l,r,lv,ink):
        n=7;P=[np.array(p,float)]
        for i in range(n):a+=rs.uniform(-.30,.30)+(-.05 if lv==0 else 0);P.append(P[-1]+np.array([math.cos(a),math.sin(a)])*l/n)
        ink=stroke(ink,P,np.linspace(r,r*.42,n+1)*[1+.25*rs.uniform(-1,1) for _ in range(n+1)],rs.randrange(9999),.5,.95)
        for i in range(2,n+1):
            if lv and rs.random()<.72:B.append(tuple(P[i]+np.array([rs.uniform(-22,22),rs.uniform(-22,22)])))
            if lv<2 and rs.random()<(.78 if lv==0 else .5):ink=br(P[i],a+rs.choice((-1,1))*rs.uniform(.5,1.05),l*rs.uniform(.34,.52),r*.42,lv+1,ink)
        return ink
    ink=br((W*.10,H*.90),-1.05,H*.62,25,0,ink);q=lay(q,ink,(44,36,32),seed+70);fl=Image.new('L',(W,H),0);cn=Image.new('L',(W,H),0);dd,dc=ImageDraw.Draw(fl),ImageDraw.Draw(cn)
    for x,y in B:
        if not(60<x<W-60 and 120<y<H-120):continue
        s=rs.uniform(25,34);a0=rs.uniform(0,6)
        if rs.random()<.28:dd.ellipse((x-s*.6,y-s*.6,x+s*.6,y+s*.6),fill=235);continue
        for i in range(5):a=a0+i*math.tau/5;u,v=x+math.cos(a)*s*.82,y+math.sin(a)*s*.82;dd.ellipse((u-s*.60,v-s*.60,u+s*.60,v+s*.60),fill=rs.randrange(150,225))
        for i in range(9):a=a0+i*.7;l=s*rs.uniform(.5,.85);dc.line((x,y,x+math.cos(a)*l,y+math.sin(a)*l),fill=170,width=2);dc.ellipse((x+math.cos(a)*l-3,y+math.sin(a)*l-3,x+math.cos(a)*l+3,y+math.sin(a)*l+3),fill=235)
    q=lay(q,fl.filter(ImageFilter.GaussianBlur(2.2)),(196,58,74),9,3.);return seal(lay(q,cn,(120,24,34),10,.3),int(W*.82),int(H*.90))
L=[('글씨1',lambda:script(0)),('난초1',lambda:orchid(1)),('매화1',lambda:plum(1)),('글씨2',lambda:script(1)),('난초2',lambda:orchid(4)[:,::-1]),('매화2',lambda:plum(3))];o=Image.new('RGB',(6*300,750))
for i,(n,f) in enumerate(L):im=Image.fromarray(np.clip(f(),0,255).astype('uint8'));im.save(O/f'{n}.png');o.paste(im.resize((300,750),3),(i*300,0))
print("저장",O)
