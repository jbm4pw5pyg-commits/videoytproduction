from platform30 import *
from math import radians
S.defs+=grad('suit',['#08101b','#172640','#081122'],False,across)+grad('plaque',['#302316','#140e0b','#302419'])+grad('paper',['#f2ded0','#cfb88c','#ac8452'])
def plaque(txt,sub,y=420):
    return T(R(-197,-52,394,103,u('plaque'),gold,1.3,4)+R(-191,-46,382,91,'none','#a98855',.7,2)+typ(txt,0,-6,25,353,gold,0,True)+typ(sub,0,25,17,354,white),258,y)
def uniform(x,y,a):
    z=E(0,-38,30,39,'#101419','#716453',.5)
    z+=F('M-34 -58L-41 -78Q3 -103 42 -77L31 -58L5 -47Z',u('suit'))+I('M-30 -58Q1 -53 32 -59','#ba9057',1)+E(0,-54,34,6,'#090d14')
    z+=P('M-15 -11L-21 -7L-63 7Q-77 56 -72 103L-58 121H62L67 14L18 -8Z',u('suit'),'#06101b',2)
    z+=F('M-17 -5L-2 26L14 -7L0 3Z','#93958c')+I('M-42 2L-64 10M29 -3L61 10M-19 -6L-28 15L-2 52L24 15L18 -4','#637284',1.8)
    z+=F('M23 23L32 20L40 23L38 33L32 37L24 31Z','#b2945b')+I('M18 45H44M-18 45H-46','#aeb2aa',1)
    return T(z,x,y,0,.92,1,a)
def desk(t):
    z=shade('#020c1b',.62)
    for i in range(12):
        z+=opacity(L(38,215+i*33,477,215+i*33,'#87a7bf',.7),.28)
    for i in range(14):z+=opacity(L(38+33*i,211,38+33*i,594,'#87a7bf',.7),.25)
    z+=P('M64 225H455V598H340V573H175V598H64Z','#071722','#c5b495',2)
    z+=R(117,347,272,60,'#4e433d','#ac946f',1.3,5)+tex('WATCH DESK',382,gold,20)
    for j in range(2):
        a=window(t,19.1,23.2)
        x=206 if j==0 else 412-108*a
        y=310 if j==0 else 256+54*a
        z+=B(x,y,18,'#206579','#9bfbff',1.8)+typ(str(j+1),x,y+6,15,22,white)
    for i in range(2):
        x=197+i*111;y=532-76*window(t,18.1,19.29)
        z+=B(x,y,18,'#a84922',gold,1.8)+typ('?',x,y+6,17,26,white)
    z+=typ('GUARDS',253,260,16,136,aqua)+typ('MEN IN UNIFORM',254,572,17,250,gold)
    return z+label('POSITIONS   /   SCHEMATIC',t-18)
def timepiece(t):
    z=B(0,0,122,'#130f10','#cc9d4c',3)+B(0,0,111,'none','#66442e',1)
    q=window(t,32.79,35.04)
    for j in range(60):
        z+=T(L(0,-106,0,-94 if j%5==0 else -100,'#cb9d53' if j/60<q*1.35 else '#644a33',2),0,0,j*6)
    z+=T(L(0,12,0,-87,'#dfad62',3.3),0,0,486*q)+B(0,0,6,'#cc9d4c')
    z+=R(-73,-29,146,69,'#100e0e',rx=9)+typ(str(round(q*81)),0,15,48,154,gold)+typ('MINUTES',0,36,14,145,white)
    return T(z,256,422,-1.5+q*1.5)
