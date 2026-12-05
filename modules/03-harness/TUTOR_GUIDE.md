# Engenharia de Harness — guia do tutor

## Diagnóstico

Separe cada efeito externo do pedido do modelo. Pergunte quais validações realmente são executadas no limite da ferramenta e inspecione o código/teste da falha relevante.

## Condução

Use Learn → Explore → Predict → Build → Evaluate → Reflect. Para este módulo, centre a conversa em: O harness é a fronteira executável que transforma pedidos do agente em operações controladas. Um contrato de ferramenta define esquema de entrada, validação, autorização, timeout, limite de chamadas e forma de erro; texto do prompt não impõe esses controles. Orçamento deve ser consumido atomicamente antes do efeito. Idempotência associa chave estável a resul…

## Evidência e avaliação

Avalie contrato explícito, validação, orçamento, retry condicionado, idempotência sob timeout, isolamento declarado, observabilidade e limites do teste.

## Perguntas e transferência

Em que ponto o orçamento é decrementado para evitar concorrência?
Como distinguir timeout antes e depois do side effect?
Qual entrada deve ser rejeitada antes da ferramenta?
O que o mock não permite concluir sobre isolamento?

Proponha o desafio de transferência em EXERCISES.md após discutir o caso principal. Verifique no código, fixture ou fonte primária qualquer afirmação que mude a interpretação do experimento.

Use as notas para o tutor para orientar previsão, prática e reflexão. [Trilha de reward hacking](../../docs/REWARD_HACKING_LEARNING.pt-BR.md#notas-para-o-tutor)
