"""Re-usable 9:16 Studio composition, camera, cut list, timed captions and render path."""
from production import *
from pathlib import Path
import numpy as np, json,subprocess,re,sys,time,ctypes as C
from functools import lru_cache
from bisect import bisect_right
from io import BytesIO
ROOT=Path('.')
LEAD=.14
FPS=30
titles=['Gardner','DART','Endurance']
files=['Gardner.wav','DART.wav','george.mp3']
END=[2055,2044,2442]
COVER=24
def fmt(t):
    m,s=divmod(round(1000*t),60000)
    return '00:%02d:%02d,%03d'%(m,s//1000,s%1000)
def opacity(z,a):return G(z,opacity=round(clamp(a),4)) if a>.002 else ''
def shade(c,v=1):return opacity(R(0,0,540,960,c),v)
def tex(text,y,color=white,h=20):
    return typ(text,260,y,h,422,color,1.8)
def glyph(t,x,y,size,color,sw=0):return typ(t,x,y,size,425,color,sw)
def label(z,t=0,y=142):
    return opacity(T(R(-198,-22,396,37,'#001324',rx=5)+R(-198,-22,5,37,gold)+typ(z,0,4,19,372,white),258,y),.93*clamp((t+.03)*6))
def spot(x,y,r,col='#000912',a=.88):
    return f'<defs><radialGradient id="light" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{r}"><stop stop-color="#2ba8b4" stop-opacity="0"/><stop offset=".5" stop-color="#011421" stop-opacity=".24"/><stop offset="1" stop-color="{col}" stop-opacity="{a}"/></radialGradient></defs>'+R(0,0,540,960,u('light'))
def mark():
    return T(R(-106,-13,212,24,'#071522',rx=3)+typ('ANIMATED RECONSTRUCTION',0,4,12,197,'#f3efe6'),154,79,a=.85)
@lru_cache(maxsize=2400)
def size(text,h):
    return ImageFont.truetype(fonts['heavy'],h*2).getlength(text)*.5
def caption(s,active):
    line=' '.join(s)
    h=min(39,int(405*40/size(line,40)))
    gap=size(' ',h)
    lens=[size(l,h) for l in s]
    total=sum(lens)+(len(lens)-1)*gap
    x=253-total/2
    z=G(R(x-12,695-h*.86,total+24,h+19,'#000812',rx=8),opacity=.8)
    for i,(l,w) in enumerate(zip(s,lens)):
        z+=typ(l,x+w/2,702,h,w+2,gold if active==i else '#ffffff',1.25)
        x+=w+gap
    return z
def build_subs(index):
    meta=json.load(open('stories.json'))[index]
    root=titles[index]
    items=json.loads(Path(('' if index==2 else root+'-')+'words.json').read_text())
    assert [i[0] for i in items]==meta['script'].split()
    out=[]
    while items:
        p=[]
        while items and (not p or len(p)<4 and len(' '.join(t[0] for t in p+[items[0]]))<20 and items[0][3]==p[0][3] and p[-1][0][-1] not in '.,?!'):
            p.append(items.pop(0))
        out.append(p)
    start=[v[0][1] for v in out]+[END[index]/30-LEAD]
    cues=[];srt=[]
    for i,p in enumerate(out):
        a,b=start[i:i+2]
        b=min(b,p[-1][2]+.16)
        raw=' '.join(x[0] for x in p)
        srt.append(f'{i+1}\n{fmt(a+LEAD)} --> {fmt(b+LEAD)}\n{raw}\n')
        toks=[x[0].upper() for x in p]
        for j,k in enumerate(p):
            cues.append((k[1],b,caption(toks,j)))
    (OUT/(root+'.en.srt')).write_text('\n'.join(srt)+'\n')
    return [c[0] for c in cues],cues
def source(st,n):
    if n not in st.plates:
        p=Path(f'art/p{n}.png')
        st.plates[n]=st.open(str(p).encode())
        assert st.status(st.plates[n])==0,p
def background(st,n,scale=1,x=270,y=480,dx=270,dy=480):
    source(st,n)
    st.plate(n,min(0,max(540-scale*540,dx-x*scale)),min(0,max(960-scale*960,dy-y*scale)),scale*.5)
def shift(st,k,x,y,s):
    source(st,k)
    st.plate(k,x,y,s*.5)
def view(st,t,scene,subs):
    a,cues=subs
    z=scene(st,t)
    j=bisect_right(a,t+.012)-1
    z+=R(0,0,540,122,u('topDark'))+mark()
    if j>=0 and t<cues[j][1]:
        z+=cues[j][2]
    st.composite(z)
def encode(index,scene,args):
    subs=build_subs(index)
    preview='proof' in args
    w=540 if preview else 1080
    st=S.Stage(w)
    path=Path('.'+titles[index]+'.mp4')
    if 'sheet' in args:
        frames=[float(x) for x in args[args.index('sheet')+1:]]
        card=Image.new('RGB',(169*6,300*math.ceil(len(frames)/6)),'#010717')
        for q,t in enumerate(frames):
            view(st,t,scene,subs)
            im=Image.frombytes('RGB',(st.w,st.h),st.pixels(),'raw','BGRX')
            card.paste(im.resize((168,299),Image.Resampling.LANCZOS),(q%6*169,q//6*300))
        card.save('.'+titles[index]+'-board.jpg',quality=93)
        return
    start=0; finish=END[index]+COVER
    if preview:
        q=args.index('proof')
        start=round(float(args[q+1])*30); finish=round(float(args[q+2])*30)
        path=Path('.'+titles[index]+'-motion.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{st.w}x{st.h}','-r','30','-i','-','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2','-preset','veryfast','-crf','17','-maxrate','8500k','-bufsize','12000k','-g','60',path]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    cvr=Image.open(OUT/(titles[index]+'.jpg')).resize((st.w,st.h)).convert('RGBA').tobytes('raw','BGRA')
    clock=time.monotonic()
    for i in range(start,finish):
        if i<END[index]:
            view(st,max(0,i/30-LEAD),scene,subs)
            p.stdin.write(st.pixels())
        else:p.stdin.write(cvr)
        if i%150==0:print(i,round(time.monotonic()-clock,2),flush=True)
    p.stdin.close()
    assert p.wait()==0
    print('done',finish,round(time.monotonic()-clock,2))