def missing(t):
    z=shade('#040817',.74)
    n=round(window(t,39.2,40.5)*13)
    for i in range(13):
        px=117+68*(i%5) if i<10 else 184+68*(i%5)
        py=301+82*(i//5)
        z+=opacity(T(R(-25,-32,50,64,'#141724',gold,3)+R(-20,-26,40,52,'none','#785e39',1)+typ(str(i+1),0,6,16,35,white),px,py),.22+.78*(i<n))
    return z+tex(str(n)+' WORKS',592,gold,43)
def scene(st,t):
    z=''
    if t<5.24:
        q=window(t,0,5.7)
        background(st,0,1.54-.52*q,242+28*q,441)
        z=spot(138+249*q,416,423,'#130308',.72)+museum(t)+opacity(tex('FOUR YEARS LATER',577,gold,25),window(t,3.2,3.64))
    elif t<7.24:
        background(st,3)
        z=button(t-5.24)
    elif t<10.28 or 13.23<=t<15.68:
        q=window(t,7.24,10.2)
        if t<10.28:background(st,14,1.02+.18*q,274,515)
        else:background(st,14,1.54+.074*(t-13.23),337,620)
        z=particles(t)+label('BOSTON  /  MARCH 18, 1990' if t<10.28 else 'ISABELLA STEWART GARDNER MUSEUM',max(.24,t-7.33))
        z+=opacity(E(239,647,152,232,u('ray')),.09+.025*sin(4*t))
    elif t<13.23 or 15.68<=t<18.91:
        q=window(t,10.26,12.58)
        background(st,15)
        z=opacity(E(127,497,221,162,u('ray')),.18)+particles(t)
        z+=clip('win',R(47,213,289,349,'white'),uniform(128,389+5*sin(t), .61*q)+uniform(260,380+3*sin(t-2),.63*q)+R(212,224,35,349,'#0e0e0d')+R(49,472,288,11,'#181310')+R(49,520,288,43,'#181410'))
        z+=opacity(E(495,297,23,19,u('ray')),.86*(.6+.4*sin(9*t)))
        z+=opacity(R(395,213+35*sin(t*4),95,2,'#bfffff'),.22)
        z+=label('DISGUISED AS POLICE' if t<13.23 else 'CLAIMED DISTURBANCE',q)
        if t>17.72:z+=opacity(F('M214 65L216 541L293 553L297 48Z','#f0c181'),.27*window(t,17.92,18.61))
    elif t<25.61:
        background(st,15,1.23,320,500)
        z=desk(t)
    elif t<27.9:
        background(st,15,1.84+.10*(t-25.61),405,423)
        z=particles(t)+shade('#290c00',.18)+opacity(plaque('THE ROBBERY','Both guards at the desk',474),window(t,25.72,26.15))
    elif t<32.8:
        q=window(t,27.8,30.34)
        background(st,16,1.02+.54*q,228+60*q,371+201*q,275,399)
        z=label('BASEMENT     /     EVIDENCE',t-27.9)+particles(t)+spot(334-106*q,291+193*q,411,'#0e0610',.63)
    elif t<39.17:
        q=window(t,32.8,39.28)
        background(st,17,1.03+.63*q,301+67*q,561-210*q)
        z=particles(t)+opacity(E(272,125,373,233,u('ray')),.07+.033*sin(t*4))
        if t<36.7:z+=opacity(timepiece(t),window(t,32.8,33.02)*(1-window(t,36.2,36.65)))
    elif t<41.55:
        background(st,17,1.69,371,355)
        z=missing(t)
    elif t<45.77:
        q=window(t,41.55,45.83)
        background(st,18,1.25+.28*q,378-221*q,375)
        z=particles(t)+shade('#170906',.25)
        if t<43.05:z+=plaque('VERMEER','STOLEN IN 1990',522)
        else:z+=plaque('REMBRANDT','HIS ONLY PAINTED SEASCAPE',522)
    elif t<52:
        q=window(t,45.76,51.9)
        background(st,0,1.25-.18*q,265,388)
        z=museum(t)+spot(237+28*q,451,404,'#100401',.62)
        if t>47.9:z+=opacity(T(typ('REQUIRED',0,0,41,300,white,2)+typ('BY HER WILL?',0,52,43,319,gold,2),258,384),window(t,48,48.33))
    elif t<56.27:
        background(st,17,1.48-.08*(t-52),245,361)
        z=particles(t)+opacity(plaque('ANTHONY AMORE','MUSEUM SECURITY DIRECTOR',474),window(t,52.26,52.58))
    elif t<61.45:
        q=window(t,58.4,60.9)
        background(st,0,1.05,250,450)
        z=shade('#160a0b',.42*(1-q))+museum(t)
        z+=opacity(T(typ('1994',0,0,67,291,gold,2,True)+typ('A DELIBERATE CHOICE',0,42,19,326,white,1.5),257,421),1-q)
        # Project the final placement onto the same wall, with a guide at the corners.
        for j in (0,1):
            z+=opacity(T(I('M-42 0H0V55M-42 303H0V248','#fad180',3.3),35+459*j,277-17*q,0,-1 if j==0 else 1,1),window(q,.08,.51)*(1-window(q,.8,1)))
        z+=opacity(E(146+260*q,262,162,100,u('ray')),.37*q)
    elif t<65.52:
        q=window(t,61.45,65.62)
        background(st,18,1.1+.65*q,249-63*q,360-37*q)
        z=particles(t)+spot(230-65*q,380,417-78*q,'#170507',.76)
    else:
        q=window(t,65.52,68.38)
        background(st,0,1.04+.5*q,270-28*q,441)
        z=museum(t)+spot(342-199*q,412,382,'#15060b',.66)
    return z+R(0,574,540,386,u('lowDark'))
if __name__=='__main__':encode(0,scene,sys.argv)
