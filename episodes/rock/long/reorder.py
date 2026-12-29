from pathlib import Path
from long.firstplan import plan as provisional
from long.plan import plan as final
def arrange():
    d=Path('long')
    parts=[]
    for a,count,kind,k in final():
        if kind=='case':
            data=[(t,n) for t,n,other,obj in provisional() if other=='case' and obj[0]==k[0]]
        else:
            data=[(t,n) for t,n,other,obj in provisional() if other=='narration' and k<=obj<k+count]
        assert sum(c for t,c in data)==count
        parts.extend(f"file 's{t:05d}.mp4'\nduration {n/30:.9f}\n" for t,n in data)
    assert len(set(parts))==len(parts)==78
    assert {i for i in (d/'cuts.txt').read_text().splitlines() if i.startswith('file ')}=={p.splitlines()[0] for p in parts}
    (d/'cuts.txt').write_text(''.join(parts))
    from long.subs import deliver
    deliver()
