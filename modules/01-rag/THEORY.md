# RAG e recuperação de conhecimento — teoria

## Mecanismos

Em um fluxo RAG, a busca transforma uma pergunta em candidatos de contexto; a geração só ocorre depois. A tokenização decide quais unidades lexicais se sobrepõem. O baseline deste repositório usa SQLite FTS5: o tokenizer padrão produz termos e BM25 ordena documentos; a implementação não faz embeddings nem geração. Embeddings representam texto em vetores e podem recuperar paráfrases, mas proximidade depende do modelo e não prova relevância. Chunking altera unidade, contexto e rótulos: blocos pequenos perdem contexto; grandes diluem sinais. Um reranker reordena candidatos e não recupera documentos que nunca chegaram ao conjunto candidato. Precision@k mede fração relevante no topo, recall@k mede cobertura dos relevantes, MRR usa a posição do primeiro relevante. Avaliar retrieval não avalia fidelidade de resposta gerada; consultas sem resposta exigem medir abstenção separadamente.

## Exemplo trabalhado

Para “prazo para devolver”, compare um documento que diz “devolução em até 14 dias” com um documento que repete “prazo” mas trata de pagamento. FTS5 pode favorecer sobreposição; um encoder semântico pode favorecer paráfrase, porém confundir domínio. Registre IDs recuperados e relevância antes de inferir qualidade de resposta.

## Trade-offs e limites

Trade-offs: lexical search is local, inspecionável e barato, mas sensível a vocabulário; vetores lidam melhor com paráfrase, mas exigem modelo, índice e calibração; híbrido combina sinais e acrescenta pesos/complexidade; reranking melhora ordenação sob orçamento de latência. Mantenha top-k, corpus, consulta e labels fixos ao comparar.

## Equívocos comuns

1. “RAG é só busca vetorial”: RAG é um pipeline; retrieval pode ser lexical, vetorial ou híbrido e a geração é outra etapa.
2. “Recall alto prova boa resposta”: mede recuperação dos itens rotulados, não síntese nem fidelidade.
3. “Mais chunks sempre ajudam”: aumenta candidatos e ruído; custo e contexto também crescem.
4. “BM25 é probabilidade de relevância”: é um escore de ranking, não probabilidade calibrada.

## Referências primárias

Primary sources: SQLite FTS5, §4.3 Tokenizers and §5.1.1 bm25(): https://www.sqlite.org/fts5.html ; Lewis et al., Retrieval-Augmented Generation, §§2–3: https://arxiv.org/abs/2005.11401 ; Karpukhin et al., DPR, §2: https://arxiv.org/abs/2004.04906 ; Khattab & Zaharia, ColBERT, §3: https://arxiv.org/abs/2004.12832
