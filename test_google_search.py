import unittest
from unittest.mock import patch
from google_search import google_results
class GoogleSearchTests(unittest.TestCase):
    def test_extracts_https_result_title_and_url(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def read(self,n): return b'<a href="https://docs.example/rust"><h3>Rust Docs</h3></a>'
        with patch("google_search.urllib.request.urlopen",return_value=Response()):
            result=google_results("rust",3)
        self.assertEqual(result,[{"title":"Rust Docs","url":"https://docs.example/rust"}])
if __name__=="__main__": unittest.main()
