import unittest
from unittest.mock import patch
from document_fetch import fetch_document
from cursor_hook import normalize_cursor

class QualityTests(unittest.TestCase):
    def test_document_fetch_extracts_title_and_text(self):
        body=b"<html><title>Official API</title><body>Federation contract docs</body></html>"
        class Response:
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def read(self,n): return body
        with patch("document_fetch.urllib.request.urlopen",return_value=Response()):
            result=fetch_document("https://example.org/docs")
        self.assertEqual(result["title"],"Official API")
        self.assertIn("Federation contract docs",result["excerpt"])
    def test_unknown_cursor_state_is_not_marked_healthy(self):
        self.assertEqual(normalize_cursor({"hook_event_name":"stop"})["state"],"unknown")
    def test_aborted_cursor_is_failure(self):
        self.assertEqual(normalize_cursor({"hook_event_name":"stop","status":"aborted"})["state"],"failure")
if __name__=="__main__": unittest.main()
