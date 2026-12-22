import unittest
from track_untracked import eligible
class TrackingTests(unittest.TestCase):
    def test_source_allowed(self): self.assertTrue(eligible("tests/new_test.py"))
    def test_cache_and_temporary_excluded(self):
        for name in ("__pycache__/x.pyc",".tmp-result.json","research-result.json"):
            self.assertFalse(eligible(name))
    def test_env_secret_excluded(self):
        self.assertFalse(eligible(".env"))
        self.assertFalse(eligible("secrets.json"))
if __name__=="__main__": unittest.main()
