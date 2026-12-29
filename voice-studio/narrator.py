"""Credit-free CPU narration. No remote speech API or model download at inference."""
import os, re, wave
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent
SR = 24000
VOICES = {
    'atlas': ('Atlas', 'UK', 'Tief · dokumentarisch', {'bm_george': .78, 'bm_daniel': .22}),
    'miles': ('Miles', 'US', 'Warm · ruhig', {'am_michael': 1}),
    'finn': ('Finn', 'UK', 'Hell · lebendig', {'bm_fable': .5, 'bm_daniel': .5}),
    'jude': ('Jude', 'US', 'Markant · dynamisch', {'am_michael': .50, 'am_fenrir': .50}),
    'ivy': ('Ivy', 'US', 'Klar · persönlich', {'af_heart': 1}),
    'flora': ('Flora', 'UK', 'Sanft · erzählend', {'bf_emma': 1}),
}
def sayable(text):
    text = text.translate(str.maketrans({'’':"'",'“':'"', '”':'"', '—':', ', '–':', ', '…':'...'}))
    return re.sub(r'\bU\.S\.(?=\s+\w)', 'United States', text).strip()

def save(file, samples):
    with wave.open(str(file), 'wb') as f:
        f.setparams((1,2,SR,0,'NONE',''))
        f.writeframes(np.rint(np.clip(samples,-1,1)*32766).astype('<i2').tobytes())

class Speaker:
    def __init__(self):
        import onnxruntime as rt
        from kokoro_onnx import Kokoro
        rt.disable_telemetry_events()
        opts=rt.SessionOptions()
        opts.intra_op_num_threads=min(os.cpu_count() or 1, 2)
        opts.inter_op_num_threads=1
        opts.add_session_config_entry('session.intra_op.allow_spinning','0')
        session=rt.InferenceSession(str(ROOT/'models/kokoro-v1.0.onnx'),opts,providers=['CPUExecutionProvider'])
        self.k=Kokoro.from_session(session,str(ROOT/'models/voices-v1.0.bin'))
        self.styles={key:sum(w*self.k.voices[v] for v,w in data[3].items()) for key,data in VOICES.items()}

    def render(self, text, voice, speed=1.0):
        accent='en-gb' if VOICES[voice][1]=='UK' else 'en-us'
        audio, rate=self.k.create(sayable(text), voice=self.styles[voice], speed=speed, lang=accent)
        audio=np.asarray(audio,dtype='f').flatten()
        if rate!=SR or len(audio)<1000 or not np.isfinite(audio).all() or abs(audio).max()<.01:
            raise ValueError('Kein verwertbares Audiosignal. Bitte prüfe die Textstelle.')
        audio-=audio.mean()
        ii=np.flatnonzero(abs(audio)>.004)
        audio=audio[max(0,ii[0]-840):ii[-1]+1560]
        fade=np.linspace(0,1,min(175,len(audio)//4))
        audio[:len(fade)]*=fade
        audio[-len(fade):]*=fade[::-1]
        return audio
