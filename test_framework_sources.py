import unittest
from research import research

class FrameworkSourceTests(unittest.TestCase):
    def test_fastapi_and_rust_compatibility_urls_included(self):
        pack=research("FastAPI RFastAPI RFaRea",limit=1,aruaru_url="")
        urls={x.get("url") for x in pack["sources"]}
        self.assertIn("https://fastapi.tiangolo.com/",urls)
        self.assertIn("https://github.com/fastapi/fastapi",urls)
        self.assertIn("https://github.com/aon-co-jp/RFastAPI",urls)
        self.assertIn("https://github.com/aon-co-jp/RFaRea",urls)
if __name__=="__main__": unittest.main()
