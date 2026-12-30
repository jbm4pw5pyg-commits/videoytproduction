from platform30 import *
from math import degrees,atan2,hypot,sqrt
S.defs+=grad('sail',['#f6e8ba','#c39f68','#76614d'],False,across)+grad('gunwale',['#d3874b','#763b20','#251920','#111d25'])+grad('seaFront',['#699198','#155268','#0a2939','#041725'])+grad('deepBlue',['#0c465b','#041929','#00101e'])+grad('pack',['#fffbef','#aec9cd','#3a677c','#21354f'])+grad('lamp30',['#fffce7:.85','#96def6:.4','#337f9f:0'],False,across)+grad('robe',['#f2c088','#744f36','#392c2a','#20222d'],False,across)
waterfx=C.CDLL('./water.so').water
waterfx.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_float,C.c_float]
waterfx.restype=None
def waves(st,t,y,amp):
    st.flush(st.surface)
    if not hasattr(st,'buf'):
        st.buf=C.create_string_buffer(8*st.w*st.h)
        st.c.cairo_surface_mark_dirty.argtypes=[C.c_void_p]
    p=st.data(st.surface);n=4*st.w*st.h
    C.memmove(st.buf,p,n);C.memmove(C.addressof(st.buf)+n,p,n)
    waterfx(st.buf,st.w,st.h,t,y,amp)
    C.memmove(p,st.buf,n);st.c.cairo_surface_mark_dirty(st.surface)
weather=gen(24,178)
def snow(t,p=1):
    a=''
    for i,(m,n,b,g,w,k) in enumerate(weather[:int(157*p)]):
        x=(m*610+t*(28+197*b)+11*sin(t*3+9*w))%610-45
        y=(n*1030+t*(13+54*b)+7*sin(b*18+t*2))%1030-25
        a+=opacity(L(x,y,x+1+b*b*6,y+1.5*b,'#fff9e0',.38+1.48*b**3),.12+g*.64)
    return a
def callout(n,tt,y=166):
    return label(n,tt,y)
def wake(t,base,span=180,alt=1):
    z=''
    for i,(a,b,c,h,f,k) in enumerate(weather[:105]):
        q=(t*(.9+f)+b)%1
        x=base[0]+(1-2*q)*span*.63+a*15
        y=base[1]+6*sin(a*24+q*7)+q*8-4*q*(1-q)*h**4*62*alt
        z+=opacity(E(x,y,1+3*c,.33+1.08*k,'#efffff'),(1-q)*.86)
    return z
def skiff(t,full):
    z=''
    if full:
        for xx,h in [(-47,82),(25,133)]:
            z+=L(xx,0,xx-3,-h,'#211821',3)+L(xx-1,0,xx-4,-h,'#dea879',.8)
            z+=L(xx-3,-h+6,91 if xx>0 else -91,0,'#2c2523',.95)
            z+=T(P(f'M{xx-4} {-h+10}Q{xx-70} {-h*.54} {xx-58} -29L{xx-4} -24Z',u('sail'),'#382923',1.2)+I(f'M{xx-13} {-h+32}Q{xx-40} {-h*.55} {xx-39} -29','#876341',.9),0,0,s=1+.016*sin(t*6))
        z+=P('M30 -122Q64 -65 78 -22L38 -27Z',u('sail'),'#513b2b',1.2)
        z+=L(-50,-76,22,-127,'#432d28',.8)
    z+=E(0,-12,89,13,'#291d18','#e3b073',2)
    for i in range(6):
        x=-57+i*21;y=-21+2*sin(3*t+i*.25)+(2 if i%2 else -1)
        z+=E(x,y+3,7,10,['#513c2b','#322d2a','#885834'][i%3],'#131a21',1)
        z+=B(x-1,y-6,5,'#301d18','#c29b79',.8)+B(x,y-7,4,'#352623')
    if full:z+=P('M-80 -13L-70 -25L-27 -20L-18 -14L35 -17L51 -26L89 -17L59 -8L-80 -10Z','#9e8059','#c9aa75',1)
    z+=P('M-96 -23Q-7 -4 96 -29L74 10Q-10 33 -78 9Z',u('gunwale'),'#1a1b1b',2)
    for y in (0,5,10,15):
        z+=I(f'M{-93+y*.64} {-21+y}Q-6 {1+y} {93-y*.61} {-26+y}','#bc8a59',1.8 if not y else .7)
    for i in (-72,-54,-21,14,54,71):
        z+=L(i,-17,i+1,-7,'#251d1c',1.7)
    return z
