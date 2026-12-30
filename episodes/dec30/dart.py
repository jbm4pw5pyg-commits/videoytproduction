from platform30 import *
from math import sqrt
S.defs+=grad('space',['#020512','#061227','#030613','#000106'])+grad('stone30',['#fff5d5','#baab93','#877e75','#41434b','#171c29','#0c101c'],False,'x1=".07" y1=".11" x2=".8" y2=".74"')+grad('edge30',['#c7e9fc:0','#04101f:.12','#000413:.95'],True)
@lru_cache(maxsize=3)
def rock(k):
    rd=seed(96+k);rr=1 if k else .55
    shape='M'+'L'.join(f'{(100+rr*rd.uniform(-6,6))*cos(j*pi/32)} {(87+rr*rd.uniform(-7,7))*sin(j*pi/32)}' for j in range(64))+'Z'
    z=F(shape,u('stone30'))
    rough=''
    for i in range(204):
        x=rd.uniform(-104,98);y=rd.uniform(-92,92);s=rd.random()**3*16+1
        rough+=T(F('M-1 .4L-.51 -.72L.05 -.93L.85 -.34L1 .52L.16 .92Z','#050913')+F('M-1 .4L-.51 -.72L.05 -.93L.33 -.42L-.3 .4Z','#fff2d6')+F('M.33 -.42L-.3 .4L1 .52Z','#7d8079'),x,y,rd.random()*47,s,s*rd.uniform(.4,.99),rd.uniform(.18,.62)*clamp(.65-(x+y)*.005))
    return z+clip('srock'+str(k),F(shape,'white'),rough+opacity(E(0,0,165,161,u('edge30')),.77))
def sky(st,t):
    background(st,4,1.22,248+24*sin(.045*t),492+34*cos(.07*t))
    return shade('#000715',.58)+''.join(opacity(B(540*a,960*b,.38+c**6*1.3,'#ffffff'),.49+.43*sin(t*f*2+d*6)) for a,b,c,d,e,f in dust[:52])
def targets(q,front=False,larger=False):
    xx=250+187*cos(q)
    yy=403+66*sin(q)
    v=T(rock(0),251,403,-9,1.02)
    s=T(rock(1),xx,yy,12*sin(q),.24+.043*sin(q))
    return E(250,403,187,66,'none','#8eadc4',1.25)+(v+s if sin(q)>0 else s+v)
def lock(x,y,b=38,c=aqua):
    z=''
    for i in range(4):z+=T(I(f'M{-b+15} {-b}H{-b}V{-b+15}',c,2.1),x,y,i*90)
    return z
def tracking(t):
    x=350+40*cos(.72*t)
    y=409+45*sin(.72*t)
    q=window(t,1.56,2.64)
    xx=250*(1-q)+x*q;yy=380*(1-q)+y*q
    return T(rock(0),154-44*t,392,-t,1.42+.14*t)+T(rock(1),x,y,6*t,.37+.09*t)+lock(xx,yy,119-q*54,gold if q<1 else aqua)+opacity(typ('DIMORPHOS',xx,yy+97,20,167,aqua,1.6),q)
