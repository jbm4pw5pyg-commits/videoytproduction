"""One aircraft across cabin, exterior, glide and landing."""
from cut import *
import cabin,air
def charge(t,p,i,power):
    c,a,b=p[i*5:i*5+3]
    x,y=c
    ux,uy=a-c
    vx,vy=b-c
    if not (power>0 and -140<x<700 and -140<y<1090):return ''
    rng=random.Random(i*6381+int(t*18))
    q=opacity(B(0,0,1.9,u('bolt')),.46+.1*sin(t*16))
    q+=B(0,0,1,'none','#276bff',.067)+B(0,0,.99,'none','#b5ffff',.025)
    for k in range(12):
        start=rng.uniform(0,6.28)
        a=start
        pts=[]
        for j in range(10):
            r=1+j*.029+rng.uniform(-.05,.05)
            a+=rng.uniform(-.061,.094)
            pts.append(f'{r*cos(a):.3f} {r*sin(a):.3f}')
        d='M'+'L'.join(pts)
        q+=opacity(I(d,'#40baff',.046),.51)+I(d,ice,.011)
    return G(q,f'matrix({ux} {uy} {vx} {vy} {x} {y})',clamp(power))
def lamps(p,t,landing=False):
    q=''
    for i,c in [(-3,'#ff553c'),(-2,'#60ffc0'),(-1,'#ff3015')]:
        x,y=p[i]
        po=hz(t%1.39,.14 if i==-1 else .82,.061)
        q+=opacity(B(x,y,10+6*po,u('heat' if i!=-2 else 'bolt'))+glint(x,y,2+po*5,c),.12+.32*po)
    if landing:
        for i in [1,3]:
            x,y=p[i*5];dx,dy=p[22]
            x=.67*x+.33*dx;y=.67*y+.33*dy-4
            q+=B(x,y,49,u('ray'))+glint(x,y,14,ice)+B(x,y,2.1,cream)
    return q

def passenger(s,t,name):
    end=name=='relief'
    tm=at(t,(0,0),(.97,.94),(1.55,1.26),(2.3,1.97),(2.74,2.37),(9.35,8.56),(9.97,9.21),(10.75,10.48),(50.19,49.70),(50.98,50.43),(51.62,51.10),(52.5,52))
    tremor=hz(t,9.78,.21)*sin(67*t)+.18*sin(16*t)
    if name=='attention':z=1.09+.18*ramp(t,0,2.72);xx=.491+.018*ramp(t,.1,2.4);yy=.488-.047*ramp(t,.1,2.55)
    elif end:z=1.61-.49*ramp(tm,49.7,51.9);xx=.394+.081*ramp(tm,49.7,51.9);yy=.438+.033*ramp(tm,49.7,51.9)
    else:z=1.92+.19*ramp(tm,8.8,10.1);xx=.322+.031*ramp(tm,8.66,10.4);yy=.401
    x,y,w,h=s.shoot('linen',z,xx,yy+tremor*.003)
    z=w/540
    s.glass(x+327*z,y+246*z,177*z,299*z,54*z)
    light=(.15+.77*ramp(t,.45,2.38))*(1-ramp(t,9.36,9.9))
    if end:
        s.shoot('port',1.33,.433+.056*(t-50.19),.621)
        q=''
        for i in range(11):
            a=(91*i-t*295)%835
            q+=B(a,484,22,u('ray'))+B(a,484,2,cream)
        s.composite(q)
    else:
        s.shoot('blue',1.31,.45+.01*t,.58)
        p=s.aircraft(t,(20.2,3.21,.36),(6.45,11.06,-2.36),705*z,(x+416*z,y+409*z+3*sin(7*t)),2,light,pov=1)
        s.composite(charge(t,p,1,light)+opacity(grit(t,104,574,'#74b9ed'),.34))
    s.restore(s.ctx)
    q=opacity(B(417,408,243,u('heat' if end else 'bolt')),.38 if end else .52*light)
    q+=opacity(R(-40,-20,700,1100,'#2c1651'),.09+.32*(1-light)*(not end))
    q+=opacity(B(147,435,241,u('mag')),.22)
    # Arm settles on the moulding, not the glass. Keep the same fixture in all angles.
    q+=T(cabin.person(tm,light),-2,0,0,.925,1)
    q+=opacity(B(370,399,200,u('bolt')),.13*light)+opacity(B(103,191,245,u('mag')),.49)
    q+=opacity(R(-60,702,758,380,u('deep')),.65)
    return T(q,x,y,0,z)
