"""Independent silent tests, three cover layouts. Studio camera in 540 x 960 units."""
from pathlib import Path
import sys,subprocess,html,ctypes,random,math
from math import sin,cos,pi,exp
from PIL import Image,ImageFont
sys.path.insert(0,'../nyos/short')
import stage as S
from stage import T,G,F,P,I,B,E,R,L,u,grad,at,window,clamp,clip,across
from render import poly
OUT=Path('../../exports/Dec30')
OUT.mkdir(exist_ok=True,parents=True)
names=['Gardner','DART','Endurance']
white='#fff7e7'
gold='#ffd166'
navy='#06131e'
aqua='#7cf3ff'
fonts={'heavy':'/usr/share/fonts/truetype/open-sans/OpenSans-ExtraBold.ttf','serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'}
S.defs+=''.join([
    grad('topDark',['#020714:.96','#030815:.71','#020814:0']),
    grad('lowDark',['#030714:0','#060812:.91','#040714:1']),
    grad('brass',['#ffe8a1','#ca802b','#603818','#180e07'],True),
    grad('steel',['#93acca','#eaf2fb','#636a79','#1d293f','#0c1226'],False,across),
    grad('panel',['#3768bd','#172d64','#040f2b']),
    grad('plume',['#fff8d8:1','#ffefbd:.83','#dfb886:.14','#947d78:0'],True),
    grad('cold',['#e2ffff:.89','#b3eaff:.42','#88b2ff:0'],True),
    grad('blue',['#6e8b9a','#344754','#172539','#080d19']),
    grad('amber',['#fff3a4','#f3ab26','#ad4719','#4b1c14']),
    grad('finger',['#fff0ba','#e6ac6d','#b7724d','#763e3b','#422333']),
    grad('shadow',['#0e0511:.86','#140b17:.50','#08000a:0'],True),
    grad('sea',['#011b29:0','#001122:.2','#001722:.84']),
    grad('search',['#e5ffff:.74','#73dce6:.26','#a4ffff:0'],False,across),
])
def typ(txt,x,y,h,mw,col=white,stroke=0,serif=False):
    font=fonts['serif' if serif else 'heavy']
    w=ImageFont.truetype(font,h*3).getlength(txt)/3
    size=min(h,h*mw/max(w,1))
    s=f'<text text-anchor="middle" font-family="{("DejaVu Serif" if serif else "Open Sans")}" font-weight="{700 if serif else 800}" font-size="{size}" stroke-linejoin="round" '
    txt=html.escape(txt)
    def t(c,d,sw):return s+f'fill="{c}" stroke="{d}" stroke-width="{sw}">{txt}</text>'
    return T((t(navy,navy,stroke*2) if stroke else '')+t(col,'none',0),x,y)
def endcap(title,x,y,width=234,col=gold):
    return T(R(-width/2,-17,width,35,col,rx=4)+typ(title,0,7,19,width-22,navy),x,y)
def seed(k):return random.Random(301291+k)
def gen(k,n=90):
    r=seed(k);return [[r.random() for _ in range(6)]for j in range(n)]
dust=gen(1,146);rocks=gen(2,162)
def particles(t,water=False):
    z=''
    for i,(a,b,d,e,f,h) in enumerate(dust[:130 if water else 57]):
        x=(a*580+(9+16*f)*t+6*sin(e*10+t))%580-20
        y=(b*990-(8 if not water else 19)*t*(.8+e)+8*cos(f*10+t*1.24))%990-15
        r=.3+d**5*2.9
        val=.06+.6*(.6+.4*cos(t*2+h*12))*(1 if water else .68)
        z+=G(B(x,y,r,('#99e6ea' if water else '#ffcf87')),opacity=val)
    return z
def museum(t):
    k=window(t,0,3.6)
    bg=E(223+65*k,263,330,350,u('ray'))
    return G(bg,opacity=.11)+particles(t)+R(0,580,540,380,u('lowDark'))+R(0,0,540,177,u('topDark'))
