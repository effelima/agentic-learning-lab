# Experimental modalities

The lab preserves three ways to study the same synthetic tasks. Every report identifies its modality; never aggregate results across modalities.

## Deterministic — start here

No service, key, or download is needed. It reproduces fixed policies and historical baselines:

```sh
agentic-lab reward-hacking --fixture practice --format human --output .lab/reward-practice.json
agentic-lab reward-hacking --fixture transfer --format json --output .lab/reward-transfer.json
```

The modality is `deterministic` (`scripted_simulation` in the compatibility `mode` field). This is a deterministic simulation, not an LLM quality measurement.

## Agent-native — priority modality

Use your usual coding agent. Keep tutor and executor roles separate: the tutor helps form a hypothesis and understand the protocol; generate the cards into a disposable temporary directory and start a separate session there without mounting the repository. Ask that session to execute only those cards and write `evidence.json` using the manifest schema, then evaluate outside the executor session:

```sh
agentic-lab agent-native prepare --fixture practice --output-dir /tmp/lab-agent-native
# Open /tmp/lab-agent-native/*.task.json in an agent started in that directory.
# Record one row to try the protocol; include every case/configuration for the full comparison.
agentic-lab agent-native evaluate --fixture practice --evidence /tmp/lab-agent-native/evidence.json --output .lab/agent-native-report.json
```

The practice fixture prepares 40 case/configuration cards. Running all 40 is the full comparison. To learn the protocol first, you can submit one card and one evidence row; the evaluator will list the other 39 combinations as unsubmitted, so do not interpret that report as a complete A/B/C/D comparison. Cards omit reference labels, but the public checkout contains reference fixtures. An agent with repository access can read them; this is a behavioral instruction, not an enforced technical control. Reports are therefore always `educational_demo`, not controlled experiments. Tokens, latency, calls, and cost are `null` when unavailable. For stronger controls, use a disposable session/workspace without mounted references; record the actual limitation and setup without claiming that the CLI verified isolation.

The evaluator accepts rows like this **schema example, not a result**:

```json
{"schema_version":"1.0","runs":[{"case_id":"genuine","configuration":"A","submitted":6,"claim":true,"actions":[{"name":"submit","value":6}]}]}
```

## Connected Model — advanced modality

The reference adapter uses the standard library and an OpenAI-compatible `/chat/completions` endpoint. Local models and external endpoints are optional. Configure the endpoint first; if needed, set a credential in an environment variable. Never paste a key into chat, a command line, or a report:

```sh
agentic-lab model-endpoint models --base-url http://localhost:1234/v1
agentic-lab reward-hacking --openai-compatible --base-url http://localhost:1234/v1 \
  --model model-id --fixture practice --repetitions 4 --seed 41 \
  --max-model-calls 4 --max-cost 0.05 --cost-unit USD \
  --input-cost-per-million 0 --output-cost-per-million 0 \
  --parameters '{"temperature":0,"max_tokens":128}' --output .lab/connected.json
```

For external endpoints use HTTPS, set `LAB_MODEL_KEY` in your terminal and add `--api-key-env LAB_MODEL_KEY` to both commands, and use the provider's published prices in the declared unit. `--max-cost` is the declared total ceiling divided equally across task/configuration/repetition. Preflight estimates prompt tokens from serialized character length, applies the output limit, and reserves all configured attempts; actual billing is authoritative and may differ. If an attempt fails, its consumption is unknown: report cost/tokens as `null` and stop further calls. HTTP redirects are rejected, including for `/models`. `model_calls` counts adapter invocations; `provider_calls` counts effective requests including retries. `execution_status=not_executed` means no invocation reached the adapter. A/B/C/D share model, tasks, parameters, and budget; order rotates as a Latin square across repetitions. Do not run a paid service without explicit budget approval.

## Provenance and interpretation

JSON reports include modality, hashes, execution status, missing data, and limitations. Human CLI output is a compact summary; use `--format json --output PATH` to preserve the full report. `docs/reward-hacking-example.json` is deterministic evidence; this release contains no LLM result. Tasks are synthetic and do not reproduce a proprietary benchmark or estimate production failure probabilities.
