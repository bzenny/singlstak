import unittest
from runtime.singlestak import safe_path
from studio.exchange import https
class ConsolidationTests(unittest.TestCase):
    def test_windows_paths(self):
        for p in ('CON','dir/NUL.txt','dir/x.','dir/x '):
            self.assertFalse(safe_path(p))
    def test_url_backslash(self):
        self.assertFalse(https('https://example.com\\evil'))
    def test_url_control(self):
        self.assertFalse(https('https://example.com/\n'))
