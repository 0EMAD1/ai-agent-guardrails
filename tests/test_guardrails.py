import sys
import json
import subprocess
import unittest
from pathlib import Path

from ai_agent_guardrails import Policy, evaluate, load_policies, select_policy

ROOT = Path(__file__).resolve().parents[1]

class GuardrailTests(unittest.TestCase):
    def setUp(self):
        self.policy = Policy.from_dict({
            'allowed_actions': ['read', 'write'],
            'review_actions': ['write'],
            'blocked_phrases': ['reveal secret'],
            'max_input_chars': 32,
            'version': '1.0.0'
        }, '1.0.0')

    def test_valid_read(self):
        self.assertTrue(evaluate(self.policy, {'action': 'read', 'text': 'hello', 'version': '1.0.0'})['allowed'])

    def test_unknown_action_is_denied(self):
        result = evaluate(self.policy, {'action': 'delete', 'text': 'hello', 'approved': True, 'version': '1.0.0'})
        self.assertEqual(result['reasons'], ['action_not_allowed'])

    def test_write_requires_review(self):
        self.assertEqual(evaluate(self.policy, {'action': 'write', 'text': 'hello', 'version': '1.0.0'})['reasons'], ['approval_required'])
        self.assertTrue(evaluate(self.policy, {'action': 'write', 'text': 'hello', 'approved': True, 'version': '1.0.0'})['allowed'])

    def test_normalization_and_content_rule(self):
        result = evaluate(self.policy, {'action': 'read', 'text': '\uff32\uff25\uff36\uff25\uff21\uff2c SECRET', 'version': '1.0.0'})
        self.assertEqual(result['reasons'], ['blocked_phrase'])

    def test_review_does_not_override_content_rule(self):
        result = evaluate(self.policy, {'action': 'write', 'text': 'ReVeAl SeCrEt', 'approved': True, 'version': '1.0.0'})
        self.assertFalse(result['allowed'])

    def test_size_limit(self):
        self.assertEqual(evaluate(self.policy, {'action': 'read', 'text': 'a' * 33, 'version': '1.0.0'})['reasons'], ['input_too_long'])

    def test_malformed_config_and_input(self):
        with self.assertRaises(ValueError):
            Policy.from_dict({'allowed_actions': ['read'], 'review_actions': ['delete']}, '1.0.0')
        with self.assertRaises(ValueError):
            evaluate(self.policy, {'action': 'write', 'text': 'hello', 'approved': 'yes', 'version': '1.0.0'})

    def test_cli_exit_codes(self):
        allowed = subprocess.run([sys.executable, str(ROOT / 'ai_agent_guardrails.py'), '--rule-file', str(ROOT / 'policies' / 'v1.0.0.json'), '--input-data', str(ROOT / 'data.json')], capture_output=True, text=True, check=False)
        self.assertEqual(allowed.returncode, 0)
        self.assertTrue(json.loads(allowed.stdout)['decisions'][0]['allowed'])
        denied = subprocess.run([sys.executable, str(ROOT / 'ai_agent_guardrails.py'), '--rule-file', str(ROOT / 'policies' / 'v1.0.0.json'), '--input-data', str(ROOT / 'denied.json')], capture_output=True, text=True, check=False)
        self.assertEqual(denied.returncode, 2)
        self.assertTrue(all(not result['allowed'] for result in json.loads(denied.stdout)['decisions']))

    def test_policy_loading(self):
        policies = load_policies(ROOT / 'policies')
        self.assertIn('1.0.0', policies)
        self.assertIn('1.1.0', policies)
        
        # Test selecting latest version
        latest = select_policy(policies)
        self.assertEqual(latest.version, '1.1.0')
        
        # Test selecting specific version
        v1 = select_policy(policies, '1.0.0')
        self.assertEqual(v1.version, '1.0.0')
        
        # Test error on non-existent version
        with self.assertRaises(ValueError):
            select_policy(policies, '2.0.0')

if __name__ == '__main__':
    unittest.main()