from art import *
import subprocess, time
from detail import escape_detail,recess
def fade(s,f):return G(s,opacity=clamp(f))
def lineart(s,x,y,w,c=amber,n=17):
    return L(x-w/2,y,x+w/2,y,c,2)+tx(x,y-10,s,n,c)
def dust(t,x,y,count=21):
    return ''.join(fade(B(x+sin(i*32)*(72+i*3)*t,y-t*38*(i%9)+390*t*t,i%3+1,'#e1b77d'),1-t) for i in range(count))
def label(s,x,y,size,c=ivory):
    return tx(x+2,y+3,s,size,'#071015')+tx(x,y,s,size,c)
def mapview(t,w,h):
    s=R(0,0,w,h,u('slab'))
    s+=G(''.join(L(i,0,i,h,'#446361',.6)+L(0,i,w,i,'#446361',.6) for i in range(0,980,26)),opacity=.46)
    s+=flag(54,58,'CELL BLOCK   /   SCHEMATIC')
    z=window(t,42.2,44.1)
    for i in range(4):
        x=151+164*i; a=clamp((z-i*.18)*3+.18)
        s+=fade(R(x,118,161,124,'#122c34',teal,2)+R(x+16,134,48,88,'#23454a',teal,1.3,5)+R(x+23,140,34,21,teal)+E(x+128,154,14,18,'none',teal,2)+R(x+64,236,36,13,amber)+tx(x+103,205,f'0{i+1}',22,ivory),a)
        s+=''.join(L(x+j*11,115,x+11*j,126,teal,2) for j in range(15))
    s+=R(130,262,700,110,'#071519',teal,2)+tx(480,337,'UTILITY CORRIDOR',25,ivory)
    for y in (270,285,354):
        s+=R(135,y,689,11,u('brass'))
    p=window(t,43.2,44.62)
    for i in range(4):
        x=232+164*i
        s+=L(x,245,x,245+60*p,amber,2.4)+B(x,245+p*60,4,amber)
    s+=L(232,305,232+492*p,305,amber,2.4)
    for j in (0,1):
        p=window(t,45.05+.79*j,45.4+.79*j);x=129+701*j
        s+=R(x-13,258,26,118,u('iron'))
        s+=fade(B(x,315,40,'#b73f23')+P(f'M{x-14} 311v-10a14 14 0 0 1 28 0v10','none',ivory,6)+R(x-20,308,40,26,ivory,'none',0,4)+B(x,321,4,dk)+tx(x,410,'LOCKED',20,amber),p)
    return s
def stitch(t,w,h):
    s=R(-48,-24,w+96,h+78,u('slab'))
    for i in range(93):
        x=(i*89)%1000
        s+=G(I(f'M{x} 0l{sin(i)*52} 120 l{-cos(i)*47} 140 l18 300','#547069',i%9+1),opacity=.086)
    s+=R(0,236,w,86,'#342b21')+R(0,242,w,70,u('brass'))+R(0,243,w,43,'#363528')+L(0,290,w,290,'#b9884d',3)
    p=clamp((t-74.98)/1.93)
    for j in range(35):
        x=20+j*29
        s+=B(x,263,4,dk)+B(x,303,4,dk)
        if j<int(p*34):s+=L(x+1,263,x+25,303,'#e9c589',4)+L(x+4,265,x+25,300,'#927041',1.8)
    x=20+29*int(p*34);a=(p*34)%1
    s+=I(f'M{x} 263q75 {-128+86*a} 154 -213','#efca86',2)+T(L(0,0,35,-155,'#e6e3c9',5)+L(2,0,32,-145,'#6a7c7b',1.5),x,282-68*sin(a*pi))
    return T(s,0,36,-4)
