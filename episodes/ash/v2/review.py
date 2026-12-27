"""Reproducible regression checks and cut sheets from the encoded video."""
from edit2 import *
import unittest,hashlib
from mix2 import meter
from scipy.io import wavfile
from cockpit import readings
class NewEdit(unittest.TestCase):
    def test_caption_coverage(self):
        full=' '.join(s[0] for s in rows)
        for a,b in [('37,000','thirty-seven thousand'),('25,000','twenty-five thousand'),('1982','nineteen eighty-two'),('24th','twenty-fourth')]:full=full.replace(a,b)
        self.assertEqual(full,' '.join((V2/'script.txt').read_text().split()))
        self.assertEqual(subs().count('-->'),29)
        for s,*attacks in rows:
            self.assertEqual(len(s.split()),len(attacks))
            for w,t in zip(s.split(),attacks):
                self.assertIn('>'+w+'<',words(t+lead+.01))
        self.assertEqual(len(shots),25)
        for i in range(frames):
            self.assertTrue(nameat(i))
            self.assertIsInstance(words(i/fps),str)
    def test_voice(self):
        self.assertEqual(hashlib.sha256((V2/'george.mp3').read_bytes()).hexdigest(),'705ee554930d7397b290b2133dfc710849126f82b23a88ecd4c3989ad50b2eca')
        self.assertLess(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(V2/'george.mp3')]))+lead,frames/fps)
    def test_exterior(self):
        camera=Lens(144)
        for pos in [(3,-122,16),(91,-54,-16),(-87,-41,-3),(59,62,-6),(-22,95,34),(110,8,-9),(28,89,-1)]:
            p=camera.aircraft(.9,pos,(0,0,0),631,draw=False)
            self.assertEqual(len(p),28)
            for i in range(4):
                face,top,side,aft,forward=p[5*i:5*i+5]
                axis=face-aft
                # Pinhole projection preserves collinearity. The projected intake is between
                # the exhaust and a one metre extension toward the nose.
                self.assertGreater(float(np.dot(axis,forward-face)),0)
                self.assertLess(abs(float(axis[0]*(forward-face)[1]-axis[1]*(forward-face)[0])),.08)
                self.assertGreater(np.linalg.norm(face-top),.6)
            if abs(pos[1])>38:
                for j in range(4):self.assertGreater(float(np.dot(p[20]-p[21],p[5*j]-p[5*j+3])),0)
        self.assertTrue(any(camera.buf[:,:,3].ravel()))
    def test_timing(self):
        for t,expected in [(5.2,'1111'),(6.6,'1110'),(7.6,'1010'),(8.81,'0000'),(41.94,'0001'),(43.86,'1111'),(45.92,'1011')]:
            self.assertEqual(''.join(str(int(v>.45)) for v in readings(t)),expected)
    def test_actor(self):
        for t in np.arange(0,52,.03333):
            sx,sy,hx,hy,ex,ey=cabin.poses(t)
            self.assertAlmostEqual(hypot(ex-sx,ey-sy),149.)
            self.assertAlmostEqual(hypot(hx-ex,hy-ey),146.)
            if 1.01<t<50.04:self.assertEqual((hx,hy),(334,481))
    def test_wheels(self):
        camera=Lens(144)
        for t in (47.92,48.69,48.90,49.57,50.14):
            lift=85*(1-ramp(t,47.71,48.90))
            p=camera.aircraft(t,(0,-106,-5.78),(-4,5.8,-5.82),973,(239,632-lift),-4.1*(1-ramp(t,48.9,49.63)),gear=1,draw=False)
            self.assertAlmostEqual(p[23,1],632-lift,places=3)
            self.assertLessEqual(p[24,1],p[23,1]+.3)
    def test_all_shots(self):
        camera=Lens(135)
        for i,(name,t) in enumerate(shots):
            end=shots[i+1][1] if i+1<len(shots) else frames/fps
            def still(m):
                draw(camera,round(m*fps))
                return np.frombuffer(camera.pixels(),dtype=np.uint8).reshape((-1,135,4))
            a=still(t+.1)
            b=still(end-.1)
            self.assertGreater(float(abs(a[:189,:,:3].astype(float)-b[:189,:,:3]).mean()),1,name)
            self.assertEqual(a[:,:,3].min(),255,name)
            self.assertTrue(np.array_equal(a,still(t+.1)),name)
def check(path,folder,expected=1575):
    folder.mkdir(exist_ok=True,parents=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate,channels','-of','json',str(path)]))
    v,a=data['streams']
    assert v['width']==1080 and v['height']==1920 and v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==expected
    assert a['channels']==2 and a['sample_rate']=='48000' and a['codec_name']=='aac' and v['codec_name']=='h264'
    assert abs(float(a['duration'])-expected/30)<.025
    data['meter']=meter(path)
    assert -18<=float(data['meter']['input_i'])<=-14 and float(data['meter']['input_tp'])<-1
    data['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    if expected==1575:
        data['rms']={}
        for name in ['foley','narration','ambience','master']:
            rate,b=wavfile.read(path.with_suffix('.stems')/(name+'.wav'))
            assert rate==48000 and b.shape==(int(52.5*rate),2)
            rms=float(10*np.log10(np.mean(b*b)))
            assert -55<rms<0 and np.abs(b).max()<1
            data['rms'][name]=round(rms,2)
    proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:a','-f','null','-','-map','0:v','-vf','scale=144:256:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    cuts=[math.ceil(t*30) for n,t in shots]+[1575]
    if expected>1575:cuts.append(expected)
    points={}
    for i,(left,right) in enumerate(zip(cuts,cuts[1:])):
        for j,n in enumerate([left,left+3,(left+right)//2,right-4,right-1]):
            points[n]=(i,j)
    boards=[Image.new('RGB',(5*146,8*258),(17,19,29)) for _ in range(4)]
    before=None
    stills=[]
    diff=[]
    for i in range(expected):
        frame=proc.stdout.read(144*256*3)
        assert len(frame)==144*256*3,(i,len(frame))
        if i in points:
            row,col=points[i]
            boards[row//8].paste(Image.frombytes('RGB',(144,256),frame),(146*col,258*(row%8)))
        if before==frame:stills.append(i)
        if before:
            diff.append(np.abs(np.frombuffer(frame,np.uint8).astype(float)-np.frombuffer(before,np.uint8)).mean())
        before=frame
    assert not proc.stdout.read(1) and proc.wait()==0
    data['identical_reduced_frames']=stills
    data['motion']={shots[i][0]:round(float(np.median(diff[l:r-1])),3) for i,(l,r) in enumerate(zip(cuts,cuts[1:])) if i<len(shots)}
    for j,b in enumerate(boards):
        b.save(folder/f'cut{j}.jpg',quality=93)
    print(json.dumps(data,indent=2))
    (folder/'metrics.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':
    if len(sys.argv)==1:unittest.main(verbosity=2)
    else:check(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 1575)
