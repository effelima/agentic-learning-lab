# Atividades — recuperação de conhecimento

Siga o ciclo comum do tutor Learn → Explore → Predict → Build → Evaluate → Reflect. Declare hipótese e `k` antes de executar; mantenha consulta, corpus e rótulos fixos durante uma comparação.

## Trilha iniciante

1. Calcule à mão o cosseno entre `[1,0]` e `[1,0]`, `[0,1]`, `[1,1]`. Explique por que `0.707` não significa “70,7% relevante”.
2. Na fixture `practice-v2`, escolha uma consulta e anote a ordem prevista em original-order e lexical. Com embeddings instalados, inclua semantic e hybrid. Compare IDs, rótulos e métrica para o mesmo `k`.
3. Reconheça antes do experimento qual caso contém código/identificador exato e qual usa paráfrase. Investigue se o ranking confirmou a previsão.

## Trilha profissional de produto

Escolha um caso (política de suporte, busca de catálogo ou artigos de ajuda). Defina limite de latência, limite de contexto e impacto relativo de omitir evidência ou incluir ruído. Compare P@k, R@k, MRR e custos frios/quentes por classe de consulta. Recomende uma estratégia, explicite o trade-off e descreva um contraexemplo que poderia invalidar a escolha.

## Trilha de engenharia

Varie `semantic_candidates`, `lexical_candidates`, `rrf_k`, pesos e `top-k`, um fator por vez. Investigue identificadores, stopwords, paráfrases, contradição e documentos semanticamente próximos sem resposta. Se estender o contrato de estratégia, mantenha a extensão explícita e registre sua versão/configuração. Separe tempo de carregamento do modelo, indexação, retrieval por consulta e geração (esta última não está implementada).

## Desafio de transferência

Crie uma fixture pequena de domínio independente e rotule-a antes de executar estratégias. Inclua uma paráfrase, um identificador exato, um negativo tematicamente semelhante, informação contraditória ou obsoleta e uma consulta sem resposta. Justifique os rótulos. Compare dois valores de `k`, explique pelo menos uma vitória lexical e uma falha do método recomendado. Não reutilize a fixture de transferência pública para ajustar parâmetros e alegar teste independente.

## Dicas progressivas e execução

Compare todas as estratégias no mesmo conjunto:

```sh
agentic-lab compare --fixture practice-v2 \
  --strategies original-order lexical semantic hybrid \
  --strategy-config 'semantic={"candidate_count":10}' \
  --strategy-config 'hybrid={"lexical_candidates":10,"semantic_candidates":10,"rrf_k":60}' \
  --top-k 3 --format human
```

Para variar `k`, repita o comando com outro valor. Exporte JSON com `--output .lab/practice-k3.json` para comparar resultados por consulta.

1. Primeiro compare IDs e posições com os mesmos rótulos.
2. Depois calcule o primeiro relevante, Precision@k e Recall@k; não atribua recall/MRR a consultas não respondíveis.
3. Por fim examine hashes/configuração, cache frio/quente, latência e tamanho do índice.

Para a busca semântica, instale o extra opcional e autorize o download separadamente: `python -m pip install -e '.[semantic]'`, depois `agentic-lab download-model --confirm-download`. Sem modelo em cache, `semantic` e `hybrid` falham com instrução clara; `original-order` e `lexical` continuam disponíveis.

## Reflexão

Qual hipótese mudou? Qual consulta foi o contraexemplo mais informativo? Uma falha veio da geração de candidatos, da rotulagem ou da métrica? O que a execução não permite concluir sobre a resposta final ou sobre usuários reais?
