import json, tempfile, unittest
from pathlib import Path
from research import research

class ResearchTests(unittest.TestCase):
    def test_sources_have_kind_url_and_time(self):
        pack=research("Rust Axum Poem Cosmo versionless",2,aruaru_url="")
        self.assertEqual(pack["schema"],"open-easy-diag-research/2")
        self.assertTrue(pack["review_required"])
        self.assertTrue(any(x["kind"]=="official-docs" for x in pack["sources"]))
        for item in pack["sources"]:
            self.assertIn("kind",item)
            self.assertIn("retrieved_at",item)
            self.assertTrue(item.get("url") or item.get("error"))
    def test_write_pack_roundtrip_shape(self):
        pack=research("Poem",1,aruaru_url="")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"pack.json"; p.write_text(json.dumps(pack),encoding="utf-8")
            self.assertEqual(json.loads(p.read_text())["query"],"Poem")
if __name__=="__main__": unittest.main()
