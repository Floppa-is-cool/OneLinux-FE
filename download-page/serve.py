from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import re
root=Path('/workspace/shared/downloads')
v=root/'v6'
archive=v/'pantheon-standalone-arm64.tar.gz'
new=root/'v7'/'One-Elementary-FE.apk'
fe8=root/'v8'/'OneOS-Linux-X520.apk'
v9=root/'v9'
system=v9/'system.raw'
v10=root/'v10'
files={'/fe10':v10/'OneOS-X520-0.10.apk','/checksums10':v10/'SHA256SUMS','/guide10':v10/'README.md','/source10':v10/'OneOS-X520-0.10-source.tar.gz','/v9':Path(__file__).with_name('v9.html'),'/fe9':v9/'OneOS-X520.apk','/system.raw':system,'/checksums':v9/'SHA256SUMS','/source':v9/'OneOS-X520-source.tar.gz','/guide':v9/'README.md','/host':v9/'Pantheon-host.png','/v8':Path(__file__).with_name('v8.html'),'/fe8':fe8,'/v7':Path(__file__).with_name('v7.html'),'/fe7':new,'/v6':Path(__file__).with_name('legacy.html'),'/':Path(__file__).with_name('index.html'),'/apk':v/'One-Elementary.apk','/zip':root/'Controller.zip','/runtime':archive}
v11=root/'v11'
apk11=v11/'OneOS-X520-All-in-One.apk'
files.update({'/v10':Path(__file__).with_name('v10.html'),'/fe11':apk11,'/source11':v11/'OneOS-X520-source.tar.gz','/guide11':v11/'README.md','/checksums11':v11/'SHA256SUMS'})
v12=root/'v12'
apk12=v12/'One-Elementary-SM-X520.apk'
files.update({'/v11':Path(__file__).with_name('v11.html'),'/fe12':apk12,'/source12':v12/'One-Elementary-source.tar.gz','/guide12':v12/'README.md','/checksums12':v12/'SHA256SUMS'})
v13=root/'v13'
apk13=v13/'One-Elementary-Xclipse.apk'
files.update({'/v12':Path(__file__).with_name('v12.html'),'/fe13':apk13,'/source13':v13/'One-Elementary-source.tar.gz','/guide13':v13/'README.md','/checksums13':v13/'SHA256SUMS'})
v14=root/'v14'
apk14=v14/'One-Elementary-0.14.apk'
files.update({'/v13':Path(__file__).with_name('v13.html'),'/fe14':apk14,'/source14':v14/'One-Elementary-source.tar.gz','/guide14':v14/'README.md','/checksums14':v14/'SHA256SUMS'})
v15=root/'v15'
apk15=v15/'One-Elementary-0.15.apk'
files.update({'/v14':Path(__file__).with_name('v14.html'),'/fe15':apk15,'/source15':v15/'One-Elementary-source.tar.gz','/guide15':v15/'README.md','/checksums15':v15/'SHA256SUMS','/return15':v15/'Switch-to-One-UI.png'})
v16=root/'v16'
apk16=v16/'One-Elementary-0.16.apk'
files.update({'/v15':Path(__file__).with_name('v15.html'),'/fe16':apk16,'/source16':v16/'One-Elementary-source.tar.gz','/guide16':v16/'README.md','/checksums16':v16/'SHA256SUMS','/desktop16':v16/'Desktop-ARM64.jpg'})
v16fix=root/'v16.1'
apk16fix=v16fix/'One-Elementary-0.16.1.apk'
files.update({'/v16':Path(__file__).with_name('v16.html'),'/fe16fix':apk16fix,'/source16fix':v16fix/'One-Elementary-source.tar.gz','/guide16fix':v16fix/'README.md','/checksums16fix':v16fix/'SHA256SUMS'})
v17=root/'v17'
files.update({'/fe17':v17/'One-Elementary-0.17.apk','/source17':v17/'One-Elementary-source.tar.gz','/checksums17':v17/'SHA256SUMS'})
v17fix=root/'v17.1'
files.update({'/fe17fix':v17fix/'One-Elementary-0.17.1.apk','/checksums17fix':v17fix/'SHA256SUMS'})
v18=root/'v18'
files.update({'/fe18':v18/'OneLinux-FE-0.18-wingpanel.apk',
              '/image18':v18/'OneLinux-FE-0.18-arm64.raw',
              '/checksums18':v18/'SHA256SUMS',
              '/menu18':v18/'wingpanel.png',
              '/report18':v18/'TESTS.md'})
class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):self.do_GET(True)
    def do_GET(self,head=False):
        chunk=re.fullmatch('/(?:piece|fe7part|fe8part|fe9part|fe11part|fe12part|fe13part|fe14part|fe15part|fe16part|fe16partfix)/([0-9]{1,3})',self.path)
        p=(apk16fix if self.path.startswith('/fe16partfix/') else apk16 if self.path.startswith('/fe16part/') else apk15 if self.path.startswith('/fe15part/') else apk14 if self.path.startswith('/fe14part/') else apk13 if self.path.startswith('/fe13part/') else apk12 if self.path.startswith('/fe12part/') else apk11 if self.path.startswith('/fe11part/') else system if self.path.startswith("/fe9part/") else fe8 if self.path.startswith('/fe8part/') else new if self.path.startswith('/fe7part/') else archive) if chunk else files.get(self.path)
        if not p or not p.is_file():return self.send_error(404)
        size=p.stat().st_size
        start,end=0,size-1
        partial=False
        if chunk:
            start=int(chunk[1])*4194304
            end=min(end,start+4194303)
        elif 'Range' in self.headers:
            r=re.fullmatch('bytes=([0-9]{1,10})-([0-9]{0,10})',self.headers['Range'])
            if not r:return self.send_error(416)
            start=int(r[1])
            if r[2]:end=min(end,int(r[2]))
            partial=True
        if start>end:return self.send_error(416)
        self.send_response(206 if partial else 200)
        if partial:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.send_header('Content-Type','text/html; charset=utf-8' if self.path in ('/','/v6','/v7','/v8','/v9','/v10','/v11','/v12','/v13','/v14','/v15','/v16') else 'image/png' if self.path=='/menu18' else 'image/jpeg' if self.path=='/desktop16' else 'application/octet-stream')
        if self.path not in ('/','/v6','/v7','/v8','/v9','/v10','/v11','/v12','/v13','/v14','/v15','/v16') and not chunk and self.path not in ('/desktop16','/menu18'):
            self.send_header('Content-Disposition',f'attachment; filename="{p.name}"')
            self.send_header('Accept-Ranges','bytes')
        self.send_header('Cache-Control','private, no-store')
        n=end-start+1
        self.send_header('Content-Length',str(n))
        self.end_headers()
        if head:return
        with p.open('rb') as f:
            f.seek(start)
            while n:
                b=f.read(min(n,131072))
                if not b:break
                self.wfile.write(b)
                n-=len(b)
ThreadingHTTPServer(('0.0.0.0',3000),Handler).serve_forever()
