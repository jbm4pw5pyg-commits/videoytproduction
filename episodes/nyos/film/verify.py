"""Run with the finished MP4. Inspect the resulting sheets in addition to the tests."""
from base import *
from scipy.io import wavfile
import numpy as np
import unittest
from crew import shot as worker
from village import witness

class Story(unittest.TestCase):
    def test_caption_timing(self):
        for a,b in zip(breaks,breaks[1:]):
            for j,text in phrase(a,b):
                self.assertIn('>'+text+'<',subtitles(sum(times(j))/2))
        self.assertEqual(len(WORDS),111)
        self.assertLess(times(110)[1],48)

    def test_arm_reach(self):
        class Test:
            def shoot(self,*args):return 0,0,540,960
        for n in range(936,1012):self.assertTrue(witness(n/FPS))
        for n in [*range(1104,1166),*range(1352,1440)]:
            self.assertTrue(worker(Test(),n/FPS,'watch' if n>=1352 else 'engineer'))

    def test_cuts(self):
        cuts=list(edit.CUTS[:-1])+[n for n,_ in CUTS]+[1440]
        self.assertEqual(len(set(cuts)),23)
        self.assertEqual(cuts,sorted(cuts))

def verify(video,folder):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(video)]))
    v,a=info['streams']
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('h264',1080,1920,'30/1',1440)
    assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
    assert all(abs(float(s['duration'])-48)<.001 for s in (v,a))
    def digest(p):
        return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-frames:v','240','-an','-f','hash','-'])
    h=digest(video)
    assert h==digest(ROOT/'exports'/'nyos-v4-portrait-review.mp4')
    print('Approved opening identical:',h)
    folder.mkdir(exist_ok=True,parents=True)
    p=subprocess.run(['ffmpeg','-xerror','-nostdin','-i',str(video),'-map','0:v',
        '-vf','scale=162:288,format=rgb24','-pix_fmt','rgb24','-f','rawvideo','-y',str(folder/'frames.raw'),'-map','0:a','-af','ebur128=peak=true','-f','null','-'],
        check=True,stderr=subprocess.PIPE,text=True)
    print(p.stderr.split('Summary:')[-1])
    frames=np.memmap(folder/'frames.raw',mode='r',dtype='uint8').reshape(-1,288,162,3)
    assert len(frames)==1440
    changes=np.array([np.abs(a.astype(np.int16)-b).mean() for a,b in zip(frames,frames[1:])])
    print('Duplicate consecutive frames',np.count_nonzero(changes==0),'minimum delta',changes.min())
    cuts=list(edit.CUTS[:-1])+[n for n,_ in CUTS]+[1440]
    for k in (0,1):
        m=Image.new('RGB',(9*164,4*290))
        for pos,n in enumerate([i for a,b in zip(cuts[k*12:],cuts[k*12+1:]) for i in [a,(a+b)//2,b-1]][:36]):
            m.paste(Image.fromarray(frames[n]),(pos%9*164,pos//9*290))
        m.save(folder/f'frames-{k}.jpg',quality=95)
    for name in ('narration','ambience','foley','master'):
        sr,samples=wavfile.read(video.with_suffix('.stems')/(name+'.wav'))
        rms=np.sqrt(np.mean(samples**2,axis=0))
        assert sr==RATE and samples.shape==(48*RATE,2) and min(rms)>.0005
        print(name,20*np.log10(rms),max(np.max(samples,axis=0)))
    print('cuts',[(n,round(changes[n-1],1)) for n in cuts[1:-1]])
if __name__=='__main__':
    if len(sys.argv)>2:
        video,folder=map(Path,sys.argv[1:3])
        del sys.argv[1:3]
        verify(video,folder)
    unittest.main(verbosity=2)

