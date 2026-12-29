import os,sys,unittest,copy
from pathlib import Path
sys.path.insert(0,'.')
from long.plan import plan,out,N,L
from long.firstplan import plan as rough
from collections import Counter
import re
class Continuity(unittest.TestCase):
    def test_pacing(self):
        self.assertGreaterEqual(N,420*30)
        self.assertEqual(N,432*30)
        self.assertEqual([x for t,n,k,s in plan()if k=='narration' for x in range(s,s+n)],list(range(3810)))
        self.assertEqual([x for t,n,k,s in plan() for x in range(t,t+n)],list(range(N)))
    def test_unique(self):
        events=[d[0]for t,n,k,d in plan() if k=='case']
        self.assertEqual(len(events),len(set(events)))
        self.assertEqual(Counter(events),Counter(d[0]for t,n,k,d in rough()if k=='case'))
    def test_joins(self):
        self.assertIn((8851,179,'narration',2701),list(plan()))
        self.assertEqual(sum(n for a,n,k,item in plan()if k=='case'),305*30)
        self.assertEqual(len([s for a,n,k,s in plan() if k=='case' and s[0].startswith('arch')]),10)
    def test_subtitles(self):
        def stamp(p):
            x,y,z=re.split(':',p)
            return int(x)*3600+int(y)*60+float(z.replace(',','.'))
        for video,length,count in [('Short',3037/30,84),('Alcatraz',N/30,132)]:
            p=out/(video+'.en.srt')
            cues=p.read_text().strip().split('\n\n')
            self.assertEqual(len(cues),count)
            end=0
            for i,c in enumerate(cues,1):
                num,interval,*phrase=c.splitlines()
                self.assertEqual(int(num),i)
                self.assertTrue(' '.join(phrase).strip())
                a,b=(stamp(m)for m in interval.split(' --> '))
                self.assertTrue(end<=a<b<=length)
                end=b
    def test_archives(self):
        urls=(L/'links.tsv').read_text().splitlines()
        for row in urls:
            n,link=row.split('\t')
            self.assertTrue(link.startswith('https://www.fbi.gov/image-repository/'))
            self.assertTrue((L/'archive'/f'{n}.png').is_file())
    def test_short(self):
        from long import portrait
        import edit
        length=edit.duration(True)
        self.assertTrue(60<=length<=120)
        self.assertEqual(round(length*30),3037)
        self.assertTrue(all(b<=edit.cuts[i+1][0]for i,(a,b)in enumerate(edit.cuts[:-1])))
if __name__=='__main__':unittest.main()
