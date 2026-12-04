# RAG e recuperação de conhecimento

## Objetivos e pré-requisitos

Ao final, você deverá comparar ranking lexical, vetorial e híbrido; explicar o que cada métrica de retrieval mede; identificar um falso positivo semântico; e recomendar uma estratégia com base em evidência e restrições. Pré-requisitos: Python básico, listas/dicionários e familiaridade com busca textual. Se BM25 ou vetores forem novos, comece pelos exemplos abaixo.

## Learn — mecanismos

RAG separa a recuperação de trechos da geração da resposta. O retriever recebe uma consulta e ordena documentos; um gerador pode depois usar esses documentos. Uma falha no conjunto recuperado é diferente de uma resposta inventada a partir de evidência correta. Esta implementação executa somente retrieval e avaliação: ela não gera respostas.

**Busca lexical.** O SQLite FTS5 tokeniza os textos e indexa termos. A estratégia existente constrói uma consulta OR com os tokens da pergunta e usa BM25 para ordenar documentos que contêm pelo menos um termo correspondente. BM25 soma contribuições dos termos, reduz o peso de termos comuns e normaliza parcialmente por comprimento do documento. Seu escore é útil para ordenação, mas não é probabilidade calibrada. O tokenizer e a consulta OR afetam acentos, pontuação, palavras frequentes e identificadores.

**Embeddings e busca vetorial.** Um encoder neural transforma texto em uma sequência de números (vetor). Durante o treino, textos relacionados são aproximados em um espaço compartilhado; a inferência aplica os pesos aprendidos sem alterar o modelo. O modelo deste laboratório é multilingual, portanto consultas e documentos em português ou inglês podem ser comparados sem prefixos de idioma. O vetor não é uma explicação nem uma etiqueta de relevância. O código calcula similaridade de cosseno: `dot(q, d) / (norm(q) * norm(d))`. O cosseno mede orientação, ignorando a magnitude; valores altos indicam proximidade segundo aquele encoder, não verdade factual.

**Indexação e chunking.** O laboratório codifica cada documento da fixture e guarda vetores localmente. O cache é identificado pelo modelo, versão da biblioteca, dimensão e conteúdo ordenado do corpus; trocar qualquer um invalida o índice. Um corpus real costuma ser dividido em chunks antes da indexação. Chunks muito curtos separam evidência do contexto; chunks grandes misturam tópicos, aumentam tokens e podem esconder correspondências. Alterar chunking exige novos rótulos porque a unidade avaliada mudou.

**Fusão.** A estratégia híbrida combina posições, não os escores incompatíveis de BM25 e cosseno. Para cada documento, o Reciprocal Rank Fusion (RRF) soma `peso / (c + posição)` em cada ranking; o padrão `c=60` suaviza diferenças entre posições. Um documento bem colocado em ambas as listas ganha apoio. Documentos ausentes em uma lista não recebem contribuição dela. Pesos e quantidade de candidatos são configuráveis. RRF não sabe se um resultado é relevante; pode promover duas listas correlacionadas e perder um resultado excluído pelos limites de candidatos.

**Reranking.** Um cross-encoder lê consulta e candidato juntos e recalcula sua compatibilidade. Ele pode reordenar candidatos, mas não recuperar o documento excluído nas etapas anteriores; exige mais inferências. Não faz parte deste laboratório.

## Explore e exemplo trabalhado

Considere a consulta “Como cancelar uma compra?” e os documentos: (A) “Para encerrar o pedido, escolha Cancelar”; (B) “Compras acima de R$ 500 precisam de aprovação”; (C) “Pedido 8F21: cancelamento confirmado”. Busca lexical pode localizar C por `cancelamento`, mas não necessariamente A se o tokenizer/palavra diferir. Um encoder pode aproximar “cancelar” de “encerrar”; ainda pode colocar B alto por compartilhar “compra”. Um identificador como `8F21` favorece busca lexical. Primeiro registre IDs, rótulos e posições; só então interprete.

As métricas existentes são calculadas sobre rótulos de documentos: Precision@k divide os relevantes no top-k por k; Recall@k divide esses relevantes pelo total rotulado; MRR usa a posição do primeiro relevante. Elas avaliam retrieval, não a correção, completude ou fidelidade de uma resposta gerada. Para consulta sem resposta, recall e MRR são indefinidos e ficam `null`; examine separadamente se retrieval retornou algo e se o sistema deveria abster-se.

## Trade-offs e limites

| Método | Indício de vantagem | Custo e limite |
| --- | --- | --- |
| Ordem original | Controle simples para detectar se a fixture favorece a ordem | Não consulta o texto |
| Lexical/BM25 | Nomes, códigos, termos raros e correspondência explícita | Paráfrases sem tokens compartilhados podem sumir |
| Semântico | Paráfrases e vocabulário equivalente | Falsos positivos temáticos; modelo, memória, índice e latência adicionais |
| Híbrido/RRF | Complementaridade entre sinais lexicais e vetoriais | Mais componentes e configuração; RRF não corrige listas ruins |

