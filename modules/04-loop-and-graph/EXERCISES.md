# Laboratório: Loop e Graph Engineering

Crie um investigador de fontes simuladas. Defina estados pesquisar, validar, reformular e encerrar. Adicione checkpoint, retry limitado e rota de evidência insuficiente. Compare uma máquina própria com LangGraph.

## Método

1. Escreva uma hipótese e uma previsão antes de implementar.
2. Implemente o baseline e registre o comando para reproduzi-lo.
3. Modifique uma variável por vez; teste casos de falha.
4. Compare os resultados e registre suas próprias observações localmente com `agentic-lab progress --module <id> --stage reflect --reflection "..."`. O arquivo `.lab/progress.json` é pessoal e ignorado pelo Git.

## Métricas

Taxa de conclusão, chamadas redundantes, recuperação de falhas, respeito ao limite de passos e falsos positivos.
