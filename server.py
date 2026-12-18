"""Local-only case management demo; not for production or real incident data."""
import argparse
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STATIC = Path(__file__).parent / "static"
STATES = ("new", "review", "closed")

def init_db(path):
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS cases (id INTEGER PRIMARY KEY, title TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('new','review','closed')))")

def add_case(path, title):
    if not isinstance(title,str) or not 1 <= len(title.strip()) <= 120:
        raise ValueError("title must contain 1-120 characters")
    with sqlite3.connect(path) as db:
        cursor = db.execute("INSERT INTO cases(title,state) VALUES (?,?)",(title.strip(),"new"))
        return {"id":cursor.lastrowid,"title":title.strip(),"state":"new"}

def list_cases(path):
    with sqlite3.connect(path) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute("SELECT id,title,state FROM cases ORDER BY id DESC")]

def change_state(path, case_id, state):
    if state not in STATES:
        raise ValueError("invalid state")
    with sqlite3.connect(path) as db:
        return db.execute("UPDATE cases SET state=? WHERE id=?",(state,case_id)).rowcount == 1

def handler(path):
    class Handler(BaseHTTPRequestHandler):
        def send(self,status,data,mime="application/json"):
            body = json.dumps(data).encode() if mime == "application/json" else data
            self.send_response(status)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            assets={"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","text/javascript; charset=utf-8"),"/style.css":("style.css","text/css; charset=utf-8")}
            if self.path == "/api/cases":
                self.send(200,list_cases(path))
            elif self.path in assets:
                name,mime=assets[self.path]
                self.send(200,(STATIC/name).read_bytes(),mime)
            else:
                self.send(404,{"error":"Not found"})
        def do_POST(self):
            if self.headers.get("Host") not in {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}:
                return self.send(403,{"error":"Invalid host"})
            origin=self.headers.get("Origin")
            if origin and origin != f"http://{self.headers.get('Host')}":
                return self.send(403,{"error":"Invalid origin"})
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=4096 or self.headers.get_content_type()!="application/json":
                    return self.send(400,{"error":"Expected small JSON body"})
                obj=json.loads(self.rfile.read(n))
                if not isinstance(obj,dict):
                    raise ValueError("Expected JSON object")
                if self.path=="/api/cases":
                    return self.send(201,add_case(path,obj.get("title")))
                if self.path.startswith("/api/cases/"):
                    case_id=int(self.path.rsplit("/",1)[1])
                    return self.send(200 if change_state(path,case_id,obj.get("state")) else 404,{"id":case_id})
                self.send(404,{"error":"Not found"})
            except (ValueError,TypeError):
                self.send(400,{"error":"Invalid request"})
    return Handler

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--db",default="cases.db")
    a=p.parse_args()
    init_db(a.db)
    with ThreadingHTTPServer(("127.0.0.1",a.port),handler(a.db)) as server:
        print(f"Local demo: http://127.0.0.1:{a.port}")
        server.serve_forever()

if __name__=="__main__":
    main()
