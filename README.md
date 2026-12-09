# Banking AI Assistant

Python assistant for a fictional bank. It answers policy questions with cited excerpts and looks up read-only demo balances. The CLI and FastAPI serve validated JSON through a LangGraph workflow. A separate MCP server exposes the balance tool to local clients.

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

### Ask in natural language

Install the optional OpenAI SDK with `.venv/bin/python -m pip install openai`.
With `OPENAI_API_KEY` set in your environment, use a model that supports function calling.
Send only synthetic demo requests.

```sh
.venv/bin/python -m banking_assistant --model YOUR_MODEL_ID "DEMO-001 hesabının bakiyesi nedir?"
```

The model selects the read-only lookup and supplies the account ID. Python validates the arguments and builds the JSON response from the synthetic store. Automated tests simulate model calls and run without a key.

See [the roadmap and progress log](banking-ai-assistant-roadmap.md) for milestone evidence.

### Look up a demo policy

```sh
.venv/bin/python -m banking_assistant --policy "Demo banka kartının yıllık ücreti nedir?"
```

The offline extractive RAG mode uses keyword retrieval to select a matching excerpt from the synthetic policy corpus and cites its reference. Ambiguous and unsupported queries return `insufficient_sources`.

### Run the LangGraph workflow

```sh
.venv/bin/python -m banking_assistant --ask "DEMO-001 hesabının bakiyesi nedir?"
.venv/bin/python -m banking_assistant --ask "DEMO-001’den para gönder."
```

```mermaid
flowchart LR
    Q["Demo question"] --> R{"LangGraph routes the request"}
    R --> B["Read synthetic balance"]
    R --> P["Retrieve and cite a policy excerpt"]
    R --> U["Return out_of_scope"]
    B --> V["Validate response"]
    P --> V
    U --> V
```

The workflow uses local rules and supports a small demo vocabulary. It accepts one demo account per balance question and has no tools that change account state.

### Connect an MCP client

Configure a local MCP client with the project's virtual environment as the
command, `-m banking_assistant.mcp_server` as its arguments, and the repository
root as its working directory.

| Setting | Value |
| --- | --- |
| Transport | stdio |
| Command | Absolute path to the project's `.venv/bin/python` |
| Arguments | `-m`, `banking_assistant.mcp_server` |
| Tool | `lookup_balance` |
| Example arguments | `{"account_id":"DEMO-001"}` |

The server exposes the same synthetic lookup used by the CLI. The MCP
integration test launches the server process and checks discovery, input
validation, and structured responses.

### Run the HTTP API

```sh
.venv/bin/python -m uvicorn banking_assistant.api:app --host 127.0.0.1 --port 8000
```

In another terminal, send a synthetic demo question:

```sh
curl -fsS http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Demo banka kartının yıllık ücreti nedir?"}'
```

Open [the local API docs](http://127.0.0.1:8000/docs) to try the endpoint
interactively. CLI, API and MCP demos work with local synthetic data. Only
the optional CLI model mode calls OpenAI.
