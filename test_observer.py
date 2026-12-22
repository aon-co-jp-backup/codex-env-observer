import json, tempfile, unittest
from pathlib import Path
from codex_env_observer.__main__ import scan

class ObserverTests(unittest.TestCase):
    def test_groups_retries_and_recognizes_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.jsonl"
            p.write_text("\n".join([
              json.dumps({"timestamp":"2026-01-01T00:00:00Z","text":"helper_unknown_error: setup refresh had errors"}),
              json.dumps({"timestamp":"2026-01-01T00:00:20Z","text":"helper_unknown_error: setup refresh had errors"}),
              json.dumps({"timestamp":"2026-01-01T00:02:00Z","type":"tool_call_output"}),
            ]))
            r=scan(Path(d))
            self.assertEqual(r["outage_groups"],1)
            self.assertEqual(r["recovered_groups"],1)
            self.assertEqual(r["observed_recovery_seconds"],[120.0])
    def test_no_eta_without_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"x.jsonl").write_text(json.dumps({"timestamp":"2026-01-01T00:00:00Z","text":"helper_unknown_error: setup refresh had errors"}))
            r=scan(Path(d))
            self.assertIsNone(r["median_recovery_seconds"])
            self.assertEqual(r["future_recovery_eta"],"unavailable")
if __name__=="__main__": unittest.main()

