"""Layered window and lamp set."""
from actor import *

@lru_cache(None)
def board(x,y,w,h,style,seed=10):
    rng=random.Random(seed)
    q=R(0,0,w,h,u(style),ink,3.8,2)
    q+=I(f'M3 {h-4} V3 H{w-4}','#e68437',2.2)
    q+=I(f'M{w-3} 4 V{h-3}H3','#3c1120',3)
    for i in range(24):
        a,b=rng.uniform(6,w-6),rng.uniform(6,h-6)
        dx,dy=(min(w-a-4,rng.uniform(10,w*.48)),0) if w>h else (0,min(h-b-5,rng.uniform(15,h*.37)))
        q+=G(I(f'M{a} {b} q{dx*.61+rng.uniform(-6,6)} {dy*.51+rng.uniform(-5,5)} {dx} {dy}',rng.choice(['#2c0f1b','#2c0f1b','#ffac50']),rng.uniform(.6,2.1)),opacity=rng.uniform(.18,.53))
    return T(q,x,y)

@lru_cache(None)
def shutter():
    q=R(-62,0,365,453,ink)+board(-62,0,24,453,'woodDark',42)
    for j in range(5):q+=board(-43+j*68,1,69,450,['woodLight','wood','woodDark'][j%3],j+6)
    q+=P('M-42 318 L224 86 H294 L-33 373Z',u('wood'),ink,4)
    q+=I('M-39 322 L226 89','#ee9345',3)
    for y in (41,352):
        q+=board(-44,y,342,58,'woodLight',y)
        for x in (-17,119,259):
            q+=B(x,y+30,7,'#361728',ink,2.5)+B(x-1,y+28,4,'#a95329')+B(x-2,y+26,1.9,cream)
    q+=R(-19,190,43,143,'#401521',ink,4,10)+R(-16,191,35,138,'#604047',ink,3.2,8)
    q+=I('M-13 311 V202 L-8 197 H8','#c57838',3.3)
    for y in (207,314):q+=B(2,y,6,ink)+B(1,y-1,4,gold)
    q+=R(0,222,16,80,'#3b1725',ink,4,7)
    q+=R(-10,214,21,91,u('metal'),ink,4.2,9)
    q+=I('M-5 225 v68',cream,2.4)
    for y in (220,298):q+=R(-13,y,26,6,'#a45829',ink,2,2)
    return q

@lru_cache(None)
def exterior():
    q=R(278,168,423,480,u('sky'))
    rng=random.Random(277)
    for j in range(57):
        q+=B(rng.randint(275,590),rng.randint(198,394),rng.uniform(.4,1.8),'#fffcae')
    q+=B(406,296,88,u('ray'))+B(406,296,24,'#ffe9a7')+B(406,296,21,'#ffd782')
    q+=F('M280 350 Q342 326 371 326 L401 306 L394 316 L455 309 Q386 324 366 338Z','#8983c9')
    q+=F('M285 426 L321 372 L353 379 L380 411 L420 384 L473 349 L510 361 L580 338 V580 H285Z','#3961a1')
    q+=F('M281 388 L325 423 L396 464 L443 416 L504 422 L585 373 V642 H281Z','#154478')
    q+=F('M285 432 L341 467 L400 485 L457 454 L518 415 L594 396 V638 H285Z','#0a344e')
    for j in range(35):
        x=rng.randint(290,563)
        y=555-abs(x-392)*.35+rng.uniform(-25,26)
        q+=E(x,y,28,21,'#0c2549')
    q+=F('M285 530 Q381 575 495 521 H560 V652 H285Z','#0c2549')
    for x,y in ((320,557),(359,567),(461,549),(448,561),(503,535),(389,576)):
        q+=B(x,y,10,u('ray'))+R(x-2,y-2,4,5,cream)
    return q

def setpieces(t,handle,light):
    q=G(R(228,107,490,620,'#331225',rx=23),opacity=.56)
    q+=board(238,122,56,570,'woodDark')+exterior()
    for i in range(8):
        x=416+42*cos(i*4.9+t*1.6)
        y=463+10*i+sin(i+t)*10
        q+=G(E(x,y,55+i*3,11,u('glo')),opacity=.8*light)
    q+=G(R(281,191,342,436,'#16317b'),opacity=.19)
    q+=T(shutter(),handle,195)
    q+=G(L(handle-57,196,handle-57,630,'#95edff',5),opacity=light)
    q+=board(213,125,439,70,'woodLight',87)+board(237,615,410,62,'wood',9)
    q+=I('M243 619 H595','#ffb957',4)
    q+=G(I('M290 619 H504','#6deaff',5),opacity=light)
    q+=R(236,674,396,14,'#351723',ink,3)+board(224,681,451,45,'woodDark',121)
    for x,y in ((248,160),(258,647),(264,704)):
        q+=B(x,y,8,ink)+B(x-1,y-1,5.3,'#905030')+B(x-2,y-3,2,'#ffe383')
    q+=G(E(402,395,192,314,u('glo')),opacity=.37*light)
    return q

def interior(stage,t):
    sx,sy,hx,hy,k,g=motion(t)
    light=clamp((k-332)/143)
    if t<1.6:
        # Start on the face and the latch. Pull back as the window slides open.
        zoom=at(t,(0,1.267),(.13,1.301),(.63,1.15),(.81,1.15),(1.2,1.034),(1.34,1.056),(1.6,1.07))
        cx=at(t,(0,214),(.34,222),(.73,247),(1.23,269),(1.6,267))
        cy=at(t,(0,442),(.64,436),(1.19,466),(1.6,457))
    elif t<4:
        zoom=at(t,(1.6,1.68),(1.735,1.69),(1.928,1.92),(2.09,1.86),(2.22,1.89))
        cx=at(t,(1.6,270),(1.72,269),(1.99,216),(2.25,218))
        cy=at(t,(1.6,406),(1.8,399),(1.96,365),(2.23,367))
    else:
        zoom=at(t,(4.4,2.32),(4.76,2.25),(5.27,2.55),(5.62,2.62))
        cx=at(t,(4.38,238),(4.69,230),(4.96,204),(5.53,223))
        cy=at(t,(4.38,407),(4.65,418),(4.96,398),(5.5,399))
    ox,oy=270-cx*zoom,480-cy*zoom
    stage.plate('room',ox,oy,.575*zoom)
    q=G(E(91,209,138,178,u('ray')),opacity=.28+.06*sin(t*16)+.04*sin(t*27))
    q+=setpieces(t,k,light)
    q+=G(E(hx-9,hy+6,36,37,'#210f1d'),opacity=.37*g)
    q+=actor(t,light)
    rng=random.Random(26)
    for i in range(35):
        xx=rng.uniform(0,555)
        yy=rng.uniform(180,720)
        x=xx-t*(5+i%4)-40*window(t,.88,2.12)+7*sin(t*4+yy)
        y=yy-10*sin(t*3+i*1.8)
        opacity=.24+.21*sin(i+t*3)
        q+=G(B(x,y,rng.uniform(.5,2.1),cream),opacity=opacity*clamp((abs(y-sy+157)+abs(x-sx)-92)/100))
    q+=G(E(460,302,181,222,u('glo')),opacity=.27*light)
    q+=G(E(66,163,168,194,u('ray')),opacity=.15+.035*sin(t*16))
    return T(q,ox,oy,0,zoom)

