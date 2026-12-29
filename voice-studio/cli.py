"""Render a plain English script via the same speech and subtitle engine, offline."""
import argparse,pathlib,time
from studio import Studio,VOICES
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('textfile',type=pathlib.Path)
    p.add_argument('--voice',choices=VOICES,default='atlas')
    p.add_argument('--speed',type=float,default=1.04)
    p.add_argument('--pause',type=float,default=.4)
    a=p.parse_args()
    s=Studio()
    uid=s.launch(dict(title=a.textfile.stem,text=a.textfile.read_text(encoding='utf-8-sig'),voice=a.voice,speed=a.speed,pause=a.pause))
    try:
        while s.running:
            print(f"\r{s.jobs[uid]['progress']} %",end='',flush=True)
            time.sleep(.6)
    except KeyboardInterrupt:
        if s.running:s.action(uid,'cancel')
    s.pool.shutdown()
    if s.jobs[uid]['status']!='ready':raise SystemExit(s.jobs[uid].get('error','Abgebrochen'))
    print('\r100 %',s.path/uid)
