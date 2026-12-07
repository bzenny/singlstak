import copy
import json
import unittest
from runtime.singlestak import ROOT
from studio.exchange import create, inspect, merge, digest

class ExchangeTests(unittest.TestCase):
    def setUp(self):
        self.intent=json.loads((ROOT/"examples/intent.json").read_text())
        self.m=dict(spec="0.1",id=self.intent["product_id"],version="0.1.0",title="Task tracker",description="Example",publisher="test",license="Apache-2.0",category="app",profile="blueprint",origin="",parent="")
    def test_roundtrip(self):
        b=create(self.intent,self.m)
        self.assertEqual(inspect(b,digest(b))["metadata"],self.m)
    def test_wrong_digest(self):
        with self.assertRaises(ValueError):inspect(create(self.intent,self.m),"0"*64)
    def test_invalid_archive(self):
        with self.assertRaises(ValueError):inspect(b"bad")
    def test_registry(self):
        e=dict(metadata=self.m,url="https://example.com/a.zip",sha256="0"*64)
        i=dict(spec="0.1",entries=[e])
        self.assertEqual(len(merge([i,i])["entries"]),1)
        j=copy.deepcopy(i);j["entries"][0]["sha256"]="1"*64
        with self.assertRaises(ValueError):merge([i,j])
    def test_unsafe_url(self):
        with self.assertRaises(ValueError):merge([dict(spec="0.1",entries=[dict(metadata=self.m,url="javascript:alert(1)",sha256="0"*64)])])
