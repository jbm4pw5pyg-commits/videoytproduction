"""From voice-studio run with its venv. Preserves the original 432 s timeline."""
import sys, os, json, re
from narrator import ROOT, SR, Speaker, save
rock=ROOT.parent/'episodes/rock'
sys.path.insert(0,str(rock))
from long.plan import plan
from edit import lines
def cues():
    for frame,n,kind,data in plan():
        if kind=='case':
            yield frame/30,(frame+n)/30,data[2]
        else:
            group=[]
            for a,b,word in lines(0):
                if not data<=a*30<data+n: continue
                if not group: first=(frame-data)/30+a
                group.append(word)
                if word.endswith(('.','?','!')):
                    yield first,(frame-data)/30+b,' '.join(group)
                    group=[]
            assert not group
def spoken(text):
    for num,words in [('1961','nineteen sixty one'),('1945','nineteen forty five'),('25','twenty five'),('50','fifty'),('55','fifty five')]:
        text=text.replace(num,words)
    return text.replace('U.S. Marshals','US Marshals')
def make():
    import time
    t=time.time()
    model=Speaker()
    takes=ROOT/'.takes'
    takes.mkdir(exist_ok=True)
    records=[]
    for i,(a,b,txt) in enumerate(cues()):
        f=takes/f'{i:03}.wav'
        s=spoken(txt)
        speed=1.055 if b-a<4.96 else (.985 if len(s)<60 else 1.03 if len(s)<75 else 1.075)
        if not f.exists():
            x=model.render(s,'atlas',speed)
            save(f,x)
        import wave
        with wave.open(str(f)) as r: d=r.getnframes()/SR
        print(i,round(time.time()-t),round(a,2),round(d,2),round(b-a,2),round(d/(b-a),2),txt,flush=True)
        records.append(dict(index=i,start=a,end=b,duration=d,text=txt,speed=speed))
    (takes/'cues.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__': make()
