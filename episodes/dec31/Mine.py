from common import *
iron='#1e1916'
def note(x,y,z):
    a=R(-158,-88,316,177,u('lightpaper'),iron,2,4)
    for i in range(7):a+=L(-155,-63+i*23,155,-63+i*23,'#c7aa86',.6)
    for i,text in enumerate(['Estamos bien','en el Refugio','los 33']):
        a+=title(text,0,-34+i*55,39 if i<2 else 54,282,'#a32a19',0,True)
    a+=T(R(-42,-17,84,34,'#bd9863'),-121,-76,-13,a=.76)+T(R(-42,-17,84,34,'#bd9863'),126,72,-29,a=.76)
    return T(a,x,y,-6,z)
def drill(t,y,s=1):
    a=R(-36,-1120,72,1098,u('steel'),iron,2)
    for i in range(18):
        yy=-72-i*45
        a+=R(-37,yy,74,9,u('ron'))
        a+=R((t*162)%59-33,yy+11,6,30,iron)
    a+=R(-51,-104,102,79,u('steel'),iron,2,6)
    for i in range(7):
        x=-55+(t*162+i*15)%105
        a+=P(f'M{x} -54 l9 -5 l3 49 l-7 11Z',u('steel'),iron,1)
    return T(a,267+s*sin(t*39),y,0,s)
def capsule(t,y):
    a=L(0,-1200,0,-184,'#141719',6)+L(1,-1200,1,-184,'#f3c874',1.2)
    a+=I('M-34 -135 L-12 -182 L12 -182 L34 -135','#ecab24',7)+R(-44,-137,88,253,u('steel'),iron,3,7)
    a+=R(-42,-134,84,69,'#e3dbca',rx=4)+R(-42,-64,84,97,'#103b69')+R(-42,30,84,82,'#a3281e')
    a+=R(-30,-112,60,78,iron,'#e8c68b',3,5)+E(0,-71,19,21,u('shadow'))+F('M-28 -36 Q-5 -80 28 -36Z','#dc6926')
    a+=E(0,-81,20,13,u('amber'))+R(-23,-80,46,5,gold)+B(0,-80,6,white)+E(0,-80,45,43,u('ray'))
    for i in range(-4,5):a+=L(i*9,-26,i*9,88,'#0e1e28',2)
    for i in range(12):a+=L(-36,-23+i*10,36,-23+i*10,'#0c1820',1.4)
    for x in [-42,42]:
        a+=R(x-4,-126,7,232,u('steel'))
        for yy in [-123,92]:
            a+=R(x-9,yy,18,23,iron,rx=4)+B(x,yy+10,6,u('steel'))
    a+=R(-45,99,90,17,u('ron'))+title('FÉNIX',0,-14,16,76,white,1)
    return T(a,270,y,0,1)
def eye(t):
    x=268+116*sin(t*.71);y=388+112*cos(t*1.04)
    return spot(x,y,333,'#080501',.78)+T(E(x,y,125,133,u('ray')),a=.34)+dust(t)
def scene(st,t):
    if t<8.14 or 39.9<t<43.03:
        plate(st,1,0,t,.08)
        y=740-211*window(t,.35,4.91) if t<8.14 else 555-46*window(t,40,43)
        return shade('#120f0c',.23)+drill(t,y,1.52)+note(272,y-84,.79+.21*window(t,3.8,5.6))+dust(t,16)+chip('DAY 17   /   THE MESSAGE')
    if 12.71<=t<16.2 or 28.9<=t<32:
        plate(st,1,0,t,.22,.03,1.09)
        return T(E(302,381,159,165,u('ray')),a=.27+.15*sin(t*5))+chip('ATACAMA   /   AUG 5, 2010' if t<18 else 'THE SURFACE   /   CHILE')+dust(t)
    if 16.2<=t<20.25 or 36.55<t<=39.9:
        plate(st,1,1,t,0,0,1.14)
        a=eye(t)
        if t>=36:a+=drill(t,100+310*window(t,36.55,39.6),.76)
        for i in range(39):
            v=(.39*t+i*.213)%1
            x=268+sin(i*54)*((90+v*120) if t>36 else 299)
            y=(355 if t>36 else 155)+v*v*393
            a+=T(poly([(-6,1),(3,-5),(7,5),(-1,7)],'#5d442c',iron,.8),x,y,v*490,.3+i%6*.21,a=1-v**4)
        return a+chip('≈ 700 METRES BELOW' if t<23 else 'AUG 22   /   BREAKTHROUGH')
    if 20.25<=t<28.9:
        plate(st,1,2,t,.28 if t>26.4 else -.25,.08,1.16)
        a=eye(t)
        if t>26.4:
            for i in range(3):
                v=(t*1.3+.33*i)%1
                a+=T(E(0,0,3,6,u('cold')),290,215+v*v*161,a=.75)
        return a+chip('TWO DAYS OF FOOD' if t<24 else 'THE EMERGENCY RATIONS')
    if t>=69.45:
        plate(st,1,5,t,-.16)
        return T(E(393,178,368,206,u('ray')),a=.66+.16*sin(t*3))+chip('DAY 69   /   ALL 33 RESCUED')+dust(t,23)
    if 55.65<=t<58.9:
        plate(st,1,4,t,.03,0,1.15)
        return dust(t)+chip('THE FIRST PASSENGER')+T(E(266,206,125,132,u('ray')),a=.3+.11*sin(6*t))
    plate(st,1,3,0,0,0,1.03)
    a=shade('#06090c',.23)
    if 32<=t<36.55:
        for i in range(4):
            q=window(t,32+i*.8,33.48+i*.8)
            x=[120,434,188,295][i];y=q*[452,514,378,598][i];X=x+(273-x)*q*.43
            a+=L(x,0,X,y,iron,12)+L(x,0,X,y,gold,2)+B(X,y,6,white)
        return a+L(204,617,355,621,iron,22)+chip('THE SEARCH   /   NARROW BORES')
    broad=window(t,48.5,53.35)
    r=23+48*broad
    a+=R(270-r,-5,r*2,975,'#0b0c0e','#876337',4)
    for x in [270-r,270+r]:
        a+=R(x-5,-10,10,980,u('steel'))
        for j in range(13):a+=R(x-7,75*j,14,9,iron)
    if t<12.71 or 48.4<=t<55.65:
        y=247+288*window(t,8,12.7) if t<12.71 else 173+416*window(t,48.4,55.25)
        a+=drill(t,y,r/54)
        a+=chip('TOO SMALL FOR A PERSON' if t<13 else 'OCT 9   /   A WIDER SHAFT')
        a+=T(E(269,y,72,92,u('ray')),a=.5+.3*sin(t*14))
    elif t<48.4:
        y=157+(t-43)*98
        a+=L(270,0,270,y,white,2)+R(255,y,30,107,u('steel'),iron,1,8)+R(256,y+13,28,13,'#e96522')+R(256,y+85,28,13,'#e96522')+chip('SUPPLIES   /   LIFELINE')
    else:
        y=108+491*window(t,58.9,62.9) if t<63.14 else 651-471*window(t,63.14,66.09) if t<66.09 else 610-379*window(t,66.09,69.48)
        a+=capsule(t,y)+chip('RESCUER   /   DESCENT' if t<63.14 else 'ONE AT A TIME   /   ASCENT' if t<66.09 else 'THE LAST MINER   /   33')
    return a+dust(t,22)
