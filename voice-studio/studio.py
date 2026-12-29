"""Small, restart-safe recording library and a bounded single CPU worker."""
from pathlib import Path
from narrator import ROOT, SR, Speaker, save, VOICES
import json, os, re, threading, time, uuid, wave, shutil, traceback
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from textwrap import wrap

def parts(text):
    """Split at sentence boundaries and paragraphs. Keep names like Dr. Gray together."""
    for line in text.splitlines():
        if not line.strip(): continue
        chunks = re.split(r'(?<=[.!?])\s+(?=[“"\'A-Z0-9])',line.strip())
        group=[]
        for i,s in enumerate(chunks):
            group.append(s)
            if i+1<len(chunks) and re.search(r'(?:\b(?:Mr|Ms|Mrs|Dr|St|Prof|Jr|Sr|vs)|\b[A-Z])\.$',s):continue
            bits=wrap(' '.join(group),width=210,break_on_hyphens=False)
            for j,chunk in enumerate(bits):
                if any(c.isalnum() for c in chunk):
                    yield chunk, (0 if j+1<len(bits) else 2 if i==len(chunks)-1 else 1)
            group=[]

def stamp(t):
    s,ms=divmod(round(t*1000),1000)
    return f'{s//3600:02}:{(s//60)%60:02}:{s%60:02},{ms:03}'

def cleaned(data):
    if not isinstance(data,dict):raise ValueError('Ungültiger Auftrag.')
    txt=data.get('text','')
    title=data.get('title','')
    voice=data.get('voice','atlas')
    if not isinstance(txt,str) or not isinstance(title,str) or not isinstance(voice,str):
        raise ValueError('Text, Titel oder Stimme fehlt.')
    txt=txt.strip()
    if not re.search('[a-zA-Z0-9]',txt):raise ValueError('Bitte englischen Text einfügen.')
    if len(txt)>60000:raise ValueError('Bitte Texte über 60.000 Zeichen in Kapitel aufteilen.')
    if voice not in VOICES:raise ValueError('Stimme nicht verfügbar.')
    speed=float(data.get('speed',1))
    pause=float(data.get('pause',.35))
    if not (.8<=speed<=1.35 and .1<=pause<=1.5):
        raise ValueError('Sprechtempo oder Pause außerhalb des Bereichs.')
    return dict(title=' '.join(title.split())[:85] or 'Neue Aufnahme',text=txt,voice=voice,speed=speed,pause=pause)

def normalize(x):
    rms=np.sqrt(np.mean(x*x))
    return np.clip(x*min(3,.128/max(.0001,rms),.925/max(.001,abs(x).max())),-.94,.94)

def mp3(src,dst):
    import lameenc
    e=lameenc.Encoder()
    e.set_bit_rate(128)
    e.set_in_sample_rate(SR)
    e.set_channels(1)
    e.set_quality(2)
    with wave.open(str(src),'rb') as r, dst.open('wb') as out:
        while chunk:=r.readframes(SR*4):
            out.write(e.encode(chunk))
        out.write(e.flush())

class Studio:
    def __init__(self, path=ROOT/'library', factory=Speaker):
        self.path=Path(path)
        self.path.mkdir(exist_ok=True,parents=True)
        self.pool=ThreadPoolExecutor(1)
        self.lock=threading.RLock()
        self.jobs={}
        self.factory=factory
        self.model=None
        self.running=None
        for item in self.path.glob('*/info.json'):
            try:
                j=json.loads(item.read_text())
                if j['id']!=item.parent.name or not re.fullmatch('[a-f0-9]{32}',j['id']):continue
                if j['status']=='working': j.update(status='error',error='Aufnahme durch Neustart unterbrochen.')
                self.jobs[j['id']]=j
            except (OSError,ValueError,KeyError):continue

    def _store(self,j):
        d=self.path/j['id']
        p=d/'info.tmp'
        p.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
        p.replace(d/'info.json')

    def history(self):
        with self.lock:
            return sorted([{k:v for k,v in j.items() if k!='text'} for j in self.jobs.values()],
                          key=lambda j:j['created'],reverse=True)

    def launch(self,args):
        info=cleaned(args)
        with self.lock:
            if self.running:raise ValueError('Es läuft bereits eine Aufnahme.')
            if shutil.disk_usage(self.path).free < 30_000_000+len(info['text'])*8500:
                raise ValueError('Zu wenig Speicherplatz. Bitte alte Aufnahmen exportieren und löschen.')
            ident=uuid.uuid4().hex
            job=dict(info,id=ident,created=time.time(),status='working',progress=0)
            (self.path/ident).mkdir()
            self._store(job)
            self.jobs[ident]=job
            self.running=ident
            self.pool.submit(self._render,ident)
            return ident

    def action(self,ident,op):
        with self.lock:
            item=self.jobs.get(ident)
            if not item:raise ValueError('Aufnahme nicht gefunden.')
            if op=='cancel' and ident==self.running:
                item['cancel']=True
            elif op=='delete' and ident!=self.running:
                shutil.rmtree(self.path/ident)
                del self.jobs[ident]
            else:raise ValueError('Aktion derzeit nicht möglich.')

    def _render(self,ident):
        j=self.jobs[ident]
        d=self.path/ident
        try:
            if self.model is None:self.model=self.factory()
            seq=list(parts(j['text']))
            if not seq: raise ValueError('Kein sprechbarer Text.')
            cues=[]
            total=sum(len(txt) for txt,_ in seq)
            done=0
            with wave.open(str(d/'audio.wav'),'wb') as f:
                f.setparams((1,2,SR,0,'NONE',''))
                f.writeframes(bytes(2*round(.08*SR)))
                for i,(txt,kind) in enumerate(seq):
                    if j.get('cancel'):break
                    arr=normalize(self.model.render(txt,j['voice'],j['speed']))
                    start=f.tell()/SR
                    f.writeframes(np.rint(arr*32767).astype('<i2').tobytes())
                    end=f.tell()/SR
                    cues.append(f'{i+1}\n{stamp(start)} --> {stamp(end)}\n'+'\n'.join(wrap(txt,48))+'\n')
                    gap=(.055, min(.28,j['pause']*.55),j['pause'])[kind] if i+1<len(seq) else .19
                    f.writeframes(bytes(2*round(gap*SR)))
                    done+=len(txt)
                    with self.lock:j['progress']=round(98*done/total)
                duration=f.tell()/SR
            if not j.get('cancel'):
                (d/'audio.srt').write_text('\n'.join(cues),encoding='utf-8')
                (d/'audio.txt').write_text(j['text'],encoding='utf-8')
                mp3(d/'audio.wav',d/'audio.mp3')
            with self.lock:
                if j.get('cancel'):
                    j.update(status='cancelled',error='Aufnahme abgebrochen.')
                    for path in d.glob('audio.*'):path.unlink()
                else:j.update(status='ready',duration=duration,progress=100)
        except Exception as e:
            traceback.print_exc()
            with self.lock:
                j.update(status='error',error='Sprachausgabe fehlgeschlagen. Text und Modellinstallation prüfen.')
        finally:
            with self.lock:
                self.running=None
                self._store(j)
