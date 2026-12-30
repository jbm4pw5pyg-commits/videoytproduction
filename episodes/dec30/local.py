"""One local Atlas reading per new episode. Run with the voice-studio Python."""
from pathlib import Path
import sys,json,numpy as np,subprocess
sys.path.insert(0,str(Path('../../voice-studio').resolve()))
from narrator import Speaker,SR,save
s=Speaker()
for item in json.load(open('stories.json'))[:2]:
    name=item['name']
    clips=[];bounds=[0]
    for i,block in enumerate(item['script'].split('\n\n')):
        x=s.render(block,'atlas',1.045)
        clips.extend([x,np.zeros(int(SR*.29))])
        bounds.append(round(sum(map(len,clips))/SR-.145,4))
    a=np.concatenate(clips)
    save(name+'.wav',a)
    print(name,len(a)/SR,flush=True)
    Path(name+'-bounds.json').write_text(json.dumps(bounds))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',name+'.wav','-b:a','160k','../../exports/Dec30/'+name+'-Atlas.mp3'],check=True)
