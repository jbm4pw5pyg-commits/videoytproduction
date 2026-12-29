import sys
sys.path.insert(0,'.')
from long.board import *
def build():
    c=Director(2)
    c.coast(0,8,0)
    c.over(R(0,0,696,540,u('left'))+R(0,109,960,431,u('dark'))+bars(960,540,893,13,22))
    c.photo(5,708,272,406,445,5)
    c.over(T(R(-198,-36,396,76,amber)+tx(0,24,'ALCATRAZ',71,dk),256,102,-3)+label('REAL HAIR.',246,259,86,ivory)+label('FAKE HEAD.',243,370,83,amber)+T(R(-165,-24,330,51,'#aa271c')+note(0,9,'FBI  /  ARCHIVE',24,ivory),707,470,5)+focus(573,261,53,4)+I('M333 443Q449 457 517 326',dk,23)+I('M333 443Q449 457 517 326','#ff5229',15)+P('M473 312L540 285L542 362Z','#ff5229',dk,3))
    c.still().save(out/'Alcatraz-Evidence.jpg',quality=95,subsampling=0)
if __name__=='__main__':build()
