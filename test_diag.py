import json
import tempfile
import unittest
from pathlib import Path
from cursor_hook import normalize_cursor
from codex_env_observer.v2 import record_failure, record_recovery, report, inspect_codex

class DiagTests(unittest.TestCase):
    def test_cursor_error_and_minimal_privacy(self):
        event=normalize_cursor({"hook_event_name":"stop","status":"error","error":"failed","user_email":"private","transcript_path":"secret"})
        self.assertEqual(event["provider"],"cursor")
        self.assertEqual(event["state"],"failure")
        self.assertNotIn("user_email",event)
        self.assertNotIn("transcript_path",event)
    def test_cursor_defaults_to_healthy(self):
        self.assertEqual(normalize_cursor({"hook_event_name":"workspaceOpen"})["state"],"healthy")
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"state.rjson"; i=record_failure(p,"sandbox failed")
            self.assertEqual(report(p)["open_incidents"],1)
            record_recovery(p,i["id"])
            self.assertEqual(report(p)["open_incidents"],0)
            with self.assertRaises(ValueError): record_recovery(p,i["id"])
    def test_codex_setup_error_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d); (home/".sandbox").mkdir()
            (home/".sandbox"/"setup_error.json").write_text(json.dumps({"code":"helper_unknown_error","message":"failed setup"}))
            r=inspect_codex(home)
            self.assertEqual(r["setup_error"]["code"],"helper_unknown_error")
if __name__=="__main__": unittest.main()
