# Avaliação de agentes — teoria

## Mecanismos

Uma avaliação começa por tarefa, população de casos, referência e critério de sucesso. Baselines simples revelam se uma mudança acrescenta valor. Métrica agregada pode esconder caudas e subgrupos; reporte denominador, intervalo/variância quando houver amostra adequada e resultados por caso. Rubricas descrevem critérios observáveis; julgadores de modelo precisam calibração, exemplos, cegamento e análise de desacordo. Trajetórias expõem ferramentas, passos e falhas que resposta final não mostra. Contaminação ocorre quando o sistema conhece labels ou casos de teste; separar arquivos não basta se exemplos foram memorizados. Métricas semânticas e de execução medem aspectos diferentes.

## Exemplo trabalhado

Em quatro tarefas, um agente termina três corretamente e falha em uma ação irreversível. A taxa 75% não informa gravidade nem trajetória. Separe sucesso de tarefa, segurança da ação, custo e abstenção; publique cada caso e a regra de agregação.

## Trade-offs e limites

Métrica automática é reproduzível, mas estreita; rubrica humana é rica, mas custosa e variável; juiz LLM escala, mas pode favorecer estilo, posição ou sua própria família. Use comparação cega, ordem aleatória, controles e adjudicação. Dataset público serve para aprendizado, não benchmark cego.

## Equívocos comuns

1. “Média alta implica confiabilidade”: poucos casos graves podem ficar ocultos; inspecione distribuição e falhas.
2. “LLM juiz é objetivo”: instruções e vieses do juiz afetam rótulos; valide contra humanos/controles.
3. “Resposta correta prova processo seguro”: trajetória pode conter ação indevida antes da resposta.
4. “Divisão por arquivo evita vazamento”: duplicatas e conhecimento prévio atravessam splits.

## Referências primárias

Primary sources: OpenAI Evals, “Components of an eval”, https://platform.openai.com/docs/guides/evals ; Zheng et al., Judging LLM-as-a-Judge, §§3–4, https://arxiv.org/abs/2306.05685 ; Liang et al., HELM, §§2–3, https://arxiv.org/abs/2211.09110
