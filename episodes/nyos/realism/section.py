"""Animate a deliberately schematic cross-section distinct from the reconstructed shots."""
import json
import math
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
sys.path.insert(0,str(PROJECT))

import render as r
from assemble import boundaries

DEFS='''<defs>
<linearGradient id="sectionSky" x2="0" y2="1"><stop stop-color="#142735"/><stop offset="1" stop-color="#3d535a"/></linearGradient>
<linearGradient id="sectionWater" x2="0" y2="1"><stop stop-color="#508b8b"/><stop offset=".29" stop-color="#204a61"/><stop offset="1" stop-color="#0e202e"/></linearGradient>
<linearGradient id="sectionEarth" x2="1" y2="1"><stop stop-color="#78695b"/><stop offset="1" stop-color="#382d36"/></linearGradient>
<radialGradient id="sectionPlume"><stop stop-color="#acd6cd" stop-opacity=".45"/><stop offset="1" stop-color="#8ba9a5" stop-opacity="0"/></radialGradient>
<clipPath id="sectionBasin"><path d="M170 125 H811 Q737 151 686 237 Q613 389 505 474 Q420 493 359 373 Q295 196 170 125 Z"/></clipPath>
</defs>'''
BASIN='M170 125 H811 Q737 151 686 237 Q613 389 505 474 Q420 493 359 373 Q295 196 170 125 Z'


def fixed():
    q=r.rect(0,0,960,540,'url(#sectionSky)')
    q+=r.path('M0 126 Q115 75 225 133 H740 Q827 79 960 122 V540 H0 Z',
              'url(#sectionEarth)','#756e63',2)
    for i in range(13):
        y=157+i*30
        q+=r.path(f'M-10 {y} Q74 {y-34} 183 {y+1} Q350 {y+62} 511 {y+33} T968 {y-10}',
                  'none','#a392762a',2)
    q+=r.path(BASIN,'url(#sectionWater)','#92b8af',2)
    q+=r.line(171,125,811,125,'#c7e1cd',2)
    return q


BASE=fixed()
rng=random.Random(44)
POINTS=[(430+rng.random()*124,368+rng.random()*72,rng.random()) for _ in range(160)]


def cross_section(t,ascending=False):
    q=BASE
    interior=''
    surface=''
    for i,(x,y,phase) in enumerate(POINTS):
        drift=2.2*math.sin(1.1*t+i)
        # Start with suspended gas markers. Each bubble grows and accelerates as it rises.
        if ascending and i<104:
            birth=phase*5.7
            age=t-birth
            if age<0:
                interior+=r.circle(x+drift,y,.65,'#82a9a7')
                continue
            progress=(age/(3.5-.85*phase))**1.48
            if progress>1:
                if progress<1.6:
                    surface+=r.ellipse(x+34*phase,124,27*(progress-.70),4,'url(#sectionPlume)')
                continue
            bx=(x-495)*(1-.57*progress)+498+drift+13*math.sin(phase*8+t*.81)*progress
            by=y-(y-125)*progress
            radius=(.84+2.6*progress)*(1+.4*phase)
            interior+=r.circle(bx,by,radius,'#849b9540','#a0d4c6',.7)
            interior+=r.circle(bx-radius*.32,by-radius*.37,max(.37,radius*.21),'#c4ead8')
        else:
            interior+=r.circle(x+drift,y,.68+.31*phase,'#93b7ae')
    q+=f'<g clip-path="url(#sectionBasin)">{interior}</g>'+surface
    if ascending:
        q+=r.text(48,72,'PRESSURE FALLS AS WATER RISES',29,'#f1e7ce',700)
        q+=r.text(681,295,'EXPANDING BUBBLES',16,'#a8d7c8',700)
        q+=r.path('M668 290 H616 L572 265','none','#93bfb6',1.25)
    else:
        q+=r.text(48,72,'CO₂ BUILDS UP IN DEEP WATER',29,'#f1e7ce',700)
        q+=r.text(680,395,'DISSOLVED GAS',16,'#a8d7c8',700)
        q+=r.path('M665 390 H612 L546 406','none','#93bfb6',1.25)
    return q+r.text(48,504,'PROCESS DIAGRAM  /  NOT TO SCALE',13,'#c0ab91',700)


def release(t):
    return cross_section(t,True)


def main():
    cuts=boundaries(HERE.parent/'voice/alignment.json')
    job={'fps':24,'width':1920,'height':1080,'caption_overlay':False,'shots':[
        dict(scene='section-depth',seconds=(cuts[3]-cuts[2])/24,camera=[1,1],caption=''),
        dict(scene='section-release',seconds=(cuts[4]-cuts[3])/24,camera=[1,1],caption='')]}
    path=Path(sys.argv[1]).with_suffix('.json')
    path.write_text(json.dumps(job,indent=2)+'\n')
    r.SCENES.update({'section-depth':cross_section,'section-release':release})
    r.DEFS+=DEFS
    sys.argv=[sys.argv[0],str(path),'-o',sys.argv[1]]
    r.main()


if __name__=='__main__':
    main()
