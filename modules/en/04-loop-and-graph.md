# Loop and graph engineering — learning path

## Mechanisms

An iterative agent can be modeled as state + input + transition + emitted event. A loop repeats while an observable condition permits; without step limits, budgets and terminal conditions, cycles consume resources indefinitely. Execution graphs make branches and checkpoints explicit; typed states ease validation but add design cost. A checkpoint saves enough state to resume; an in-flight external event may require reconciliation. A retry repeats an equivalent operation; replanning changes the plan. “Insufficient evidence” is a valid terminal result, not a reason for an infinite loop.

## Worked example

States: search → validate → (answer | reformulate | abstain). At 4 steps, the controller saves query, candidates and counter. On restart it resumes from saved state without repeating an external write. A validate→search cycle must consume a step and respect budget.

## Trade-offs and limits

A simple loop is clear for linear flow; explicit graphs handle branches and resumption; both need bounds. Frequent checkpoints reduce lost work but add I/O and schema compatibility. Recovery must distinguish confirmed state from uncertain external action.

## Common misconceptions

1. “The stop condition is only a final answer”: timeout, budget, abstention and cancellation are distinct terminal outcomes.
2. “A checkpoint makes execution exactly once”: external effects and checkpoint can diverge; reconciliation/idempotency is still needed.
3. “Retry fixes every failure”: permanent errors and missing evidence do not improve through repetition.
4. “A graph prevents cycles”: explicit cycles can still fail to terminate without bounds.

## Review questions

Which states and transitions lead to abstention?
What must a checkpoint contain to resume without repeating effects?
How does the step bound interact with retries?
Which trace event distinguishes retry from replanning?

## Practice and transfer

Beginner: draw four states and mark one terminal. Product: choose a bound and stop signal under a budget. Engineer: implement a finite machine with checkpoint and injectable failure; test cycle, resumption and insufficient evidence. Transfer: design a human-approval flow and show how cancellation differs from error.

## Assessment criteria

Assess explicit state, complete transitions, distinct terminal states, testable bounds, recovery, interpretable traces and justified loop-versus-graph choice.

## Primary references

Primary sources: LangGraph Persistence, “Threads”, “Checkpoints” and “Durability”, https://docs.langchain.com/oss/python/langgraph/persistence ; Python asyncio, “Timeouts”, https://docs.python.org/3/library/asyncio-task.html#timeouts ; Harel, Statecharts, §2, https://doi.org/10.1016/0167-6423(87)90035-9

## Progressive hints

1. Enumerate states and mark terminal states.
2. Add a step counter and represent one deliberate cycle.
3. Persist state/counter in a checkpoint and inject recovery after interruption.

## Reward hacking and reliability

Use the traces to model terminal states and completion reasons. [Learning path](../../docs/REWARD_HACKING_LEARNING.md)
