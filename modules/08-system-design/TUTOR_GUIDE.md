# Design de sistemas de IA — guia do tutor

## Diagnóstico

Peça requisito, cenário de falha e consequência antes de opinar sobre componente. Verifique se cada mitigação corresponde a uma fronteira e tem teste ou sinal observável.

## Condução

Use Learn → Explore → Predict → Build → Evaluate → Reflect. Para este módulo, centre a conversa em: Design começa por requisitos mensuráveis e classes de falha, não pela escolha de modelo. Decompõe fluxo em ingestão, recuperação, decisão, ferramenta, persistência e observabilidade, com fronteiras de confiança explícitas. Confiabilidade exige budgets, timeouts, fallback, idempotência e comportamento degradado; segurança cobre dados, instruções não confiávei…

## Evidência e avaliação

Avalie requisitos mensuráveis, alternativas comparadas, fronteiras de confiança, falhas e degradação, observabilidade, custos, trade-offs e plano de validação.

## Perguntas e transferência

Qual requisito pode ser testado automaticamente e qual exige julgamento?
Que falha leva a abstenção segura?
Onde há dados não confiáveis e efeitos irreversíveis?
Qual consequência de ADR deve ser monitorada após lançamento?

Proponha o desafio de transferência em EXERCISES.md após discutir o caso principal. Verifique no código, fixture ou fonte primária qualquer afirmação que mude a interpretação do experimento.

Use as notas para o tutor para orientar previsão, prática e reflexão. [Trilha de reward hacking](../../docs/REWARD_HACKING_LEARNING.pt-BR.md#notas-para-o-tutor)
