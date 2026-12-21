# AI Agent Guardrails Toolkit - Policy Versioning and Audit Logging

Enhance the AI Agent Guardrails Toolkit with policy versioning and audit logging features to track changes and ensure compliance.

The first milestone provides a small, deterministic validation engine and a command-line interface. It uses synthetic input data and the Python standard library.

## Run locally

Requires Python 3.10 or newer. No additional packages or external services are needed.

    python ai_agent_guardrails.py --rule-file rules.json --input-data data.json

Each event is evaluated against the policy and produces a JSON decision with an allow/deny flag, reason codes, and the policy version. Try the supplied denied events:

    python ai_agent_guardrails.py --rule-file rules.json --input-data denied.json

Exit codes

- 0: every event is allowed
- 1: malformed policy or input
- 2: one or more events are denied

## Policy Format

- version: unique identifier for the policy
- allowed_actions: exact allowed action names
- review_actions: allowed actions that also require a boolean approval signal
- blocked_phrases: case-insensitive, Unicode-normalized matching phrases
- max_input_chars: maximum permitted input size

## Verification

    python -m unittest discover -s tests -v

The tests exercise allowed and denied actions, the review requirement, normalization, invalid configuration, input limits, and actual CLI exit codes.

## Scope

This tool is a defensive demonstration of a policy enforcement point. Phrase matching is a heuristic, a policy gate cannot understand arbitrary prompt intent, and the sample approval flag must be supplied by a trusted orchestration layer in a production system. The toolkit never executes the proposed tool action or contacts any remote targets.

## Planned Improvements

1. Add structured audit events and policy version information.
2. Build a local visual policy and decision explorer.
3. Expand negative cases and evaluate rule performance with synthetic data.

Project discovery inspiration includes public DEV Community discussions about AI-agent guardrails and prompt injection. This implementation was developed from scratch and uses no third-party source code.

<!-- MAD verified demos -->
## Verified demonstrations

These screenshots and recordings are captured from the actual running project during sandbox verification.

**Verification:** All configured tests and the demonstration completed successfully. [View the test transcript](demo/verification.txt).

- [Watch the recorded demonstration](demo/cli-demo.webm)
![Verified demonstration: screen-cli](demo/screen-cli.png)

- [terminal.txt](demo/terminal.txt)
