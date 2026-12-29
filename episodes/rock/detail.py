from art import *
def recess(x,y,k):
    outline='M-81 -56L-69 -62L-65 -75L-44 -73L-20 -77L-4 -74L25 -78L56 -76L60 -70L73 -70L81 -52L80 -29L85 -11L80 8L81 55L75 66L61 70L47 77L23 73L-8 76L-28 72L-64 75L-69 69L-78 62L-85 29L-81 17L-84 6L-81 -19Z'
    s=P(outline,'#503a2a','#392519',5)+P('M-80 -54L-69 -63L-63 -74L-44 -72L-21 -75L-7 -74L23 -77L55 -75L60 -69L73 -69L79 -52','none','#ac8963',3)
    s+=T(F(outline,'#091117'),2,-4,0,.91,.86)
    s+=R(-46,-64,9,119,u('iron'))+R(6,-64,13,120,u('iron'))+R(-64,-60,3,111,u('iron'))
    s+=F('M-78 60 L-47 46 L43 49 L75 62 L37 71 L-54 70Z','#624a36')
    s+=I('M-72 66L-54 73L-26 71L-8 74L19 72L46 74L63 70L76 65','#bd8650',3)
    for i in range(63):
        xx=76*sin(i*25);yy=(64+sin(7*i)*6)*(1 if i%4 else -1)
        s+=T(F('M-3 -1L-2 -3L3 -1L4 2L-3 3Z',('#31231d','#b58f62','#815730','#443931','#846444')[i%5]),xx,yy,i*142,.3+(i%6)*.13)
    return T(s,x,y,0,k/160)
def boot(t,s=1):
    # cuff and work boot oriented with toes following the heel around the reveal
    sock=R(-58,-10,62,29,'#533f2c')
    upper=P('M-9 -24Q0 -29 18 -25L23 -19L20 -6Q22 9 44 14Q68 18 70 29Q73 38 61 39L-10 34L-13 18Z',u('leather'),'#080e10',2)
    upper+=F('M-13 25L15 25L49 32L69 31L68 38L59 42L19 37L15 35L15 38L-12 36Z','#080f12')
    upper+=I('M-10 25L16 26L44 31L66 33M-9 -19L11 -19L14 0L34 16M51 16Q66 19 67 27','#906843',1.8)
    upper+=I('M-8 -14L3 -14L7 12L3 22L-7 22M4 23L22 24L33 17M39 17L46 30','#342d26',2.2)
    upper+=F('M-9 -6L-2 -8L2 12L-9 12Z','#251c16')
    for j in range(6):
        x1=15+j*j*.35;y1=-16+5*j
        upper+=B(x1,y1,1.52,'#b3a373')+L(x1-.8,y1,x1+6,y1-1.6,'#68533d',1.7)
    for j in range(9):upper+=L(25+j*4,35+j*.36,26+j*4,37+j*.36,'#41362a',1)
    trouser=P('M-248 -32L-89 -38L-55 -30L-52 -33L-35 -28L-17 -32L-6 -23L-6 -6L0 7L-6 22L-41 19L-46 22L-58 19L-73 26L-219 23Z',u('denim'),dk,2)
    trouser+=F('M-140 2L-85 -16L-102 5L-29 1L-59 8L-11 13L-33 18L-59 15L-73 24L-166 20Z','#112332')+F('M-110 -35L-51 -23L-78 -17L-57 -6L-87 -14L-107 -8Z','#39525a')
    trouser+=I('M-138 -29L-89 -36L-55 -28L-43 -27M-31 -25L-17 -27L-8 -21M-105 -10L-52 -16M-94 -9L-111 2M-56 -17L-76 -1M-29 5L-48 12M-11 16L-5 12','#748180',1.4)
    trouser+=P('M-30 -30L-15 -32L-12 -6L-4 18L-21 22L-28 -6Z','#263e47','#101f28',1.3)+I('M-27 -30L-16 -31M-23 17L-7 14','#a08d67',1)
    return sock+T(upper,-1,1,16-36*t)+trouser
def escape_detail(cam,t):
    p=window(t,84.77,87.18)
    m=cam.bg(2,2.38+.39*p,.607-.007*p,.682+.044*p)
    x,y=m(.606,.728);k=(2.38+.39*p)*151
    cam.over(recess(x,y,k))
    sc=k/160
    d=window(t,85.16,87.36)
    sock='<defs>'+grad('denim',['#627782','#263f4c','#0c1a21'])+grad('leather',['#503b26','#1a1b1b','#43342b','#0b0f13'])+'</defs>'
    def withdraw(s,b):
        x1=57-194*s
        y1=7+6*cos(pi*s*2)-b*27
        return clip('opening'+str(b),F('M-67 -61L344 -121L311 99L69 95L52 58L-54 51L-68 34Z',dk),T(boot(s),x1,y1,9-20*s,.94-.29*s))
    sock+=T(withdraw(window(t,84.74,85.66),1)+withdraw(d,0),x,y,0,sc)
    dust=''
    for i in range(28):
        v=clamp((t-(85.06+i%7*.17))/.87)
        dust+=fade(B(x+46+sin(i*11)*118+24*v,y+sc*66+156*v**2,2+i%4,['#b3946a','#554535','#cf9959'][i%3]),.95-abs(v-.31))
    return sock+dust
def fade(s,f):return G(s,opacity=clamp(f))
