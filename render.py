#!/usr/bin/env python3
"""Deterministic, editable 2D cutout animation engine. SVG scene graph + librsvg/FFmpeg."""
import argparse, ctypes as C, ctypes.util, html, json, math, random, subprocess, pathlib, sys
from functools import lru_cache
from bisect import bisect_right
R=pathlib.Path(__file__).parent
W,H=960,540
INK='#26333b'; CREAM='#f2d6a1'; SKIN='#d99569'; HAIR='#453344'; COAT='#247f80'; DARK='#164d59'; GOLD='#e9ad50'
S=math.sin; PI=math.pi

def clamp(v):return max(0,min(1,v))
def ease(v):v=clamp(v);return v*v*(3-2*v)
def mix(a,b,t):return a+(b-a)*t
def at(t,*pairs):
 for (a,x),(b,y) in zip(pairs,pairs[1:]):
  if t<=b:return mix(x,y,ease((t-a)/(b-a)))
 return pairs[-1][1]
def tag(name,**p):return '<'+name+' '+' '.join(str(k.replace('_','-'))+'="'+html.escape(str(v),quote=True)+'"' for k,v in p.items())+'/>'
def rect(x,y,w,h,fill,stroke='none',sw=1,rx=0):return tag('rect',x=x,y=y,width=w,height=h,fill=fill,stroke=stroke,stroke_width=sw,rx=rx)
def circle(x,y,r,fill,stroke='none',sw=1):return tag('circle',cx=x,cy=y,r=r,fill=fill,stroke=stroke,stroke_width=sw)
def ellipse(x,y,rx,ry,fill,stroke='none',sw=1):return tag('ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=fill,stroke=stroke,stroke_width=sw)
def path(d,fill='none',stroke=INK,sw=2):return tag('path',d=d,fill=fill,stroke=stroke,stroke_width=sw,stroke_linecap='round',stroke_linejoin='round')
def line(x,y,X,Y,col=INK,sw=2):return path(f'M{x} {y}L{X} {Y}','none',col,sw)
def group(body,transform='',opacity=1):return f'<g transform="{transform}" opacity="{opacity}">{body}</g>'
def text(x,y,s,size=24,color=INK,weight=600,anchor='start',font='DejaVu Sans'):return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{html.escape(s)}</text>'
def poly(points,fill,stroke=INK,sw=2):return tag('polygon',points=' '.join(f'{x},{y}' for x,y in points),fill=fill,stroke=stroke,stroke_width=sw,stroke_linejoin='round')
def shadow(x,y,rx=48):return ellipse(x,y,rx,7,'#162b352e')
def limb(x,y,a,b,skin=SKIN,coat=COAT):
 # A connected two-segment puppet limb, with the elbow and wrist set by angles.
 ex=x+40*S(a);ey=y+40*math.cos(a);wx=ex+37*S(b);wy=ey+37*math.cos(b)
 p=path(f'M{x} {y} Q{ex} {ey} {wx} {wy}','none',INK,24)+path(f'M{x} {y} Q{ex} {ey} {wx} {wy}','none',coat,19)
 p+=ellipse(wx,wy,11,8,skin,INK,2)+line(wx-6,wy+2,wx+1,wy+3,'#a85e48',1)
 return p,(wx,wy)
def gripping_arm(shoulder, wrist, skin, coat):
 """Solve a two-segment arm for a reachable wrist, with a consistent elbow bend."""
 x,y=shoulder
 wx,wy=wrist
 dx,dy=wx-x,wy-y
 distance=math.hypot(dx,dy)
 if not 3 < distance < 77:
  raise ValueError(f'Grip out of reach: {distance:.2f}')
 along=(40**2-37**2+distance**2)/(2*distance)
 bend=math.sqrt(40**2-along**2)
 ex=x+(along*dx-bend*dy)/distance
 ey=y+(along*dy+bend*dx)/distance
 arm=f'M{x} {y} L{ex} {ey} L{wx} {wy}'
 return (path(arm,'none',INK,23)+path(arm,'none',coat,18)
         +ellipse(wx,wy,10,8,skin,INK,2)+line(wx-6,wy+2,wx+3,wy+3,'#a85e48',1.4))

def character(x,y,scale,t,pose='idle',face='neutral',mirror=1,variant=0,prop=None,blend_from=None,blend_amount=1.0,gaze=3,grip=None):
 """Original puppet: rooted feet, two articulated arms, 6 face states, separate hand prop."""
 coat=[COAT,'#ad684e','#667eab','#97734f'][variant%4]; skin=[SKIN,'#9b6449','#edb78a','#b98559'][variant%4]
 sway=1.5*S(t*2.7); walk=pose=='walk'; leg=12*S(t*8) if walk else 0; bob=abs(S(t*8))*4 if walk else sway
 poses= {'idle':(-.26,-.12,.28,.05),'phone':(-.2,-.12,.85,2.4),'point':(-.25,-.2,1.12,1.75),'think':(-.7,.1,.78,2.7),'work':(.6,1.37,1.1,1.5),'celebrate':(-1.6,-2.35,1.65,2.3),'walk':(-.55*S(t*8),-.4*S(t*8),.55*S(t*8),.4*S(t*8))}
 a,b,c,d=poses[pose]
 if blend_from:
  a,b,c,d=[mix(v,w,ease(blend_amount)) for v,w in zip(poses[blend_from],poses[pose])]
 a+=.06*S(t*3);c-=.05*S(t*2)
 q=shadow(0,0,43)
 # feet / trouser creases
 for sx,dx in [(-16,leg),(17,-leg)]:
  knee=sx+dx*.5+ (max(0,dx)*.7 if walk else 0); foot_y=-12-(max(0,dx)*.6 if walk else 0)
  q+=path(f'M{sx} -103 L{knee} -58 L{sx+dx} {foot_y}','none',INK,24)+path(f'M{sx} -103 L{knee} -58 L{sx+dx} {foot_y}','none','#344c60',19)
  q+=group(path(f'M{sx+dx-10} -13 q18 -6 22 6 l2 6 h-30 Z','#e0c49d',INK,2)+line(sx+dx-8,-2,sx+dx+16,-2,INK,2),f'translate(0 {foot_y+12})')
 # upper body and back arm
 left,_=limb(-28,-158,a,b,skin,coat); right,hand=limb(28,-158,c,d,skin,coat)
 if grip is not None:
  wrist=(grip[0],grip[1]-bob)
  right=gripping_arm((28,-158),wrist,skin,coat)
 body=left+path('M-29 -170 Q-12 -181 0 -178 Q19 -180 30 -166 L39 -100 Q2 -88 -37 -101 Z',coat,INK,3)
 body+=path('M-10 -176 L0 -152 12 -176 15 -102 -14 -102 Z','#efd7ae',INK,1.5)+path('M-27 -163 L-9 -139 -17 -133 -5 -111 M27 -161 L12 -141 18 -134 9 -114','none',DARK,2)
 body+=path('M-35 -153 Q-15 -144 -14 -102 L-34 -101Z','#174e5b','none')+path('M29 -160 Q37 -132 39 -102 L27 -97 L24 -146 Z','#399597','none')+path('M-14 -171 L0 -152 12 -171','none','#ad9270',1.4)+rect(-28,-124,15,12,'none',DARK,1,1)+circle(20,-110,2.2,GOLD)+right
 if prop=='phone':
  hx,hy=hand;body+=group(rect(-9,-16,18,29,INK,INK,2,3)+rect(-6,-12,12,18,'#8ebec4')+rect(-5,-10,10,3,'#e56148')+circle(0,8,1.5,'#b3c9c8'),f'translate({hx} {hy}) rotate(19)')
 body+=rect(-10,-190,20,19,skin,INK,2,7)+ellipse(0,-222,39,41,skin,INK,3)
 body+=path(['M-39 -225 Q-48 -259 -13 -264 Q4 -277 31 -256 Q49 -247 37 -218 L27 -231 23 -250 Q-15 -232 -32 -244 L-34 -220 Z','M-39 -224 Q-49 -259 -16 -266 Q23 -278 39 -248 L39 -230 Q4 -258 -34 -230Z','M-39 -219 Q-52 -251 -25 -264 Q-3 -281 26 -263 Q48 -252 40 -216 L28 -222 22 -245 -28 -240 -34 -222 Z','M-39 -225 Q-48 -259 -13 -264 Q4 -277 31 -256 Q49 -247 37 -218 L27 -231 23 -250 Q-15 -232 -32 -244 L-34 -220 Z'][variant%4],HAIR,INK,2)
 if variant==1:body+=ellipse(0,-260,40,9,'#a47950',INK,2)+rect(-22,-287,45,24,'#a47950',INK,2,6)
 if variant==2:body+=path('M-27 -221 q12 -13 25 0 q12 -13 27 0 M-1 -221 H1','none','#433d48',2.4)
 body+=path('M-26 -252 Q0 -270 26 -249 M-18 -246 Q7 -256 20 -250','none','#8d665a',2)
 body+=path('M-37 -218 Q-30 -192 -8 -183 Q17 -183 27 -197 Q-5 -188 -24 -211Z','#ab6955','none')+path('M-29 -228 Q-14 -242 7 -239','none','#f1b18c',2)+ellipse(-38,-219,8,12,skin,INK,2)+path('M-41 -221 q8 -5 5 6','none','#9a5d50',1.5)
 # glance and blink override, brow expressions
 blink=abs((t+variant*.37)%3.7-2.8)<.09; eyes=2 if blink else (11 if face=='shock' else 8)
 for ex in [-13,15]:
  body+=ellipse(ex,-222,10,eyes,'#fff5dc',INK,1.5)+ellipse(ex+gaze,-222,3.8,max(1,eyes*.65),INK)
  tilt= -5 if face=='shock' else (4 if face=='worry' and ex<0 else 0)
  body+=path(f'M{ex-8} {-235+tilt} q8 -4 16 0','none',HAIR,3)
 body+=path('M2 -221 L7 -211 1 -209','none','#a15f4d',1.7)
 if face=='shock':body+=ellipse(3,-199,7,9,'#522f37',INK,1.5)
 elif face=='happy':body+=path('M-10 -204 Q3 -192 17 -205 Q6 -183 -10 -204 Z','#592e32',INK,1.5)+path('M-6 -203 Q4 -197 11 -203','none','#fff1d2',3)
 elif face=='worry':body+=path('M-7 -198 Q3 -207 14 -199','none',INK,2.6)
 else:body+=path('M-7 -200 Q4 -196 13 -200','none',INK,2.2)
 body+=path('M-27 -211 l8 3 M22 -211 l7 -3','none','#bb7457',1.5)
 for i in range(5):body+=line(-33+i*3,-118,-32+i*3,-113,DARK,.8)+line(24+i*2,-115,24+i*2,-110,DARK,.8)
 return group(q+group(body,f'translate(0 {bob:.2f})'),f'translate({x} {y}) scale({scale*mirror} {scale})')

def bulb(x,y,lit=False,scale=1):
 b=path('M-12 9 Q-39 -10 -20 -32 Q0 -49 21 -31 Q39 -10 12 9 L11 22 -11 22 Z','#ffe399' if lit else '#8a9b9b',INK,2.6)+path('M-10 14 L10 14 M-10 19 L10 19 M-7 25 H7','none',INK,3)+path('M-7 10 L-9 -9 0 -1 9 -9 7 10','none','#ad7546',2)
 return group(b,f'translate({x} {y}) scale({scale})')

def clock(x,y,t):
 q=circle(0,0,31,'#f1d8a8',INK,3)+circle(0,0,25,'none','#a6825b',1.7)
 for i in range(12):
  a=i*PI/6;q+=line(19*S(a),19*math.cos(a),23*S(a),23*math.cos(a),INK,1.6)
 q+=line(0,0,-12,-12,INK,3)+line(0,0,19*S(t*.5),-19*math.cos(t*.5),'#b85c45',2)+circle(0,0,3,INK)
 return group(q,f'translate({x} {y})')

def window(x,y,w,h,night=True):
 q=rect(x-9,y-9,w+18,h+18,'#a36e58',INK,2,3)+rect(x,y,w,h,'#233d57' if night else '#79a3a6',INK,2)
 q+=circle(x+w*.75,y+h*.23,18,'#ebd69d')
 for i in range(7):
  xx=x+i*w/7;hh=30+(i*29)%80;q+=rect(xx,y+h-hh,w/7-2,hh,'#28495c')
  for j in range(2):q+=rect(xx+5,y+h-hh+10+j*19,5,9,'#c5aa65' if i%2 else '#3f5367')
 q+=line(x+w/2,y,x+w/2,y+h,'#a36e58',7)+line(x,y+h/2,x+w,y+h/2,'#a36e58',7)+rect(x-15,y+h,w+30,10,'#c3946d',INK,1)
 return q
@lru_cache(None)
def grain(seed):
 rng=random.Random(seed);return ''.join(circle(rng.randrange(W),rng.randrange(H),rng.choice([.35,.55,.75]),rng.choice(['#f8e6bd25','#253d4220'])) for i in range(1800))

def apartment(t,advanced=False):
 q=rect(0,0,W,H,'#c89872')+rect(0,0,W,358,'url(#wallwarm)')
 for i in range(20):q+=line(i*53,0,i*53,355,'#c49b77',1)
 q+=rect(0,356,W,12,'#8d6856')+rect(0,368,W,172,'#a77b60')
 for i in range(17):q+=line(i*95-260,540,470+(i-8)*25,368,'#825c51',1.6)
 for yy in [401,435,477,530]:q+=line(0,yy,W,yy,'#805d50',1.5)
 q+=window(70,50,235,195)+path('M44 30 Q66 110 38 269 L99 269 Q116 127 89 30 Z','#9c554d',INK,2)+path('M294 30 Q268 121 306 269 L361 269 Q329 128 348 30 Z','#9c554d',INK,2)+path('M49 32 Q80 140 53 244 M326 34 Q293 151 343 247','none','#cb8070',2)+path('M35 32 H357','none','#5a463e',6)+clock(665,97,t)+rect(755,75,126,150,'#8f634e',INK,3,3)+rect(766,86,104,128,'#eed0a4')+poly([(770,190),(811,125),(846,180),(869,144),(869,214),(770,214)],'#496f75','none')+circle(843,116,13,GOLD)
 q+=rect(62,318,247,118,'#40646b',INK,3,15)+rect(72,304,226,76,'#547e7d',INK,3,15)+rect(56,350,55,80,'#3b6066',INK,3,14)+rect(260,350,55,80,'#3b6066',INK,3,14)+path('M110 391 H260','none','#9db5a8',2)
 q+=path('M95 324 Q130 316 179 325 L181 377 Q140 386 91 376 Z','#365e64',INK,2)+path('M187 325 Q225 316 271 324 L269 377 Q226 384 184 376 Z','#436c70',INK,2)+path('M98 330 H175 M191 330 H263','none','#81a29b',1.6)+rect(119,350,68,31,'#d7b17c',INK,2,5)+path('M128 356 l42 20 M128 367 l19 11 M147 354 l31 15','none','#bd8b68',1.6)
 q+=rect(330,320,25,118,'#885e49',INK,2,2)+path('M342 322 q-24 -35 -32 -53 q24 1 32 28 q14 -39 31 -42 q3 22 -31 67','#6f9172',INK,2)+ellipse(342,321,15,4,'#a1765d',INK,1)
 q+=ellipse(484,427,236,48,'#99594e',INK,2)+ellipse(484,427,203,36,'#d3a779', '#c4a16d',2)+ellipse(484,427,174,26,'#9b6153','#e6c38c',2)
 for i in range(18):
  a=i*PI/9;q+=line(484+201*math.cos(a),427+35*S(a),484+222*math.cos(a),427+44*S(a),'#facb8f',1.8)
 q+=rect(700,290,196,20,'#795245',INK,3,3)+rect(717,310,11,131,'#795245',INK,2)+rect(866,310,11,131,'#795245',INK,2)
 q+=path('M790 290 V193','none',INK,5)+ellipse(790,290,29,6,'#735142',INK,2)+poly([(764,159),(816,159),(833,211),(747,211)],'#e4b46a',INK,3)
 q+=ellipse(790,211,42,6,'#c59052',INK,2)
 q+=character(493,436,1.12,t,'phone','shock' if t>3.9 else 'neutral',prop='phone',blend_from='idle' if advanced else None,blend_amount=ease((t-2.85)/.6),gaze=4 if t>3.9 else 2)
 dark=ease((t-4.05)/.18);q+=rect(0,0,W,H,'#13283d') if False else group(rect(0,0,W,H,'#172a43'),opacity=.53*dark)
 if t<4.05:q+=tag('ellipse',cx=790,cy=226,rx=103,ry=82,fill='url(#glow)',opacity=.55)
 else:q+=tag('ellipse',cx=555,cy=295,rx=65,ry=47,fill='url(#blueglow)',opacity=.68)
 return q

@lru_cache(None)
def street_bg():
 q=rect(0,0,W,H,'url(#nightsky)')+circle(810,65,41,'#e7d399')+circle(827,57,38,'#263f58')
 for i in range(38):q+=circle((i*73+17)%960,(i*41+8)%122,1.2,'#b9c9b8')
 for i in range(8):
  x=i*135-35;h=180+(i*51)%105;y=363-h;col=['#526770','#55616c','#76615c','#536d73'][i%4]
  q+=rect(x,y,127,h,col,INK,2)+rect(x-4,y-8,135,12,'#354653',INK,1)+rect(x+3,y+8,5,h-10,'#7c8079')
  for yy in range(int(y+18),275,15):
   q+=line(x+8,yy,x+120,yy,'#304653',.65)
   for xx in range(x+12+(yy%2)*18,x+120,29):q+=line(xx,yy,xx,yy+12,'#304653',.55)
  for j in range(3):
   for k in range(3):
    wx=x+12+j*37;wy=y+17+k*42;q+=rect(wx,wy,24,30,'#263a4d',INK,1,1)+line(wx+12,wy,wx+12,wy+30,col,2)+line(wx,wy+15,wx+24,wy+15,col,2)
  q+=rect(x+7,310,112,41,'#213d4f',INK,2)+rect(x+11,283,104,23,'#9a805d',INK,1)+text(x+63,300,['BAKERY','CLOCKS','MARKET','BIKES'][i%4],12,'#f3d9a8',700,'middle')
  q+=line(x+62,310,x+62,350,col,3)+line(x+11,335,x+115,335,col,2)+rect(x+10,308,106,5,'#c3a979')
  for j in range(6):q+=poly([(x+7+j*19,305),(x+25+j*19,305),(x+24+j*19,315),(x+6+j*19,315)],'#a76c56' if j%2 else '#d3bd8c','none')
  q+=path(f'M{x+13} 324 L{x+25} 318 M{x+72} 345 L{x+91} 325','none','#708187',1.3)
 for x in [36,307,595,880]:
  q+=rect(x,324,20,20,'#655948',INK,1,2)+path(f'M{x+10} 324 q-19 -18 -12 -36 q14 5 12 20 q16 -16 23 -10 q-3 15 -23 26','#54786d',INK,1)
 for x in range(15,960,90):q+=line(x,355,x+15,380,'#586e73',1)
 q+=rect(0,351,W,30,'#81908b')+rect(0,381,W,159,'url(#road)')+line(0,390,W,390,'#c4b397',3)
 for i in range(11):q+=rect(i*102,485,48,4,'#aea794')
 for i in range(16):q+=path(f'M{i*62} 355 l15 24','none','#647477',1.4)
 for x in [65,445,900]:q+=rect(x,366,24,7,'#4c6469',INK,1,1)+line(x+3,369,x+21,369,'#a4a59a',1)
 for x in [188,765]:q+=path(f'M{x} 372 V203 Q{x} 179 {x+26} 179 H{x+44}','none',INK,7)+rect(x+31,175,25,11,'#425765',INK,2,3)
 return q

def street(t,advanced=False,foreground_walkway=False):
 q=street_bg();q+=group(path('M-25 0 H25 L43 23 -43 23 Z','#375363',INK,2)+path('M-19 4 H18 L27 17 H-30 Z','#6c93a2',INK,1)+rect(-49,24,98,19,'#47646f',INK,3,7)+circle(-28,44,10,INK)+circle(29,44,10,INK)+rect(-47,26,10,5,'#f9d49a')+rect(39,26,8,5,'#ad554c'),f'translate({-70+t*100} 398) scale(.8)')
 q+=character(127+t*18,374,.48,t,'walk','worry',variant=2)+character(850-t*22,377,.52,t+.4,'walk','neutral',-1,1)
 if foreground_walkway:
  q+=rect(0,456,W,84,'#63746f')+rect(0,449,W,7,'#8e9282')+line(0,449,W,449,'#344e5b',2)
  for x in range(-80,1100,112):
   q+=line(x,456,480+(x-480)*1.20,540,'#536862',1.4)
  q+=line(0,508,W,508,'#526662',1.5)
 q+=character(350+min(t,3.1)*38 if advanced else 350+t*38,469,.98,t,'walk' if t<3.1 or not advanced and t<3.6 else 'think','worry',prop=None,blend_from='idle' if advanced and t>=3.1 else None,blend_amount=ease((t-3.1)/.4),gaze=4)
 if not advanced:q+=group(rect(56,32,175,40,'#20343d',CREAM,1,8)+circle(75,52,5,'#e9ad50')+text(89,57,'POWER OUTAGE',13,'#f3d9a8',700),opacity=ease(t*2))
 return q

def wheel(x,y,r,t):
 q=circle(x,y,r,'#425565',INK,5)+circle(x,y,r-7,'#c1baa1',INK,2)
 for i in range(12):
  a=i*PI/6+t*3;q+=line(x,y,x+(r-9)*S(a),y+(r-9)*math.cos(a),'#697879',1.7)
 return q+circle(x,y,6,INK)

def workshop(t,advanced=False,crank=False):
 q=rect(0,0,W,H,'#a5a08a')+rect(0,0,W,375,'url(#shopwall)')
 for i in range(12):q+=line(i*87,0,i*87,375,'#a5a08b',1.5)
 q+=rect(0,375,W,165,'#756b5a')+rect(55,40,315,155,'#82715d',INK,3,4)
 for i in range(23):
  for j in range(10):q+=circle(65+i*13,50+j*14,1.4,'#594e41')
 for x in [88,149,220,292]:q+=path(f'M{x} 96 v52 l6 13 6 -13 v-52 q-6 -22 -12 0 Z','#b2b9af',INK,2)
 q+=path('M112 92 q-18 7 -8 19 l14 15 13 -2 6 -12 -16 -18 -9 9 Z','#7a9093',INK,2)+path('M193 75 l-9 47 7 11 8 -6 9 -49 Z','#c69967',INK,2)+path('M250 85 l30 35 -7 8 -30 -35 Z','#b2b8a5',INK,2)+path('M307 110 l20 13 -8 28 -21 -7 Z','#c2855c',INK,2)
 q+=rect(52,199,320,19,'#6b4c3b',INK,3)+rect(77,219,18,135,'#6b4c3b',INK,2)+rect(325,219,18,135,'#6b4c3b',INK,2)
 for i in range(6):
  q+=rect(65+i*46,167,34,32,['#ad7458','#627f7e','#d1ad6b'][i%3],INK,1,3)+rect(70+i*46,173,23,11,'#e1d3ac',INK,.6)+line(74+i*46,178,90+i*46,178,'#5c635a',1)
 q+=rect(100,233,200,112,'#705a4c',INK,2)+rect(110,244,180,27,'#9e7a5a',INK,1)+rect(110,277,180,27,'#9e7a5a',INK,1)+rect(110,310,180,27,'#9e7a5a',INK,1)+rect(177,252,42,6,'#cfb982',INK,1)+rect(177,287,42,6,'#cfb982',INK,1)+rect(177,320,42,6,'#cfb982',INK,1)
 q+=rect(738,65,164,188,'#78755f',INK,3)+rect(750,77,140,159,'#e5ce9e')+text(820,104,'WORKSHOP',13,INK,700,'middle')
 q+=path('M768 205 L820 138 869 205 Z','none',INK,3)+circle(820,138,20,'none',INK,2)+line(820,118,820,157,INK,2)
 if not crank:
  q+=character(479,445,1.07,t,'work','happy' if (t>2.9 and advanced) or t>5 else 'neutral',blend_from='idle' if advanced else None,blend_amount=ease(t/.75),gaze=5)
 # bicycle wheel with moving spokes and original mechanical rig
 spin=(t-.55*(1-math.exp(-t/.55)) if crank else max(0,t-.65))*1.8;q+=wheel(645,371,101,spin)+wheel(845,371,101,spin*.3)
 q+=path('M645 371 L706 235 764 371 845 371 788 227 706 235 764 371 645 371','none','#c05d46',9)+path('M706 235 l-8 -27 M788 227 l14 -36 h33','none',INK,5)+ellipse(698,207,27,6,INK)+circle(764,371,20,'#c6ac76',INK,3)
 q+=rect(681,257,31,42,'#4c575c',INK,2,4)+circle(696,297,9,'#d1b66f',INK,2)+path('M711 277 Q796 278 819 139','none','#d2a13f',3)
 if crank:
  angle=spin*3
  cx,cy=549,322
  hx,hy=cx+12*math.cos(angle),cy+12*S(angle)
  # A separate shaft and belt leave the wrist readable against the prop.
  q+=path(f'M{cx} {cy-13} L645 354 L645 389 L{cx} {cy+13} Z','#35454a',INK,3)
  q+=circle(cx,cy,17,'#677776',INK,3)+circle(cx,cy,10,'#c4ac75',INK,2)
  q+=line(cx,cy,hx,hy,'#d7c58d',6)+circle(hx,hy,5,INK)
  q+=character(479,445,1.07,t,'work','neutral',gaze=5,grip=((hx-479)/1.07,(hy-445)/1.07))
 if t>4:q+=tag('ellipse',cx=820,cy=139,rx=68,ry=68,fill='url(#glow)',opacity=ease((t-4)/.6)*.8)
 return q

def lamp(t,advanced=False):
 q=rect(0,0,W,H,'#526776')+rect(0,0,W,363,'url(#shopwall)')+window(57,52,235,202)+rect(0,363,W,177,'#827763')
 for i in range(9):q+=line(i*150-140,540,440+(i-4)*50,363,'#5e5d55',1.5)
 q+=rect(488,281,405,21,'#735141',INK,3,3)+rect(525,302,20,156,'#735141',INK,3)+rect(840,302,20,156,'#735141',INK,3)
 q+=path('M640 280 V170','none',INK,6)+ellipse(640,279,30,7,'#98734d',INK,3)
 on=t>.9; q+=bulb(640,151,on,1.4)
 if on:q+=tag('ellipse',cx=640,cy=157,rx=250,ry=175,fill='url(#glow)',opacity=ease((t-.9)/.4)*.85)
 q+=character(396,463,1.18,t,'celebrate' if t>2.6 else 'point','happy' if on else 'neutral',blend_from='point' if advanced and t>2.6 else None,blend_amount=ease((t-2.6)/.7),gaze=5 if t<2.6 else 0)
 q+=rect(511,272,104,10,'#ad815e',INK,2)+rect(515,262,94,10,'#697d72',INK,2)+path('M521 266 H602','none','#a6b0a1',1)+rect(746,260,55,20,'#51676d',INK,2,2)+path('M755 260 Q745 180 646 178','none','#cfa957',3)
 if t>3.7:
  for i in range(8):
   a=i*PI/4;rr=45+5*S(t*3);q+=line(640+rr*S(a),151+rr*math.cos(a),640+(rr+15)*S(a),151+(rr+15)*math.cos(a),'#ffdf89',3)
 return q

def phone_detail(t):
 q=rect(0,0,W,H,'url(#nightsky)')
 q+=group(path('M170 540 L302 337 Q276 287 329 258 L362 256 L386 408 L293 540Z','#d99569',INK,3)+path('M342 540 L487 416 L551 439 L511 540Z','#246f78',INK,4),'translate(45 0)')
 q+=group(rect(353,45,240,416,'#303a43',INK,5,30)+rect(365,57,216,382,'#8eacb3',INK,2,23)+rect(368,80,210,355,'#253f51',rx=13)+rect(419,57,108,15,'#2c3c4a',rx=6)+circle(473,449,7,'#8b9b9d')+text(474,137,'11:48 PM',27,'#eef5e5',700,'middle')+rect(413,195,120,56,'none','#edc7a2',4,8)+rect(533,212,8,23,'#edc7a2',rx=2)+rect(420,202,9,42,'#e67058',rx=2)+text(474,309,'3%',60,'#ffb081',700,'middle')+text(474,342,'LOW BATTERY',15,'#e7d6bc',700,'middle'),f'rotate(-8 474 253) translate(0 {S(t*2)*2})')
 q+=group(path('M540 540 Q523 458 540 407 Q557 367 585 372 Q607 378 590 419 L585 460 L642 540Z','#d99569',INK,3)+path('M553 411 q9 -15 20 -13 M559 421 q8 -10 18 -10','none','#99614f',2),'translate(0 0)')
 return q

def dynamo_detail(t):
 q=rect(0,0,W,H,'url(#shopwall)')+rect(48,38,864,464,'#e6c99b',INK,3,15)+rect(65,55,830,430,'#eecfa2',INK,1,6)
 for i in range(24):q+=line(77,70+i*17,881,70+i*17,'#d4ba91',.7)
 q+=wheel(295,294,167,t*3.2)+path('M295 294 L403 98 483 318','none','#b65d48',13)+rect(417,162,63,91,'#5b6d72',INK,3,9)+circle(447,254,15,'#debc6c',INK,3)+line(429,180,468,180,'#c3ccbd',3)
 q+=path('M480 204 C587 204 568 155 664 155','none',INK,7)+path('M480 204 C587 204 568 155 664 155','none','#cf9441',3)
 for i in range(4):
  a=(t*1.5+i*.25)%1;q+=circle(480+184*a,204-49*ease(a),4.5,'#ffcd56')
 q+=bulb(710,166,True,1.3)+tag('ellipse',cx=710,cy=166,rx=96,ry=85,fill='url(#glow)',opacity=.55)
 q+=text(290,100,'MOTION',22,INK,700,'middle')+text(711,100,'ELECTRICITY',22,INK,700,'middle')+path('M495 90 H611 L600 80 M611 90 L600 100','none','#9b6a40',4)
 return q


def city_intro(t):
 q=rect(0,0,W,H,'url(#nightsky)')+circle(790,92,55,'#eed3a0')+circle(809,79,51,'#243b54')
 for i in range(65):
  q+=circle((i*149+33)%960,(i*71+18)%205,.75+(i%3)*.35,'#d7e0d4')
 # fog bands and multiple city depth layers
 for depth in range(3):
  shade=['#476275','#354f63','#233d51'][depth]
  base=400+depth*47
  dx=t*(.8+depth*.9)
  for i in range(13):
   x=i*93-100-dx;w=73+(i*29+depth*17)%38;h=105+(i*53+depth*31)%220
   y=base-h
   q+=rect(x,y,w,h,shade,'#23384a',1)+rect(x-2,y-5,w+4,7,'#253c4a')
   if (i+depth)%4==0:q+=path(f'M{x+w*.6} {y} V{y-32} l12 -4','none','#203548',2)
   for k in range(min(7,int(h//25))):
    for j in range(3):
     lit=(i*17+j*11+k*7+depth)%5 in (0,1)
     shut= .58+((i*23+depth*19)%120)/100
     fill='#ebbe78' if lit and t<shut else '#1c344b'
     q+=rect(x+10+j*(w-20)/3,y+13+k*25,11,14,fill,'#20364a',.8)
  q+=rect(0,base,W,540-base,shade)
 q+=rect(0,496,W,44,'#182c3a')+path('M0 495 H960','none','#426174',3)
 q+=group(ellipse(480,490,485,47,'#162b41'),opacity=.45)
 return q
def apartment_v3(t):return apartment(t+2.875,True)
def street_v3(t):return street(t,True)
def workshop_v3(t):return workshop(t,True)
def lamp_v3(t):return lamp(t,True)
def idea_detail(t):
 q=rect(0,0,W,H,'url(#nightsky)')
 # defocused, stylized shop silhouettes: distinct shapes, not a crop of the wide shot
 for i in range(6):
  x=160*i-32;h=250+(i*39)%115
  q+=group(rect(x,420-h,146,h,'#354f61')+rect(x+13,420-h+38,120,75,'#263d50')+rect(x+15,420-h+135,115,93,'#314758'),opacity=.80)
 q+=rect(0,420,960,120,'url(#road)')
 q+=character(438,785,2.38,t+1.9,'point','happy' if t>.5 else 'worry',blend_from='think',blend_amount=ease((t-.24)/.78),gaze=5)
 # Idea is visualized as a bicycle symbol, not a replacement caption.
 p=ease((t-.35)/.48);cx=722;cy=185
 if p>0:
  q+=group(circle(cx,cy,81,'#e0c599','#273a43',3)+circle(cx,cy,69,'#f1d8a8','#a77c51',1.5)+circle(cx-31,cy+18,24,'none',INK,3)+circle(cx+33,cy+18,24,'none',INK,3)+path(f'M{cx-31} {cy+18} L{cx-12} {cy-18} {cx+5} {cy+18} {cx+33} {cy+18} {cx+18} {cy-18} {cx-12} {cy-18} {cx+5} {cy+18}','none','#a45641',3)+line(cx-12,cy-18,cx-17,cy-29,INK,2)+line(cx+18,cy-18,cx+27,cy-29,INK,2),f'translate({cx*(1-p)} {cy*(1-p)}) scale({p})',opacity=p)
 return q

def workshop_v4(t):return workshop(t,advanced=True,crank=True)

def street_v4(t):return street(t,advanced=True,foreground_walkway=True)

SCENES={'workshop_v4':workshop_v4,'street_v4':street_v4,'city_intro':city_intro,'apartment_v3':apartment_v3,'street_v3':street_v3,'idea_detail':idea_detail,'workshop_v3':workshop_v3,'lamp_v3':lamp_v3,'apartment':apartment,'phone_detail':phone_detail,'street':street,'workshop':workshop,'dynamo_detail':dynamo_detail,'lamp':lamp}
DEFS='<defs><linearGradient id="wallwarm" x2="1" y2="1"><stop stop-color="#e6b98c"/><stop offset="1" stop-color="#bd8865"/></linearGradient><linearGradient id="nightsky" x2="0" y2="1"><stop stop-color="#192e48"/><stop offset="1" stop-color="#4f6879"/></linearGradient><linearGradient id="road" x2="0" y2="1"><stop stop-color="#596970"/><stop offset="1" stop-color="#374650"/></linearGradient><linearGradient id="shopwall" x2="1" y2="1"><stop stop-color="#c6c1a6"/><stop offset="1" stop-color="#8d988a"/></linearGradient><radialGradient id="glow"><stop offset="0" stop-color="#ffdf85" stop-opacity=".85"/><stop offset="1" stop-color="#ffdf85" stop-opacity="0"/></radialGradient><radialGradient id="blueglow"><stop offset="0" stop-color="#a2e3ff" stop-opacity=".8"/><stop offset="1" stop-color="#a2e3ff" stop-opacity="0"/></radialGradient><radialGradient id="vignette"><stop offset=".65" stop-color="#122c3d" stop-opacity="0"/><stop offset="1" stop-color="#172735" stop-opacity=".22"/></radialGradient></defs>'
def shot_boundaries(shots):
 starts=[0.0]
 for shot in shots:
  starts.append(starts[-1]+shot['seconds'])
 return starts

def frame(job,seconds,boundaries=None):
 starts=shot_boundaries(job['shots']) if boundaries is None else boundaries
 ix=min(len(job['shots'])-1,max(0,bisect_right(starts,seconds)-1))
 shot=job['shots'][ix]
 t=seconds-starts[ix]
 zoom=mix(*shot['camera'],ease(t/shot['seconds']))
 art=SCENES[shot['scene']](t+shot.get('scene_offset',0))+grain(ix)
 fx,fy=shot.get('focus',[480,270]); fx=min(W-W/(2*zoom),max(W/(2*zoom),fx)); fy=min(H-H/(2*zoom),max(H/(2*zoom),fy))
 q=group(art,f'translate(480 270) scale({zoom}) translate({-fx} {-fy})')
 # readable motion-graphic overlays, outside camera layer
 cap=shot['caption']
 if job.get('caption_overlay',True):
  q+=group(rect(0,480,960,60,'#142d39',rx=0),opacity=.88)+text(480,516,cap,22,'#fff3d4',600,'middle')
 elif shot.get('callout'):
  call=shot['callout'];q+=group(rect(42,43,278,34,'#1b303a', '#f0d7a1',1,5)+text(56,65,call,15,'#f4dfb2',700),opacity=ease(t*2))
 # subtle lens vignette for original documentary look
 q+=rect(0,0,960,540,'url(#vignette)')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">{DEFS}{q}</svg>'

def validate(j):
 if j['fps'] not in (24,25,30):
  raise AssertionError('fps must be 24, 25 or 30')
 if any(type(j[k]) is not int or j[k]<=0 or j[k]%2 for k in ('width','height')):
  raise AssertionError('Resolution needs positive even dimensions')
 if not j['shots']:
  raise AssertionError('Timeline needs at least one shot')
 for index,shot in enumerate(j['shots'],1):
  duration=shot['seconds']
  zoom=shot['camera']
  focus=shot.get('focus',(480,270))
  offset=shot.get('scene_offset',0)
  if (shot['scene'] not in SCENES or not isinstance(shot['caption'],str)
      or not math.isfinite(duration) or duration<1/j['fps']
      or len(zoom)!=2 or not all(math.isfinite(z) and z>=1 for z in zoom)
      or len(focus)!=2 or not all(math.isfinite(v) for v in focus)
      or not math.isfinite(offset) or offset<0):
   raise AssertionError(f'Invalid shot {index}: {shot["scene"]}')
 duration=shot_boundaries(j['shots'])[-1]
 if not math.isfinite(duration):
  raise AssertionError('Timeline duration must be finite')
 return duration
class Rect(C.Structure):_fields_=[('x',C.c_double),('y',C.c_double),('width',C.c_double),('height',C.c_double)]
class Renderer:
 def __init__(self,w,h):
  self.w,self.h=w,h;self.r=C.CDLL(ctypes.util.find_library('rsvg-2')); self.c=C.CDLL(ctypes.util.find_library('cairo')); self.g=C.CDLL(ctypes.util.find_library('gobject-2.0'))
  def fn(lib,name,restype,*args):f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
  P=C.c_void_p;I=C.c_int
  self.new=fn(self.r,'rsvg_handle_new_from_data',P,C.c_char_p,C.c_size_t,P);self.render=fn(self.r,'rsvg_handle_render_document',I,P,P,C.POINTER(Rect),P)
  self.surface=fn(self.c,'cairo_image_surface_create',P,I,I,I)(0,w,h);self.ctx=fn(self.c,'cairo_create',P,P)(self.surface)
  self.flush=fn(self.c,'cairo_surface_flush',None,P);self.data=fn(self.c,'cairo_image_surface_get_data',P,P);self.free=fn(self.g,'g_object_unref',None,P);self.viewport=Rect(0,0,w,h)
  self.png=fn(self.c,'cairo_surface_write_to_png',I,P,C.c_char_p)
 def draw(self,svg):
  d=svg.encode();handle=self.new(d,len(d),None)
  if not handle:raise RuntimeError('invalid SVG')
  try:
   if not self.render(handle,self.ctx,C.byref(self.viewport),None):raise RuntimeError('render error')
   self.flush(self.surface);return C.string_at(self.data(self.surface),self.w*self.h*4)
  finally:self.free(handle)
def main():
 p=argparse.ArgumentParser();p.add_argument('job',type=pathlib.Path);p.add_argument('-o','--output',type=pathlib.Path,default=pathlib.Path('preview.mp4'));p.add_argument('--preview',action='store_true');p.add_argument('--audio',type=pathlib.Path);p.add_argument('--still',type=float);a=p.parse_args();j=json.loads(a.job.read_text());dur=validate(j);w,h=(960,540) if a.preview else (j['width'],j['height']);r=Renderer(w,h)
 if a.still is not None:r.draw(frame(j,a.still));r.png(r.surface,str(a.output).encode());return
 cmd=['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{w}x{h}','-r',str(j['fps']),'-i','-']
 if a.audio:cmd+=['-i',str(a.audio),'-af','apad','-map','0:v','-map','1:a','-c:a','aac','-b:a','160k','-shortest']
 cmd+=['-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)]
 boundaries=shot_boundaries(j['shots'])
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for n in range(round(j['fps']*dur)):
   proc.stdin.write(r.draw(frame(j,n/j['fps'],boundaries)))
   if n%120==0:print(f'Frame {n}',flush=True)
 finally:proc.stdin.close()
 if proc.wait():raise RuntimeError('ffmpeg failed')
if __name__=='__main__':main()
