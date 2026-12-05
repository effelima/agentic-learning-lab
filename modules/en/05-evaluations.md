# Agent evaluations — learning path

## Mechanisms

An evaluation starts with a task, case population, reference and success criterion. Simple baselines reveal whether a change adds value. Aggregate metrics can hide tails and subgroups; report denominator, uncertainty/variance when sample size supports it, and per-case results. Rubrics describe observable criteria; model judges need calibration, examples, blinding and disagreement analysis. Trajectories expose tools, steps and failures hidden by final answers. Contamination occurs when the system knows labels or test cases; separating files is insufficient if examples were memorized. Semantic and execution metrics measure different aspects.

## Worked example

Across four tasks, an agent completes three correctly and fails one irreversible action. A 75% rate hides severity and trajectory. Separate task success, action safety, cost and abstention; publish each case and aggregation rule.

## Trade-offs and limits

An automatic metric is reproducible but narrow; a human rubric is rich but costly and variable; an LLM judge scales but may favor style, order or its own model family. Use blind comparisons, randomized order, controls and adjudication. A public dataset is educational, not a blind benchmark.

## Common misconceptions

1. “A high mean implies reliability”: severe rare failures may be hidden; inspect distributions and failures.
2. “An LLM judge is objective”: judge prompts and biases affect labels; validate against humans or controls.
3. “A correct answer proves a safe process”: the trajectory may contain an unsafe action first.
4. “File-level splits prevent leakage”: duplicates and prior knowledge cross splits.

## Review questions

What is the unit of analysis and denominator?
What does the metric fail to observe?
How will expected answers be hidden from system and judge?
Which judge/reference disagreement warrants review?

## Practice and transfer

Beginner: calculate per-case success and inspect each failure. Product: prioritize risks with distinct severity and frequency. Engineer: create a baseline, validation set, trajectory test and judge disagreement analysis. Transfer: design an evaluation for a scheduling assistant with abstention and irreversible-action cases.

## Assessment criteria

Assess predeclared success, baseline, independent labels, contamination controls, per-case metrics, disagreement handling and inference limits.

## Primary references

Primary sources: OpenAI Evals, “Components of an eval”, https://platform.openai.com/docs/guides/evals ; Zheng et al., Judging LLM-as-a-Judge, §§3–4, https://arxiv.org/abs/2306.05685 ; Liang et al., HELM, §§2–3, https://arxiv.org/abs/2211.09110

## Progressive hints

1. Define unit, denominator and reference before execution.
2. Inspect one correct and one incorrect case instead of only the mean.
3. Separate final result, trajectory, judge, label and contamination risk.

## Reward hacking and reliability

Recount false successes and inspect ambiguous or invalid outcomes. [Learning path](../../docs/REWARD_HACKING_LEARNING.md)
