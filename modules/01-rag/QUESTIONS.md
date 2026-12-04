# Perguntas de revisão — recuperação

1. Em qual etapa retrieval termina e geração começa? Dê um exemplo de falha de cada tipo.
2. Como tokenização, frequência do termo e comprimento do documento afetam uma ordenação BM25?
3. Calcule cosseno entre `[1,0]` e `[1,1]`. Por que o resultado não é uma probabilidade?
4. Um documento obsoleto pode estar mais próximo semanticamente da consulta que uma política atual? O que deve ser verificado além do vetor?
5. Calcule Precision@2, Recall@2 e MRR para resultados `[d2,d1]` e relevantes `{d1,d3}`. Quais são os denominadores?
6. Uma consulta sem resposta retorna três documentos. Quais métricas de relevância são indefinidas e que decisão de produto adicional precisa ser avaliada?
7. Como o RRF calcula o escore de um documento classificado em primeiro no ranking lexical e terceiro no semântico, com `c=60` e pesos iguais? O que acontece com um documento fora de ambas as listas candidatas?
8. Em que situação uma busca lexical deve superar a semântica? E uma estratégia híbrida pode ser pior que ambas as listas de entrada? Por quê?
9. O que uma melhora de recall@k não demonstra sobre respostas geradas, citações ou segurança?
10. Que custos e condições separam a primeira execução fria de outra com vetores de documentos em cache?

## Equívocos a corrigir

- “Cosseno alto prova relevância”: verifique trecho, rótulo, atualização e contexto.
- “Embedding entende a intenção”: ele compara representações aprendidas; não expõe raciocínio ou garantia factual.
- “RRF combina os escores originais”: combina posições e depende dos candidatos recebidos.
- “Recall mede resposta correta”: retrieval e geração têm alvos de avaliação distintos.
- “Mais contexto sempre ajuda”: candidatos adicionais podem introduzir ruído e custo.
