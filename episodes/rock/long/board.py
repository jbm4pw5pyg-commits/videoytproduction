"""Insert footage for the long cut. Every camera move and label is keyed to the case notes."""
import sys
sys.path.insert(0,'.')
from film import *
from long.plan import plan,N,out
from pathlib import Path
import textwrap
D=Path('long')
def note(x,y,s,n=18,c=ivory,anchor='middle',font='DejaVu Sans',weight=700):
    return tx(x,y,s,n,c,anchor,font,weight)
def halo(x,y,t,k=1):
    return T(B(0,0,9,amber,dk,2)+fade(B(0,0,11+30*(t%1),'none',amber,2),1-t%1),x,y,0,k)
def progress(t,a,b):return window(t,a,b)
def cell(x,y,k,t,hot=False):
    a=window(t,1.3,3.8)
    d=R(-71,-108,142,221,'#091a23',teal,2)+R(-59,-101,112,212,u('brass'))
    d+=T(climber(-13,10,t*.37,1,True),0,0,a=1 if hot else 1-a)
    d+=T(''.join(R(-55+17*i,-107,8,219,u('iron'))for i in range(7))+R(-64,-14,129,20,u('iron')),0,0 if hot else -193*a,a=1 if hot else 1-a)
    return T(d,x,y,0,k)
def sheet(x,y,s,txt,t=0,c=dk):
    return T(R(-111,-39,226,79,u('paper'),'#513d2b',2,3)+R(-103,-31,209,64,'none','#503425',1)+tx(0,10,txt,min(29,382/len(txt)),c),x,y,s,1)
def focus(x,y,r,t):
    theta=clamp((t-.97)*.77)
    s=f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#291809" stroke-width="5" stroke-dasharray="{theta*6.28*r} 1500" transform="rotate(-90 {x} {y})"/>'
    return s+s.replace('#291809',amber).replace('width="5"','width="3"')
def badge(x,y,s,n=22):
    a=len(s)*n*.56+28
    return R(x-a/2,y-n,a,n+11,dk,'none',0,4)+tx(x,y,s,n)
def deck(p,t):
    return R(0,0,960,540,u('slab'))+fade(''.join(L(i,0,i,540,teal,.4)+L(0,i,960,i,teal,.4) for i in range(0,967,30)),.23)
def trace(A,B,q,c=amber,dotted=False):
    x,y=A;X,Y=B
    if dotted:
        v=round(hypot(X-x,Y-y)/13)
        return ''.join(L(mix(x,X,j/v),mix(y,Y,j/v),mix(x,X,(j+.51)/v),mix(y,Y,(j+.51)/v),c,3)for j in range(int(v*q)))
    return L(x,y,mix(x,X,q),mix(y,Y,q),c,3)
