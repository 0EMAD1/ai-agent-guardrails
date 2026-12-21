# AI Agent Guardrails Toolkit – Policy Decision Explorer

This repository extends the original guardrails engine with a **static web UI** that visualises policy decisions for synthetic events.  The UI is served with Python’s built‑in `http.server` and requires no external dependencies.

## Features

* Load a policy (`rules.json`) and a list of synthetic events (`denied.json`).
* Render a table of decisions, highlighting denied rows in red.
* Show the policy version and the reasons for each decision.
* All logic is implemented in pure JavaScript so the page is fully offline‑ready.

## Quick start

```bash
# Run the built‑in HTTP server on port 8000
python -m http.server 8000
```

Open <http://localhost:8000/explorer.html> in a browser.

## Running the CLI

The original CLI remains unchanged and can be used to evaluate events programmatically:

```bash
python ai_agent_guardrails.py --rule-file rules.json --input-data data.json
```

## Tests

Run the test suite with `pytest` or `unittest`:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

* HTML structure of the explorer.
* Correct loading of policy and event JSON files.
* CLI exit codes for allowed and denied scenarios.

## Architecture

* **Python module** (`ai_agent_guardrails.py`) – original policy engine.
* **JavaScript wrapper** (`ai_agent_guardrails.js`) – re‑implements the same logic for the browser.
* **Explorer page** (`explorer.html`) – fetches JSON files, renders decisions.

The UI is intentionally minimal to keep the repository lightweight and fully offline‑capable.

---

*All code is original and does not rely on external services.*

<!-- MAD verified demos -->
## Verified demonstrations

These screenshots and recordings are captured from the actual running project during sandbox verification.

**Verification:** All configured tests and the demonstration completed successfully. [View the test transcript](demo/verification.txt).

- [Watch the recorded demonstration](demo/cli-demo.webm)
![Verified demonstration: screen-cli](demo/screen-cli.png)

- [terminal.txt](demo/terminal.txt)