def coiffure(t,w,h):
    short=h>w
    p=window(t,18.55,20.78)
    broom=w*(1.26-1.11*p)
    s=''
    for i in range(122):
        x=w*((i*37.317)%1)
        y=h*((.862 if short else .745)+.048*sin(i)+.053*cos(1.7*i))
        if x>broom:
            x=broom-44*(.5+.5*sin(i*.2));y+=sin(i*.1)*11
        s+=I(f'M{x} {y}q{cos(i)*15} {sin(7*i)*13} {sin(i)*19} {cos(i*3)*7}',('#1f1712','#3b2114','#140f0f')[i%3],1.6)
    b=R(-6,-550,12,552,u('brass'))+R(-44,0,94,29,'#563721',dk,2,6)
    for i in range(-39,40,2):b+=L(i,26,i*1.52-9,75+sin(i)*3,'#9b703d' if i%3 else '#362216',3)
    return s+smear(broom+80,h*.806,120,21)+T(b,broom+78,h*(.8 if short else .67),13,1.12)
def cap(w,h,caption,short):
    size=min(33 if short else 24,(w-(102 if short else 94))/(.583*len(caption)))
    y=h*(.755 if short else .9)
    x=w*(.462 if short else .5)
    cw=min((w-58 if short else w-70),len(caption)*size*.572+36)
    return fade(R(x-cw/2,y-size-5,cw,size+17,'#020a0f','none',0,5),.84)+tx(x,y,caption,size,'#fff8eb','middle','DejaVu Sans',700)
