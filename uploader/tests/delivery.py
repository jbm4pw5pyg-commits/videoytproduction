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
for day,start in [('2027-01-01',9),('2027-03-28',8),('2027-07-01',8),('2027-10-31',9)]:
    with tempfile.TemporaryDirectory() as work:
        place=Path(work)/(day+' 001523')
        d.start(place)
        jobs=[]
        for i in [1,2,3]:
            for ext in ('.jpg','.mp4'):(place/(str(i)+ext)).write_bytes(b'demo')
            jobs.append(dict(name=str(i),title='Clip '+str(i),state='Bereit',channel='UC'+'A'*22,route='Direct',slot=i,caption='Test',tags='Test'))
        d.prepare(place,jobs)
        plan=d.json.loads((place/'Plan.json').read_text())
        assert [p['at'] for p in plan]==[f'{day}T{h:02d}:00:00Z' for h in (start,start+3,start+6)]
        print(day, [p['at'][11:16] for p in plan], 'UTC')
        other=Path(work)/(day+' 001524')
        d.start(other)
        for ext in ('.jpg','.mp4'):(other/('1'+ext)).write_bytes(b'demo')
        try:d.prepare(other,[dict(jobs[0],at=f'{day}T19:00:00Z')])
        except ValueError:pass
        else:raise AssertionError
