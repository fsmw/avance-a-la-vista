"""Arranque local sin instalar dependencias."""
import argparse,webbrowser,threading
import importlib.util
from pathlib import Path
import subprocess
import sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from instalacion import preparar,responder,MAX,transmitir
class Local(BaseHTTPRequestHandler):
    def ejecutar(self):
        names=('localhost','127.0.0.1')
        host=self.headers.get('Host','')
        if host.split(':')[0] not in names or self.headers.get('Origin','http://'+host)!='http://'+host:
            self.send_error(403);return
        data=b''
        if self.command=='POST':
            if self.headers.get_content_type()!='application/json':self.send_error(415);return
            n=int(self.headers.get('Content-Length',0))
            if n<0 or n>MAX:self.send_error(413);return
            data=self.rfile.read(n)
            if self.path == '/api/chat/eventos':
                self.send_response(200)
                self.send_header('Content-Type', 'application/x-ndjson; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('X-Accel-Buffering', 'no')
                self.send_header('Connection', 'close')
                self.end_headers()
                try:
                    for linea in transmitir(data):
                        self.wfile.write(linea)
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                return
        status,mime,body,file=responder(self.command,self.path,data)
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'")
        if file:self.send_header('Content-Disposition','attachment; filename="'+file+'"')
        self.end_headers();self.wfile.write(body)
    do_GET=ejecutar
    do_POST=ejecutar

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--puerto',type=int,default=8765)
    args.add_argument('--sin-navegador',action='store_true')
    args.add_argument('--grail', action='store_true', help='Sincronizar memoria en segundo plano')
    op=args.parse_args()
    if op.grail and not importlib.util.find_spec('grail'):
        args.error('Instala requisitos-grail.txt o inicia sin --grail para trabajar solo con SQLite.')
    serv=ThreadingHTTPServer(('127.0.0.1',op.puerto),Local)
    url=f'http://127.0.0.1:{op.puerto}/'
    print('OdinIA | '+url+' | Ctrl+C para salir.',flush=True)
    if not op.sin_navegador:threading.Timer(.4,webbrowser.open,args=(url,)).start()
    proceso = None
    def abrir_grail():
        global proceso
        if op.grail:
            proceso = subprocess.Popen([sys.executable, str(Path(__file__).with_name('proyector.py'))])
    try:
        preparar(abrir_grail)
        serv.serve_forever()
    except KeyboardInterrupt:pass
    finally:
        serv.server_close()
        if proceso is not None and proceso.poll() is None:
            proceso.terminate()
            proceso.wait()
