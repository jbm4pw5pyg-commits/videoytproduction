import sys,tempfile,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import prepare as d
with tempfile.TemporaryDirectory() as work:
    place=Path(work)/'2027-01-01 001523'
    d.start(place)
    assert (place/'Start.txt').read_text()=='YT-DESK-1\n'
    for k in ['Lok.mp4','Lok.jpg']:(place/k).write_bytes(k.encode())
    d.prepare(place,[dict(name='Lok',title='X')])
    item=d.json.loads((place/'Plan.json').read_text())[0]
    assert item['state']=='Nur Ablage' and item['route']=='Manual' and item['size']==7 and item['sha']==hashlib.sha256(b'Lok.mp4').hexdigest()
    assert (place/'Paare.tsv').read_text().split('\t')[0]=='Lok'
    try:d.prepare(place,[])
    except FileExistsError:pass
    else:raise AssertionError
    print('Delivery OK')