def flight(s,t,name):
    i=next(i for i,(k,v) in enumerate(shots) if k==name)
    v=interval(t,shots[i][1],shots[i+1][1])
    q=''
    if name in ('view','failure','turn','restart','inlet'):
        s.shoot('blue',1.29,.403+.21*v,.57)
        if name=='view':
            b=.47+.47*ramp(v,.18,.62)
            p=s.aircraft(t,(20,3.24,.42),(6.03,11.65,-2.03),880+325*v,(260,430+5*sin(6*t)),4-5*v,b,pov=1)
            q+=charge(t,p,1,b)+charge(t,p,0,b*.67)
            q+=opacity(grit(t,147,582,'#b3d5ff'),.4)
            q+=R(-80-50*v,-121-100*v,700+100*v,1121+180*v,'none','#111328',62,315)
        elif name=='inlet':
            b=.09
            # Camera runs into the outermost inlet along the positive x axis.
            p=s.aircraft(t,(11.5-9.14*v**1.65,-23.25+2.42*v,-2.91+1.23*v),(-1.1,-20.8,-1.7),815+488*v*v,blue=b)
            rng=random.Random(277)
            for i in range(173):
                f=(rng.random()+.73*t)%1
                angle=6.28*rng.random()+.37*f
                rad=660*(1-f)**1.43+57+75*v
                q+=T(F('M-3 -1L0 -3L4 2L1 3Z',rng.choice(['#99685e','#e7cda5','#4f4949','#867375'])),270+rad*cos(angle),442+rad*sin(angle),angle*57.3,1.9-f,.95,1-ramp(f,.7,1))
            q+=haze('#ffae60',.6*ramp(v,.92,1))
        else:
            failed=name=='failure'
            b=(1-ramp(t,5.72,5.91))*.83 if failed else 0
            power=hz(t,5.85,.096) if failed else .73*hz(t,41.53,.125)
            pos=(13-1.6*v,-26.91+2.65*v,-2.67+.96*v) if failed else (9+4*v,-22.95-4.1*v,-2.32+.51*v)
            p=s.aircraft(t,pos,(-1.1,-20.8,-1.7),1420 if failed else 1204,(241+v*22,441+6*power*sin(t*47)),4-v*5,b)
            q+=charge(t,p,2,b)
            x,y=p[10]
            q+=opacity(B(x,y,287,u('heat')),power*.88)
            q+=opacity(grit(t,111,650,'#9ccdf9'),.33 if failed else .1)
            if not failed:q+=opacity(B(x,y,248,u('glo')),.18*ramp(t,41.55,42.4))
    elif name=='hero':
        s.shoot('blue',1.12,.468+.06*v,.52)
        s.cloud(t,1,.48)
        p=s.aircraft(t,(123-42*v,18-56*v,-9+9*v),(5,0,-1),723+54*v,(281-25*sin(5*v),355+102*v),-10+16*v)
        q+=lamps(p,t)+opacity(grit(t,87,444),.29)
        q+=opacity(label('24  JUNE  1982',257,574,31,'#fee19a'),ramp(v,0,.13)*(1-ramp(v,.81,.95)))
    elif name in ['sail','clear','plume']:
        s.shoot('blue',1.23,.41+.18*v,.53)
        if name=='sail':
            s.cloud(t,3,.82,y=500)
            p=s.aircraft(t,(54-71*v,-65-10*v,14-6*v),(12-10*v,0,-1),705-301*v,(219+46*v,315+153*v),8-3*v)
            q+=opacity(label('FLIGHT  009',257,184,42)+label('BRITISH AIRWAYS',257,219,23,orange),ramp(v,0,.17)*(1-ramp(v,.74,1)))
        elif name=='clear':
            s.cloud(t,3,.95,y=600-294*v)
            p=s.aircraft(t,(-57+39*v,-55-34*v,-8+3*v),(1,0,0),695-124*v,(157+154*v,360+116*v),13-6*v)
        else:
            s.cloud(t,1,.68)
            p=s.aircraft(t,(88-32*v,16-21*v,-3),(12,0,-1),565+174*v,(290-51*v,427+18*v),-6+3*v)
        s.composite(lamps(p,t))
        s.cloud(t,1,.72*(1-ramp(v,.07,.63)) if name=='clear' else (.27+.61*v if name=='plume' else .31))
        s.cloud(t,2,.63,y=638-88*v)
        q+=opacity(grit(t,95,625,'#d4d7df'),.32)
    elif name=='approach':
        s.shoot('port',1.15,.45+.08*v,.57)
        p=s.aircraft(t,(111-44*v,-8-6*v,-2.7),(1,0,-1),654+186*v,(259+13*v,335+164*v),5-7*v,gear=1)
        q+=lamps(p,t,True)
        q+=opacity(label('JAKARTA',259,227,35),ramp(v,0,.21)*(1-ramp(v,.81,.97)))
    elif name=='runway':
        x,y,w,h=s.shoot('port',1.58,.328+.35*v,.678)
        road=y+h*.762
        contact=48.90
        roll=max(0,t-contact)
        f=1-ramp(t,contact,49.63)
        px=84+184*v
        s.composite(E(px,road,326,9,'#0c0c1a'))
        b=-4.15*f
        z=1082-335*v
        pos=(9-24*v,-106,-5.78)
        # Exact projection of main-gear pivot. All camera movement is relative to that contact.
        py=road-106*(1-ramp(t,47.71,contact))
        p=s.aircraft(t,pos,(-4,5.8,-5.82),z,(px,py),b,gear=1,roll=roll*65)
        q+=lamps(p,t)
        rng=random.Random(951)
        if roll:
            for j in range(62):
                k=roll-rng.uniform(0,.27)
                if k<0:continue
                q+=opacity(E(px-15-366*k+rng.gauss(0,27),road-10-k*rng.uniform(31,83),16+44*k,9+21*k,u('glo')),.36*(1-k))
        for k in range(8):
            a=(k*143-543*t)%1144-380
            q+=R(a,road+31,73,3,'#637090')+B(a,road+97,18,u('bolt'))+B(a,road+97,3,cream)
        for k in range(4):q+=R((k*380-912*t)%1520-420,road+146,237,8,'#7185a5')
    return q
