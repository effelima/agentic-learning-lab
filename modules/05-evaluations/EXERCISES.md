# Laboratório: Agent Evals

Monte casos de investigação sintéticos com respostas verificadas, fontes contraditórias, duplicatas e ausência de evidência. Compare duas versões do agente e use validadores determinísticos antes de um juiz opcional.

## Método

1. Escreva uma hipótese e uma previsão antes de implementar.
2. Implemente o baseline e registre o comando para reproduzi-lo.
3. Modifique uma variável por vez; teste casos de falha.
4. Compare os resultados e registre suas próprias observações localmente com `agentic-lab progress --module <id> --stage reflect --reflection "..."`. O arquivo `.lab/progress.json` é pessoal e ignorado pelo Git.

## Métricas

Acurácia, precisão, recall, taxa de abstenção apropriada, sucesso de ferramentas, custo e dispersão entre repetições.
