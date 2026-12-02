# RAG e recuperação de conhecimento — revisão

Qual diferença observável separa falha de retrieval de falha de geração?
Como um tokenizer muda uma consulta com acentos ou stopwords?
Calcule precision@2, recall@2 e MRR manualmente para IDs recuperados [d2,d1] e rótulos {d1,d3}.
Quando o sistema deve abster-se, e qual métrica mede essa decisão?

## Equívocos a corrigir

1. “RAG é só busca vetorial”: RAG é um pipeline; retrieval pode ser lexical, vetorial ou híbrido e a geração é outra etapa.
2. “Recall alto prova boa resposta”: mede recuperação dos itens rotulados, não síntese nem fidelidade.
3. “Mais chunks sempre ajudam”: aumenta candidatos e ruído; custo e contexto também crescem.
4. “BM25 é probabilidade de relevância”: é um escore de ranking, não probabilidade calibrada.
