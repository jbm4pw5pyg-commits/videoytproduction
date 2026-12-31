from common import *
import importlib
k=int(sys.argv[1])
scene=importlib.import_module(titles[k]).scene
n=titles[k]
test='test' in sys.argv
W=540 if test else 1080
st=S.Stage(W)
subs=build_subs(k)
def still():
    return Image.frombytes('RGB',(W,W*16//9),st.pixels(),'raw','BGRX')
def cover():
    plate(st,k,4,0,[-.03,.0,-.015][k],0,1.02)
    a,b,c=[('THE CHASE','IN REVERSE','GEORGIA   /   1862'),('33 ALIVE','A NOTE FROM BELOW','ATACAMA   /   2010'),('THE BRIDGE','THAT TWISTED','WASHINGTON   /   1940')][k]
    z=R(0,0,540,352,u('topDark'))+R(0,448,540,512,u('lowDark'))
    z+=T(R(-165,-21,330,39,gold,rx=3)+typ(c,0,6,21,316,navy),265,147)
    z+=typ(a,260,631,92,441,white,3)+typ(b,260,711,80,446,gold,3)
    st.composite(z)
    if not test:still().save(OUT/(n+'.jpg'),quality=94,subsampling=0)
    return st.pixels()
def frame(i):
    t=max(0,i/30-LEAD)
    view(st,t,scene,subs)
    return st.pixels()
def encode(dest,seq,silent=False):
    a=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{W*16//9}','-framerate','30','-i','-']
    if not silent:a+=['-i',n+'.m4a','-c:a','copy']
    a+=['-c:v','libx264','-preset','veryfast','-threads','2','-filter_threads','1','-maxrate','5M','-bufsize','9M','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)]
    proc=subprocess.Popen(a,stdin=subprocess.PIPE)
    card=cover()
    for i in seq:
        proc.stdin.write(frame(i) if i<END[k] else card)
        if i%300==0:print(n,i,round(time.time()-start,1),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
start=time.time()
if test:
    times=[[.3,4,8,13,16,19,23,26,29,32,36,39,42,45.4,49,51,54,57,60,63,67],[1,4,7,10,14,17,19,22,27,30,34,37,40,42,45,49,53,56,60,64,67,70,72],[1,4,8,13,17,21,24,28,32,35,39,42,45,50,53,56,59,61,64,67,69,71,73]][k]
    board=Image.new('RGB',(6*156,4*278))
    for j,t in enumerate(times+[0]):
        frame(round(30*t)) if t else cover()
        board.paste(still().resize((156,278)),(j%6*156,j//6*278))
    board.save('.'+n+'-proof.jpg',quality=90)
    t=[51.6,38.2,66.4][k];startframe=round(t*30)
    encode('.'+n+'-silent.mp4',range(startframe,startframe+120),True)
else:encode(OUT/(n+'.mp4'),range(END[k]+24))
