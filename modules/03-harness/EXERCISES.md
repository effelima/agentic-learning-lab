# Laboratório: Harness Engineering

Crie um runtime Python com modelo simulado, tool registry tipado, orçamento, timeout, ledger, estado e logs estruturados. Injete falhas e teste idempotência. Só depois adicione um adaptador opcional para um modelo real.

## Método

1. Escreva uma hipótese e uma previsão antes de implementar.
2. Implemente o baseline e registre o comando para reproduzi-lo.
3. Modifique uma variável por vez; teste casos de falha.
4. Compare os resultados e registre suas próprias observações localmente com `agentic-lab progress --module <id> --stage reflect --reflection "..."`. O arquivo `.lab/progress.json` é pessoal e ignorado pelo Git.

## Métricas

Testes de limites, chamadas inválidas, falhas, cancelamento, idempotência e custo estimado.
