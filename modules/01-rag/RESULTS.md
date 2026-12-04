# Resultados experimentais observados

Uma comparação local com embeddings reais foi executada nos três datasets, com `k=1, 3, 5`, usando os mesmos rótulos e configurações de estratégia. O relatório completo, incluindo todas as métricas, latências frias/quentes, tempo de indexação, tamanho dos caches, proveniência e inspeção por consulta, está em [`docs/SEMANTIC_RETRIEVAL_RESULTS.md`](../../docs/SEMANTIC_RETRIEVAL_RESULTS.md).

Resumo para discussão: em `practice-v2`, para `k=3`, semantic e hybrid tiveram MRR 0.917, contra 0.722 lexical; hybrid teve Recall@3 0.889 contra 0.861 semantic. Em `transfer-v2`, semantic teve MRR 0.750 e hybrid 0.667; lexical teve 0.500. No dataset histórico, as três estratégias query-aware empataram nas métricas agregadas em todos os cortes. Semantic e hybrid retornaram candidatos para as três consultas sem resposta de `practice-v2`, enquanto lexical absteve-se em duas.

Esses resultados são observações em fixtures sintéticas pequenas e públicas. Não são benchmark cego, avaliação de respostas geradas, comparação entre provedores ou evidência de eficácia educacional. A execução quente reutiliza vetores dos documentos, mas ainda carrega o modelo e calcula embedding da consulta. Veja o relatório antes de fazer qualquer recomendação geral.
