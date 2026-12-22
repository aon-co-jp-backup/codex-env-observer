import unittest
from research import research

class FrameworkSourceTests(unittest.TestCase):
    def test_framework_urls_included(self):
        pack=research("FastAPI RFastAPI RFaRea RPoem RPoRea",limit=1,aruaru_url="")
        urls={x.get("url") for x in pack["sources"]}
        for url in ("https://fastapi.tiangolo.com/","https://github.com/fastapi/fastapi",
                    "https://github.com/aon-co-jp/RFastAPI","https://github.com/aon-co-jp/RFaRea",
                    "https://github.com/aon-co-jp/RPoem","https://github.com/aon-co-jp/RPoRea"):
            self.assertIn(url,urls)
if __name__=="__main__": unittest.main()
