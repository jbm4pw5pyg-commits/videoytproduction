import sys
sys.path.insert(0,'.')
from long.plan import *
from edit import lines,stamp
import textwrap
def deliver():
    cues=[]; chapters=[]; transcription=[]
    for at,n,k,i in plan():
        frame=round(at/30)
        t=frame//60
        clock=f'{t}:{frame%60:02}'
        if k=='narration':
            if i in (0,630,1071,1865,2496,2880,3310):
                chapters.append(f"{clock} "+{0:'The broken nose',630:'Four men, three empty beds',1071:'Inside the walls',1865:'The secret workshop',2496:'The night of the escape',2880:'What the search found',3310:'The official verdict'}[i])
            for s,e,phrase in lines(0):
                if i<=s*30<i+n:
                    cues.append((at/30+s-i/30,min((at+n)/30,at/30+e-i/30),phrase))
            transcription.append((clock,'George',' '.join(p for s,e,p in lines(0) if i<=s*30<i+n)))
        else:
            if i[0]=='temp':chapters.append(f'{clock} Could they have survived?')
            cues.append((at/30,(at+n)/30,'\n'.join(textwrap.wrap(i[2],57))))
            transcription.append((clock,'On screen',i[2]))
    assert len(cues)==len(list(lines(0)))+61 and all(0<=a<b<=432 and (not j or a>=cues[j-1][1]-.001) for j,(a,b,_)in enumerate(cues))
    (out/'Alcatraz.en.srt').write_text(''.join(f'{j+1}\n{stamp(s)} --> {stamp(e)}\n{txt}\n\n'for j,(s,e,txt) in enumerate(cues)))
    (out/'Chapters.txt').write_text('\n'.join(chapters)+'\n')
    (out/'Transcript.txt').write_text('\n\n'.join(f'{clock}   {who}\n{p}' for clock,who,p in transcription))
    (L/'narration-additions.txt').write_text('\n\n'.join(p for a,b,p in transcription if b=='On screen'))
    print(len(cues),len((L/'narration-additions.txt').read_text()),'characters of extra narration')
    print('\n'.join(chapters))
if __name__=='__main__':deliver()
