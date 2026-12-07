import json
import unittest
from studio.bridge import negotiate, dispatch, receive
from runtime.singlestak import ROOT

class BridgeTests(unittest.TestCase):
    def test_reported_is_not_verified(self):
        self.assertFalse(negotiate('codex',['runtime'],['runtime'])['ready'])
    def test_reference(self):
        self.assertTrue(negotiate('reference',['text'],[])['ready'])
    def test_unknown(self):
        with self.assertRaises(ValueError): negotiate('custom',['unknown'],[])
    def test_result_binding(self):
        i=json.loads((ROOT/'examples/intent.json').read_text()); t=dispatch('manual',i,[])
        with self.assertRaises(ValueError): receive(t,{'task_id':'other'})
        self.assertFalse(receive(t,{'task_id':t['task_id'],'status':'partial'})['accepted'])
