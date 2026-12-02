# Fine-tuning — learning path

## Mechanisms

Supervised fine-tuning (SFT) optimizes a model on input→output examples; label quality and coverage bound learned behavior. LoRA freezes base weights and trains low-rank matrices; QLoRA combines adapters with a quantized base model to reduce memory, without removing training and evaluation costs. DPO tunes relative preferences from chosen/rejected pairs; it does not turn subjective judgment into truth. Split by source/group/time, deduplicate before splitting and reserve an untouched test set. Leakage and overfitting can raise train/validation scores without generalization; evaluate regression on old tasks. RAG is an alternative when knowledge changes often and needs provenance; prompts/harness may better fit executable rules.

## Worked example

If near-duplicate examples appear in train and test, an intent classifier may memorize phrasing. Group by template/entity before splitting. Compare a no-training baseline, conceptual SFT and a rule/harness, measuring per-class error and regression; a GPU is unnecessary to audit the split.

## Trade-offs and limits

SFT needs demonstrations; LoRA reduces trainable parameters but still needs a base, data and compute; QLoRA lowers memory with quantization trade-offs; DPO needs consistent preferences. RAG keeps sources updateable with inference-time cost; tuning can encode behavior but makes attribution and fact updates harder.

## Common misconceptions

1. “LoRA trains the whole model”: it typically trains adapters while freezing the base; inspect the actual setup.
2. “QLoRA is free because it uses less VRAM”: compute, data and evaluation remain necessary.
3. “DPO removes bias”: it optimizes observed preferences, including inconsistent ones.
4. “Good validation proves generalization”: duplicates and poor splits contaminate validation.

## Review questions

Which behavior change requires weights rather than retrieved context?
How can related groups be kept across split boundaries?
Which old tasks would detect forgetting?
What costs remain with QLoRA?

## Practice and transfer

Beginner: find a duplicate across splits. Product: compare RAG, prompting and tuning on cost/latency/update needs. Engineer: design a group split, baseline and regression evaluation without downloading a model. Transfer: audit a new classification dataset and state what evidence would be needed before real training.

## Assessment criteria

Assess adaptation objective, method fit, split integrity, deduplication, untouched test, cost, forgetting, evidence limits and absence of claims from mocks.

## Primary references

Primary sources: Ouyang et al., Training language models to follow instructions with human feedback, §3, https://arxiv.org/abs/2203.02155 ; Hu et al., LoRA, §§2–4, https://arxiv.org/abs/2106.09685 ; Dettmers et al., QLoRA, §§3–4, https://arxiv.org/abs/2305.14314 ; Rafailov et al., DPO, §§3–4, https://arxiv.org/abs/2305.18290

## Progressive hints

1. Identify groups sharing template, entity or source.
2. Find duplicates across train, validation and test before calculating metrics.
3. Compare a no-training alternative and regression plan on old tasks.
