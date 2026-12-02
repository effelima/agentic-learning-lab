# Laboratório: RAG e recuperação de conhecimento

Use o corpus sintético em datasets/rag.jsonl. Implemente busca lexical com SQLite FTS5 ou BM25, depois embeddings locais e busca híbrida. Compare top-k e contexto completo com o mesmo gerador (opcional).

## Método

1. Escreva uma hipótese e uma previsão antes de implementar.
2. Implemente o baseline e registre o comando para reproduzi-lo.
3. Modifique uma variável por vez; teste casos de falha.
4. Compare os resultados e registre suas próprias observações localmente com `agentic-lab progress --module <id> --stage reflect --reflection "..."`. O arquivo `.lab/progress.json` é pessoal e ignorado pelo Git.

## Métricas

Recall@k, MRR, tokens de contexto, latência; qualidade/citações se houver gerador. Separe avaliação de retrieval da geração.
