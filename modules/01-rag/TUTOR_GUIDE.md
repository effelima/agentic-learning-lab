# RAG e recuperação de conhecimento — guia do tutor

## Diagnóstico

Antes de começar, peça ao estudante que diferencie recuperação, geração e avaliação; use uma consulta e o código real para identificar se a lacuna está nos candidatos, nos rótulos ou na resposta.

## Condução

Use Learn → Explore → Predict → Build → Evaluate → Reflect. Para este módulo, centre a conversa em: Em um fluxo RAG, a busca transforma uma pergunta em candidatos de contexto; a geração só ocorre depois. A tokenização decide quais unidades lexicais se sobrepõem. O baseline deste repositório usa SQLite FTS5: o tokenizer padrão produz termos e BM25 ordena documentos; a implementação não faz embeddings nem geração. Embeddings representam texto em vetores e po…

## Evidência e avaliação

Avalie: previsão refutável; cálculo correto e denominador explícito; separação retrieval/geração; interpretação de erro por consulta; escolha justificada de abstenção; limite declarado da fixture pública.

## Perguntas e transferência

Qual diferença observável separa falha de retrieval de falha de geração?
Como um tokenizer muda uma consulta com acentos ou stopwords?
Calcule precision@2, recall@2 e MRR manualmente para IDs recuperados [d2,d1] e rótulos {d1,d3}.
Quando o sistema deve abster-se, e qual métrica mede essa decisão?

Proponha o desafio de transferência em EXERCISES.md após discutir o caso principal. Verifique no código, fixture ou fonte primária qualquer afirmação que mude a interpretação do experimento.
