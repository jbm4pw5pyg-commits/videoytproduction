"""Generate per-paragraph timing and source notes using the finished voice tracks."""
from pathlib import Path
import json
data=json.loads(Path('stories.json').read_text())
ref=json.loads(Path('sources.json').read_text())
for item in data:
    name=item['name']
    words=json.loads(Path(('' if name=='Endurance' else name+'-')+'words.json').read_text())
    lines=item['script'].split('\n\n')
    assert len(lines)==len(item['shots'])==len(ref['beats'][name])
    assert [w[0] for w in words]==item['script'].split()
    content=['# '+item['title'],item['caption'],item['keywords'],'## Storyboard and evidence','Times mark the start of each spoken paragraph in the finished MP4. Cuts may anticipate a word. Costumes, light, set details and camera paths are illustrative.']
    for i,paragraph in enumerate(lines):
        start=round(100*(next(x[1] for x in words if x[3]==i)+.14))
        minute,second=divmod(start,6000)
        content.extend([f'### {minute:02d}:{second/100:05.2f}',paragraph,item['shots'][i],' · '.join(f'[{key}]({ref["urls"][key]})' for key in ref['beats'][name][i].split())])
    content.append('## Source locations')
    for label,key,note in item['sources']:
        content.extend([f'### [{label}]({ref["urls"][key]})', note])
    Path(name+'.md').write_text('\n\n'.join(content)+'\n')
    out=Path('../../exports/Dec30')
    out.mkdir(exist_ok=True,parents=True)
    (out/(name+'-Upload.txt')).write_text('\n\n'.join([item['title'],item['caption'],'TAGS',item['keywords'],'SOURCES',*(f'{label}\n{ref["urls"][key]}' for label,key,note in item['sources'] if key!='shipwiki')])+'\n')
