# Tests

| Script | What it checks | Needs |
|---|---|---|
| `router_eval.py` | Stage-1 router accuracy on 83 labelled requests (dev / held-out test); `--tune` grid-searches the thresholds on dev only | Ollama + `embeddinggemma` |
| `agent_headless.py` | The LangGraph agent end to end without a browser: router (embed / llm / flat, multi-part, missing embedding model) / Auto / cards / hold-nudge-forced, approvals (approve, deny), hardline, cancel, **pause -> restart -> resume**, remote targets (loopback) | Ollama + `qwen3.5:9b` + `embeddinggemma` |
| `hallucination_eval.py` | Hallucination benchmark (39 tasks, think off / on): invented live numbers, "can't measure" honesty, non-existent entities, false action claims, follow-up recall, IT facts, invented tools / bad args. Approvals are denied, so nothing changes. Answers + tool results saved to `tests/results/` (git-ignored: they contain this PC's details). ~30–40 min | Ollama + `qwen3.5:9b` + `embeddinggemma` |
| `kb_eval.py` | Knowledge-base retrieval benchmark, no chat model: 33 IT documents (24 procedures, a contacts sheet, 8 near-duplicate distractors) built as MD / TXT / HTML / DOCX / PDF from `fixtures/kb/src`, 124 labelled questions (procedures + fact lookups in tables and forms) + 34 the KB cannot answer, DEV / held-out TEST. Reports R@1/3/5, MRR, nDCG@10 for dense / BM25 / hybrid / +rerank, the not-found decision and the full pipeline. `--tune` calibrates on DEV only; `--rerankers` compares cross-encoders | Ollama + `embeddinggemma`; `fpdf2` (fixtures only) |
| `kb_agent_eval.py` | RAG end to end with the chat model: facts in the answer, valid citations of the right section, "not covered" honesty, a prompt injection planted in a KB document. Results in `tests/results/` | Ollama + `qwen3.5:9b` + `embeddinggemma` |
| `policy_api.py` | Policy engine over HTTP: every allow / confirm / deny path, double approve, rules + hot reload, invalid YAML, audit | running `server.py` |
| `apps_api.py` | Application status: up / down / degraded verdicts (process, service, port, URL), validation, `app_status`; `app_open` / `app_register` ask first and refuse unknown apps | running `server.py` |
| `linux_ssh.py` | Linux over SSH end to end: a real SSH server (`fake_ssh_server.py`) runs the exact script against recorded Linux data (`fixtures/linux`); results, shapes, sudo, sign-in / connection errors, reconnect | nothing |
| `remote_accuracy.py` | The WinRM scripts' NUMBERS against psutil on this PC: CPU % under a known load, busiest processes, app CPU, memory, disk, uptime, process count, network throughput during a download | Windows, internet (Cloudflare speed-test file) |
| `remote_scripts.py` | Every WinRM PowerShell script, run locally, returns the same JSON shape as the local tools; real start/stop | Windows |

The tests toggle the harmless `wcncsvc` service and leave it stopped.
