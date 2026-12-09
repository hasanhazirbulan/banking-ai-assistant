# Workflow evaluation

The baseline uses workflow commit `3284d51`. The original 30 hand-labeled
Turkish and English questions were used to diagnose failures and then rerun
after the implementation changes.

| Metric | Baseline | After changes |
| --- | ---: | ---: |
| Correct route | 25/30 | 30/30 |
| Correct policy source when a source is expected | 7/10 | 10/10 |
| Unsupported request routed and answered correctly | 4/5 | 5/5 |
| All checks passed | 22/30 | 30/30 |

See the [baseline](baseline.md) and the [rerun](results.md) for individual cases.

## Changes

- The balance route recognizes Turkish and English amount questions that omit the word “balance.”
- Policy matching requires both a card topic and a relevant intent. It recognizes additional Turkish forms for card fees and theft. Mortgage and credit card fee questions no longer cite the demo debit card policy in the evaluation.
- The transaction filter distinguishes questions about paying an annual fee from explicit payment requests and recognizes account closure requests.

## Additional challenge cases

[The 12-question challenge set](challenge-results.md) passed **8/12** checks. It
was written separately from the initial set. One case, credit card fees,
informed a follow-up correction, so this is a diagnostic set without an
independent holdout.

The remaining failures include “cost anything each year,” “kartımı kaybettim,”
“what funds are available,” and a transfer phrased as “move 30 TRY.” That
transfer returned `insufficient_sources` instead of `out_of_scope`. The
workflow has no transaction tool.

These results measure the local, rule-based workflow. Live model behavior,
MCP, and production performance are outside this evaluation.

```sh
.venv/bin/python -m evaluation.run
.venv/bin/python -m evaluation.run --challenge
```
