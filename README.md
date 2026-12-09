# Banking AI Assistant

Python demo for a fictional bank. The first increment provides read-only balance lookup and Pydantic-validated JSON responses using synthetic accounts.

## How balance lookup works

```mermaid
flowchart LR
    CLI["CLI receives a demo account ID"] --> Lookup["Look up account in synthetic data"]
    Lookup --> Found{"Account found?"}
    Found -->|Yes| Balance["ok with balance and currency"]
    Found -->|No| Missing["not_found with null data"]
    Balance --> JSON["Pydantic-validated JSON response"]
    Missing --> JSON
```

Every response identifies the synthetic dataset in `sources`. Balance amounts are decimal strings so values such as `1250.50` keep their precision when serialized.

## Run locally

Requires Python 3.12.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m banking_assistant DEMO-001
.venv/bin/python -m banking_assistant DEMO-999
.venv/bin/python -m unittest discover -s tests -v
```

### Example response

Running `python -m banking_assistant DEMO-001` returns:

```json
{
  "status": "ok",
  "answer": "DEMO-001 bakiyesi 1250.50 TRY.",
  "sources": ["synthetic:demo-balances"],
  "data": {
    "account_id": "DEMO-001",
    "amount": "1250.50",
    "currency": "TRY"
  }
}
```

See [the roadmap and progress log](banking-ai-assistant-roadmap.md) for the policy Q&A and agent integration milestones.
