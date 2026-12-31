"""Align each local English recording to its script. No cloud calls."""
import json,re,subprocess,sys
ix=int(sys.argv[1]) if len(sys.argv)>1 else 2
name=["Lok","Mine","Bruecke"][ix]
from pathlib import Path
from pocketsphinx import Decoder
voice=json.loads(Path('stories.json').read_text())[ix]['script']
speech=subprocess.check_output(['ffmpeg','-v','error','-i',name+'.wav','-ac','1','-ar','16000','-f','s16le','-'])
bounds=json.loads(Path(name+'-bounds.json').read_text())
d=Decoder(loglevel='ERROR')
d.add_word('uncoupled','AH N K AH P AH L D', True)
words=[]
for i,p in enumerate(voice):
    a,b=bounds[i:i+2]
    lex=[re.findall(r"[a-z']+",s.lower()) for s in p.split()]
    phon=[y for x in lex for y in x]
    d.set_align_text(' '.join(phon))
    d.start_utt()
    d.process_raw(speech[round(a*16000)*2:round(b*16000)*2],False,True)
    d.end_utt()
    segs=[(s.word,s.start_frame*.01+a,(s.end_frame+1)*.01+a) for s in d.seg() if s.word[0] not in '<[']
    assert [t[0].split('(')[0] for t in segs]==phon,(i,segs,phon)
    pos=0
    for tok,syll in zip(p.split(),lex):
        start=round(segs[pos][1],3)
        pos+=len(syll)
        end=round(min(segs[pos-1][2],b),3)
        words.append([tok,start,end,i])
    print(i, ' '.join(f'{t[0]}@{t[1]:.2f}' for t in words if t[3]==i))
assert len(words)==len(' '.join(voice).split())
Path(name+'-words.json').write_text(json.dumps(words,ensure_ascii=False)+'\n')
