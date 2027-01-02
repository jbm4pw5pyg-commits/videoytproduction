"""Read a private Sheets export and shortlist retention drops for scene inspection."""
import datetime as dt, json,sys,statistics
def run(day,rows,samples):
    slot=1+(dt.date.fromisoformat(day)-dt.date(2027,1,3)).days%3
    history={}
    for s in samples[1:]:
        if len(s)<6 or s[4]=='' or s[5]=='':continue
        h=int(s[1])
        if h in (24,72) and h<=float(s[2])<h+7:
            history.setdefault(s[0],{})[h]=[float(s[4]),round(1000*float(s[5])/float(s[4]),2) if float(s[4]) else None]
    films={}
    for r in rows[1:]:
        if not r:continue
        r=r+['']*14
        points=sorted(json.loads(r[11] or '[]'))
        drops=[(round(a[1]-b[1],4),a[0],b[0]) for a,b in zip(points,points[3:]) if b[1]<a[1] and b[0]-a[0]<.041]
        films[r[0]]=dict(title=r[1],duration=r[3],average_pct=r[10],status=r[12],curve_checked=r[13],largest_drop_ratio=max(drops,default=None),views_and_likes_per_1000=history.get(r[0],{}))
    return dict(day=day,experiment_slot=slot,regular_slots=[i for i in [1,2,3] if i!=slot],films=films)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],**json.load(sys.stdin)),ensure_ascii=False))
