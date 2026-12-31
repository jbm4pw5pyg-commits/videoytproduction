import sys,json,numpy as np,subprocess
from pathlib import Path
sys.path.insert(0,str(Path('../../voice-studio').resolve()))
from narrator import Speaker,SR,save
s=Speaker()
for item in json.load(open('stories.json')):
    k=item['name']
    clips=[];bounds=[0]
    for block in item['script']:
        x=s.render(block,'atlas',1.065)
        clips.extend([x,np.zeros(int(SR*.25))])
        bounds.append(round(sum(map(len,clips))/SR-.125,4))
    a=np.concatenate(clips);save(k+'.wav',a)
    print(k,len(a)/SR,bounds,flush=True)
    Path(k+'-bounds.json').write_text(json.dumps(bounds))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',k+'.wav','-b:a','56k','.'+k+'.mp3'],check=True)
