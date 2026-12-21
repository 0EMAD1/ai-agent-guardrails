import unittest, json, os, subprocess, sys

class ExplorerTest(unittest.TestCase):
    def test_html_contains_table(self):
        with open('explorer.html','r',encoding='utf-8') as f:
            content=f.read()
        self.assertIn('<table id="decisions"',content)
        self.assertIn('id="policy-version"',content)
    def test_policy_and_events_load(self):
        policy=json.load(open('rules.json'))
        events=json.load(open('denied.json'))
        self.assertIn('allowed_actions',policy)
        self.assertIsInstance(events,list)
    def test_cli_exit_codes(self):
        allowed=subprocess.run([sys.executable,'ai_agent_guardrails.py','--rule-file','rules.json','--input-data','data.json'],capture_output=True,text=True)
        self.assertEqual(allowed.returncode,0)
        denied=subprocess.run([sys.executable,'ai_agent_guardrails.py','--rule-file','rules.json','--input-data','denied.json'],capture_output=True,text=True)
        self.assertEqual(denied.returncode,2)

if __name__=='__main__':
    unittest.main()
