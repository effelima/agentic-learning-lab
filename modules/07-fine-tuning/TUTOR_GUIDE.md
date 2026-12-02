# Ajuste fino — guia do tutor

## Diagnóstico

Comece pela alteração desejada e pela alternativa sem treino. Verifique split e duplicatas no código/dataset antes de interpretar qualquer número de avaliação.

## Condução

Use Learn → Explore → Predict → Build → Evaluate → Reflect. Para este módulo, centre a conversa em: Supervised fine-tuning (SFT) otimiza o modelo para exemplos entrada→saída; qualidade e cobertura dos rótulos delimitam comportamento aprendido. LoRA congela pesos-base e treina matrizes de baixa ordem; QLoRA combina adaptadores com quantização do modelo-base para reduzir memória, sem eliminar custos de treino e avaliação. DPO ajusta preferências relativas us…

## Evidência e avaliação

Avalie objetivo de adaptação, adequação do método, integridade dos splits, deduplicação, teste intocado, custo, esquecimento, limitações de evidência e ausência de alegação a partir de mock.

## Perguntas e transferência

Qual mudança de comportamento requer pesos em vez de contexto recuperado?
Como evitar que grupos semelhantes atravessem splits?
Que tarefas antigas detectariam esquecimento?
Quais custos permanecem em QLoRA?

Proponha o desafio de transferência em EXERCISES.md após discutir o caso principal. Verifique no código, fixture ou fonte primária qualquer afirmação que mude a interpretação do experimento.
