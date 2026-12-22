import unittest
from recommendations import advise

class RecommendationTests(unittest.TestCase):
    def check(self, setup=None, hints=()):
        return advise({"codex_local":{"setup_error":setup,"hints":list(hints)}})["recommendations"]

    def test_access_denied_recommends_acl_debug_without_mutation(self):
        r=self.check({"code":"helper_unknown_error","message":"failed to create deny-write path"},["access_denied"])
        self.assertEqual(r[0]["id"],"sandbox_acl")
        self.assertEqual(r[0]["severity"],"high")
        self.assertIn("読み取り専用",r[0]["agent_action"])
        self.assertGreaterEqual(len(r[0]["verification"]),2)

    def test_sharing_violation_recommends_lock_check(self):
        r=self.check({"code":"helper_unknown_error","message":"refresh failed"},["sharing_violation"])
        self.assertEqual(r[0]["id"],"runtime_lock")
        self.assertIn("ロック",r[0]["human"])

    def test_unknown_setup_recommends_log_capture(self):
        r=self.check({"code":"helper_unknown_error","message":"generic"},[])
        self.assertEqual(r[0]["id"],"unknown_setup")
        self.assertTrue("ログ" in r[0]["agent_action"])

    def test_healthy_has_smoke_tests(self):
        r=self.check(None,[])
        self.assertEqual(r[0]["id"],"healthy")
        self.assertEqual(r[0]["severity"],"info")
        self.assertIn("write probe",r[0]["verification"])

    def test_output_contract_for_human_and_agent(self):
        out=advise({"codex_local":{"hints":["access_denied"],"setup_error":{"message":"access denied"}}})
        self.assertEqual(out["audience"],["developer","ai-agent"])
        item=out["recommendations"][0]
        for key in ("id","severity","human","agent_action","verification"):
            self.assertIn(key,item)
        self.assertTrue(all(isinstance(x,str) for x in item["verification"]))

if __name__=="__main__": unittest.main()

