import unittest
from prepare_submission import metadata,https_url,TOOLS
class SubmissionTests(unittest.TestCase):
    def test_manifest(self):
        m,c=metadata("https://test.example.com/mcp")
        x=m["extensions"]["com.openai"]
        self.assertEqual(len(x["review"]["test_cases"]["positive"]),5)
        self.assertEqual(len(x["review"]["test_cases"]["negative"]),3)
        self.assertEqual({r["tools_triggered"] for r in x["review"]["test_cases"]["positive"]},TOOLS)
        self.assertEqual(c["mcpServers"]["grf-verification"]["extensions"]["com.openai"]["auth"]["type"],"none")
        self.assertLessEqual(len(x["interface"]["defaultPrompt"]),3)
        self.assertTrue(all(len(v)<=128 for v in x["interface"]["defaultPrompt"]))
        self.assertNotIn("demo_recording_url",x["review"])
    def test_invalid_url(self):
        for u in ["http://example.com/mcp","https://localhost/mcp","https://user:pass@example.com/mcp","https://example.com/wrong","https://example.com/mcp?token=abc"]:
            with self.assertRaises(ValueError): https_url(u,True)
