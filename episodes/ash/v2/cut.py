"""Flight Nine second cut. Word onsets are local to the selected ElevenLabs take."""
from camera import *
fps=30
frames=1575
lead=.18
shots=[('attention',0),('view',2.76),('failure',4.98),('engineers',6.63),('needles',7.74),('recoil',9.36),('hero',10.77),('sail',13.96),('fire',17.45),('volcano',20.53),('plume',22.96),('inlet',24.55),('melt',26.22),('stick',27.60),('clear',30.97),('cool',33.41),('free',36.42),('drop',37.89),('turn',40.02),('restart',41.23),('lights',42.62),('shutdown',44.17),('approach',46.1),('runway',47.83),('relief',50.19)]
def nameat(n):
    return [s for s,j in shots if n>=math.ceil(j*fps)][-1]
rows=[
("You're 37,000",.015,.21),("feet above",1.33,1.58),("the ocean",1.84,1.94),("when the engines",2.68,2.84,2.97),("start glowing",3.41,3.72),("blue.",4.09),
("Then one",5.15,5.41),("cuts out.",5.68,5.98),("Then another.",6.64,6.85),("And within",7.44,7.58),("moments,",7.94),("all four",8.47,8.76),("have gone",9.01,9.17),("quiet.",9.41),
("On the night",10.72,10.86,10.99),("of June",11.22,11.31),("24th,",11.56),("1982,",12.52),("British Airways",13.88,14.24),("Flight Nine",14.68,15.00),("was gliding",15.52,15.74),("towards the sea.",16.12,16.47,16.60),
("The crew",17.58,17.74),("had no idea",17.99,18.16,18.4),("what they'd",18.81,18.97),("just flown into.",19.1,19.36,19.62),
("A volcano",20.55,20.68),("in Indonesia",21.34,21.5),("had blasted",22.13,22.3),("ash high",22.75,23.08),("into the sky.",23.35,23.52,23.68),
("Inside",24.95),("the engines,",25.34,25.46),("the ash",25.99,26.14),("melted.",26.48),("It stuck",27.55,27.67),("to the",27.96,28.06),("turbine vanes",28.19,28.57),("and choked",29,29.13),("the airflow.",29.54,29.66),
("But as",31.15,31.31),("the plane",31.43,31.53),("glided clear",31.84,32.25),("of the ash,",32.55,32.63,32.75),("the engines",33.37,33.48),("cooled.",34),
("The deposits",35.08,35.18),("hardened,",35.79),("then broke",36.46,36.64),("away.",36.98),
("They'd lost",37.93,38.09),("25,000 feet",38.36,39.39),("when one",39.98,40.13),("engine",40.35),("finally came",40.68,41.06),("back to life.",41.28,41.52,41.69),
("Then the others.",42.63,42.84,42.97),("The crew",44.14,44.28),("had to shut",44.53,44.67,44.8),("one down",45,45.18),("again.",45.43),("Three",46.11),("were enough.",46.42,46.56),
("Flight Nine",47.76,48.02),("landed safely",48.41,48.73),("in Jakarta.",49.11,49.21),("Everyone",50.56),("survived.",51.00)]
ends={5:4.7,7:6.42,13:10.18,17:13.69,21:17.2,25:20.27,30:24.41,34:27.2,39:30.54,45:34.79,49:37.58,55:42.33,56:43.77,62:47.38,65:50.24,67:51.99}
def words(t):
    t-=lead
    j=bisect_right([row[1]-.042 for row in rows],t)-1
    if j<0 or t>=ends.get(j,53):return ''
    s,*attacks=rows[j]
    size,wid,tot=parts(s)
    x=-tot/2;q=''
    for i,(word,w,a) in enumerate(zip(s.split(),wid,attacks)):
        active=i==bisect_right(attacks,t+.041)-1
        q+=T(lettering(word,'#83ff8a' if active else '#fff8df',size,3.7),x+w/2,-1 if active else 0,0,1+.059*hz(t,a+.042,.068) if active else 1)
        x+=w+12
    y=711+39*(1-ramp(t,.55,1.3))
    if 7.55<t<9.3 or 42.39<t<45.99:y=757
    if 6.42<t<=7.55:y=577
    if 39.84<t<=41.06:y=492
    return T(q,254,y,0,min(1,389/tot)*(.965+.035*ramp(t,attacks[0]-.05,attacks[0]+.043)))
def subs():
    def stamp(t):
        ms=round((t+lead)*1000)
        return f'00:00:{ms//1000:02d},{ms%1000:03d}'
    br=(0,3,6,8,9,11,14,18,20,22,24,26,28,31,33,35,38,40,44,46,48,50,52,54,56,57,61,63,66,68)
    return ''.join(f"{i+1}\n{stamp(rows[l][1])} --> {stamp(ends.get(h-1,rows[h][1]-.02 if h<len(rows) else 52))}\n"+' '.join(x[0] for x in rows[l:h])+'\n\n' for i,(l,h) in enumerate(zip(br,br[1:])))
