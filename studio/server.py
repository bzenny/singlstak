"""Local-only browser UI; no provider keys, subprocesses, network fetches or uploads to third parties."""
import argparse
import base64
import binascii
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from runtime.singlestak import ROOT, compile_intent, validate_genome, dump
from studio.exchange import create, inspect, merge, MAX, digest

from studio.bridge import negotiate, dispatch, receive

TOKEN=secrets.token_urlsafe(32)
STATIC=Path(__file__).resolve().parent

class Handler(BaseHTTPRequestHandler):
    def send(self,code,data,kind="application/json",filename=None):
        self.send_response(code)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        if filename:self.send_header("Content-Disposition",'attachment; filename="'+filename+'"')
        self.end_headers()
        self.wfile.write(data)
    def js(self,code,obj):
        self.send(code,dump(obj).encode())
    def allowed(self):
        return self.headers.get("Host") in (f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}")
    def do_GET(self):
        if not self.allowed():return self.js(403,{"error":"invalid host"})
        if self.path=="/api/bootstrap":
            return self.js(200,{"token":TOKEN,"bootstrap":(ROOT/"SINGLE-STAK.md").read_text()})
        table={"/bridge":("bridge.html","text/html; charset=utf-8"),"/bridge.js":("bridge.js","text/javascript"),"/":("index.html","text/html; charset=utf-8"),"/style.css":("style.css","text/css"),"/app.js":("app.js","text/javascript")}
        if self.path not in table:return self.js(404,{"error":"not found"})
        p,k=table[self.path]
        self.send(200,(STATIC/p).read_bytes(),k)
    def do_POST(self):
        if not self.allowed() or self.headers.get("X-Studio-Token")!=TOKEN:
            return self.js(403,{"error":"invalid local session"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=MAX*2:raise ValueError("request size")
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):raise ValueError("expected object")
            if self.path=="/api/negotiate":return self.js(200,negotiate(data["provider"],data["required"],data["reported"]))
            if self.path=="/api/dispatch":return self.js(200,dispatch(data["provider"],data["intent"],data["reported"]))
            if self.path=="/api/receive":return self.js(200,receive(data["task"],data["result"]))
            if self.path=="/api/compile":return self.js(200,compile_intent(data["intent"]))
            if self.path=="/api/pack":
                b=create(data["intent"],data["metadata"])
                return self.send(200,b,"application/zip","product.stak.zip")
            if self.path=="/api/inspect":
                return self.js(200,inspect(base64.b64decode(data["archive"],validate=True),data.get("expected","")))
            if self.path=="/api/registry":return self.js(200,merge(data["indexes"]))
            if self.path=="/api/genome":
                errors=validate_genome(data["genome"],release=bool(data.get("release",False)))
                return self.js(200,{"valid":not errors,"errors":errors,"warning":"Structural validation only"})
            return self.js(404,{"error":"not found"})
        except (ValueError,KeyError,TypeError,AttributeError,OSError,binascii.Error,RecursionError) as e:
            return self.js(400,{"error":str(e)})
def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8765);a=p.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",a.port),Handler) as server:
        print(f"Studio: http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()
if __name__=="__main__":main()
