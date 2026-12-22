# AI Agent Guardrails Toolkit

This repository extends the original guardrails engine with policy versioning and audit logging capabilities.

## Features

* Load policies from a directory (`policies/`) with support for multiple versions
* Select specific policy versions or use the latest available
* Write structured audit logs to `audit.log`
* Backward compatibility with existing `--rule-file` flag
* All logic is implemented in pure Python so the tool is fully offline-ready

## Quick start

```bash
# Run the CLI with a specific policy version
python ai_agent_guardrails.py --policy-dir policies --policy-version 1.0.0 --input-data data.json

# Or use backward compatibility with rule file
python ai_agent_guardrails.py --rule-file policies/v1.0.0.json --input-data data.json
```

## Running the CLI

The original CLI remains unchanged and can be used to evaluate events programmatically:

```bash
python ai_agent_guardrails.py --policy-dir policies --policy-version 1.0.0 --input-data data.json
```

## Tests

Run the test suite with `pytest` or `unittest`:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

* Policy loading and version selection
* Correct evaluation of events against policies
* CLI exit codes for allowed and denied scenarios
* Audit log generation

## Architecture

* **Python module** (`ai_agent_guardrails.py`) – main policy engine with new versioning and audit features
* **Policy directory** (`policies/`) – contains multiple policy versions in JSON format
* **Audit logging** – structured JSON logs written to `audit.log`

The tool is intentionally minimal to keep the repository lightweight and fully offline-capable.

---

*All code is original and does not rely on external services.*

<!-- MAD verified demos -->
## Verified demonstrations

These screenshots and recordings are captured from the actual running project during sandbox verification.

**Verification:** All configured tests and the demonstration completed successfully. [View the test transcript](demo/verification.txt).

- [Watch the recorded demonstration](demo/demo.webm)
![Verified demonstration: screen-1](demo/screen-1.png)

