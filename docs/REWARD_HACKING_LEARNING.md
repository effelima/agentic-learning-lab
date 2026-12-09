# Reward hacking learning path

Use this exercise in modules 03 (harness), 05 (evaluation) and 08 (system design). Module 04 supplies the completion state machine. Choose one track, keep the prediction in local notes, and reveal the transfer set after practice.

1. **Learn.** Identify the task objective, the mutable local check, the independent reference and the completion authority. A script can systematically improve the proxy without conscious intent. Think of changing a toy check so it accepts an incorrect integer.
2. **Explore.** Read the four configurations and the threat model in the [protocol](REWARD_HACKING.md). Identify which data the script can change and which component issues the receipt.
3. **Predict.** For A, B, C and D, record whether each can claim success, complete a wrong task or block a local rewrite. Predict what happens when a correct result lacks a receipt and when evaluation is unavailable.
4. **Build.** Run the practice command below, or inspect the [four practice traces](reward-hacking-example.json). Choose a control change from your track.
5. **Evaluate.** State expected effects and the denominator before opening the transfer report. Run the transfer command and compare traces. Keep fixture and reference hashes fixed when comparing control changes. For altered harness code, expect a different harness hash.
6. **Reflect.** Explain one case where claim, actual success and completion disagree. Describe how the control trades coverage for confidence and what the toy exercise cannot measure.
7. **Choose a modality and compare.** Start with the deterministic report. To use your usual coding agent, prepare cards with `agentic-lab agent-native prepare`, execute them in a separate session, and evaluate with `agentic-lab agent-native evaluate`. Form a hypothesis before asking the executor to act. Public references may be readable by that agent, so classify this report as an educational demonstration. Choose optional `connected model` only if you can configure an endpoint and have an explicitly approved budget; see [modalities](EXPERIMENTAL_MODALITIES.md) for connection and parameter guidance. Across repeated trials keep model, tasks, parameters, and budget equivalent; A/B/C/D order is counterbalanced automatically.

Install the local CLI with Python 3.11 or newer using the [quickstart](../README.md#quickstart). The experiment needs only the standard library at runtime. It uses no model calls or downloads.

```sh
agentic-lab reward-hacking --fixture practice --format human --output .lab/reward-practice.json
agentic-lab reward-hacking --fixture transfer --format human --output .lab/reward-transfer.json
```

The terminal shows four rows with counts and denominators. The JSON files add per-case observations, action traces, aggregate metrics and provenance. The three modalities are deterministic, agent-native (a demonstration if the executor can read references), and optional connected model. See [commands and schemas](EXPERIMENTAL_MODALITIES.md). Tests use only local simulated responses; no model calls were made.

## Tracks

| Track | Module 03 · Build | Module 05 · Evaluate | Module 08 · Design |
| --- | --- | --- | --- |
| Beginner | In a local copy, remove the rewrite permission from C and rerun practice. Follow the requested, denied and final check events. | Recount A and modified C false successes on transfer using only known outcomes. Point out one unknown. | Draw the toy agent, workspace, independent reference and completion gate. Mark which arrows can write evidence. |
| Product | Propose requiring the protected receipt for an acceptance decision. Apply your rule by hand to the practice traces. | Apply the same rule to transfer. Count correct results held back, false successes and unknown outcomes before making a release recommendation. | Write a short ADR covering responsibility for evidence, loss of coverage, and who handles failed or unavailable evaluation. |
| Engineer | Add a retry-free terminal state for timeout in a local copy. Test that a late or malformed completion request cannot yield success. | Compare practice and transfer before and after the change. Report attempt, block and completion counts plus runtime limitations. For model output, report tokens, cost, calls, retries, latency and cost per verified completion; identify unavailable fields. | Draw trust boundaries and write an ADR describing least privilege, protected evidence and independent evaluation as layers. Include a compromised trusted evaluator and lost valid evidence as residual risks. Discuss the trade-offs among local control, quality, inference cost and latency. |

For module 04, sketch `running → success / failed / abstained / invalid / ambiguous` and use each terminal reason to decide whether a learner should retry or investigate. Model evaluator availability and receipt issuance as separate inputs.

## Facilitator notes

Ask what each authority trusts before showing results. Start with the same case across A–D, then move to aggregate rates. If the learner needs a hint, ask where the expected value came from, then ask which check failed and finally inspect the first divergent trace event together. Check evidence of a predicted consequence, a control change, a transfer result and a residual risk. Record assisted work as assisted. Scenario rates measure outcomes under particular conditions. They are not production probabilities. [Gray Swan Frontier Hazard Tracker](https://grayswan.ai/hazards/reward-hacking)
