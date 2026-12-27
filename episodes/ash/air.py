"""Airborne sequences. Three camera axes plus a profile tracking shot on rollout."""
from jet import *
def lightning(t,points,n=9):
    rng=random.Random(int(t*17)+437)
    q=''
    for x,y,a in points:
        p=f'M{x} {y}'
        for j in range(n):
            x+=cos(a)*rng.uniform(7,15)+rng.uniform(-7,7)
            y+=sin(a)*rng.uniform(7,15)+rng.uniform(-7,7)
            p+=f'L{x:.1f} {y:.1f}'
        q+=opacity(I(p,'#1ea7ff',6),.33)+I(p,'#75fbff',1.8)+I(p,ice,.7)
    return q
def wing(s,t,name):
    if name=='glass':
        v=interval(t,2.4,4.6)
        s.shoot(z=1.28,cx=.42+.15*v,cy=.56)
        power=.37+.63*ramp(v,.18,.84)
        q=T(wingview(t,power,1055*t),310-53*v,409-44*v+sin(t*12),-5+v*2,1.01+.36*v)
        q+=opacity(grit(t,92,720,'#96cdeb'),.61)
        q+=opacity(lightning(t,[(122,330,-1.7),(458,420,-.9),(375,576,.3)],7),power)
        # Passenger view through a double glazed port. Move out of frame on the cut in.
        q+=R(-64,-60,667,1137,'none','#0f0f27',36,100)
        q+=f'<path fill-rule="evenodd" fill="url(#night)" d="M-35 -80H600V1080H-35Z M270 {35-94*v} Q{555+27*v} {35-94*v} {555+27*v} 270 V610 Q{555+27*v} {862+31*v} 270 {862+31*v} Q{-14-27*v} {862+31*v} {-14-27*v} 610V270 Q{-14-27*v} {35-94*v} 270 {35-94*v}Z"/>'
        q+=R(-14-27*v,44-94*v,582+54*v,813+125*v,'none','#0f0f27',66,242)
        q+=R(19-27*v,79-94*v,515+54*v,742+125*v,'none','#5a7db8',6,203)
        q+=opacity(F('M-54 649 L419 92 L442 92L-52 693Z M55 730L521 98L535 113L85 715Z','#97fcff'),.09)
        return q
    a=name=='flare'
    if a or name=='ignition':
        start=4.6 if a else 38.9
        v=interval(t,start,6.24 if a else 40.68)
        s.shoot(z=1.38,cx=.4+.2*v,cy=.57)
        x=hz(t,5.46,.08) if a else hz(t,39.76,.11)
        power=(1-ramp(t,5.38,5.56)) if a else 0
        spin=(1060*min(t,5.43)+320*max(0,t-5.43)+113*(1-exp(-max(0,t-5.43)*7))) if a else 174*t+min(1.2,max(0,t-39.2))**2*605
        q=P('M-304 -250L400 -76L286 -15L-302 -121Z',u('jet'),nav,3)+P('M26 -158L50 -38L89 -51L118 -119Z',u('mirror'),nav,4)
        q+=T(nacelle(t,spin,power,x),4,0)
        q=view(q,38+14*v,0,1.93+.37*v,-7+3*v+3*x,270,442+x*sin(t*53)*16)
        q+=opacity(grit(t,118,788,ice),.42 if a else .14)
        q+=opacity(B(283,441,388,u('heat')),x*.84)
        return q+haze(cream,x*.25)
    v=interval(t,22.92,24.34)
    s.shoot(z=1.18,cy=.53)
    z=2.15+1.14*v+10.75*v**7
    q=T(rotor(t,1156*t,.23,0),270,436,3,z)
    rng=random.Random(822)
    for i in range(178):
        k=(rng.random()+t*.92)%1
        a=rng.random()*6.28+.47*k*k
        radius=(1-k)**1.68*461+z*28
        x=270+cos(a)*radius;y=436+sin(a)*radius
        q+=T(F('M-4 -1 L-2 -3 L3 0L1 3Z',rng.choice(['#95858c','#524650','#b8a5ae','#2b1d32'])),x,y,a*57.3,1.8-k,.86*(1.9-k),min(1,(1-k)*4))
    return q+haze('#ff9d51',.7*ramp(v,.91,1))