def mapset(scene,t):
    p=window(t,.34,4.35); s=deck(p,t)
    s+=F('M0 0H382L429 49 409 108 310 96 298 151 182 179 158 225 42 225 0 196Z','#28504d')
    s+=F('M0 540V418L129 405 147 355 185 318 278 341 378 356 416 326 526 317 584 356 614 411 653 465 724 540Z','#315953')
    s+=P('M447 130L484 94 539 111 547 146 508 172 446 159Z','#447064',teal,1.8)
    s+=T(E(0,0,25,9,'#a29168',ivory,1),532,251,18)
    s+=I('M69 223L184 318','#e48246',3)+L(107,217,107,277,'#bd7139',4)+L(165,271,165,322,'#bd7139',4)
    for i in range(46):
        x=185+i*15;y=170+(i*83)%151
        if y>240 and x<242:continue
        s+=fade(I(f'M{x-9*(t%5)} {y}l-12 3',teal,1),.29)
    s+=note(226,116,'MARIN COUNTY',16)+note(361,394,'SAN FRANCISCO',16)+note(578,269,'ALCATRAZ',15,amber,'start')+note(564,139,'ANGEL ISLAND',15,ivory,'start')+note(764,382,'BAY  /  SCHEMATIC',13,teal)
    s+=halo(532,250,t,.79)
    if scene in ('route','strait','unknown','wrong'):
        q=1 if scene in ('strait','unknown') else p
        s+=trace((532,250),(492,136),q,amber,scene!='wrong')
        if scene in ('strait','unknown'):
            s+=trace((492,136),(364,68),1 if scene=='unknown' else p,amber,True)+badge(701,88,'RACCOON STRAIT',19)+L(599,84,446,94,amber,1)
        if scene=='wrong':s+=halo(492,136,t)+fade(badge(805,182,'GILES  /  1945',24),p)
        else:s+=badge(784,213,'PLANNED ROUTE',20)
        if scene=='unknown':s+=T(label('?',0,0,91,amber),444,230+cos(3*t)*6,a=p)
    elif scene=='ruler':
        s+=trace((527,255),(503,319),p)+L(480,312,526,328,amber,2)
        s+=T(label('1¼ MI',0,0,69,amber)+label('≈ 2.0 KM',0,33,26),739,318,a=window(t,.9,2.1))
    elif scene in ('point','scott','beach'):
        if scene=='beach':
            s+=halo(57,213,t)+note(46,189,'CRONKHITE BEACH',15,ivory,'start')
        if scene=='scott':
            s+=halo(497,219,t)+badge(389,211,'PARKER')+badge(760,318,'DEC 1962')
        if scene=='point':
            s+=halo(188,316,t)+badge(146,360,'FORT POINT')+badge(764,321,'SCOTT  /  1962')
            for j in range(23):s+=fade(T(F('M8 -5L-9 0L8 5L4 0Z',teal),485-323*((j*.61+t*.18)%1),264+sin(j*3)*25,-8),.67)
    return s
