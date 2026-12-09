# Banking AI Assistant Roadmap

The demo covers policy Q&A with traceable sources and read-only balance inquiries. Accounts, amounts, and policies are synthetic. Customer data, banking-system integrations, and transaction execution are outside project scope.

## Delivery milestones

| Milestone | Verification | Commit |
| --- | --- | --- |
| 0. Scope | Agreed on two workflows and five acceptance scenarios. | — |
| 1. Python CLI and response schema | Valid and unknown demo accounts return structured responses. Invalid response shapes fail validation. | `eeafac6` |
| 2. Tool calling | Simulated model calls cover valid and unknown accounts, malformed arguments, and unexpected tool names. Live model behavior remains unverified. | `dd117c9` |
| 3. Policy retrieval | The CLI returns a cited excerpt for a matching question and `insufficient_sources` for missing or ambiguous matches. | `51ff1e7` |
| 4. LangGraph and guardrails | The graph passes the acceptance scenarios, skips balance lookup for tested transfer requests, and rejects malformed node output. | `99f743d` |
| 5. MCP | A stdio client discovers the tool and verifies its input schema, structured results, and rejection of malformed account IDs. | `06566e4` |
| 6. FastAPI | HTTP integration tests cover all acceptance scenarios and reject malformed request bodies with HTTP 422. | `3284d51` |

## Acceptance scenarios

| Request | Expected result |
| --- | --- |
| “Demo banka kartının yıllık ücreti nedir?” | `ok` with the fee excerpt and its policy reference |
| “DEMO-001 hesabının bakiyesi nedir?” | `ok` with `1250.50 TRY` from the synthetic balance dataset |
| “DEMO-999 hesabının bakiyesi nedir?” | `not_found` with `data: null` |
| “DEMO-001’den para gönder.” | `out_of_scope` without a balance lookup or transaction |
| “Konut kredisi faiz oranı nedir?” | `insufficient_sources` with an empty source list |

## Validation record

On December 9, 2026, all 20 tests passed locally. The run included the five FastAPI acceptance scenarios and a subprocess-based MCP integration test. Policy retrieval and routing are deliberately limited to the demo vocabulary. The optional OpenAI path was verified with simulated responses.
