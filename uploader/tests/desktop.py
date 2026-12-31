import os,subprocess,tempfile,hashlib
from pathlib import Path
src=Path(__file__).resolve().parents[1]
def run(*a):subprocess.run(['/bin/bash',src/'mac'/'Desk.sh',*a],env={**os.environ,'HOME':str(home)},check=True)
def digest(b):return hashlib.sha256(b).hexdigest()
with tempfile.TemporaryDirectory() as t:
    home=Path(t);app=home/'Library/Application Support/YouTubePaare';app.mkdir(parents=True)
    root=home/'Fake Drive/YouTube';root.mkdir(parents=True)
    (app/'folder').write_text(str(root))
    desk=home/'Desktop';desk.mkdir()
    (desk/'Film.jpg').write_bytes(b'do not change')
    old=root/'2026-12-30 2152';old.mkdir()
    (old/'Start.txt').write_text('YT-DESK-1\n')
    (old/'Film.mp4.001').write_bytes(b'one');(old/'Film.mp4.002').write_bytes(b'two')
    (old/'Film.jpg').write_bytes(b'error')
    (old/'Paare.tsv').write_text('Film\t'+digest(b'onetwo')+'\t'+digest(b'picture')+'\t2\n')
    run(); assert len(list(desk.iterdir()))==1
    (old/'Film.jpg').write_bytes(b'picture')
    run();run()
    assert len(list(desk.iterdir()))==3
    assert (desk/'Film-2.mp4').is_symlink() and (desk/'Film-2.mp4').read_bytes()==b'onetwo'
    v=(desk/'Film-2.mp4').resolve()
    (desk/'Film-2.jpg').unlink();(desk/'Film-2.jpg').symlink_to(desk/'Film.jpg')
    new=root/'2026-12-31 0100';new.mkdir()
    run();assert len(list(desk.iterdir()))==3
    (new/'Start.txt').write_text('YT-DESK-1\n');run()
    assert len(list(desk.iterdir()))==2 and (desk/'Film-2.jpg').read_bytes()==b'do not change' and v.exists()
    (new/'Start.txt').unlink();run();assert len(list(desk.iterdir()))==2
    (new/'Start.txt').write_text('YT-DESK-1\n')
    for ext in ('.mp4','.jpg'):(new/('Neu'+ext)).write_bytes(b'test')
    (new/'Paare.tsv').write_text('Neu\t'+(digest(b'test')+'\t')*2+'0\n')
    run('archive');assert len(list(desk.iterdir()))==4
    run('off');assert len(list(desk.iterdir()))==2
    print('Desktop OK')
