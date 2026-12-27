"""Append 18 selectable cover frames without re-encoding the animation."""
from pathlib import Path
import tempfile,sys,subprocess,shutil
def run(*args):
    subprocess.run(['ffmpeg','-v','error','-n',*map(str,args)],check=True)
def build(file,art):
    file=file.resolve()
    target=file.with_name(file.stem+'-Shorts.mp4')
    with tempfile.TemporaryDirectory() as root:
        w=Path(root)
        run('-i',file,'-an','-c:v','copy',w/'src.mp4')
        run('-loop',1,'-framerate',30,'-i',art,'-frames:v',18,'-vf','scale=1080:1920:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads',2,'-profile:v','high','-level:v','4.0','-crf',15,'-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-an',w/'tail.mp4')
        (w/'reels.txt').write_text("file 'src.mp4'\nfile 'tail.mp4'\n")
        run('-f','concat','-i',w/'reels.txt','-i',file.with_suffix('.stems')/'master.wav','-map','0:v','-map','1:a','-c:v','copy','-af','apad=whole_dur=53.1','-c:a','aac','-b:a','256k','-movflags','+faststart',target)
    shutil.copyfile(Path(__file__).with_name('YouTube.txt'),target.with_name('YouTube.txt'))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