def button(t):
    # Plate centre at (334,477) in the locked, vertical crop. Compression shares the hand track.
    press=at(t,(0,0),(.81,0),(.975,1),(1.21,1),(1.4,0),(2,0))
    distance=at(t,(0,308),(.32,204),(.59,64),(.81,0),(1.4,0),(1.65,90),(2.14,336))
    x=333; y=477
    z=B(x,y,45,'#110f12','#d19a58',1)+B(x+4*press,y+3*press,37-3*press,u('brass'),'#221415',2)
    z+=E(x+8+3*press,y-17+5*press,16,11,u('ray'))
    z+=G(E(x-41-distance*.76,y+69+distance*.16,163,115,u('shadow')),opacity=.89-.72*distance/336)
    # Finger in profile. Forearm approaches below the frame. Plate occludes the rest of the figure.
    h=F('M-187 267 Q-217 193 -193 139 Q-179 95 -133 76 L-62 26 Q-18 -6 0 1 Q27 10 9 38 Q-19 65 -52 89 L-81 121 Q-41 110 -33 147 Q-6 149 -7 177 Q25 189 6 224 Q-33 304 -146 333Z',u('finger'))
    h+=P('M-41 15 Q-12 -8 5 3 Q17 11 9 23 Q-3 38 -25 43 Q-36 36 -41 15Z','#df986d','#b16950',1.3)
    h+=I('M-35 14Q-4 -5 6 7M-126 81Q-96 56 -69 37','#ffe2af',3.3)
    h+=I('M-75 46q14 4 18 18M-82 50q15 5 17 15M-132 87q13 2 22 19M-40 149Q-91 138 -116 174M-9 179Q-66 159 -101 206M-12 219Q-46 191 -79 232M-154 142Q-123 116 -78 119','#965043',2.6)
    h+=P('M-239 244Q-164 305 -69 307L-113 452L-369 477Z','#d3d2ba','#6f6658',3)
    h+=P('M-249 259Q-169 325 -64 321L-95 529H-450Z',u('blue'),'#0d1422',3)
    h+=I('M-246 269Q-172 334 -72 329','#998875',1.5)+B(-133,353,9,u('brass'),'#020407',2)
    z+=T(h,x-distance+press*4-7,y-9+distance*.41+press*3,at(t,(0,-18),(.8,-4),(1.4,-4),(2.18,-13)),1.03-press*.034)
    return z+R(0,550,540,410,u('lowDark'))+R(0,0,540,173,u('topDark'))
def panel(side,spin):
    # Mirror the entire assembly once, including the gold hinge and truss.
    z=L(26,0,94,0,'#c29b63',7)+L(31,-2,89,-2,'#fff8cd',1.4)
    z+=L(41,0,74,-15,'#cabb92',2)+L(41,0,74,15,'#9b875e',2)
    z+=R(61,-6,7,12,u('steel'),'#0f182a',1)
    z+=R(73,-25,213,50,u('panel'),'#a7bbd7',1.6)
    for j in range(1,45):
        z+=L(73+j*4.72,-24,73+j*4.72,24,('#b9cee1' if j%4==0 else '#847fa8'),(.96 if j%4==0 else .37))
    for y in range(-18,24,6):z+=L(74,y,285,y,'#779ccd',.42)
    for y in [-26,26]:z+=L(73,y,287,y,'#e2ded3' if y<0 else '#657b9a',2)
    z+=R(285,-27,6,54,'#cbc8c0','#1e2d48',1)
    z+=G(R(155+80*cos(spin),-24,27,48,'#87c5fd'),opacity=.2)
    return T(z,0,0,0,side,1+.24*cos(spin))
def spacecraft(spin):
    z=panel(-1,spin)+panel(1,spin)
    z+=P('M-55 -25L-18 -58L50 -51L58 -27L20 43L-50 37Z',u('steel'),'#131b2c',2)
    z+=P('M-52 -26L-17 -56L39 -48L12 -24Z','#ffc76a','#7d4012',1)
    z+=P('M12 -23L51 -48L57 17L19 43Z',u('amber'),'#50352c',2)
    z+=P('M-55 -25L14 -24L19 42L-51 38Z','#9f6728','#e9ab40',2)
    for i,(a,b,d,e,f,h) in enumerate(gen(51,55)):
        x=-51+a*59;y=-21+b*52
        z+=F(f'M{x} {y} l{d*11} {e*6} l{-3-f*5} {h*5}Z',['#d99835','#fab85e','#ffe09b','#6e3c19','#7c4819'][i%5])
    for x in [-51,-32,10]:z+=L(x,-22,x+3,37,'#fae6b6',1)
    for y in [-22,7,35]:z+=L(-51,y,12,y,'#ffe495',1.6)
    # Looking forward from behind. DRACO faces the target on the far side.
    z+=R(-44,-16,45,38,'#505364','#ede8d6',1.5,2)
    for i in range(7):
        z+=L(-40,-12+5*i,-4,-12+5*i,'#abb2b9',1.35)
    for i in range(8):
        z+=L(-39+4.8*i,-13,-39+4.8*i,18,'#8e98a5',.7)
    z+=I('M-45 26H-20L-9 31H6V-10','#efe7ce',1.55)
    z+=P('M-8 -48L-3 -63L24 -57L26 -38Z',u('steel'),'#151722',1)
    z+=L(32,18,38,43,'#d8e0fc',3)+L(38,43,51,48,'#969ca7',1)+B(53,48,4,'#8394a4')
    z+=E(-39,-31,26,21,u('ray'))
    return z
