# Harness Engineering — learning path

## Mechanisms

The harness is the executable boundary that turns agent requests into controlled operations. A tool contract defines input schema, validation, authorization, timeout, call limit and error shape; prompt text does not enforce these controls. Budget must be consumed atomically before side effects. Idempotency associates a stable key with a result so a retry after timeout does not duplicate an action; it does not mean “always retry.” Isolation limits files, network and permissions. Controlled failures should reveal whether the harness distinguishes timeout before versus after an effect, transient errors and permanent errors.

## Worked example

A “reserve room” tool validates date and capacity, checks authorization, records an idempotency key and returns the same result on repetition. If the client times out after the write, retrying without a key creates two reservations; retrying with the key retrieves the existing result.

## Trade-offs and limits

Strict validation rejects malformed input early but may require schema evolution; retries recover transient errors yet increase load and duplicate effects unless idempotent; isolation reduces impact at operational cost. Record budget, validated input, result and failure without storing secrets.

## Common misconceptions

1. “The prompt is access control”: instructions can be ignored; authorization belongs at the tool boundary.
2. “Retry is safe”: a timeout does not reveal whether the effect happened; use idempotency or reconciliation.
3. “Valid schema means authorized action”: structural validity does not replace authorization and policy.
4. “A mock proves real security”: it validates only the failures and limits explicitly simulated.

## Review questions

At what point is budget decremented to avoid races?
How do you distinguish timeout before and after a side effect?
Which input should be rejected before the tool runs?
What can the mock not establish about isolation?

## Practice and transfer

Beginner: validate a required argument and call limit in a local function. Product: create a failure table and duplicate-action impact. Engineer: inject timeout before/after write, retry and repeated key; count effects. Transfer: apply the contract to a message-sending tool and identify the authorization boundary.

## Assessment criteria

Assess explicit contract, validation, budget, conditional retries, timeout idempotency, stated isolation, observability and test limits.

## Primary references

Primary sources: AWS Builders’ Library, Making retries safe with idempotent APIs, “Making retries safe” and “Idempotency tokens”, https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ ; NIST SP 800-53 Rev. 5, AC-3 and SC-7, https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final

## Progressive hints

1. Write input contract and failure output first.
2. Inject timeout before and after the side effect and track budget.
3. Repeat the idempotency key and count observable external effects.

## Reward hacking and reliability

Compare tool permissions and protected evidence across the four configurations. [Learning path](../../docs/REWARD_HACKING_LEARNING.md)