def curve(t):
    q=(t-39.1)*pi/2.95
    x=258-184*cos(q)
    y=348
    primary=T(rock(0),258,y,5,.88)
    moon=T(rock(1),x,y-5,0,.225)
    d=math.exp(-((x-258)/72)**4)
    z=(primary+moon if sin(q)>0 else moon+primary)+opacity(E(247,y,210,157,u('cold')),.15*(1-d))
    z+=label('REFLECTED LIGHT  /  SCHEMATIC',t-39.1)
    z+=R(53,490,412,138,'#041020','#29435e',1,5)+L(77,536,438,536,'#7590a0',1)+L(77,607,438,607,'#526686',1)
    phase=clamp((t-39.1)/7.6)
    points=[]
    for j in range(1+round(phase*132)):
        u1=j/132
        points.append((77+361*u1,531+60*math.exp(-((184*cos(u1*7.6*pi/2.95))/72)**4)))
    z+=I('M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in points),aqua,3)+B(*points[-1],5,gold)
    z+=typ('TIME  →',380,514,14,100,white)
    return z
def scene(st,t):
    z=''
    if t<6.45:
        background(st,1,1.03+.03*sin(.43*t),270,480)
        z=flight(t*.67)
        z+=label('DART    /    PLANETARY DEFENCE',.35)
    elif t<11.36:
        z=sky(st,t)+T(rock(1),276,406,t*2,1.32+(t-6.3)*.075)
        z+=lock(276,413,183)
        z+=T(typ('DID IT MOVE?',0,4,31,353,gold,2),260,619,a=window(t,6.83,7.53))
        z+=label('DIMORPHOS',t-6.42)
    elif t<23.03:
        a=t-11.36
        z=sky(st,t)+targets(a*.52+.38)
        z+=label('26 SEPTEMBER 2022' if t<17.78 else 'NO THREAT TO EARTH' if t<19.7 else 'DIDYMOS + DIMORPHOS',a)
        if t<17.78:z+=T(spacecraft(a),30+36*a,600-10*a,-12,.27)
        if t>19.65:
            x=250+187*cos(a*.52+.38);y=403+66*sin(a*.52+.38)
            z+=lock(x,y,39)+L(x,y+39,249,560,aqua,1.2)+tex('DIMORPHOS',591,aqua,21)
    elif t<26.69:
        z=sky(st,t)+tracking(t-23.03)+label('AUTONOMOUS TARGETING',t-23.03)
    elif t<31.19:
        a=t-26.69
        v=window(t,26.68,31.4)
        background(st,1,1.1+3.45*v*v,297,490+150*v,269,399)
        z=shade('#132331',.19)+label('CAMERA VIEW    /    ILLUSTRATION',a)
        z+=lock(260,441,188)+I('M248 442H272M260 430V454',white,1.5)
        for j in range(10):
            z+=opacity(R(0,(a*136+103*j)%960,540,2,'#deeffd'),.09)
    elif t<35.18:
        background(st,1)
        z=flight((t-31.19)*1.12+2.35)+label('IMPACT    /    ~14,000 MPH',t-31.16)
    elif t<39.1:
        a=t-35.18
        background(st,19,1.02+.31*window(a,0,4.1),294,411)
        z=label('TELESCOPES ON EARTH',a)
        for i,(b,c,e,d,f,g) in enumerate(dust[:29]):
            z+=opacity(B(534*b,270*c,1+e*.5,'#cce8fe'),.44+.4*cos(2*t+g*6))
    elif t<46.7:
        z=sky(st,t)+curve(t)
    elif t<54.89:
        a=t-46.7
        z=sky(st,t)+targets(.2+a*2*pi/4.15)
        z+=label('BEFORE IMPACT' if t<50.96 else 'MINIMUM CHANGE FOR SUCCESS',a)
        z+=tex('11 H 55 MIN' if t<50.96 else '73 SECONDS',608,gold,46)
    elif t<60.16:
        a=t-54.89
        background(st,1,1.25,287,551)
        z=flight(3.24+a*.38)+label('EJECTA AND RECOIL',a)
        if a>1.56:
            z+=T(F('M-5 0V-116H-15L0 -145L15 -116H5V0Z',aqua),246,461,-13,.82)+typ('EJECTA',180,294,19,161,aqua,2)
            z+=T(F('M-5 0V-116H-15L0 -145L15 -116H5V0Z',gold),276,506,167,.73)+typ('RECOIL',369,576,18,125,gold,2)
    else:
        a=t-60.16
        z=sky(st,t)+targets(.14+a*1.28)
        z+=label('ORBITAL PERIOD CHANGE',a)
        z+=tex('−32 MIN 42 S' if a<3.36 else '−33 MIN 15 S',581,gold,42)+tex('IMMEDIATELY AFTER IMPACT' if a<3.36 else 'AFTER SEVERAL WEEKS',621,aqua,19)
    return z+R(0,645,540,315,u('lowDark'))
if __name__=='__main__':encode(1,scene,sys.argv)