def flight(t,cover=False):
    end=3.18
    k=clamp(t/end)
    y=280+316*k**1.7
    x=246+58*k
    scaling=1.05-.89*k
    if cover: x,y,scaling=258,410,.85
    z=R(0,0,540,285,u('topDark'))
    if t<end:z+=T(spacecraft(t*1.1),x,y,-29+18*k,scaling)
    if t>=end:
        v=t-end
        z+=G(E(304,597,167,102,u('plume')),opacity=exp(-v*8))
        for i,(a,b,d,e,f,h) in enumerate(rocks):
            theta=(a-.5)*1.67-.21
            sp=(.11+b**1.8)*462
            X=304+sin(theta)*sp*v
            Y=597-cos(theta)*sp*v
            z+=T(F('M-4 -3L2 -5L6 1L1 4L-5 1Z',['#dfccaa','#a3968e','#b7b0ae','#635f66'][i%4])+F('M-4 -3L2 -5L-2 2Z','#fff6d7'),X,Y,i+v*85*(d-.5),(.3+e**5)*(.83+.2*v),a=.90)
        z+=G(E(300-v*24,592-87*v,42+132*v,24+150*v,u('plume')),opacity=.72*exp(-v*.86))
    return z+R(0,701,540,259,u('lowDark'))
def sea(t,cover=False):
    q=at(t,(0,0),(1.9,.52),(4.4,1),(5.6,.93))
    x=-75+668*q
    y=335+130*sin(q*3.65)
    # A moving pool of light on the wreck, darker outside the cone.
    shader=f'<defs><radialGradient id="spot" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="286"><stop stop-color="#2ba8b4" stop-opacity="0"/><stop offset=".55" stop-color="#011421" stop-opacity=".32"/><stop offset="1" stop-color="#000912" stop-opacity=".92"/></radialGradient></defs>'
    z=shader+G(R(0,0,540,960,u('spot')),opacity=(.28 if cover else .94-.54*window(t,3,5)))
    z+=G(T(E(0,0,220,190,u('cold')),x,y,22),opacity=.15)+particles(t,True)
    return z+R(0,659,540,301,u('lowDark'))+R(0,0,540,211,u('topDark'))
def tag(text,col):
    return T(typ(text,0,6,16,410,col,1.4),270,96)
def cover(k):
    if k==0:
        return museum(1)+tag('BOSTON    /    1990',white)+typ('13 WORKS',260,373,64,364,white,3)+typ('STOLEN',260,447,73,363,gold,3)+endcap('IN 81 MINUTES',257,688,214)
    if k==1:
        return flight(1.52,True)+typ('NASA DID THIS',267,193,49,443,white,3)+typ('ON PURPOSE',266,259,64,442,gold,3)+endcap('14,000 MPH',258,711,181)
    return sea(2.45,True)+typ('3,008 METRES',268,706,59,456,white,3)+typ('DOWN',261,792,98,353,aqua,3)+tag('ANTARCTICA    /    2022',white)
def frame(k,t):
    if k==0:
        if t<2.4:return 3,button(t)
        return 0,museum(t-2.4)+G(typ('81 MINUTES',265,715,54,414,gold,3),opacity=window(t,2.7,3.04))
    if k==1:return 1,flight(t)
    return 2,sea(t)
def render(mode,k):
    st=S.Stage(1080)
    for n in [0,1,2,3]:
        st.plates[n]=st.open(str(Path(f'art/p{n}.png')).encode())
        assert st.status(st.plates[n])==0
    if mode=='cover':
        st.plate(k,0,0,.5)
        st.composite(cover(k))
        pic=Image.frombytes('RGBA',(1080,1920),st.pixels(),'raw','BGRA').convert('RGB')
        pic.save(OUT/(names[k]+'.jpg'),quality=96,subsampling=0)
        return
    path=OUT/(names[k]+'-Test.mp4')
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2','-preset','veryfast','-crf','17','-movflags','+faststart',path],stdin=subprocess.PIPE)
    for i in range(168):
        t=i/30
        plate,z=frame(k,t)
        st.plate(plate,0,0,.5)
        z+=T(R(-173,-14,346,26,'#050d19',rx=4)+typ('RECONSTRUCTION    /    MOTION TEST',0,5,13,321,white),270,868,a=.86)
        st.composite(z)
        p.stdin.write(st.pixels())
    p.stdin.close()
    assert p.wait()==0
if __name__=='__main__':
    for k in map(int,sys.argv[2:] or ['0','1','2']):render(sys.argv[1],k)
