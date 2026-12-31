from pathlib import Path
import zipfile,sys,re
base=Path(__file__).resolve().parent
destination=Path(sys.argv[1])
destination.mkdir(exist_ok=True,parents=True)
chan=sys.argv[2]
assert re.fullmatch('UC[-_0-9A-Za-z]{22}',chan)
script=(base/'cloud/Code.gs').read_text().replace('YOUR_CHANNEL_ID',chan)
(destination/'Uploadplaner.txt').write_text(script)
(destination/'Anleitung.txt').write_text((base/'README.md').read_text().split('## Übergabe')[0])
with zipfile.ZipFile(destination/'YouTube-Mac.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in (base/'mac').iterdir():z.write(f,'YouTube-Mac/'+f.name)
    z.write(destination/'Anleitung.txt','YouTube-Mac/Anleitung.txt')
with zipfile.ZipFile(destination/'YouTube-Mac.zip') as z:
    assert z.testzip()==None and (z.getinfo('YouTube-Mac/Einrichten.command').external_attr>>16)&0o111