class Film(Cam):
    def movie(self,timecode):
        short=self.short;t=source(timecode,short)
        w,h=self.W,self.H;cx,cy=w/2,h/2;self.broken=False
        if short and t>=124.44:
            self.cover(t);return
        bg,over,prop=self.bg,self.over,self.prop
        s=''; mode=''; bar=0
        if t<6.57:
            j=window(t,0,4.6)
            # Guard's fingertips arrive at the dummy first, then his wrist gives it a push.
            p=window(t,2.92,3.55)
            r=clamp((t-4.34)/2.13)
            z=(1+.14*j+.14*r) if not short else (1+.036*j)
            x,y=bg(8,z,.363 if short else .44,.53)(.331,.543)
            size=(267 if short else 211)*z
            y+=size*.064
            base=x
            x-=size*(p*.065+sin(pi*r)*(.155 if short else .32));y+=size*(.055*p+.19*r+1.12*r*r)
            rot=-69-12*p-171*r**1.25
            over(smear(x,y+size*.36,size*.60,size*.19,.98*(1-r)))
            prop(0,x,y,size,rot)
            dx=at(t,(.3,3.38),(1.6,1.45),(2.93,.395),(3.55,.320),(4.34,.7),(5.4,2.8))
            hand=size*(2.68 if not short else 2.19)
            u1=base+size*dx+hand*.475
            v1=cy+size*(.088+.095*p-.45*max(0,dx-.47))
            prop(1,u1,v1,hand,-4+6*p)
            s+=flecks(t,w,h)+bars(w,h,534 if not short else 425,(21 if short else 131)-26*j,23)
            if t<2.8:s+=fade(flag(44,100 if short else 75,'ALCATRAZ    /    JUNE 1962'),1-window(t,2.46,2.8))
        elif t<9.43:
            q=t-6.57; d=clamp(q/1.04); hit=max(0,q-1.04)
            b=abs(sin(hit*10))*exp(-hit*4)
            impact=sin(64*hit)*exp(-hit*13)
            bg(2,2.36 if not short else 1.67,.475,.822)
            y=h*(.654 if short else .751)+14*impact
            x=w*.57-43*d+14*sin(hit*4)
            size=282 if not short else 315
            over(fade(R(0,0,w,h,dk),.32)+smear(x,y,size*.8,32,d))
            yy=y-size*.429-646*(1-d*d)-60*b
            self.broken=(hit>0)
            prop(0,x,yy,size,(-252-8*d+16*(1-exp(-hit*8))-14*b))
            if hit>0:
                s+=dust(hit,x-27,y)
                for i in range(9):
                    u1=x-27-(i+2)*20*(1-exp(-hit*4));v1=y+(i%3)*6-abs(sin(hit*9))*128*exp(-hit*4)*(i+1)/8
                    s+=T(P('M-16 -5L-9 -15L10 -7L12 3L-2 7Z','#c7834b','#452716',1)+F('M-15 -5L-9 -15L10 -7L5 -2Z','#efc798'),u1,v1,cos(i)*345*(1-exp(-5*hit)),.98 if i==2 else .25)
        elif t<13.10 or 83.03<=t<84.77 or 119.31<=t<121.65:
            p=t if t<15 else t-83 if t<99 else t-119
            m=bg(0,1.04+.014*(p%9),.48+.034*sin(p),.5)
            x,y=m(.715,.176)
            s+=waves(t,w,h,m(0,.71)[1],.24)+beam(x,y,12*sin(1.54*t))
            if t<99:
                night=t>80
                s+=R(0,0,w,h,u('left'))
                s+=T(label('ALCATRAZ',0,0,100 if not short else 81)+tx(0,37,'JUNE 11, 1962    /    NIGHT' if night else 'JUNE 12, 1962    /    MORNING',18,amber,'middle','DejaVu Sans'),cx if short else 299,cy+13-16*window(p,0 if night else 9.43,1 if night else 10.3))
        elif t<16.08:
            a=t-13.1
            bg(1,1+a*.06,.50,.53)
            over(fade(R(0,0,w,h,dk),.47))
            for i in range(3):
                g=window(a,i*.57,.32+i*.57)
                x,y=(cx+(i-1)*121,cy+(i-1)*138-52) if short else (cx+268*(i-1),cy)
                y-=190*(1-g)
                if g>0:
                    over(smear(x,y+77,144,55,g))
                    prop(0,x,y,168 if short else 217,-29+13*i-32*(1-g),g)
            s+=bars(w,h,268 if not short else 440,64 if not short else 26,20)+flecks(t,w,h)
        elif t<18.02:
            a=t-16.08
            bg(8,1.3,.3,.5)
            x=cx+81+31*a
            prop(0,x,cy+212,667+35*a,-12)
            s+=flecks(t,w,h)+fade(R(0,0,w,h,u('dark')),.54)
        elif t<20.85:
            bg(7,1+.11*window(t,18.02,20.84),.34+.07*window(t,18,21) if short else .58,.58)
            s+=coiffure(t,w,h)+flecks(t,w,h)
        elif t<25.5:
            bg(9,1+.036*(t-20.85),.48,.46)
            prop(9,w*.51,h*.45,421 if short else 407,at(t,(20.85,-17),(21.64,-3),(25.5,1)))
            over(R(0,0,w,h,u('left')) if not short else fade(R(0,0,w,h,dk),.49))
            for i,(name,tm) in enumerate(zip(['FRANK MORRIS','JOHN ANGLIN','CLARENCE ANGLIN'],[20.94,22.72,23.34])):
                k=window(t,tm,tm+.28)
                s+=fade(T(tx(0,0,name,48 if short else 44,ivory,'start')+L(0,9,65,9,amber,3),34 if short else 69,cy-90+76*i+38*(1-k)),k)
            s+=fade(T(R(-127,-37,254,75,'none',rust,5,4)+tx(0,22,'MISSING',60,rust),cx if short else w*.76,cy+134 if short else cy,-11,1.7-.7*window(t,24.48,24.71)),window(t,24.48,24.71))
        elif t<30.34:
            p=window(t,25.5,30.34)
            bg(1,1+p*.38,.48,.54)
            s+=fade(R(0,0,w,h,dk),.63)
            for i in range(4):
                x=cx+(i-1.5)*(112 if short else 195);y=cy-38
                a=window(t,25.55+.18*i,25.92+.18*i)
                gone=window(t,27.50+i*.15,28.27+i*.15) if i<3 else 0
                b=R(-61,-112,122,226,'#060e12',teal,3)+R(-54,-104,108,211,u('brass'))
                b+=smear(0,92,70,15)+T(climber(-7,15,.44*i+t*.37,.91,True),0,0,0,1,1,1-gone)
                b+=G(''.join(R(-50+j*21,-107,8,214,u('iron')) for j in range(6))+R(-55,4,110,12,u('iron')),f'translate({-119*gone} 0)',1-gone)
                b+=tx(0,157,'0'+str(i+1),36,amber if i==3 else ivory)
                s+=T(b,x,y+50*(1-a),0,.73 if short else 1,a=a*(1-.82*gone))
            if t>28:s+=fade(bars(w,h,330 if not short else 436,49-70*p,24),.83*window(t,28,30.34))
        elif t<32.44 or 66.31<=t<67.87:
            # Backlight at wall, separated by the upper rail of the gallery.
            a=t-30.34 if t<40 else t-66.31
            m=bg(4,1.36+.09*a,.38 if short else .29,.553)
            x,y=m(.345,.595)
            y-=35 if short else 18
            s+=smear(x,y+58,62,12)+climber(x,y,a,1.19 if short else .94,True)+R(0,y-27,x+64,7,u('iron'))
            for j in range(6):s+=R(x+48-j*53,y-27,6,124,u('iron'))
            s+=flecks(t,w,h)
            if t<40:s+=bars(w,h,410 if short else 342,30+17*a,22)+fade(R(0,0,w,h,u('dark')),.54)+label('ALLEN WEST',cx if short else w*.68,h*.676,46 if short else 54,amber)
        elif t<35.53:
            q=window(t,32.44,35.53)
            bg(9,1.12+q*.17,.47,.55)
            prop(9,cx+10,cy-4,379+29*q,-8+3*q)
            prop(7,cx+192,cy-190+(1-window(t,33.48,34.34))*-270,201,14+(1-q)*20)
            prop(8,cx-204-405*(1-window(t,32.94,33.71)),cy+45,136,-13-15*(1-q))
            s+=T(R(-183,-33,366,66,u('paper'))+tx(0,10,'WITNESS ACCOUNT',33,dk,'middle','DejaVu Sans Mono'),cx,cy+98+(1-window(t,32.52,33.02))*283,4)
            s+=fade(T(F('M-10 -25 L81 -25 L433 580 L10 580Z',u('light')),321+304*q,0,22),.48)
        elif 84.77<=t<87.18:
            s+=escape_detail(self,t)+flecks(t,w,h)+fade(R(0,0,w,h,'#001d2a'),.31)
        elif t<40.18 or 50.88<=t<54.17 or 59.22<=t<62.0 or 87.18<=t<89.88:
            p=window(t,35.55,39.88)
            z=1+1.08*p if t<50 else 1.63+.14*sin(t*1.8)
            if short:z=1.09
            if t>84:z=1.14 if t<87.18 else (1.43 if short else 2.1)
            m=bg(2,z,.49+.115*p if not short else .605,.51+.17*p)
            x,y=m(.606,.728)
            k=z*(151 if not short else 257)
            a=0
            if t>=50:
                if t<87.18:over(recess(x,y,k))
                else:over(E(x,y,k*.486,k*.45,'#0a1112','#543c25',5)+R(x-16,y-k*.37,21,k*.74,u('iron')))
                a=window(t,51.25,53.42) if t<54.17 else 1-window(t,59.42,60.68) if t<62 else 1 if t<87.18 else 0
                if 50<t<54.17:s+=dust((t-51.2)%1,x-k*.43,y+k*.37)
                if t>=87.18:x+=sin(18*t)*4*max(0,sin(7*t))
                prop(7,x-k*1.04*a,y+42*a,k,15*a+(.8*sin(19*t) if t>87.18 else 0),1-a if 84<t<87.18 else 1)
            if 37<t<40.18:
                s+=fade(R(x-k*.37,y-k*.31,k*.74,k*.64,'none',amber,2)+L(x,y-k*.31,x,y-k*.54,amber,2)+label('AIR VENT',x,y-k*.56,29,amber),window(t,37.57,38.52))
            s+=flecks(t,w,h)
            if t>84:s+=fade(R(0,0,w,h,'#001d2a'),.38)
            if t>87.18:s+=flag(47,113 if short else 67,'WEST’S CELL')
        elif 42.12<=t<47.72:
            s=mapview(t,w,h)+fade(L(0,104+58*(t-42),w,104+58*(t-42),teal,1),.29)
        elif t<50.88 or 89.88<=t<91.8:
            climb=t>=89.88
            a=t-(89.88 if climb else 47.72 if t>47 else 40.18)
            m=bg(3,1.23,.51+.035*sin(a*1.7),.66-.18*a)
            x=cx-32; y=cy+69+25*a
            k=1.35 if short else 1.14
            s+=R(x+k*33,-10,11,h+20,u('iron'))+R(x-90,0,9,h,u('iron'))
            for i in range(-23,23):
                s+=R(x+21*k,y+k*(45+28*i),35*k,6,u('brass'))
            if climb or t>=49.25:s+=climber(x,y,a if climb else a-1.23,k)
            if climb:s+=climber(x,y+168*k,a,k)
            s+=flecks(t,w,h)
        elif t<57.69:
            a=t-54.17;bg(4,1.13,.53,.42)
            x=341+96*window(a,0,1.7); y=308+1.1*sin(120*a)
            over(smear(x,y+104,352,43))
            prop(6,x,y,495,2+sin(93*t)*.34)
            s+=R(655,0,305,540,u('slab'))+R(655,0,22,540,u('iron'))
            for z in range(13):
                x0=x+116+z*8
                s+=I(f'M{x0} {y-5+2*sin(39*t+z)}l5 8','#dfa254',1)
            s+=fade(E(649,y-3,46,24,u('ray')),.22*window(a,.9,1.58)*abs(sin(t*22)))
            for i in range(13):
                k1=(a*3+i*.478)%1
                s+=fade(E(653-118*k1*abs(sin(i)),y-6+k1*k1*207-68*k1,1+i%3,1.5,'#ffb566'),window(a,.99,1.47))
            s+=T(label('VACUUM',0,0,42)+label('MOTOR',0,43,42,amber)+I('M-64 8H-161L-356 78',ivory,1.6)+B(-356,78,4,amber),812,195,a=window(a,.2,.6))
        elif t<59.22:
            a=(t-57.69)/1.53;bg(1,1.35,.61-.19*a,.59)
            s=beam(1023,220,12-39*a)+bars(w,h,229,-146*a,26)+flecks(t,w,h)
        elif t<67.87:
            a=t-62;bg(4,1.25-.03*a,.35+.052*a,.4)
            if a>1:prop(2,733,442+116*(1-window(a,1,2.3)),290,10)
            s+=flecks(t,w,h)+fade(E(155,226,240,201,u('ray')),.24+.05*sin(6*t))
        elif t<72.32 or 93.66<=t<98.0 or 108.30<=t<110.18 or t>=121.65:
            cliff=93.66<=t<95.82
            day=95.82<=t<98
            m=bg(11 if cliff else 10 if day else 6,1.03+.027*sin(.99*t),.47+.089*cos(.7*t),.51)
            top=m(0,.907 if cliff else .51 if day else .412)[1]
            s+=waves(t,w,h,top,.34,not day)
            if cliff:s+=beam(*m(.177,.121),-17+13*sin(3*t))
            if day:
                g=(t-95.82)/2.18
                x=-61+g*762; y=332+sin(t*6)*4
                over(s);s=''
                prop(11,x,y-64,308,-2+sin(t*4)*2)
                s+=swell(t,x,y,433)+foam(t,x-133,y,359)
            if t<73:
                s+=fade(T(label('SAN FRANCISCO BAY',0,0,63),cx,cy-22*window(t,69.9,71.2)),window(t,69.9,70.6))
            if t>=121.65:
                s+=fade(R(0,0,w,h,dk),.81*window(t,123.51,124.59))
                if not short:
                    s+=fade(tx(cx,cy-25,'ALCATRAZ   /   JUNE 1962',36,amber)+tx(cx,cy+15,'ANIMATED RECONSTRUCTION',17,ivory,'middle','DejaVu Sans')+tx(cx,cy+55,'Sources   /   FBI    •    Federal Bureau of Prisons',17,teal,'middle','DejaVu Sans'),window(t,124.08,124.58))
        elif t<75.02 or 79.08<=t<83.03:
            bg(4,1.22,.55,.68)
            if t<75.02:
                for i in range(4):
                    p=window(t,72.32+i*.30,72.85+i*.3)
                    prop(2,292+129*i+4*sin(3*t),316-540*(1-p),303+12*window(t,73.43,75.02),(-27+i*16)*p)
                s=R(0,0,w,h,u('left'))+T(label('50+',0,0,121,amber)+label('RAINCOATS',0,48,39),183,263,a=window(t,73.4,74))
            elif t<80.67:
                prop(4,cx,cy-18,314+31*window(t,79,80.8),-17+14*window(t,79,80.68))
            else:
                g=window(t,80.67,82)
                over(smear(466,384,420,72))
                prop(3,cx,cy,669+20*g,1-2*g)
                s=T(R(-93,-32,186,34,dk,'none',0,4)+lineart('14 FT   /   4.27 M',0,0,660*g,amber,25)+L(330*g,-10,330*g,10,amber,3)+L(-330*g,-10,-330*g,10,amber,3),cx,408,a=window(t,80.7,81.1))
        elif t<76.78:s=R(0,0,w,h,dk)+stitch(t,w,h)
        elif t<79.08:
            bg(3,1.57,.79,.43)
            k=window(t,76.8,78.61)
            s+=R(0,217,w,158,u('brass'))+R(145,208,54,174,u('brass'))+R(773,208,54,174,u('brass'))
            for j in (137,776):
                for v in (0,11,45,56):
                    s+=R(j+v,205,6,181,u('brass'),'#4b3822',1,3)
                for v in (220,272,340,371):
                    s+=B(j+34,v,7,'#2e2e22','#735436',1)+B(j+32,v-1,4,'#a37447')
            s+=G(''.join(I(f'M{(73*j)%960} {221+(81*j)%141}l{4+j%29} 0','#150f0b' if j%2 else '#fff3d4',.9) for j in range(145)),opacity=.22)
            s+=smear(394+130*k,227,233,28,k)
            b=R(0,0,410,108,u('slab'),'#9e7d48',2,14)+R(0,27,410,9,'#806140')+''.join(L(j*16,24,j*16+10,37,'#e0c599',2) for j in range(25))
            s+=T(b,198+130*k,130-102*(1-k))
            for i in range(8):
                r=(i*.618+t*.7)%1
                s+=fade(E(385+27*i+sin(i+t*2)*31,226-141*r,49*r,98*r,u('glo')),k*(1-r)*.36)
        elif t<93.66:
            m=bg(5,1.19,.229 if short else .35,.54)
            x,y=m(.206,.787 if not short else .681)
            p=window(t,91.87,92.93)
            s+=smear(x+41,y+8,137,19)+E(x+43,y,89,13,dk)
            s+=T(R(-173,-13,174,16,u('iron'))+R(-165,-20,161,8,u('brass')),x+131,y,-2+68*p)
            s+=clip('roof',R(0,0,w,y,dk),climber(x+29,y+94-53*p,t-91.83,1.08))
            s+=beam(*m(.805,.173),14*sin(2*t))
        elif t<102.41 or 106.11<t<108.30:
            m=bg(10,1.43,.585,.71)
            a=t-98; x=cx+68*sin(a*.86);y=cy-2+13*sin(a*3.1)
            over(waves(t,w,h,m(0,.52)[1],.25,False)+smear(x,y+78,263,64))
            if t<103:
                prop(5,x,y+26,241+31*a,4*sin(3*t)-7)
                s+=swell(t,x,y+115,412)+foam(t,x+128,y+116,110)
            else:
                prop(10,x,y,397,28+sin(a*3)*4)
                s+=swell(t,x,y+45,489)
        elif t<=106.11:
            bg(9,1.2,.51,.51)
            prop(5,cx+225,cy+39,319,11)
            p=window(t,102.44,103.92)
            prop(9,cx+214-348*p,cy+12,241+147*p,15-27*p)
            s+=flecks(t,w,h)+flag(52,59,'ILLUSTRATION')
        else:
            a=t-110.18
            bg(9,1.1,.45,.5)
            paper=R(-304,-162,607,354,u('paper'),'#332d23',2,5)+R(-292,-151,583,332,'none','#5b3924',2)
            paper+=tx(-265,-94,'ALCATRAZ',55,dk,'start')+tx(263,-96,'JUNE 1962',22,dk,'end','DejaVu Sans Mono')+L(-269,-79,274,-79,dk,2)
            if t<114.91:
                paper+=tx(0,-29,'FEDERAL BUREAU OF INVESTIGATION',20,dk,'middle','DejaVu Sans Mono')+tx(0,25,str(1962+int(17*window(a,0,1.58))),48,dk)
                paper+=T(R(-203,-38,406,75,'none','#8f211b',4)+tx(0,20,'U.S. MARSHALS',54,'#8f211b'),0,100,-6,1+.55*(1-window(t,113.14,113.41)),a=window(t,113.14,113.41))
            else:
                for i,j in enumerate(['F. MORRIS','J. ANGLIN','C. ANGLIN']):
                    paper+=tx(-258,-22+i*47,j,24,dk,'start','DejaVu Sans Mono')+tx(245,-22+i*47,'MISSING',24,'#8f211b','end','DejaVu Sans Mono')
                paper+=T(tx(0,13,'PRESUMED DROWNED',43,'#8f211b')+R(-219,-34,438,64,'none','#8f211b',3),21,128,-3,a=window(t,117.6,117.92))
            s+=T(paper,cx,cy-39,4-a*.88,.93+.018*a)
        if t<4.2 or t>=9.43 and t<13.10:s+=fade(tx(45,54 if short else 37,'ANIMATED RECONSTRUCTION',13,ivory,'start','DejaVu Sans'),.85)
        for start,end,p in self.cues:
            if start-.015<=timecode<end:
                caption=cap(w,h,p,short)
                if (4.5<=t<6.57 or 91.8<=t<93.66 or 87.18<t<89.88) and short: caption=T(caption,0,-476)
                if (4.5<=t<6.57 or 84.77<=t<87.18) and not short: caption=T(caption,0,-380)
                s+=caption;break
        if 108.30<t<110.18:
            s+=fade(R(0,0,w,h,dk),.4*window(t,108.3,109.96))
        if (62<t<66.31 or 110.18<t<119.31):
            s+=fade(T(F('M-80 -2 L150 -2 L565 565 L192 568Z',u('light')),185+77*sin(t*1.1),0,13),.27)
        over(s)
    def cover(self,t=0):
        self.broken=False
        cx,cy=self.W/2,self.H/2
        if self.short:
            self.bg(1,1.16,.5,.5)
            self.over(R(0,0,540,960,u('dark'))+bars(540,960,452,34,21)+smear(270,586,249,84))
            self.prop(0,264,392,406,-39)
            self.over(R(0,445,540,410,u('dark'))+T(R(-170,-28,340,56,amber)+tx(0,21,'ALCATRAZ',56,dk),270,579,-4)+label('FAKE HEADS.',251,688,84,ivory)+label('REAL HAIR.',251,775,89,amber))
        else:
            self.bg(0,1.12,.52,.52)
            self.over(R(0,0,769,540,u('left'))+R(0,287,960,253,u('dark'))+smear(727,449,244,77))
            self.prop(0,720,282,449,-42)
            self.over(bars(960,540,882,21,29)+T(R(0,-54,391,60,amber)+tx(195,-6,'ALCATRAZ',58,dk),82,151,-2)+label('THE FOURTH',282,280,82)+label('MAN',278,424,170,amber))
def run(short=0,res=2,mode='main'):
    c=Film(short,res)
    dur=duration(short)
    if mode=='cover':
        c.cover();c.still().save(out/('Short.jpg' if short else 'Alcatraz.jpg'),quality=96,subsampling=0);return
    start=time.monotonic()
    if mode=='pilot':dur=27
    m=round(dur*30)
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-s',f'{c.w}x{c.h}','-pix_fmt','bgra','-r','30','-i','-','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-an',mode+'.mp4']
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(m):
        t=i/30
        if mode=='pilot':
            if t>=19.5:t+=89.88-19.5
            elif t>=13:t+=47-13
        c.movie(t)
        enc.stdin.write(c.pixels())
        if i%300==0 or i==m-1:print(mode,i+1,m,round(time.monotonic()-start,2),flush=True)
    enc.stdin.close()
    assert enc.wait()==0
if __name__=='__main__':run(int(sys.argv[1]),float(sys.argv[2]),sys.argv[3])
