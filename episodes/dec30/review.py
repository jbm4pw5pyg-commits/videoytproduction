"""Decode the final video at the presentation rate and save samples around every edit."""
import subprocess,sys,json,time, numpy as np
from pathlib import Path
from PIL import Image
cuts={
 "Endurance":[5.96,10.28,13.75,18.62,20.59,25.38,27.88,31.91,40.32,47.7,51.24,53.79,60.18,63.07,64.45,66.31,69.52,76.02,81.4],
 "Gardner":[5.24,7.24,10.28,13.23,15.68,18.91,25.61,27.90,32.80,36.70,39.17,41.55,43.05,45.77,52,56.27,61.45,65.52,68.50],
 "DART":[6.45,11.36,17.78,19.65,23.03,26.69,31.19,35.18,39.10,46.70,50.96,54.89,60.16,63.52,68.1333]}
windows={'Endurance':[(35.2,0,350,240,240),(44.9,190,420,145,145)],'Gardner':[(5.73,114,283,240,250)],'DART':[(31.62,26,202,460,460)]}
k=sys.argv[1]
src=Path('../../exports/Dec30')/(k+'.mp4')
qa=json.loads(Path(k+'-QA.json').read_text())
hits=[int(np.ceil((t+(.14 if t!=cuts[k][-1] else 0))*30-1e-6))+i for t in cuts[k] for i in (-1,0)]
sheet=Image.new('RGB',(126*8,224*((len(hits)+7)//8)))
patches=[Image.new('RGB',(112*6,112*5)) for _ in windows[k]]
start=time.monotonic()
p=subprocess.Popen(['ffmpeg','-loglevel','error','-xerror','-threads','2','-re','-i',src,'-an','-filter_threads','1','-vf','scale=540:960','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
count=0
while True:
    d=p.stdout.read(540*960*3)
    if not d:break
    if count in hits:
        i=hits.index(count)
        sheet.paste(Image.frombytes('RGB',(540,960),d).resize((126,224)),(126*(i%8),224*(i//8)))
    for j,(t,x,y,w,h) in enumerate(windows[k]):
        i=count-round(t*30)
        if 0<=i<30:
            patches[j].paste(Image.frombytes('RGB',(540,960),d).crop((x,y,x+w,y+h)).resize((112,112)),(112*(i%6),112*(i//6)))
    count+=1
assert p.wait()==0 and count==int(qa['streams'][0]['nb_frames'])
sheet.save('.'+k+'-edits.jpg',quality=90)
for j,r in enumerate(patches):r.save(f'.{k}-motion{j}.jpg',quality=90)
print(k,count,round(time.monotonic()-start,2))
