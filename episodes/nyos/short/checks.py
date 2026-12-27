"""Scene continuity checks and verification of the encoded file."""
import json, math, sys, subprocess, unittest
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from actor import motion,elbow,expression
from edit import FPS, LENGTH, CUTS, GROUPS, timings, captions, interior, vista


class Coverage:
    """Check that the camera footprint stays on the painting, including overscan."""
    def draw(self,*args):pass
    def composite(self,*args):pass
    def plate(self,key,x,y,s):
        w,h={'room':(941,1672),'valley':(1054,1492)}[key]
        self.edges=(-x,-y,x+w*s-540,y+h*s-960)


class Checks(unittest.TestCase):
    def test_window(self):
        for n in range(65):
            t=n/FPS
            sx,sy,hx,hy,k,g=motion(t)
            wx,wy=hx-28,hy+10
            ex,ey=elbow((sx,sy),(wx,wy))
            self.assertAlmostEqual(math.hypot(sx-ex,sy-ey),148)
            self.assertAlmostEqual(math.hypot(wx-ex,wy-ey),147)
            if .625<=t<=1.82:
                self.assertEqual(g,1)
                self.assertEqual(hx,k)
                self.assertEqual(hy,454)
        self.assertGreater(motion(1.34)[4]-motion(.5)[4],140)

    def test_eyeline(self):
        self.assertGreater(expression(1.94)[0],.9)
        self.assertGreater(expression(2.12)[3],8)
        self.assertLess(expression(5.10)[3],-5)

    def test_camera(self):
        view=Coverage()
        for n in range(LENGTH*FPS):
            if n<CUTS[2] or CUTS[3]<=n<CUTS[4]:interior(view,n/FPS)
            else:vista(view,view,n/FPS)
            self.assertGreater(min(view.edges),0,f'Frame {n} has uncovered edges')

    def test_voice(self):
        self.assertEqual(len(timings()),17)
        self.assertEqual([i for a,b in GROUPS for i in range(a,b)],list(range(17)))
        for text,start,end in timings():
            self.assertIn('>'+text+'<',captions((start+end)/2))
        self.assertFalse(captions(4.09))


def inspect(mp4):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mp4)]))
    v,a=meta['streams']
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('h264',1080,1920,'30/1',240)
    assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
    assert all(abs(float(s['duration'])-8)<.001 for s in (v,a))
    print(v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'],a['channels'],a['sample_rate'],a['duration'])
    p=subprocess.run(['ffmpeg','-xerror','-nostdin','-i',str(mp4),'-af','ebur128=peak=true','-f','null','-'],
                     check=True,stderr=subprocess.PIPE,text=True)
    print(p.stderr.split('Summary:')[-1])
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(mp4),'-vf','scale=144:256,format=gray','-an','-f','rawvideo','-'])
    frames=np.frombuffer(raw,np.uint8).reshape((-1,256,144))
    assert len(frames)==240
    delta=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2))
    print('Minimum consecutive frame change',delta.min(),'identical pairs',np.sum(delta==0))
    assert not np.any(delta==0)
    print('Mean absolute pixel change at cuts',[(n,round(float(delta[n-1]),3)) for n in CUTS[1:-1]])
    for stem in ('ambience','foley','narration','master'):
        rate,data=wavfile.read(mp4.with_suffix('.stems')/(stem+'.wav'))
        rms=np.sqrt(np.mean(data**2,axis=0))
        assert rate==48000 and data.shape==(8*rate,2) and min(rms)>.0005
        print(stem,'stereo RMS dBFS',20*np.log10(rms))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1].endswith('.mp4'):
        inspect(Path(sys.argv.pop(1)))
    unittest.main(verbosity=2)

