"""Cross-check the distributed films against their audit and the release copy."""
from pathlib import Path
import json, hashlib, subprocess
from PIL import Image
root=Path('../../exports/Dec30')
for row in json.loads(Path('stories.json').read_text()):
    k=row['name']
    qa=json.loads(Path(k+'-QA.json').read_text())
    path=root/(k+'.mp4')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==qa['sha256']
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',path]))
    a,b=info['streams']
    assert [a['codec_name'],a['width'],a['height'],a['r_frame_rate'],b['codec_name'],b['channels']]==['h264',1080,1920,'30/1','aac',2]
    duration=float(info['format']['duration'])
    assert duration==float(qa['format']['duration']) and 60<=duration<=120
    assert abs(duration-qa['cover_s']-.8)<.001 and int(a['nb_frames'])==int(qa['streams'][0]['nb_frames'])
    assert len(row['script'].split())==qa['spoken_words']==row['words']
    assert all(row[field] in (root/(k+'-Upload.txt')).read_text() for field in ('title','caption','keywords'))
    assert Image.open(root/(k+'.jpg')).size==(1080,1920)
    assert ' '.join(s.splitlines()[2] for s in (root/(k+'.en.srt')).read_text().strip().split('\n\n'))==' '.join(row['script'].split())
    print(k,duration,qa['cover_s'],qa['spoken_words'],qa['cues'])
