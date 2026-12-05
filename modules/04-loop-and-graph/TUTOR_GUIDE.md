# Engenharia de loops e grafos — guia do tutor

## Diagnóstico

Desenhe o rastro real como sequência de estados e eventos. Verifique a condição de saída no código e confirme se checkpoint contém evidência, orçamento e versão do estado.

## Condução

Use Learn → Explore → Predict → Build → Evaluate → Reflect. Para este módulo, centre a conversa em: Um agente iterativo pode ser modelado como estado + entrada + transição + evento de saída. O loop repete enquanto uma condição observável permitir; sem limite de passos, orçamento e condição terminal, ciclos consomem recursos indefinidamente. Grafos de execução tornam ramificações e checkpoints explícitos; estados tipados facilitam validação, mas aumentam cu…

## Evidência e avaliação

Avalie estado explícito, transições completas, terminais distintos, limites testáveis, recuperação, rastro interpretável e justificativa para loop versus grafo.

## Perguntas e transferência

Quais estados e transições levam à abstenção?
O que precisa estar no checkpoint para retomar sem repetir efeitos?
Como o limite de passos interage com retries?
Qual evento do rastro diferencia retry de replanejamento?

Proponha o desafio de transferência em EXERCISES.md após discutir o caso principal. Verifique no código, fixture ou fonte primária qualquer afirmação que mude a interpretação do experimento.

Use as notas para o tutor para orientar previsão, prática e reflexão. [Trilha de reward hacking](../../docs/REWARD_HACKING_LEARNING.pt-BR.md#notas-para-o-tutor)