class Director(Cam):
    def __init__(self,res=2):
        super().__init__(False,res)
        self.archive={}
        for file in (D/'archive').glob('*.png'):
            self.archive[int(file.stem)]=(self.open(str(file).encode()),Image.open(file).size)
    def photo(self,num,x,y,w,maxh,deg=0):
        surf,(wi,hi)=self.archive[num]
        k=min(w/wi,maxh/hi)
        pw,ph=wi*k,hi*k
        self.over(smear(x+13,y+15,pw*.88,ph*.87)+T(R(-pw/2-8,-ph/2-9,pw+16,ph+22,'#efe0c2','#30281d',1),x,y,deg))
        c=self.push(x,y,k,deg)
        self.source(c,surf,-wi/2,-hi/2)
        self.filt(self.get(c),4)
        self.paint(c,1);self.restore(c)
        return pw,ph
    def coast(self,n,t,q):
        z=self.bg(n,1.03+.052*q,.52+.027*cos(t*.62),.501)
        horizon={6:.42,0:.706,11:.905,10:.51}[n]
        a=waves(t,960,540,z(0,horizon)[1],.35,n!=10)
        if n==0:a+=beam(*z(.713,.174),7*sin(t*1.38))
        if n==11:a+=beam(*z(.178,.123),-14+12*cos(t*1.1))
        return a
    def frame(self,item,t,seq):
        scene,head,story=item
        p=window(t,.02,4.97); q=window(t,.48,2.8);s=''
        x,y=480,238;bg,prop,over=self.bg,self.prop,self.over
        credit='ANIMATED RECONSTRUCTION'
        if scene.startswith('arch'):
            num=int(scene[4:])
            bg(9,1.09,.47,.47)
            over(fade(R(0,0,960,540,dk),.37))
            w,h=self.photo(num,512+266*(1-window(t,-.28,.49)),239,650,332+47*p,-2.62+3.3*p)
            loc={1:(.26,.45),5:(.12,.51),6:(.64,.25),7:(.26,.49),8:(.61,.46),9:(.487,.565),10:(.36,.41),11:(.461,.568),12:(.454,.42),0:(.42,.666)}
            frac,v=loc[num]
            if t>.7:s+=focus(512+(frac-.5)*w,239+(v-.5)*h,min(h*.159,54),t)
            credit='FBI ARCHIVE' if num!=1 else 'LIBRARY OF CONGRESS   /   1986'
            s+=T(R(-87,-19,174,38,amber)+note(0,6,'EXHIBIT  '+str([0,6,5,1,9,11,10,8,12,7].index(num)+1).zfill(2),17,dk),142,371+127*(1-window(t,.22,.85)),-4)
            s+=flecks(t,960,540)
        elif scene in ('wrong','route','strait','unknown','point','scott','ruler','beach'):
            s+=mapset(scene,t);credit='BAY MAP   /   NOT TO SCALE'
        elif scene in ('island','see','drift','line','giles','boat','empty','shore','flow','fate','temp','tide','rescue'):
            n={'island':11,'see':0,'giles':0,'boat':10,'shore':11,'rescue':10,'fate':10}.get(scene,6)
            s=self.coast(n,t+seq,p)
            if scene=='see':
                for i in range(160):
                    xx=(i*173+43*t)%990;yy=(i*79+700*t)%569-18
                    s+=fade(L(xx,yy,xx+4,yy+22,teal,.95),.39)
                s+=fade(label('1937',245,312,116),window(t,.29,1.58))
            elif scene=='island':
                s+=T(label('ALCATRAZ ISLAND',0,0,62)+L(-235,21,235,21,amber,3),483,301-29*q,a=window(t,.22,1.4))
            elif scene=='drift':
                s+=T(label('COLE',0,0,66)+label('ROE',298,0,66)+L(-105,27,403,27,amber,2),331,215-18*p,a=window(t,0,.7)*(1-window(t,2.6,4.85)))
                s+=T(label('MISSING',0,0,55,amber),481,270,a=window(t,2.93,4.19))
            elif scene=='line':
                bg(2,1.03+.28*p,.49+.109*p,.59)
                s=bars(960,540,182+64*p,-102*p,21)+beam(1030,133,-19+10*cos(t+1))
            elif scene in ('boat','giles'):
                a=t/5; xx=-82+a*1115;yy=(337 if scene=='boat' else 433)+sin(4*t)*4
                over(s);prop(11,xx,yy-67,304,-3+2*sin(t*3))
                s=swell(t,xx,yy,381)+foam(t,xx-144,yy,277)
                if scene=='giles':s+=label('1945',250,265,90,amber)
            elif scene in ('empty','flow'):
                xx=325+247*p;yy=270+13*cos(t*2.7)
                over(s+smear(xx,yy+54,251,32))
                prop(3 if scene=='empty' else 10,xx,yy,362 if scene=='empty' else 293,4*sin(2*t)+(0 if scene=='empty' else 29))
                s=swell(t,xx,yy+(51 if scene=='empty' else 29),437)+foam(t,xx+105,yy+44,183)
            elif scene=='shore':
                s+=L(702,337,831,401,amber,2)+badge(650,331,'SHORELINE')+halo(831,401,t)
            elif scene=='temp':
                s+=T(R(-13,-151,26,271,dk,ivory,3,13)+B(0,124,27,dk,ivory,3)+B(0,124,18,teal)+R(-6,-110+104*q,12,231-104*q,teal)+''.join(L(17,k*24-132,28,k*24-132,ivory,2)for k in range(10)),259,238)
                s+=T(label('50–55°F',0,0,87)+label('10–13°C',0,61,55,teal),564,250,a=window(t,.43,1.5))
            elif scene=='tide':s+=T(label('SIX MONTHS LATER',0,0,65,ivory),480,267-17*p,a=window(t,.35,1.5))
            elif scene=='rescue':s+=T(label('HYPOTHERMIA',0,0,54,ivory)+I('M-211 38H-77L-60 22 -41 47 -25 6 -4 56 24 38H211',amber,4),490,251,a=q)
            elif scene=='fate':s+=T(label('WHAT HAPPENED TO THE THREE?',0,0,47),480,221-16*p,a=q)
        elif scene in ('lamps','triad','still','count','two','section','split','height','periscope','mirror','clock'):
            bg(1 if scene not in ['section','split','height','periscope','mirror'] else 3 if scene=='height' else 4,1.04+.08*p,.51+.06*sin(t*.71),.58-.18*p)
            if scene=='clock':
                over(fade(R(0,0,960,540,dk),.4))
                s+=B(480,245,162,'#08191c','#c68e4c',5)+B(480,245,150,'none','#986d47',1)
                for i in range(12):
                    v=i*pi/6
                    s+=B(480+127*sin(v),245-127*cos(v),7,amber if i<1+t*2.5 else '#396068')
                s+=T(L(0,13,0,-103,ivory,4),480,245,72*t)+T(L(0,0,0,-68,amber,5),480,245,288+6*t)+B(480,245,8,amber)+badge(751,267,'12 CHECKS')
            elif scene in ('lamps','count'):
                if scene=='count':bg(2,1.21,.55,.57)
                s+=beam(997,110,-12+13*sin(1.7*t))+bars(960,540,251,-322*p,29)+flecks(t,960,540)
            elif scene in ('triad','two','still'):
                over(fade(R(0,0,960,540,dk),.49))
                if scene=='two':
                    for i in range(4):
                        k=window(t,i*.57,.56+i*.57)
                        if i==3:prop(7,164+i*213,243,167,1.1*sin(17*t))
                        else:over(R(87+i*213,176,154,131,dk,'#967855',6)+R(118+i*213,191,8,107,u('iron')));prop(7,164+i*213,243-32*k,167,15*k,1-k)
                        s+=badge(164+i*213,363,['MORRIS','JOHN','CLARENCE','WEST'][i],19)
                elif scene=='triad':
                    for i,n in enumerate(['F. MORRIS','J. ANGLIN','C. ANGLIN']):
                        s+=T(cell(0,0,1.18,t+i*.31,True)+badge(0,163,n),261+219*i,213+35*(1-p),a=window(t,i*.64,.6+i*.64))
                else:
                    s+=cell(480,236,1.48,t,True)+T(label('WEST',0,0,71,amber),718,255,a=q)+bars(960,540,748,98+31*p,21)
            elif scene in ('height','split','section'):
                over(fade(R(0,0,960,540,dk),.54))
                if scene=='height':
                    s+=trace((269,402),(269,83),p)+L(236,83,302,83,amber,4)+L(236,402,302,402,amber,4)+T(label('≈ 30 FT',0,0,66)+label('9 METRES',0,43,32,amber),455,245,a=q)+climber(652,405,t,1.14)+R(690,0,14,540,u('iron'))
                else:
                    s+=R(197,119,565,288,'#0e2429',teal,3)+R(202,373,553,29,u('iron'))+R(193,98,568,24,u('brass'))
                    for x in (216,572):
                        s+=R(x,231,173,140,'#3c4b48',ivory,2)+R(x+8,302,95,32,u('brass'))+R(x+9,331,8,40,'#8e7757')+R(x+112,329,56,36,'#172525')
                    for x in range(432,548,28):s+=R(x,125,13,247,u('iron'))
                    if scene=='split':
                        s+=trace((344,230),(344,122),p)+badge(622,202,'CELL BLOCK ROOF',20)+fade(badge(469,102,'PRISON ROOF'),p)
                    else:s+=trace((351,341),(482,341),q)+trace((482,341),(482,160),window(t,2,4.6))+badge(571,157,'SERVICE CHASE')
            else:
                s+=T(R(-24,0,48,302,u('iron'))+R(-43,-12,84,46,u('brass'))+R(-45,287,82,42,u('brass'))+L(-19,22,18,-2,ivory,3)+L(-17,314,16,294,ivory,3),293+30*p,79)
                if scene=='periscope':s+=T(badge(0,0,'PERISCOPE')+L(-72,0,-218,-57,amber,2),558,149,a=q)
                else:s+=beam(1033,107,-15*cos(t*1.3))+bars(960,540,374,48+63*p,15)
            s+=flecks(t,960,540)
        else:
            s+=self.objects(scene,t,p,q)
        self.over(s)
        self.titles(head,story,t,seq,credit)
    def objects(self,scene,t,p,q):
        s='';prop,over=self.prop,self.over
        self.bg(4 if scene in ('blade','pressure','soap','pump','bolt','pieces','uniform','plan') else 9,1.12+.05*p,.489+.04*p,.51+.058*p)
        if scene in ('calendar','timeline','tickets'):
            names={'calendar':['DECEMBER','1961','PLANNING BEGINS'],'timeline':['JANUARY','1960','FRANK MORRIS'],'tickets':['LATE 1960','1961','THE ANGLINS']}[scene]
            if scene=='tickets':
                for i,(name,year) in enumerate([('JOHN','1960'),('CLARENCE','EARLY 1961')]):
                    s+=T(R(-170,-120,340,240,u('paper'))+R(-155,-105,310,210,'none',dk,2)+tx(0,-23,name,46,dk)+L(-123,-7,123,-7,dk,2)+tx(0,55,year,53,'#863d26'),290+374*i,249-358*(1-window(t,.18+i*1.41,.7+i*1.41)),(-6+11*i)+2*p)
            else:
                g=R(-179,-149,358,298,u('paper'))+R(-179,-149,358,72,'#882f19')+tx(0,-95,names[0],53,ivory)+tx(0,27,names[1],108,dk)+L(-131,47,131,47,dk,2)+tx(0,101,names[2],33,dk)
                for i in range(10):g+=R(-150+32*i,-157,9,24,u('iron'))
                s+=T(g,480,238-476*(1-window(t,-.28,.6)),-7+10*p,1+.03*p)
            prop(8,797-55*p,313,125,17-10*p)
        elif scene in ('wire','search','files','accounts','pages','car'):
            if scene=='car':
                g=R(-261,-105,522,223,u('paper'))+P('M-191 42 L-181 6 L-147 3L-79 -39Q5 -53 56 -39 L103 2L173 19 L182 46Z','#11232b',dk,3)
                for j in [-115,118]:g+=B(j,44,28,dk)+B(j,44,18,'#876645')+B(j,44,9,'#273b3f')
                g+=F('M-118 1L-77 -33L-14 -34L-13 0ZM-4 0L-3 -35L49 -31L88 2Z','#ad9366')+L(-181,18,142,18,amber,2)+tx(0,-68,'INFORMANT’S ACCOUNT',23,dk)
                s+=T(g,332+181*p,245,-6+8*p)
            elif scene=='wire':
                for i in range(6):
                    k=(t*.58+i/6)%1
                    s+=fade(B(121,87,580*k,'none',amber,3),1-k)
                s+=T(R(-251,-105,502,210,u('paper'))+note(0,-48,'SAN FRANCISCO BAY',28,dk)+L(-185,-28,185,-28,dk,2)+tx(0,16,'BOAT OPERATORS',38,dk)+tx(0,61,'WATCH FOR DEBRIS',29,'#992a18'),570,253+420*(1-window(t,.19,.75)),4-8*p)
            elif scene=='accounts':
                s+=sheet(324,168,-5,'FBI  /  SMOKESTACK',t)+T(sheet(0,0,3,'BOP  /  DRAINPIPE'),654,314-275*(1-window(t,.85,1.61)),2,1.1)
                s+=trace((371,210),(599,266),q)
            else:
                for i,name in enumerate({'files':['F. MORRIS','J. ANGLIN','C. ANGLIN'],'pages':['PRISON LIBRARY','MAGAZINES','RUBBER SEAMS'],'search':['THEFT REPORTS','OUTSIDE HELP','UNCONFIRMED']}[scene]):
                    a=window(t,.72*i,.72*i+.57)
                    tile=R(-112,-125,224,251,u_('paper'))+tx(0,-75,name,26,dk)+''.join(R(-85,k*18-54,114+(k*37+i*29)%61,4,'#60482f')for k in range(8))+L(-83,98,68,98,'#8a3026',2)
                    s+=T(tile,239+239*i,256-482*(1-a),i*7-9+p*3)
                if scene=='search':
                    s+=T(R(-150,-45,302,90,dk,rust,3,7)+tx(0,24,'NO MATCH',66,rust),478,243,-8,a=window(t,2.77,3.04))
        elif scene=='layers':
            self.prop(0,338+38*p,241,287,-18+17*p)
            s+=R(441,0,519,540,u('right'))
            for i,n in enumerate(['CARDBOARD','TOILET PAPER','CEMENT CHIPS','HUMAN HAIR']):
                s+=T(L(-91,0,-12,0,amber,2)+B(-94,0,5,amber)+tx(0,9,n,34,ivory,'start'),605,144+64*i,a=window(t,.7*i,.7*i+.5))
        elif scene=='pair':
            self.prop(10,349,243,442,41-7*p)
            s+=T(B(0,0,101,dk,amber,3)+B(0,0,77,u('brass'),ivory,2)+L(-55,-20,55,20,dk,11)+B(0,0,72,'none','#a88249',3)+badge(0,139,'BRASS BOLT'),697,219,0,.7+.3*q,a=window(t,.5,1.2))
            s+=trace((235,233),(620,172),window(t,.6,1.91))
        elif scene=='blade':
            teeth='M-310 -27L310 -27L310 17'+''.join(f'L{310-i*10-5} 28L{300-i*10} 17' for i in range(62))+'Z'
            for i in range(2):
                k=window(t,.63*i,.63*i+1.4)
                s+=T(P(teeth,u('brass'),dk,2)+L(-301,-25,300,-25,'#c8d0bb',2)+B(-284,-5,9,dk)+B(283,-5,9,dk)+''.join(L(j*43-277,-17,j*43-258,11,'#685343',1)for j in range(13)),432+74*i-670*(1-k),202+70*i,-17+34*i+5*p)
        elif scene=='pieces':
            self.prop(7,392,231,336)
            g=R(-224,-131,448,262,'#805639',dk,4,13)+R(-218,-125,436,250,'none','#bd9568',2,14)+P('M-59 -131V-160H59V-131','none','#492513',13)
            for x1 in (-148,148):g+=R(x1,-132,34,265,'#392415')+R(x1-5,-84,44,52,u('brass'),dk,2)
            s+=T(g,1056-652*q,245+13*p,11-12*q)
        elif scene=='uniform':
            g=P('M-52 -100L-129 -66L-199 69L-139 93L-95 21L-95 138L95 138L95 21L139 93L199 69L129 -66L52 -100Z','#435442',dk,3)
            g+=P('M-55 -100L-17 -5L-63 -32L-46 -45L-84 -62Z M55 -100L17 -5L63 -32L46 -45L84 -62Z','#586858',dk,2)
            for j in range(5):g+=B(0,j*32-22,5,'#c6a960',dk,1)
            for x1 in [-70,28]:g+=R(x1,-16,46,57,'#364838','#202f24',2)+F(f'M{x1} -12 h46 l-23 16Z','#859572')
            s+=T(g,482,228+378*(1-window(t,0,.91)),-3+6*p)
            s+=T(E(0,0,86,24,dk)+P('M-75 -7Q-115 -70 0 -71Q115 -70 75 -7Z','#455343',dk,3)+R(-73,-17,146,11,u('brass'))+B(0,-28,10,amber),479,133-275*(1-window(t,1.4,2.15)),-6+5*q,.82)
        elif scene in ['bolt','soap']:
            x1=455+30*p
            s+=R(89,159,774,181,u('iron'),dk,3,8)+R(87,228,776,11,dk)
            for j in [148,815]:s+=B(j,248,32,u('brass'),dk,2)+L(j-19,249,j+19,249,dk,5)
            s+=B(478,235,53,dk)
            col='#cfcead' if scene=='soap' else '#455253'
            bolt=P('M-56 -37L0 -66L56 -37L56 37L0 66L-56 37Z',col,dk,3)+B(0,0,37,'none','#7b765f',2)+L(-23,-5,23,5,'#6a694e',8)
            s+=T(bolt,478,235+(1-q)*-138 if scene=='soap' else 235-141*q,200*q,1+.28*(1-q))
            if scene=='soap':s+=T(badge(0,0,'SOAP',33),686,301,a=q)
        elif scene=='plan':
            over(fade(R(0,0,960,540,dk),.57))
            prop(3,475,238,551,-3+6*p)
            s+=trace((176,398),(785,398),p)+trace((789,384),(789,86),p)+badge(479,396,'14 FT')+badge(790,220,'6 FT')
        elif scene=='pressure':
            s+=R(0,280,960,143,u('brass'))+R(182,251,573,49,u('slab'),'#9f8342',2,9)
            for i in range(32):s+=L(202+17*i,262,213+17*i,281,'#d6a957',2)
            plank=R(-348,0,696,80,'#543320',dk,3,3)+R(-344,4,689,15,'#976739')+''.join(I(f'M-323 {21+6*i}q62 -8 314 1t302 0','#704321',2)for i in range(9))
            s+=T(plank,470,72+106*q,3-3*q)
            for i in range(8):
                r=(i*.618+t*.7)%1
                s+=fade(E(240+68*i+sin(i+t*2)*31,257-134*r,49*r,98*r,u('glo')),q*(1-r)*.48)
        else:
            assert scene=='pump',scene
            self.prop(3,631,271,439,4-7*p)
            s+=T(I('M339 237 Q401 98 521 236','#1e2826',13)+I('M339 234 Q401 95 521 233','#7e6a46',2),0,0)
            for j in range(12):
                k=(j*.083+t*.54)%1
                s+=B(339+124*(1-k)*k+182*k*k,236-273*(1-k)*k,2,amber)
            for i in range(11):s+=R(335-i*(14+5*sin(6*t)),172,12,124,u('brass'))
            s+=R(325,152,42,164,u('iron'))+R(286-10*(14+5*sin(6*t)),152,51,164,u('iron'))
        return s+flecks(t,960,540)
    def titles(self,head,story,t,seq,credit):
        top=fade(R(0,0,960,62,'#021116'),.896)
        top+=R(38,19,5,25,amber)+tx(54,41,head,27,ivory,'start')+note(924,37,credit,13,teal,'end')
        bottom=fade(R(0,423,960,117,'#031218'),.956)+R(37,523,886,2,'#294547')+R(37,523,886*clamp(t/5),2,amber)
        words=story.split()
        if len(story)>59:
            h=min(range(1,len(words)),key=lambda i:abs(len(' '.join(words[:i]))-len(' '.join(words[i:]))))
            cues=[' '.join(words[:h]),' '.join(words[h:])]
        else:cues=[story]
        for j,s in enumerate(cues):
            bottom+=note(480,480+(j-.5*(len(cues)-1))*32,s,min(24,1410/len(s)),ivory)
        self.over(top+bottom)
u_=u
if __name__=='__main__':
    d=Director(.24)
    test=[i for a,b,k,i in plan()if k=='case']
    img=Image.new('RGB',(d.w*5,d.h*13))
    for j,item in enumerate(test):
        d.frame(item,2.78,j)
        img.paste(d.still(),((j%5)*d.w,(j//5)*d.h))
    img.save(D/'all.jpg',quality=92)
