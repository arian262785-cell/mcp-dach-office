import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcp_dach_office.server import handle_request

class TestMcpDachOffice(unittest.TestCase):
    def test_initialize_and_list(self):
        init = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], "mcp-dach-office")
        tools = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools["result"]["tools"]]
        self.assertIn("verify_iban", names)
        self.assertIn("calculate_bgb193_deadline", names)

    def test_bgb193_weekend_rollover(self):
        # 2027-01-01 + 1 day = 2027-01-02 (Saturday) -> Monday 2027-01-04
        resp = handle_request({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "calculate_bgb193_deadline", "arguments": {"start_iso": "2027-01-01", "days": 1}}
        })
        payload = json.loads(resp["result"]["content"][0]["text"])
        self.assertTrue(payload["shifted_by_bgb193"])
        self.assertEqual(payload["effective_deadline"], "2027-01-04")

    def test_sandbox_doc_search(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "vertrag.txt").write_text("Kuendigungsfrist: 30 Tage zum Quartalsende", encoding="utf-8")
            resp = handle_request({
                "jsonrpc": "2.0", "id": 4, "method": "tools/call",
                "params": {"name": "search_sandbox_docs", "arguments": {"query": "Quartalsende"}}
            }, sandbox_root=td)
            payload = json.loads(resp["result"]["content"][0]["text"])
            self.assertEqual(len(payload["hits"]), 1)
            self.assertEqual(payload["hits"][0]["file"], "vertrag.txt")

if __name__ == "__main__":
    unittest.main()
