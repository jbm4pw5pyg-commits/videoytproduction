"""Automatic coverage, cut sheets, decoded video and meter reports."""
from preview import *
import subprocess,sys,unittest,hashlib
from mix import meter
from scipy.io import wavfile

class Episode(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(len(shots),22)
        self.assertEqual(len(set(n for n,t in shots)),22)
        self.assertEqual(sorted(t for n,t in shots),[t for n,t in shots])
        self.assertEqual(sum(1 for line in srt().splitlines() if '-->' in line),25)
        self.assertEqual(len(phrases),57)
        for i,(name,t) in enumerate(shots):self.assertEqual(shot(math.ceil(30*t)/30),i)
    def test_words(self):
        for phrase,*ts in phrases:
            for word,t in zip(phrase.split(),ts):
                self.assertIn('>'+word+'<',captions(t+.005))
        words=' '.join(k[0] for k in phrases)
        for a,b in [('37,000','thirty-seven thousand'),('25,000','twenty-five thousand'),('1982','nineteen eighty-two')]:words=words.replace(a,b)
        self.assertEqual(words,' '.join(x['text'] for x in json.loads((HERE/'script.json').read_text())))
        for t in range(frames):self.assertIsInstance(captions(t/30),str)
    def test_contact(self):
        for n in range(frames):
            t=n/30
            sx,sy,hx,hy,ex,ey=poses(t)
            self.assertAlmostEqual(hypot(ex-sx,ey-sy),149.)
            self.assertAlmostEqual(hypot(hx-ex,hy-ey),146.)
            if 1.01<t<50.04:self.assertEqual((hx,hy),(334,481))
    def test_motion(self):
        camera=Camera(135)
        for i,(name,t) in enumerate(shots):
            end=shots[i+1][1] if i+1<len(shots) else 52
            def still(m):
                draw(camera,round(m*30))
                return np.frombuffer(camera.pixels(),dtype=np.uint8).reshape((-1,135,4))
            a=still(t+.1)
            b=still(end-.1)
            self.assertGreater(float(abs(a[:189,:,:3].astype(float)-b[:189,:,:3]).mean()),1,name)
            self.assertEqual(a[:,:,3].min(),255,name)
            self.assertTrue(np.array_equal(a,still(t+.1)),name)
    def test_voice(self):
        rate,a=wavfile.read(HERE/'voice.wav')
        self.assertEqual(rate,48000)
        self.assertEqual(a.shape,(2496000,2))

def check(path,folder,expected=1560):
    folder.mkdir(exist_ok=True,parents=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate,channels','-of','json',str(path)]))
    v,a=data['streams']
    assert v['width']==1080 and v['height']==1920 and v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==expected
    assert a['channels']==2 and a['sample_rate']=='48000' and a['codec_name']=='aac' and v['codec_name']=='h264'
    assert abs(float(a['duration'])-expected/30)<.025
    data['meter']=meter(path)
    assert -18<=float(data['meter']['input_i'])<=-14 and float(data['meter']['input_tp'])<-1
    data['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    if expected==1560:
        data['rms']={}
        for name in ['foley','narration','ambience','master']:
            rate,b=wavfile.read(path.with_suffix('.stems')/(name+'.wav'))
            assert rate==48000 and b.shape==(52*rate,2)
            rms=float(10*np.log10(np.mean(b*b)))
            assert -55<rms<0 and np.abs(b).max()<1
            data['rms'][name]=round(rms,2)
    proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:a','-f','null','-','-map','0:v','-vf','scale=144:256:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    cuts=[math.ceil(t*30) for n,t in shots]+[1560]
    if expected>1560:cuts.append(expected)
    points={}
    for i,(left,right) in enumerate(zip(cuts,cuts[1:])):
        for j,n in enumerate([left,left+3,(left+right)//2,right-4,right-1]):
            points[n]=(i,j)
    boards=[Image.new('RGB',(5*146,8*258),(17,19,29)) for _ in range(3)]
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
    else:check(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 1560)