def boat(t,offshore=False):
    a=t-(31.9 if offshore else 25.35)
    x=166+32*a if not offshore else 116+29*a
    q=1.88*t-.008*x
    v=sin(q);b=27 if offshore else 11
    y=(534 if offshore else 557)+b*v+6*sin(3.2*t)
    r=-(12 if offshore else 6)*cos(q)+2*sin(t*4.2)
    s=.96+.11*sin(t*.4) if offshore else .51
    z=T(skiff(t,offshore),x,y,r,s)
    z+=T(wake(t,(0,7),166,1.3),x,y,r,s)
    if not offshore:
        for j in (1,2):
            z+=T(skiff(t+.41*j,False),x+168*j-64,503-27*j+6*sin(q+j),r*.73,.34-.058*j)
    # A near crest occludes the hull, travelling in phase with pitch and heave.
    # Break the near foam into separate irregular crests ending at the sides.
    for j in range(13):
        dist=100-4*j
        points=[(i,6+j*1.63+4*sin(i*.054+t*4)+3*sin(i*.142+t*6)+1.4*sin(.42*i+j)) for i in range(-dist,dist,3)]
        path='M'+'L'.join(f'{xx:.2f} {yy:.2f}' for xx,yy in points)
        z+=T(opacity(I(path,'#c4dddd' if j in (0,1,6) else ('#14313a' if j%2 else '#30505a'),2.7 if j>1 else 1.3),(.89-.057*j)),x,y,r,s)
    z+=T(wake(t+.21,(0,11),151,1.3),x,y,r,s)
    z+=wake(1.7*t,(x+82*s,y+1.35*r*s),32,1.65)
    return z
def hikers(t,k):
    # World-space alternating foot plants. The swing foot clears the slope.
    x=123+k*86+18*t
    def surf(x):return 706-.50*x
    def boot(offset):
        phase=t*1.14+offset
        step=phase%1
        fixed=x-(18/1.14)*step
        p=clamp((step-.57)/.43)
        a=fixed+(18/1.14)*(p*p*(3-2*p))
        return a,surf(a)-5.8*sin(pi*p)
    foot=[boot(0),boot(.5)]
    hip=(x-2,surf(x)-20.6+1.25*cos(4*pi*t*1.14))
    z=''
    for j,(xx,yy) in enumerate(foot):
        z+=opacity(T(E(0,0,18,3,'#493f5a'),xx-10,yy+4,-24),.32)
        ax,ay=hip;dx=xx-ax;dy=yy-ay
        dist=hypot(dx,dy);off=sqrt(max(0,14**2-(dist/2)**2))
        knee=((xx+ax)*.5+dy/dist*off,(yy+ay)*.5-dx/dist*off)
        color=['#262733','#433831'][j]
        z+=L(ax,ay,*knee,color,7)+L(*knee,xx,yy-2,color,5.3)+L(xx-1.6,yy-.4,xx+4,yy-3,'#121924',4)
        z+=L(knee[0]-1.5,knee[1]+3,xx-1,yy-3,'#ad9769',1)
    ax,ay=hip
    z+=T(P('M-7 0L-5 -14Q1 -24 7 -14L9 2L-6 4Z',u('robe'),'#252531',.9)+R(-11,-17,8,17,'#614534','#362922',1.5,2)+B(2,-20,5.9,'#694127','#20222c',1)+E(4,-20,3.8,4,'#27202b')+I('M-3 -23Q3 -29 7 -21','#e7c68e',1.25),ax,ay,23+3*sin(t*7))
    ang=2*pi*1.14*t
    # The pole tip stays at its plant during stance and swings clear.
    tx,ty=foot[0]
    tx+=16;ty-=8
    hand=(tx-3,ty-22)
    z+=L(tx,ty,hand[0]-.7,hand[1]-6,'#221d22',1.4)+L(ax+5,ay-12,ax+7,ay-5,'#392c25',5)+L(ax+7,ay-5,*hand,'#65472a',4.4)+B(*hand,2.4,'#1b1924')
    return z
