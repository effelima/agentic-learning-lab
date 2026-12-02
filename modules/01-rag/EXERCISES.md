# RAG e recuperação de conhecimento — atividades

## Núcleo e trilhas

Iniciante: execute original-order e lexical na mesma fixture e conte IDs relevantes. Produto: escolha k sob orçamento de contexto e explique o custo de falsos positivos. Engenheiro: implemente variante de tokenização, mantenha dataset fixo e compare por consulta. Desafio de transferência: crie consulta parafraseada e consulta sem resposta; declare rótulos e hipótese antes de rodar.

## Desafio de transferência

Iniciante: execute original-order e lexical na mesma fixture e conte IDs relevantes. Produto: escolha k sob orçamento de contexto e explique o custo de falsos positivos. Engenheiro: implemente variante de tokenização, mantenha dataset fixo e compare por consulta. Desafio de transferência: crie consulta parafraseada e consulta sem resposta; declare rótulos e hipótese antes de rodar.

Registre previsão, procedimento, observações e limitações. Não trate fixture pública como benchmark cego.

## Dicas progressivas

1. Compare primeiro os mesmos IDs de consulta e documento.
2. Calcule a posição do primeiro rótulo relevante e depois precision/recall no mesmo k.
3. Verifique tokenizer, candidatos e saída por consulta antes de concluir sobre geração.
