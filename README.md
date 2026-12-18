# Banking AI Assistant

Banking AI Assistant is a Python prototype for answering routine questions at a fictional bank. It uses synthetic accounts and policies to demonstrate how a banking assistant can cite its sources, fetch an account balance through a read-only tool, and return a validated JSON response.

- **Policy questions.** Ask “Demo banka kartının yıllık ücreti nedir?” to get the relevant policy excerpt and its source ID. If there is no clear match, the assistant reports that it lacks a source.
- **Balance inquiries.** Ask “DEMO-001 hesabının bakiyesi nedir?” to retrieve the amount and currency from the demo dataset. Unknown accounts return a structured `not_found` response.

The demo runs locally from the CLI or through a FastAPI endpoint. It also exposes the balance lookup to MCP clients. Real customer data and transaction execution are outside the demo scope.

## Project retrospective

**Problem.** Banking answers must be grounded in policy and account data.

**Engineering decision & trade-off.** Separate read-only lookup, policy retrieval, rule routing and validated responses rather than allowing a model to invent figures.

**What changed / evidence.** 26 documented tests include five simulated SDK scenarios. DEMO-001 returns 1250.50 TRY; unsupported requests abstain. No real banking deployment.

**What I would do differently today.** Evaluate independent paraphrases and live model behavior separately; add authentication and account authorization before real data.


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

## What I learned

| Technology | How I used it and what I learned |
| --- | --- |
| Python and Pydantic | I modeled successful and missing-account responses as separate types. Using `Decimal` internally and serializing it as a string showed me how to preserve the amount across the JSON boundary. |
| OpenAI function calling | I exposed a read-only balance tool with a JSON Schema and validated the model's arguments in Python. The lookup supplies the balance, which keeps the amount independent of model output. I tested this path with simulated model responses. |
| Policy retrieval | I matched questions against a small synthetic corpus and returned the relevant excerpt with its source ID. Testing missing and ambiguous matches taught me to make insufficient evidence an explicit response. |
| LangGraph | I split balance lookup, policy retrieval, and out-of-scope handling into separate nodes. A shared validation step gives each route the same response contract. |
| MCP and FastAPI | I exposed the balance lookup over MCP stdio and the full workflow through a FastAPI endpoint. Reusing the application logic kept tool discovery and HTTP request handling separate from the banking rules. |
| Testing | I used unit tests for validation, a subprocess test for MCP, and API integration tests for the five acceptance scenarios. This gave me a way to verify each interface locally with synthetic data. |

## Tests

```sh
.venv/bin/python -m unittest discover -s tests -v
```

The full suite passed 26 tests with the optional OpenAI SDK installed. It covers request and response validation, the five FastAPI acceptance scenarios, and MCP discovery and invocation in a separate process. See the [roadmap and validation record](banking-ai-assistant-roadmap.md) for milestone details.

### Offline tool-calling integration test

The CLI uses the real OpenAI Python SDK to make an HTTP request to a local test server. The tests check the outgoing tool schema and return simulated Chat Completions responses. All five scenarios passed: a known account, an unknown account, invalid arguments, an unexpected tool name, and a response without a tool call.

**No live OpenAI API call was made.** The test uses a placeholder key and sends traffic only to the local test server. It verifies SDK request serialization, response parsing, and tool execution in the CLI. Live model behavior remains unverified.

```sh
.venv/bin/python -m pip install 'openai>=2,<3'
.venv/bin/python -m unittest discover -s tests -p 'test_openai_http.py' -v
```

The HTTP integration tests are skipped when the optional SDK is absent.

## Workflow evaluation

The [workflow evaluation](evaluation/analysis.md) compares the original
30-question benchmark before and after improvements to routing and policy
matching. A separate 12-question challenge set documents where the rules still
miss alternate phrasings.

```sh
.venv/bin/python -m evaluation.run
.venv/bin/python -m evaluation.run --challenge
```
