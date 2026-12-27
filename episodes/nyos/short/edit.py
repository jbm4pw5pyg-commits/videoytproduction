"""Cut list, word highlights and final H.264 export for the 8 s portrait study."""
import argparse, json, subprocess, tempfile
from stage import *
from interior import interior
from land import Mist, vista
from audio import mixdown, LEAD, SECOND
from PIL import ImageFont

CUTS=(0,48,65,133,166,240)
GROUPS=[(0,1),(1,4),(4,6),(6,8),(8,10),(10,12),(12,15),(15,17)]

@lru_cache(None)
def timings():
    a=json.loads((DIR.parent/'voice'/'alignment.json').read_text())
    words=a['words'][:17]
    assert ' '.join(x['text'] for x in words)==a['paragraphs'][0]
    return [(v['text'],v['start']+(LEAD if i<10 else SECOND),v['end']+(LEAD if i<10 else SECOND))
            for i,v in enumerate(words)]

def lettering(word,color,size,stroke=4,font='Open Sans',y=0):
    # Round-keylined, optically centred type. Paint outline separately for librsvg.
    params=f'font-family="{font}" font-weight="800" text-anchor="middle" font-size="{size}" stroke-linejoin="round"'
    def row(y,c,s,sw):
        return f'<text {params} y="{y}" fill="{c}" stroke="{s}" stroke-width="{sw}">{word}</text>'
    return row(y+2.6,ink,ink,stroke*2+.6)+row(y,ink,ink,stroke*2)+row(y,color,color,.52)

@lru_cache(None)
def font_file():
    return subprocess.check_output(['fc-match','Open Sans:style=Extrabold','-f','%{file}'],text=True)

def captions(t):
    if t<.055:return ''
    words=timings()
    for i,(a,b) in enumerate(GROUPS):
        start=words[a][1]-.064
        end=words[b][1]-.064 if b<len(words) else 6.37
        if b==10:end=3.975
        if not start<=t<end:continue
        pos=max([j for j in range(a,b) if t>=words[j][1]-.041] or [a])
        size=[45,36,37,44,41,38,38,46][i]
        ft=ImageFont.truetype(font_file(),size*4)
        widths=[ft.getlength(v[0])/4 for v in words[a:b]]
        total=sum(widths)+(len(widths)-1)*12
        scale=min(1,403/total)
        x=-total/2
        q=''
        for j,w in enumerate(widths):
            word=words[a+j][0]
            m=t-words[a+j][1]
            active=pos==a+j
            color=('#78ff71' if active else '#fffef3')
            pop=1+.07*exp(-((m-.035)/.057)**2) if active else 1
            q+=T(lettering(word,color,size,3.8),x+w/2,-1 if active else 0,0,pop)
            x+=w+12
        elapsed=t-start
        bounce=at(elapsed,(0,.87),(.096,1.035),(.16,1))
        return T(q,256,706+6*(1-window(elapsed,0,.1)),0,scale*bounce)
    return ''

def location(t):
    if t<6.36:return ''
    f=window(t,6.36,6.65)
    a=window(t,6.57,6.79)
    name=lettering('LAKE NYOS','#fff6d2',54,3.7,'DejaVu Serif')
    loc=lettering('CAMEROON   ·   1986','#ffce62',22,2.4,'Open Sans')
    return T(name,263,634+21*(1-f),0,.94+.06*f,a=f)+T(loc,263,674+9*(1-a),a=a)

def frame(stage,mist,n,subtitles=True):
    t=n/FPS
    is_room=n<65 or 133<=n<166
    q=interior(stage,t) if is_room else vista(stage,mist,t)
    q+=G(R(-1,-1,542,962,u('edge')),opacity=.75)
    q+=G(R(-2,533,544,430,u('deep')),opacity=.44 if is_room else .49+.46*window(t,6.2,6.66))
    if subtitles:q+=captions(t)+location(t)
    stage.composite(q)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-o','--output',type=Path,required=True)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--clean',action='store_true')
    args=parser.parse_args()
    out=args.output.resolve()
    stems=out.with_suffix('.stems')
    if out.exists() or stems.exists():parser.error('Choose an unused output name')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp)
        stage=Stage(360 if args.preview else 1080)
        mist=Mist(stage)
        audio=mixdown(tmp/'stems')
        cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-f','rawvideo','-pix_fmt','bgra',
             '-s',f'{stage.w}x{stage.h}','-r',str(FPS),'-i','-','-i',str(audio),
             '-map','0:v','-map','1:a','-c:v','libx264','-threads','3',
             '-preset','veryfast' if args.preview else 'medium','-crf','16',
             '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
             '-c:a','aac','-b:a','256k','-movflags','+faststart',str(tmp/'film.mp4')]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for n in range(FPS*LENGTH):
                frame(stage,mist,n,not args.clean)
                proc.stdin.write(stage.pixels())
                if n%15==0:print(n,flush=True)
        finally:
            proc.stdin.close()
        if proc.wait():raise RuntimeError('encode failed')
        (tmp/'stems').rename(stems)
        (tmp/'film.mp4').rename(out)

if __name__=='__main__':main()

