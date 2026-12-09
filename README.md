# Banking AI Assistant

Banking AI Assistant is a Python prototype for two workflows in a fictional bank. It retrieves policy excerpts with source references and looks up balances for synthetic accounts. Both workflows return Pydantic-validated JSON.

## Quick start

With Python 3.12 installed, run the following from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m banking_assistant --ask "DEMO-001 hesabının bakiyesi nedir?"
```

The response includes an application status, a human-readable answer, provenance in `sources`, and account data when available. Balance amounts are serialized as decimal strings to preserve precision.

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

## Request flow

```mermaid
flowchart LR
    CLI["CLI · --ask"] --> Route{"LangGraph router"}
    API["FastAPI · POST /ask"] --> Route
    Route -->|Balance request| Balance["Read synthetic balance"]
    Route -->|Policy question| Policy["Retrieve and cite a policy excerpt"]
    Route -->|Unsupported request| Refuse["Return out_of_scope"]
    Balance --> Validate["Validate JSON with Pydantic"]
    Policy --> Validate
    Refuse --> Validate
```

The router uses local rules. Policy retrieval matches keywords against a small synthetic corpus and returns a cited excerpt. Missing or ambiguous matches return `insufficient_sources`. Balance requests require a single demo account ID. The tools are read-only, and the application stores only synthetic data.

## Interfaces

### HTTP API

Start the local server and send a request from a second terminal.

```sh
.venv/bin/python -m uvicorn banking_assistant.api:app --host 127.0.0.1 --port 8000
```

```sh
curl -fsS http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Demo banka kartının yıllık ücreti nedir?"}'
```

The OpenAPI interface is available at [localhost:8000/docs](http://127.0.0.1:8000/docs).

### MCP

Configure an MCP client to launch the server via stdio. Set the working directory to the repository root and use the absolute path to the project's `.venv/bin/python` as the command.

| Field | Value |
| --- | --- |
| Arguments | `-m`, `banking_assistant.mcp_server` |
| Tool | `lookup_balance` |
| Example input | `{"account_id":"DEMO-001"}` |

### OpenAI tool calling

The optional CLI model mode lets an OpenAI model select the balance tool and provide its arguments. The application validates those arguments and builds the response from the synthetic store.

Install the OpenAI SDK, set `OPENAI_API_KEY`, and replace `YOUR_MODEL_ID` with a model that supports function calling. Use synthetic demo questions.

```sh
.venv/bin/python -m pip install 'openai>=2,<3'
.venv/bin/python -m banking_assistant --model YOUR_MODEL_ID "DEMO-001 hesabının bakiyesi nedir?"
```

For direct access without a model, pass an account ID to the CLI or use `--policy` with a policy question.

## Tests

```sh
.venv/bin/python -m unittest discover -s tests -v
```

The suite covers request and response validation, the five acceptance scenarios through FastAPI, and MCP discovery and invocation in a separate process. OpenAI responses are simulated, so tests run without an API key. See the [roadmap and validation record](banking-ai-assistant-roadmap.md) for milestone details.
