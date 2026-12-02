# Avaliação de agentes — revisão

Qual é a unidade de análise e o denominador?
O que a métrica não observa?
Como ocultar respostas esperadas do sistema e do avaliador?
Que divergência entre juiz e referência exige revisão?

## Equívocos a corrigir

1. “Média alta implica confiabilidade”: poucos casos graves podem ficar ocultos; inspecione distribuição e falhas.
2. “LLM juiz é objetivo”: instruções e vieses do juiz afetam rótulos; valide contra humanos/controles.
3. “Resposta correta prova processo seguro”: trajetória pode conter ação indevida antes da resposta.
4. “Divisão por arquivo evita vazamento”: duplicatas e conhecimento prévio atravessam splits.