`top-k` maior tende a aumentar cobertura e também o volume de candidatos irrelevantes. O modelo multilingual MiniLM usado pelo adaptador FastEmbed tem 384 dimensões e licença Apache-2.0; o catálogo FastEmbed lista o artefato ONNX quantizado em cerca de 0,22 GB. FastEmbed usa ONNX Runtime e funciona em CPU. Isso reduz dependências em comparação com Sentence Transformers + PyTorch; não significa consumo de memória nulo. O primeiro uso exige download explícito e armazenamento local. Resultados, velocidade e qualidade dependem do hardware, modelo, corpus e consulta; não existe vencedor universal.

## Equívocos específicos

1. **“Cosseno alto significa que o documento responde à pergunta.”** Cosseno só compara vetores segundo o espaço treinado; documentos do mesmo tema, contraditórios ou obsoletos podem ser próximos. Confira o trecho e o rótulo.
2. **“Busca semântica substitui BM25.”** Códigos, nomes raros, versões e números podem ser sinais lexicais decisivos. Compare por classe de consulta, não apenas média.
3. **“RRF tira a média dos escores.”** RRF soma contribuição baseada na posição. A escala original de cada retriever não participa; um resultado fora do limite de candidatos não pode ser recuperado pela fusão.
4. **“Recall de retrieval mede qualidade de resposta RAG.”** Recall mede cobertura dos documentos rotulados; não avalia geração, uso de evidência, citações ou abstenção correta.
5. **“Mais documentos no top-k sempre melhora.”** Pode recuperar evidência adicional e também aumentar ruído, contexto e custo da etapa seguinte.

## Avaliação

Antes de comparar, fixe dataset e hashes, `k`, IDs relevantes, modelo e configuração. Declare a hipótese e o custo aceitável. Observe resultados por consulta, P@k, R@k, MRR, abstenção, latência de recuperação, tempo de indexação e tamanho do índice. Separe execução fria (sem vetor em cache) da quente. Investigue contraexemplos e trate dados sem resposta separadamente. Não ajuste parâmetros usando a fixture de transferência e depois apresente-a como teste independente.

Critérios: (a) previsão falsificável; (b) cálculo correto com denominador; (c) explicação do ranking e de uma falha; (d) distinção retrieval/geração; (e) recomendação ligada a requisitos e custo; (f) limitação e contraexemplo documentados.

### O que a comparação local mostrou

No `practice-v2`, em `k=3`, semantic e hybrid alcançaram MRR 0.917, acima de lexical (0.722); hybrid recuperou um pouco mais de relevantes (Recall@3 0.889 contra 0.861). Isso não se repetiu como vitória universal: no `transfer-v2`, semantic teve MRR 0.750, hybrid 0.667 e lexical 0.500; no `historical-v1`, as estratégias query-aware empataram nas métricas agregadas. No caso de política de reembolso, todos colocaram o documento obsoleto em primeiro lugar. Similaridade e fusão não inferem atualidade nem resolvem contradições.

No caso “estender a data de devolução”, a ordem original venceu por acaso da posição da fixture; semantic confundiu extensão com atraso e RRF colocou o relevante em terceiro. Na consulta sobre telefone de suporte, semantic e hybrid encontraram o registro de evidência negativa, enquanto lexical não retornou documentos. Porém, nas três consultas sem resposta do `practice-v2`, semantic e hybrid retornaram candidatos em todas; proximidade vetorial não é uma regra de abstenção. Os resultados completos, incluindo `k=1,3,5`, casos individuais, latência e cache frio/quente, estão em [`docs/SEMANTIC_RETRIEVAL_RESULTS.md`](../../docs/SEMANTIC_RETRIEVAL_RESULTS.md).

O experimento usou FastEmbed 0.8.0 e a revisão `faf4aa4225822f3bc6376869cb1164e8e3feedd0` do export ONNX multilíngue. FastEmbed registrou a mudança de pooling para mean pooling; revisão e versão fazem parte da proveniência porque mudanças do encoder alteram os vetores. A medição quente reduziu o tempo de indexação de centenas de milissegundos para cerca de 1–3 ms neste host, mas não eliminou carregamento do modelo ou inferência da consulta. Não generalize essas latências para outro hardware ou corpus.

## Referências primárias

- SQLite FTS5, §4.3 “Tokenizers” e §5.1.1 “The bm25() function”: https://www.sqlite.org/fts5.html
- Robertson & Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond”, §§2–3: https://doi.org/10.1561/1500000019
- Sentence Transformers, modelos multilíngues e idiomas suportados: https://sbert.net/docs/sentence_transformer/pretrained_models.html
- FastEmbed, modelos suportados (dimensão, licença e tamanho declarado): https://qdrant.github.io/fastembed/examples/Supported_Models/
- FastEmbed, API `TextEmbedding` e opções CPU/cache/local_files_only: https://github.com/qdrant/fastembed/blob/main/fastembed/text/text_embedding.py
- Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, §§2–3: https://arxiv.org/abs/2005.11401
- Cormack, Clarke & Buettcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods”: https://doi.org/10.1145/1571941.1572114

O texto é uma síntese educacional do projeto, não revisão por especialista humano. Verifique nas fontes a afirmação usada no seu experimento.