def sub(t,x,y,s):
    # Schematic untethered yellow survey vehicle, lights and side thrusters.
    z=opacity(F('M32 -8L410 -102L416 169L31 5Z',u('lamp30')),.55)
    z+=P('M-66 -20L27 -21Q51 -20 56 1L43 17H-65Z',u('amber'),'#161926',2)
    z+=R(-53,-24,87,9,'#ffb729','#201d21',1.2,3)+R(-58,6,104,11,'#172a36','#74633f',1.3,3)
    z+=R(-50,-29,22,6,'#abc8c5','#0d1920',1,2)+R(-28,-28,51,5,'#10232e')
    for i in (-41,15):
        z+=B(i,-5,9,'#182c35','#b39148',2)+B(i,-5,4,'#090f1a','#5d767a',1)
        z+=L(i+3*cos(t*22),-5+3*sin(t*22),i-3*cos(t*22),-5-3*sin(t*22),'#9ca8a3',1)
    z+=L(-65,16,41,17,'#b3c5cc',2.4)+R(40,-13,15,21,'#1d3340','#a4a8aa',1,4)
    for j in (-7,2): z+=B(52,j,3,'white')+E(54,j,19,21,u('glo'))
    z+=R(-66,-6,9,13,'#121827')+B(-67,-2,2.5,'#ff532d')
    return T(z,x,y,8+3*sin(t*1.4),s)
def crack(t):
    q=window(t,19.02,19.66)
    z=I('M149 420L207 444L223 427L244 421L275 405L317 401L374 374L400 324','#130f19',q*6+.001)
    for j,(a,b,c,d,e,f) in enumerate(weather[:65]):
        dt=t-19.35-.26*a
        if dt<0:continue
        X=265+(b-.5)*422*dt;Y=431-218*dt*c+320*dt*dt
        z+=T(F('M-7 -1L8 -.6L2 2L-3 1Z',['#fff5cd','#c5976a','#634222','#ecffff'][j%4]),X,Y,dt*450*d+e*180,.27+f**3*1.3)
    return z
