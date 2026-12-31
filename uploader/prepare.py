"""Publish a start marker before production, then validate the finished batch locally.
Drive synchronization must upload Paare.tsv LAST. A batch is immutable after delivery.
"""
import argparse,hashlib,os,re,shutil,json
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
if __package__:
    from .preflight import check
else:
    from preflight import check
def publication_time(batch_name,slot):
    if slot not in (1,2,3):raise ValueError('Expected slot 1, 2 or 3')
    day=datetime.strptime(batch_name[:10],'%Y-%m-%d')
    local=day.replace(hour=(10,13,16)[slot-1],tzinfo=ZoneInfo('Europe/Berlin'))
    return local.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:00Z')
def sha(f):
    with open(f,'rb') as h:
        return hashlib.file_digest(h,'sha256').hexdigest()
def start(folder):
    if not re.fullmatch(r'20[0-9]{2}-[0-9]{2}-[0-9]{2} [0-9]{4}([0-9]{2})?',folder.name):raise ValueError('Bad batch name')
    folder.mkdir(exist_ok=True,parents=True)
    if (folder/'Paare.tsv').exists():raise FileExistsError('Closed batch')
    (folder/'Start.txt').write_text('YT-DESK-1\n')
def prepare(folder,items,src=None):
    if (folder/'Paare.tsv').exists():raise FileExistsError('Closed batch')
    if (folder/'Start.txt').read_text()!='YT-DESK-1\n':raise ValueError('Missing start marker')
    rows=[];plan=[];seen=set();slots=set();titles=set();videos=set()
    for e in items:
        n=e['name']
        if not re.fullmatch('[A-Za-z0-9_][A-Za-z0-9_-]{0,35}',n) or n.lower() in seen:raise ValueError(n)
        seen.add(n.lower())
        if e.get('route')=='Direct':
            slot=e.get('slot',len(plan)+1)
            scheduled=publication_time(folder.name,slot)
            if slot in slots or e.get('at',scheduled)!=scheduled:raise ValueError('Duplicate or mismatched Berlin time')
            if e.get('format','Short')!='Short' or e.get('state')!='Bereit' or not re.fullmatch(r'UC[-_0-9A-Za-z]{22}',e.get('channel','')):raise ValueError('Direct jobs require a channel and a cleared Short')
            if not all(isinstance(e.get(k),str) and e[k].strip() for k in ('title','caption','tags')):raise ValueError('Missing upload metadata')
            title=' '.join(e['title'].casefold().split())
            tags=[v.strip() for v in e['tags'].split(',') if v.strip()]
            if (title in titles or title[0] in '=+@-' or re.search('[<>]', e['title']+e['caption'])
                or len(e['title'].encode('utf-16-le'))>200 or len(e['caption'].encode())>4900
                or not tags or len(','.join(tags))+2*sum(' ' in t for t in tags)>500):
                raise ValueError('Duplicate title or invalid upload metadata')
            titles.add(title)
            slots.add(slot)
            e=dict(e,at=scheduled)
        for ext in ('.jpg','.mp4'):
            f=folder/(n+ext)
            if src and not f.exists():
                try:os.link(src/f.name,f)
                except OSError:shutil.copyfile(src/f.name,f)
            if not f.is_file() or f.stat().st_size==0 or (src and not f.samefile(src/f.name) and sha(f)!=sha(src/f.name)):raise ValueError(str(f))
        video=folder/(n+'.mp4');still=folder/(n+'.jpg')
        h=sha(video);j=sha(still)
        if e.get('route')=='Direct':
            if h in videos:raise ValueError('Duplicate video in direct batch')
            videos.add(h)
            report=check(video,still)
            print(json.dumps(report),flush=True)
            if sha(video)!=h or sha(still)!=j:raise ValueError('Files changed during media check')
        size=video.stat().st_size
        parts=0;checks=[]
        if size>98*1024**2:
            with video.open('rb') as stream:
                while data:=stream.read(90*1024**2):
                    parts+=1;checks.append(hashlib.sha256(data).hexdigest())
                    (folder/f'{n}.mp4.{parts:03}').write_bytes(data)
        rows.append(f'{n}\t{h}\t{j}\t{parts}\n')
        plan.append(dict(name=n,sha=h,jpg=j,size=size,parts=parts,checks=checks,format=e.get('format','Short'),title=e.get('title',''),caption=e.get('caption',''),tags=e.get('tags',''),state=e.get('state','Nur Ablage'),route=e.get('route','Manual'),at=e.get('at',''),channel=e.get('channel','')))
    if not rows:raise ValueError('Empty')
    (folder/'Plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
    with (folder/'Paare.tsv').open('x') as out:out.writelines(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--stories',type=Path)
    p.add_argument('--from-dir',type=Path)
    a=p.parse_args()
    if a.stories:prepare(a.folder,json.loads(a.stories.read_text()),a.from_dir)
    else:start(a.folder)
