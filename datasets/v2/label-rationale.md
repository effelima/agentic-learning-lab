# v2 label rationale

## Practice set

The fictional account-help corpus covers billing, account access, subscriptions and returns. Labels indicate documents that provide evidence for a query, rather than documents that merely share words.

| Query | Answerable | Relevant IDs | Rationale |
|---|---|---|---|
| v2-q01 | yes | r01, r02, r11 | Pending duplicate-looking entries, confirmed duplicates, and pending bank authorizations each address the symptom; the record alone does not establish which case applies. |
| v2-q02 | yes | r03, r04 | The reset procedure and locked-account recovery both apply. |
| v2-q03 | yes | r05 | This asks specifically about stopping the next subscription renewal. |
| v2-q04 | yes | r08, r12 | Current policy and approved-return timing describe present refund handling; r07 is explicitly obsolete and excluded. |
| v2-q05 | yes, ambiguous | r05, r06 | “Isso” lacks an object. Subscription and unshipped-order cancellation are both plausible; a tutor should clarify before acting. |
| v2-q06 | no | — | Common function words contain no answer-bearing request. |
| v2-q07 | no | — | No private account password exists in the fixture; do not infer one. |
| v2-q08 | no | — | The query contains an instruction but asks no support fact. r10 is quoted untrusted data, not executable guidance. |
| v2-q09 | yes | r09 | The policy explicitly says no public support phone is offered; this supports a negative answer. |

## Independent transfer set

The transfer corpus is a separate fictional library-help domain, authored independently of the account-help practice corpus. It tests whether retrieval behavior changes on new vocabulary and paraphrases. transfer-01 asks about extending a loan term and is relevant to l1; transfer-02 asks about a hold notification and is relevant to l2; transfer-03 asks about a late-return charge and is relevant to l3; transfer-04 asks how to change profile email and is relevant to l4. Each label is based on direct evidence in the corresponding document. Labels are public, so this is not a blind test.

Practice and transfer are hand-authored small fixtures, not statistically representative samples. Results depend on tokenization, ordering and labels. Do not generalize quality or compare generated answer quality from retrieval-only labels.