def sky(s,t,name):
    q=''
    if name=='nose':
        f=interval(t,10.63,12.68)
        s.shoot(z=1.12,cx=.45+.09*f,cy=.51)
        s.cloud(t,1,.54)
        q+=T(front(t,-11+7*f,[0]*4),302-62*f,347+96*f,0,.49+.62*f**2)
        q+=opacity(grit(t,90,286,ice),.35)
        q+=opacity(label('24  JUNE  1982',266,576,31,'#fee19a'),ramp(f,0,.18)*(1-ramp(f,.82,1)))
    elif name in ['coast','clear']:
        clear=name=='clear'
        f=interval(t,28.93,31.73) if clear else interval(t,12.68,16.12)
        s.shoot(z=1.21,cx=.42+.16*f,cy=.513)
        s.cloud(t,3 if clear else 1,.86 if clear else .36,y=617-f*388)
        px=109+284*f if clear else 157+224*f
        py=326+174*f+14*sin(4*f)
        angle=12-8*f
        z=.53+.32*f if clear else 1.28-.75*f
        q+=T(side(t),px,py,angle,z)
        if not clear:
            title=label('FLIGHT  009',258,242,48)+label('BRITISH AIRWAYS',258,277,22,'#ffb847')
            q+=opacity(title,ramp(f,.05,.22)*(1-ramp(f,.79,.96)))
        s.composite(q)
        s.cloud(t,1,.86*(1-ramp(f,.02,.57)) if clear else .38)
        s.cloud(t*.9,2,.61,y=635-101*f)
        q=opacity(grit(t,59,628,'#fdfaff'),(.31 if not clear else .51*(1-f)))
    elif name=='final':
        f=interval(t,44.48,46.54)
        s.shoot('port',1.13,.45+.09*f,.55)
        q+=E(258,755,228*f,18,'#090d21')
        q+=T(front(t,5-6*f,[1,0,1,1],1),281-43*f,345+159*f,0,.43+.54*f+.47*f**4)
        for i in range(7):
            x=(i*100+16)%640-50
            q+=B(x,748,18,u('ray'))+B(x,748,2.5,cream)
        q+=opacity(label('JAKARTA',264,252,31,cream),ramp(f,.08,.23)*(1-ramp(f,.79,.97)))
    elif name=='touch':
        v=interval(t,46.54,49.70)
        land=47.83
        roll=max(0,t-land)
        z=1.22+.04*v
        s.shoot('port',1.51,.34+.32*v,.67)
        road=634
        # The main gear pivot stays on the runway through compression and rotation.
        sink=97*(1-ramp(t,46.38,land))
        comp=8*hz(t,47.99,.105)+3*ramp(t,47.82,47.97)
        ang=-4.5*(1-ramp(t,47.86,48.54))
        x=150+218*v
        py=road-sink
        q+=R(-2,road-25,546,500,u('night'))
        for i in range(10):
            ox=(i*79-315*t)%790-110
            q+=B(ox,road-27,12,u('ray'))+B(ox,road-27,2.3,'#fdac54')
            q+=R(ox,road+6,57,1.5,'#465379')
        for i in range(5):
            ox=(i*224-632*t)%1120-309
            q+=R(ox,road+128,165,10,'#7b84a4')
            q+=B(ox,road+194,35,u('bolt'))+B(ox,road+194,4,ice)
        q+=opacity(E(x+28,road,289,11,'#03081b'),.97-.005*sink)
        q+=T(T(side(t,1,comp,roll),24,-67+comp),x,py,ang,z)
        if roll>0:
            rng=random.Random(63)
            for i in range(39):
                dt=roll-rng.uniform(0,.29)
                if dt<0:continue
                q+=opacity(E(x-28-350*dt+rng.gauss(0,22),road-10-dt*rng.uniform(16,90),11+dt*56,6+23*dt,u('glo')),.4*(1-dt))
        q+=opacity(grit(t,8,665,cream,2),.16)
    return q

def mountain(s,t):
    v=t-19.66
    z=1.43-.39*ramp(v,0,2.05)+.26*ramp(v,2.27,3.35)
    x,y,w,h=s.shoot('java',z,.495+.01*sin(v*1.6),.571-.124*ramp(v,.18,2.08)-.13*ramp(v,2,3.28))
    X=x+w*.482;Y=y+h*.592
    s.cloud(v,0,1,X,Y,z)
    q=opacity(B(X,Y-25,214*z,u('heat')),.56+.15*sin(v*12))
    rng=random.Random(521)
    for i in range(134):
        dt=(v+rng.random()*1.37)%1.37
        if dt>v:continue
        vx=rng.uniform(-145,145)
        vy=rng.uniform(128,344)
        px=X+z*(vx*dt+rng.uniform(-61,61))
        py=Y+z*(-15-vy*dt+194*dt**2)
        if py>Y-2:continue
        q+=B(px,py,6,u('heat'))+L(px,py,px-.019*vx,py+.02*(vy-388*dt),cream,1.8)
    q+=opacity(lightning(t,[(116,97,1.39),(178,206,.96),(241,288,2.4)],12),hz(v,2.61,.14))
    q+=opacity(label('MT. GALUNGGUNG',254,623,24,'#ffd481'),ramp(v,.53,.88)*(1-ramp(v,2.65,3)))
    q+=opacity(grit(t,81,220,'#c7afac',.7),ramp(v,1.7,3.1)*.49)
    return q
