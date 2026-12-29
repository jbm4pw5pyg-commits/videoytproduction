"""One-time, verified download of local TTS weights. No user text is sent."""
import hashlib
from pathlib import Path
import subprocess
base=Path(__file__).resolve().parent/'models'
checks={
'kokoro-v1.0.onnx':'7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5',
'voices-v1.0.bin':'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
def valid(file,digest):
    if not file.is_file():return False
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()==digest
if __name__=='__main__':
    base.mkdir(exist_ok=True)
    for name,digest in checks.items():
        dest=base/name
        if not valid(dest,digest):
            print('Lade',name,flush=True)
            tmp=dest.with_suffix('.part')
            subprocess.run(['curl','-fL','--retry','3','--proto','=https','--proto-redir','=https',
                            '-o',str(tmp),'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+name],check=True)
            if not valid(tmp,digest):raise SystemExit('Prüfsumme falsch für '+name)
            tmp.replace(dest)
        print(name,'OK')
