import http.client
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from server import init_db, handler
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        db=Path(cls.temp.name)/"test.db"
        init_db(db)
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),handler(db))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.temp.cleanup()
    def call(self,method,path,body=None,headers=None):
        conn=http.client.HTTPConnection("127.0.0.1",self.server.server_port)
        h=dict(headers or {})
        if body is not None:h["Content-Type"]="application/json"
        conn.request(method,path,json.dumps(body) if body is not None else None,h)
        r=conn.getresponse(); data=r.read();status=r.status;conn.close()
        return status,data
    def test_lifecycle(self):
        status,data=self.call("POST","/api/cases",{"title":"Synthetic login alert"})
        self.assertEqual(status,201);case=json.loads(data)
        self.assertEqual(self.call("POST",f"/api/cases/{case['id']}",{"state":"review"})[0],200)
        self.assertTrue(any(c["id"]==case["id"] and c["state"]=="review" for c in json.loads(self.call("GET","/api/cases")[1])))
    def test_invalid(self):
        self.assertEqual(self.call("POST","/api/cases",{"title":""})[0],400)
    def test_cross_origin(self):
        self.assertEqual(self.call("POST","/api/cases",{"title":"Test"},{"Origin":"https://example.invalid"})[0],403)
    def test_frontend(self):
        status,body=self.call("GET","/")
        self.assertEqual(status,200);self.assertIn(b"Case console",body)
