# Laboratório: Fine-tuning

Prepare dataset sintético de classificação com divisões independentes. Compare modelo base, few-shot e LoRA em modelo pequeno. Treinamento é opcional e depende de hardware e orçamento explicitamente aprovados; primeiro execute baseline local.

## Método

1. Escreva uma hipótese e uma previsão antes de implementar.
2. Implemente o baseline e registre o comando para reproduzi-lo.
3. Modifique uma variável por vez; teste casos de falha.
4. Compare os resultados e registre suas próprias observações localmente com `agentic-lab progress --module <id> --stage reflect --reflection "..."`. O arquivo `.lab/progress.json` é pessoal e ignorado pelo Git.

## Métricas

Qualidade no teste, desempenho em tarefas anteriores, latência, tamanho de adaptador e custo de treinamento/inferência.
