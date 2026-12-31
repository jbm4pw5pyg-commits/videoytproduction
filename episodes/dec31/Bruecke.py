from common import *
iron='#102930'
def air(t,y=440):
    a=''
    for i in range(24):
        x=(t*(206+i%7*29)+143*i)%972-207
        yy=y-140+12*i+12*sin(t*3+i)
        a+=T(I('M0 0 q30 -8 75 0 t88 -5',white,.8+i%2*.6),x,yy,5*sin(t+i),a=.29)
    return a
def model(t,flutter=False):
    a=''
    for i in range(12):
        y=-105+18*i
        pts=[]
        for j in range(24):
            x=-268+j*24;p=math.exp(-x*x/18000)
            yy=y+40*sin(4*t+x/68)*p+(18 if y>0 else -18)*p
            pts.append((x,yy))
        a+=G(I('M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts),aqua,1.3),opacity=.53)
        x,y=pts[int((t*8+i*7)%23)]
        a+=B(x,y,3,aqua)
    a+=T(R(-93,-10,186,20,u('ron'),gold,2)+R(-93,-24,8,16,u('steel'))+R(85,-24,8,16,u('steel')),0,0,42*sin(t*4))
    return T(R(-247,-141,494,282,'#071722','#759aab',2,14)+a,268,417,a=.93)
def sea(t,y):
    a=''
    for j in range(50):
        x=(j*133+t*39)%610-55;yy=y+j*5.2+4*sin(3*t+j*.7)
        a+=T(I('M-16 0q15 -5 33 0t21 -2','#bfe0df',1.8),x,yy,s=.31+j*.025,a=.17+.12*sin(2*t+j))
    return a
def deck(t,fail=False):
    a=''
    swing=window(t,32.85,35.6)
    if t<9:swing=.18
    phi=3.19*t
    amt=sin(phi)*swing*.785
    def vert(v,e,dy=0):
        w=47+226*v*v+80*v**7
        h=sin(2*pi*v)
        c=271-15*v
        level=345+305*v*v+338*v**8+(1-swing)*34*sin(9*v-4*t)*sin(pi*v)
        tilt=h*amt
        x=c+e*w*cos(tilt)
        y=level+e*w*sin(tilt)+dy
        return (round(x,2),round(y,2))
    def cable(v,e):
        return (270-16*v+e*(52+244*v*v),175+136*v+133*sin(v*pi))
    def post(x,y,w,h):
        return R(x-w/2,y,w,h,u('steel'),iron,2)+R(x-w*.38,y,w*.33,h,'#386466')+R(x+.7,y,w*.35,h,'#172e33')
    for x in [218,322]:a+=post(x,163,14,237)
    for y in [169,209,250,284]:
        a+=L(218,y,322,y,iron,9)+L(219,y-3,321,y-3,'#628384',2)
        if y<250:a+=I(f'M224 {y+5}l91 30M224 {y+35}l91 -30','#33525a',5)
    for x in [221,319]:
        a+=R(x-22,394,44,16,'#7f8476',iron,1)
    for e in [-1,1]:
        a+=I('M'+' L'.join('%.2f %.2f'%cable(j/32,e) for j in range(33)),iron,5)
    for j in range(32):
        v=j/32;b=(j+1)/32
        delay=67.59+abs(j-16)*.083
        fall=max(0,t-delay) if fail and 10<=j<=22 else 0
        drop=min(730,137*fall**2)
        if drop>290:continue
        slope=fall*17*sin(j*91)
        def p(q,e,u=0):return vert(q,e,drop+(slope if q==b else -slope)+u)
        for e in (-1,1):
            if j%2==0 and fall==0:
                a+=L(*cable(v,e),*p(v,e),iron,1.1+v)
            elif fall>0:a+=L(*cable(v,e),cable(v,e)[0]+18*sin(t*6+j),cable(v,e)[1]+72,iron,1.4)
        a+=poly([p(v,-1),p(v,1),p(b,1),p(b,-1)],'#4c5253' if j%4 else '#535756','#40494d',.7)
        if j%2==0:a+=L(*p(v,0),*p(b,0),'#e7d6a5',1.2+v*1.6)
        for e in (-1,1):
            a+=L(*p(v,e*.87),*p(b,e*.87),'#bdbdab',1+2*v)
            a+=L(*p(v,e),*p(b,e),iron,4+4*v)
            h=-9-14*v
            a+=L(*p(v,e),*p(v,e,h),iron,2+1.6*v)+L(*p(v,e,h),*p(b,e,h),'#517777',2+v)
            a+=L(*p(v,e,h*.55),*p(b,e,h*.55),iron,1.8)
    if fail:
        for i in range(66):
            q=t-69-.007*(i%20)
            if 0<q<2.1:
                x=263+sin(i*32.4)*(28+92*q)
                y=520-(56+i%27*4)*q+138*q*q
                if y<538:a+=T(E(0,0,8+q*13,12+q*19,u('haze')),x,y,29*sin(i),a=.66*(1-q/2.1))
    for j in range(32):
        v=j/32
        if fail and 10<=j<=22 and t>67.59+abs(j-16)*.083:continue
        for e in (-1,1):
            a+=L(*vert(v,e,-9-14*v),*vert((j+1)/32,e,-9-14*v),'#375054',2.4)
    return a
def scene(st,t):
    if t<3.96 or 16.97<t<24.72 or 43.38<=t<51.27:
        plate(st,2,1,t,-.06 if t>17 else .12,0,1.04)
        if t<4 or t>43:return model(t)+chip('WIND TUNNEL   /   SCALE MODEL' if t<4 else 'TORSIONAL FLUTTER')
        a=shade('#100c09',.11)+dust(t,16)
        p=window(t,17.33,21.69)
        for i in [-1,1]:
            a+=I(f'M92 {520+i*8} l{334*p} {-92*p}','#582b1c',3)
            for j in range(int(p*12)):
                a+=L(93+28*j,511+i*8-j*7.7,99+28*j,502+i*8-j*7.7,'#3b261b',2)
        return a+chip('THE PROPOSED WIND DEFLECTORS' if t>20.3 else 'THE ENGINEERING STUDY')
    if 24.72<=t<30.7:
        plate(st,2,2,t,0,.0,1.13)
        return sea(t,559)+air(t,382)+chip('NOV 7   /   9:30 AM   /   42 MPH')
    if 52.3<=t<55.55 or 59.79<=t<66.16:
        plate(st,2,3,t,-.17,0,1.03)
        a=shade('#0f1c25',.10)
        for i in range(57):
            y=(i*89+t*(21+i%6*5))%435+134;x=(i*211)%449
            a+=T(E(0,0,1,5,white),x,y,5,a=.21)
        return a+chip('TUBBY   /   INSIDE THE CAR')
    if t>70.61:
        plate(st,2,5,t,.03,.01,1.04)
        return sea(t,498)+air(t,400)
    if 55.55<=t<59.79:
        plate(st,2,4,t,.01,.02,1.1)
        return air(t)+chip('THE ROAD WAS STILL TWISTING')
    plate(st,2,0,t,.1,.1,1.12)
    z=shade('#071923',.18)+sea(t,427)+deck(t,t>=66.15)+air(t,339)
    if 9<=t<17:z+=chip('TACOMA NARROWS   /   JULY 1940')
    if 33<=t<43.38:z+=chip('10:03 AM   /   THE TWIST' if t<38.8 else '10:07 AM   /   UP TO 45°')
    if t>66.1:z+=chip('11:02 AM   /   THE DECK FALLS')
    return z