def scene(st,t):
    if t<5.96:
        z1=3.0-.45*window(t,.1,3.7)+.42*window(t,3.7,6)
        background(st,2,z1,315-16*window(t,.2,3),512,260,457)
        z=spot(130+160*window(t,.15,2.3),446,176+20*sin(t)) + opacity(R(0,0,540,374,u('topDark')),.98)+particles(t,True)
        z+=callout('WEDDELL SEA     /     3,008 M',t-.12)
    elif t<10.28:
        a=t-5.96
        background(st,5,1.25-.23*window(a,0,4.6),258,428)
        z=snow(t,.56)+opacity(E(48,283,248,275,u('ray')),.15)+callout('ANTARCTICA     /     1915',a)
    elif t<13.75:
        a=t-10.28
        background(st,5,1.64+.24*window(a,0,4),330-60*window(a,0,4),493)
        z=snow(t)+label('ENDURANCE',a)
    elif t<18.62:
        a=t-13.75;f=window(a,0,5)
        background(st,5,1.33-f*.21,290,546-57*f)
        z=snow(t,.8)+callout('TRAPPED IN PACK ICE',a)
        # Shearing sheets of foreground ice, textured with fissures and spindrift.
        for k in (0,1):
            zz=''
            for j,(A,B1,C1,D1,E1,F1) in enumerate(weather[:48]):
                xx=A*175-132
                yy=B1*91+16+xx*.035
                zz+=T(P('M-28 1L-14 -7L5 -13L18 -8L32 2L22 15L-11 20Z',u('pack'),'#95b3c1',.48)+F('M-28 1L-14 -7L5 -13L18 -8L32 2L13 1L5 6L-14 3Z','#cedde4' if j%2 else '#f7ede3')+I('M-22 0L-11 2L3 1L5 -6M12 6L22 4L19 11','#8daaba',.75),xx,yy,19*(D1-.5),.22+1.23*C1)
            z+=T(zz,-20+f*97 if not k else 560-f*97,530+55*k,5-k*7,1 if not k else -1,1,a=.83)
        z+=snow(t+6,.27)
    elif t<20.59:
        a=t-18.62
        q=window(a,.2,.9)
        background(st,11,1.12+.27*q,258+5*exp(-((a-.94)/.26)**2)*sin(67*a),430+q*29)
        z=crack(t)+snow(t,.4)
    elif t<25.38:
        a=t-20.59
        background(st,6,1.53-.48*window(a,0,5.1),242+a*9,441)
        z=snow(t,.79)+callout('28 MEN     /     ON THE ICE',a)
    elif t<27.88:
        background(st,7,1.19,266+5*sin(t),527+5*cos(3*t))
        waves(st,t,369,.98)
        z=boat(t)+snow(t,.25)
    elif t<31.91:
        a=t-27.88
        background(st,7,1.02+.31*window(a,0,4.4),230,375)
        waves(st,t,446,.98)
        z=snow(t,.18)+callout('ELEPHANT ISLAND     /     1916',a)
    elif t<40.32:
        a=t-31.91
        background(st,8,1.14+.06*sin(.72*a),270+7*sin(a),480+4*sin(2*t))
        waves(st,t,403,1.37)
        z=boat(t,True)+snow(t,.28)+callout('JAMES CAIRD' if a<4.34 else '800 MILES TO SOUTH GEORGIA',a if a<4.34 else a-4.34)
    elif t<47.7:
        a=t-40.32; q=window(a,0,7.4);s=1.06+.34*q
        cx=252+65*q;cy=510+28*q
        background(st,9,s,cx,cy)
        z=T(''.join(hikers(a+k*.2,k) for k in range(3)),270-s*cx,480-s*cy,0,s)+snow(t,.78)+callout('SOUTH GEORGIA',a)
    elif t<51.24:
        a=t-47.7
        background(st,10,1.34-.28*window(a,0,3.8),244,460)
        z=opacity(E(390,144,295,231,u('ray')),.13+.02*sin(a))+snow(t,.09)
        z+=opacity(T(R(-142,-39,284,78,'#081522',rx=5)+typ('28 / 28',0,1,39,229,gold)+typ('SURVIVED',0,25,17,238,white),247,248),window(a,.31,.89)*.96)
    elif t<53.79:
        a=t-51.24
        z=R(0,0,540,960,u('deepBlue'))+particles(t,True)
        z+=opacity(T(typ('1915',0,-75,46,340,white,1)+L(0,-52,0,27,aqua,2)+typ('2022',0,93,65,344,aqua,1),257,406-26*a),window(a,0,.32))
    elif t<60.18:
        a=t-53.79
        background(st,12,1.21,227+a*14,483)
        z=spot(79+89*a,540,380)+sub(t,-26+69*a,323+15*sin(t)+a*17,1.4-a*.083)+particles(t,True)+callout('ENDURANCE22     /     SEARCH',a)
    elif t<63.07:
        a=t-60.18
        background(st,12,1.28,247,574)
        z=shade('#021423',.62)+particles(t,True)
        z+=T(B(0,0,8,'none',aqua,2)+B(0,0,3,aqua)+typ('RECORDED POSITION',0,-24,18,327,aqua,1)+L(0,14,0,15+211*window(a,.22,1.5),gold,2)+opacity(B(0,237,11,gold)+typ('WRECK',0,278,24,315,gold,2)+typ('~4 MI SOUTH',90,127,18,157,white,2),window(a,1.28,1.65)),246,276)
        z+=label('SEARCH AREA     /     SCHEMATIC',a)
    elif t<64.45 or 66.31<=t<69.52:
        a=t-63.07 if t<64.45 else t-66.31+1.4
        background(st,13,1.06+.3*window(a,0,5.5),298,529,268,456)
        z=spot(94+a*75,483,309,'#000b15',.74)+particles(t,True)
    elif t<66.31:
        a=t-64.45
        background(st,2,2.29+.17*a,290,261,274,447)
        z=spot(236+a*45,421,257)+particles(t,True)
    elif t<76.02:
        a=t-69.52
        q=window(a,3.3,5.78)
        background(st,2,1.03+1.55*q,270+29*q,440+64*q,261,434)
        z=spot(114+209*window(a,0,2.66)-61*q,435,368-122*q,'#000910',.80)+particles(t,True)
    else:
        a=t-76.02
        q=window(a,0,4.75)
        background(st,2,2.58-1.48*q,299-30*q,504-43*q,261,434)
        z=spot(266,433,246+165*q)+particles(t,True)
        z+=opacity(T(R(-180,-39,360,87,'#001421',rx=7)+typ('ORIGINAL NAME   /   1912',0,-9,16,306,aqua)+typ('POLARIS',0,34,41,321,gold,0,True),257,240),window(a,3.92,4.12))
    return z+R(0,601,540,359,u('lowDark'))
if __name__=='__main__':encode(2,scene,sys.argv)
