from long.firstplan import plan as provisional
from long.plan import plan as final
def test():
    parts=[];new=[]
    for a,count,kind,k in final():
        if kind=='case':
            data=[(t,n) for t,n,other,obj in provisional() if other=='case' and obj[0]==k[0]]
        else:
            data=[(t,n) for t,n,other,obj in provisional() if other=='narration' and k<=obj<k+count]
        assert sum(c for t,c in data)==count
        assert a==sum(n for _,n in parts)
        parts.extend(data)
    assert len(set(parts))==len(parts)==78
    assert {t for t,n in parts}=={a for a,n,k,item in provisional()}
    print('All cuts in sync with planned audio and visual cues')
test()
