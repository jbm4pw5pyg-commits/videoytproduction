"""Full-height reconstruction and remapped narrative, using one performance."""
import sys
sys.path.insert(0,'.')
from film import *
from long.plan import out
import edit as timeline
import film,art
def setup():
    timeline.cuts=[(0,50.81),(62.06,102.38),(106.15,110.03),(119.31,124.44)]
    timeline.table=timeline.table.replace('full of pipes.','full of pipes.').replace("there's a little air vent.","there's a little air vent.").replace('searchers recovered a packet','searchers recovered|a packet').replace('of letters sealed in rubber.','of letters sealed in rubber.').replace('Pieces of their equipment turned up.','Pieces of their equipment|turned up.').replace('if they got out of the water.','if they got out|of the water.').replace('investigators piece it together.','investigators|piece it together.')
    timeline.table=timeline.table.replace('Behind it runs a passage','Behind it runs|a passage').replace('They collected more than','They collected|more than').replace('a passage|full of pipes.','a passage|full of pipes.')
    timeline.out=out
    for m in (art,film):m.out=out
setup()
def handcam(self,t):
    short=source(t,1)
    w,h,cx,cy=540,960,270,480
    q=short
    s=''; off=0
    if 67.87<=q<72.32:
        m=self.bg(6,1.05,.41+.04*sin(t),.51)
        s+=waves(t,w,h,m(0,.4)[1],.34)+fade(label('SAN FRANCISCO BAY',cx,455,49),window(q,69.9,70.6))
    elif 32.44<=q<35.53:
        a=q-32.44
        self.bg(9,1.14+.02*a,.414,.52)
        self.prop(8,78,324,153,-8-a*2)
        self.prop(7,365,376-592*(1-window(a,0,.62)),256,9)
        s+=T(R(-185,-29,370,60,u('paper'))+tx(0,12,'WITNESS ACCOUNT',38,dk),cx,567+475*(1-window(a,.37,.79)),-7)
    elif 42.12<=q<47.72:
        z=window(q,42.15,44.51);s=R(0,0,w,h,u('slab'))+flag(41,111,'CELL BLOCK   /   SCHEMATIC')
        s+=R(243,182,91,493,'#08181f',teal,2)
        for x in (260,279,298):s+=R(x,188,11,483,u('iron'))
        for i in range(4):
            y=208+i*114
            a=clamp((z-i*.18)*3+.18)
            s+=fade(R(76,y,158,108,'#163842',teal,2)+R(85,y+12,49,84,'#304d55',teal,1.2)+R(90,y+20,39,23,teal)+tx(182,y+71,'0'+str(i+1),32)+R(227,y+43,13,35,amber)+L(236,y+57,290,y+57,amber,3),a)
        s+=L(288,267,288,267+342*window(q,43.2,44.45),amber,4)
        for i,y in enumerate([183,673]):
            s+=fade(B(292,y,34,'#b73f23')+T(P('M-12 0V-12a12 12 0 0 1 24 0V0','none',ivory,5)+R(-15,-4,30,22,ivory,'none',0,2)+B(0,5,4,dk),292,y)+label('LOCKED',396,y+8,26),window(q,45.05+.8*i,45.43+.8*i))
        s+=T(tx(0,0,'UTILITY CORRIDOR',26,teal),389,437,90)
        off=86
    elif 72.37<=q<75.02:
        self.bg(4,1.12,.66,.57)
        for i in range(3):
            a=window(q,72.33+i*.32,72.98+i*.32)
            self.prop(2,146+107*i,485-710*(1-a),296,-31+i*30)
        s+=fade(label('50+ RAINCOATS',cx,275,59,amber),window(q,73.29,73.94))
    elif 75.02<=q<76.78:
        s=R(0,0,w,h,u('slab'))+T(stitch(q,960,540),480-449*window(q,74.9,76.8),80,28)
    elif 76.78<=q<79.08:
        self.bg(3,1.09,.77,.53)
        p=window(q,76.84,78.29)
        s+=R(0,475,w,147,u('brass'))
        for x in (20,451):s+=R(x,462,51,170,u('brass'),'#30281a',2,3)+R(x+6,462,42,170,u('brass'))+B(x+24,501,7,dk)+B(x+24,592,7,dk)
        s+=smear(271,475,206,33,p)+T(R(-188,0,376,138,u('slab'),amber,2,7)+R(-184,107,368,9,'#806140')+''.join(L(j*16-182,104,j*16-170,117,'#f1d59f',2) for j in range(23)),248+12*p,177+171*p)
        for i in range(7):
            r=(i*.618+t*.7)%1
            s+=fade(E(228+27*i+sin(i+t*2)*31,478-151*r,44*r,118*r,u('glo')),p*(1-r)*.4)
    elif 79.08<=q<83.03:
        self.bg(4,1,.554,.611)
        if q<80.67:self.prop(4,267,465,361,-19+21*window(q,79,80.8))
        else:
            p=window(q,80.67,82.09)
            self.prop(3,268,457,496,6-8*p)
            s+=T(lineart('14 FT    /    4.27 M',0,0,443*p,amber,28),cx,603,a=window(q,80.68,81.14))
    elif 84.77<=q<87.18:
        p=window(q,84.77,87.18)
        m=self.bg(2,1.11+.11*p,.607,.706);x,y=m(.606,.728)
        from detail import recess, boot
        self.over(recess(x,y,387))
        s='<defs>'+grad('denim',['#627782','#263f4c','#0c1a21'])+grad('leather',['#503b26','#1a1b1b','#43342b','#0b0f13'])+'</defs>'
        for i in (0,1):
            d=window(q,84.74 if not i else 85.16,85.66 if not i else 87.36)
            s+=T(clip('foot'+str(i),F('M-67 -61L344 -121L311 99L69 95L52 58L-54 51L-68 34Z',dk),T(boot(d),57-194*d,7+6*cos(pi*d*2)-(1-i)*27,9-20*d,.94-.29*d)),x,y,0,387/160)
        s+=flecks(t,w,h)+fade(R(0,0,w,h,'#001d2a'),.31);off=-481
    elif 95.82<=q<98:
        m=self.bg(10,1.04,.52,.52)
        self.over(waves(q,w,h,m(0,.52)[1],.25,False))
        x=-121+558*window(q,95.82,98);y=576+sin(q*6)*4
        self.prop(11,x,y-64,308,-2+sin(q*4)*2)
        s+=swell(q,x,y,433)+foam(q,x-133,y,359)
    else:
        Film.movie(self,t)
        return
    for a,b,sub in self.cues:
        if a-.015<=t<b:s+=T(cap(w,h,sub,True),0,off);break
    self.over(s)
class Portrait(Film): movie=handcam
def srt():
    cues=list(timeline.lines(1));print(duration(1),len(cues))
    (out/'Short.en.srt').write_text(''.join(f'{j+1}\n{stamp(s)} --> {stamp(e)}\n{p}\n\n' for j,(s,e,p) in enumerate(cues)))
if __name__=='__main__':
    srt()
    if sys.argv[1]=='view':
        st=Portrait(1,.32);ts=[10,34,38.9,43.2,46.6,49.94,52.4,54.95,56.66,58.4,60.43,62.55,64.14,67.,69.,71.6,73.24,75.8,78.3,80.5,82.5,84.24,88.,90.27]
        img=Image.new('RGB',(6*st.w,4*st.h))
        for i,t in enumerate(ts):st.movie(t);img.paste(st.still(),((i%6)*st.w,(i//6)*st.h))
        img.save('long/portrait.jpg',quality=93)
    else:
        old=film.Film; film.Film=Portrait
        film.run(1,2,'long/vertical')
