import tempfile,unittest,time,threading,wave
from pathlib import Path
import numpy as np
from studio import cleaned,parts,stamp,Studio,SR
class MockSpeaker:
    def render(self,*args):
        return np.sin(np.arange(SR)*.1).astype('f')*.06

class Tests(unittest.TestCase):
    def test_sentences(self):
        items=list(parts("Dr. Lee ran. No? Fine!\nNow leave."))
        self.assertEqual(items,[('Dr. Lee ran.',1),('No?',1),('Fine!',2),('Now leave.',2)])
        text='How far could the boat have drifted? '*220
        self.assertEqual(' '.join(t for t,_ in parts(text)),text.strip())
        self.assertTrue(all(len(t)<=210 for t,_ in parts('One '*400)))
    def test_validation(self):
        for bad in [dict(text='!!'),dict(text='One',voice='bad'),dict(text='Hi',speed='nan'),dict(text='Go',pause=-1),dict(text='a'*60001)]:
            with self.assertRaises(ValueError):cleaned(bad)
    def test_export_and_reload(self):
        with tempfile.TemporaryDirectory() as d:
            s=Studio(d,MockSpeaker)
            uid=s.launch(dict(title='Test',text='First.\nSecond.',pause=.4))
            s.pool.shutdown()
            reloaded=Studio(d)
            item=reloaded.history()[0]
            self.assertEqual(item['status'],'ready')
            self.assertAlmostEqual(item['duration'],2.67,places=3)
            for ext in ['mp3','txt','srt','wav']:self.assertGreater((Path(d)/uid/('audio.'+ext)).stat().st_size,5)
            self.assertIn('00:00:01,480 --> 00:00:02,480',(Path(d)/uid/'audio.srt').read_text())
            reloaded.action(uid,'delete')
            self.assertFalse((Path(d)/uid).exists())
    def test_cancel(self):
        gate=threading.Event()
        class Wait(MockSpeaker):
            def render(self,*args):
                gate.wait(2)
                return super().render(*args)
        with tempfile.TemporaryDirectory() as d:
            s=Studio(d,Wait)
            uid=s.launch(dict(text='One. Two.'))
            with self.assertRaises(ValueError):s.launch(dict(text='Another.'))
            s.action(uid,'cancel');gate.set();s.pool.shutdown()
            self.assertEqual(s.history()[0]['status'],'cancelled')
            self.assertFalse((Path(d)/uid/'audio.wav').exists())
    def test_time(self):
        self.assertEqual(stamp(3600.001),'01:00:00,001')
if __name__=='__main__':unittest.main()
