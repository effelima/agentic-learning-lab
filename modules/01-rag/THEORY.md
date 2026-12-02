# RAG e recuperação de conhecimento

Recuperação seletiva de evidências para condicionar a geração. Diferencie busca lexical (BM25), semântica (embeddings), híbrida e reranking. Chunking, filtros e orçamento de contexto afetam recall e precisão. RAG não altera pesos do modelo.

## Objetivo

Conseguir explicar o conceito, justificar trade-offs e validar uma implementação mínima. Consulte [referências](REFERENCES.md) e depois faça os [exercícios](EXERCISES.md).

## Avaliação

Recall@k, MRR, tokens de contexto, latência; qualidade/citações se houver gerador. Separe avaliação de retrieval da geração.
