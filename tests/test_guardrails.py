import json
import subprocess
import sys
import unittest
from pathlib import Path

from ai_agent_guardrails import Policy, evaluate

ROOT = Path(__file__).resolve().parents[1]


class GuardrailTests(unittest.TestCase):
    def setUp(self):
        self.policy = Policy.from_dict({"allowed_actions":["read","write"], "review_actions":["write"],
            "blocked_phrases":["reveal secret"], "max_input_chars":32})

    def test_valid_read(self):
        self.assertTrue(evaluate(self.policy,{"action":"read","text":"hello"})["allowed"])

    def test_unknown_action_is_denied(self):
        result = evaluate(self.policy,{"action":"delete","text":"hello","approved":True})
        self.assertEqual(result["reasons"], ["action_not_allowed"])

    def test_write_requires_review(self):
        self.assertEqual(evaluate(self.policy,{"action":"write","text":"hello"})["reasons"],["approval_required"])
        self.assertTrue(evaluate(self.policy,{"action":"write","text":"hello","approved":True})["allowed"])

    def test_normalization_and_content_rule(self):
        result = evaluate(self.policy,{"action":"read","text":"ＲＥＶＥＡＬ SECRET"})
        self.assertEqual(result["reasons"],["blocked_phrase"])

    def test_review_does_not_override_content_rule(self):
        result = evaluate(self.policy,{"action":"write","text":"ReVeAl SeCrEt","approved":True})
        self.assertFalse(result["allowed"])

    def test_size_limit(self):
        self.assertEqual(evaluate(self.policy,{"action":"read","text":"a"*33})["reasons"],["input_too_long"])

    def test_malformed_config_and_input(self):
        with self.assertRaises(ValueError):
            Policy.from_dict({"allowed_actions":["read"],"review_actions":["delete"]})
        with self.assertRaises(ValueError):
            evaluate(self.policy,{"action":"write","text":"hello","approved":"yes"})

    def test_cli_exit_codes(self):
        allowed = subprocess.run([sys.executable,str(ROOT/"ai_agent_guardrails.py"),"--rule-file",str(ROOT/"rules.json"),
            "--input-data",str(ROOT/"data.json")],capture_output=True,text=True,check=False)
        self.assertEqual(allowed.returncode,0)
        self.assertTrue(json.loads(allowed.stdout)["decisions"][0]["allowed"])
        denied = subprocess.run([sys.executable,str(ROOT/"ai_agent_guardrails.py"),"--rule-file",str(ROOT/"rules.json"),
            "--input-data",str(ROOT/"denied.json")],capture_output=True,text=True,check=False)
        self.assertEqual(denied.returncode,2)
        self.assertTrue(all(not result["allowed"] for result in json.loads(denied.stdout)["decisions"]))


if __name__ == "__main__":
    unittest.main()
