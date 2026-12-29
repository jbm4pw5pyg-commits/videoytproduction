"""Private, single-user HTTP interface. No outbound calls."""
import argparse, json, mimetypes, os, re, threading, webbrowser
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from studio import Studio, ROOT, VOICES

class Handler(BaseHTTPRequestHandler):
    def allowed(self):
        host=self.headers.get('Host','').split(':')[0].lower()
        return host in self.server.hosts
    def headers_for(self,mime,n,code=200):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','private, no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'none'")
        self.send_header('Content-Length',str(n))

    def answer(self,obj,code=200):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.headers_for('application/json; charset=utf-8',len(data),code)
        self.end_headers()
        if self.command!='HEAD':self.wfile.write(data)

    def serve(self,file,name=None):
        if not file.is_file():return self.send_error(404)
        size=file.stat().st_size
        r=self.headers.get('Range')
        a,b=0,size-1
        if r:
            m=re.fullmatch(r'bytes=(\d+)-(\d*)',r)
            if not m:return self.send_error(416)
            a=int(m[1]);b=min(int(m[2]),b) if m[2] else b
            if a>b:return self.send_error(416)
        mime={'.srt':'application/x-subrip','.wav':'audio/wav','.js':'text/javascript'}.get(file.suffix,mimetypes.guess_type(str(file))[0] or 'application/octet-stream')
        with file.open('rb') as f:
            self.headers_for(mime,b-a+1,206 if r else 200)
            self.send_header('Accept-Ranges','bytes')
            if r:self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
            if name:self.send_header('Content-Disposition',f'attachment; filename="{name}"')
            self.end_headers()
            if self.command=='HEAD':return
            f.seek(a)
            try:
                while f.tell()<=b:
                    data=f.read(min(131072,b+1-f.tell()))
                    if not data:break
                    self.wfile.write(data)
            except (BrokenPipeError,ConnectionResetError):pass

    def do_GET(self):
        if not self.allowed():return self.send_error(403)
        path=urlsplit(self.path).path
        if path=='/api/state':
            return self.answer(dict(jobs=app.history(),voices={k:v[:3] for k,v in VOICES.items()},cloud=self.server.cloud))
        if path.startswith('/'):
            if path in ('/','/index.html','/studio.css','/studio.js','/mark.svg'):
                return self.serve(ROOT/'static'/(path[1:] or 'index.html'))
            m=re.fullmatch('/sample/([a-z]+).wav',path)
            if m and m[1] in VOICES:return self.serve(ROOT/'static'/(m[1]+'.wav'))
        m=re.fullmatch('/(job|play|file)/([a-f0-9]{32})(?:[.](wav|mp3|srt|txt))?',path)
        if m:
            with app.lock:
                job=app.jobs.get(m[2])
                if not job:return self.send_error(404)
                item=job.copy()
            if m[1]=='job':return self.answer(item)
            if item['status']=='ready' and m[3]:
                filename=re.sub('[^a-zA-Z0-9_-]+','-',item['title']).strip('-') or 'Tonspur'
                name=f"{filename}-{item['voice']}.{m[3]}" if m[1]=='file' else None
                return self.serve(app.path/m[2]/('audio.'+m[3]),name)
        self.send_error(404)
    do_HEAD=do_GET
    def do_POST(self):
        if not self.allowed() or self.headers.get('X-Tonspur')!='1' or self.headers.get_content_type()!='application/json':
            return self.send_error(403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=500000:raise ValueError('Ungültige Anfrage.')
            data=json.loads(self.rfile.read(n))
            if self.path=='/api/start':
                return self.answer({'id':app.launch(data)},202)
            if self.path in ('/api/cancel','/api/delete') and isinstance(data,dict):
                app.action(data.get('id'),self.path.split('/')[-1])
                return self.answer({'ok':True})
            self.send_error(404)
        except (TypeError,ValueError,OverflowError) as e:
            self.answer({'error':str(e) or 'Ungültige Eingabe.'},400)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--port',type=int,default=8754)
    args.add_argument('--open',action='store_true')
    a=args.parse_args()
    app=Studio()
    srv=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    srv.cloud=False
    srv.hosts={'localhost','127.0.0.1'}
    url=f'http://127.0.0.1:{a.port}/'
    print('Tonspur',url,flush=True)
    if a.open:threading.Timer(.6,webbrowser.open,args=[url]).start()
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:srv.server_close()
