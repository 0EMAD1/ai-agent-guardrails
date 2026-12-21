import argparse
import json
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime


def normalize(value):
    return unicodedata.normalize('NFKC', value).casefold()


def strings(value, name):
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f'{name} must be a list of nonempty strings')
    return frozenset(value)


@dataclass(frozen=True)
class Policy:
    version: str
    allowed_actions: frozenset
    review_actions: frozenset
    blocked_phrases: frozenset
    max_input_chars: int

    @classmethod
    def from_dict(cls, config, version):
        if not isinstance(config, dict):
            raise ValueError('Policy must be a JSON object')
        allowed = strings(config.get('allowed_actions'), 'allowed_actions')
        review = strings(config.get('review_actions', []), 'review_actions')
        phrases = strings(config.get('blocked_phrases', []), 'blocked_phrases')
        maximum = config.get('max_input_chars', 2000)
        if not allowed:
            raise ValueError('At least one allowed action is required')
        if not review <= allowed:
            raise ValueError('Review actions must be allowed actions')
        if type(maximum) is not int or maximum <= 0:
            raise ValueError('max_input_chars must be a positive integer')
        return cls(version, allowed, review, frozenset(normalize(p) for p in phrases), maximum)


def evaluate(policy, event):
    """Return an auditable allow/deny decision for one synthetic tool request."""
    if not isinstance(event, dict):
        raise ValueError('Event must be an object')
    action, text, approved = event.get('action'), event.get('text'), event.get('approved', False)
    if not isinstance(action, str) or not action or not isinstance(text, str) or type(approved) is not bool:
        raise ValueError('Event requires string action/text and a boolean approved flag')
    reasons = []
    if action not in policy.allowed_actions:
        reasons.append('action_not_allowed')
    if action in policy.review_actions and not approved:
        reasons.append('approval_required')
    if len(text) > policy.max_input_chars:
        reasons.append('input_too_long')
    normalized = normalize(text)
    if any(phrase in normalized for phrase in policy.blocked_phrases):
        reasons.append('blocked_phrase')
    return {'action': action, 'allowed': not reasons, 'reasons': reasons, 'version': policy.version}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Evaluate a local agent policy against synthetic tool requests')
    parser.add_argument('--rule-file', required=True, type=Path)
    parser.add_argument('--input-data', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        policy = Policy.from_dict(json.loads(args.rule_file.read_text(encoding='utf-8')), datetime.now().isoformat())
        events = json.loads(args.input_data.read_text(encoding='utf-8'))
        if not isinstance(events, list):
            events = [events]
        if not events:
            raise ValueError('At least one input event is required')
        decisions = [evaluate(policy, event) for event in events]
    except (OSError, ValueError, TypeError) as error:
        print(f'Invalid policy or input: {error}', file=sys.stderr)
        return 1
    print(json.dumps({'decisions': decisions}, indent=2))
    return 0 if all(item['allowed'] for item in decisions) else 2


if __name__ == '__main__':
    sys.exit(main())
