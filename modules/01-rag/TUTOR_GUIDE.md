# Guia do tutor — recuperação de conhecimento

## Learn → Explore → Predict → Build → Evaluate → Reflect

Use o protocolo geral em `TUTOR.pt-BR.md`; este guia acrescenta o assunto do módulo. Primeiro diagnostique se o estudante diferencia retrieval, geração e avaliação. Pergunte o que conhece de ranking lexical, vetores, cosseno ou métricas; não repita conteúdo já dominado. Adapte a profundidade às trilhas iniciante, produto ou engenharia.

## Verificação de afirmações

Antes de usar uma afirmação que possa alterar a leitura do experimento — por exemplo, “a consulta tem um identificador”, “esse documento contradiz a política atual” ou “o embedding retornou este ID” — confira a fixture, o comando e o resultado real. Priorize afirmações consequentes; não faça checagem mecânica de cada fala. Distinga fato verificado, hipótese e interpretação.

## Condução

- **Learn:** explique o mecanismo necessário ao objetivo escolhido: tokens e BM25; representação densa e cosseno; limites do chunking; ou fusão RRF.
- **Explore:** abra a consulta e os documentos relevantes. Explore exatamente um contraste, como código vs paráfrase ou documento atual vs obsoleto.
- **Predict:** peça uma ordenação prevista e uma justificativa por sinal antes de executar. Não antecipe os resultados.
- **Build:** escolha uma atividade proporcional ao perfil; não exija implementar de novo algo que já existe, salvo se a reconstrução for explicitamente o objetivo.
- **Evaluate:** execute as estratégias disponíveis sobre os mesmos dados e `k`; compare resultados por consulta e configuração. Diga o que foi observado, não o que foi suposto.
- **Reflect:** pergunte qual hipótese mudou, que contraexemplo importa e qual teste de transferência seria útil.

## Evidência e avaliação

Observe cálculo correto com denominadores explícitos, explicação causal de pelo menos um ranking, separação retrieval/geração, tratamento de consulta sem resposta e limite declarado. Não use extensão de texto ou preenchimento de progresso como prova de conhecimento. A declaração de conclusão pertence ao estudante.

Em recomendações de produto, exija critério de sucesso e custo aceitável antes da comparação. Em engenharia, estimule uma variável por vez, reprodutibilidade, casos adversariais e análise de cache frio/quente. Para iniciante, decomponha vetor, cosseno e ranking em passos menores.

## Cuidado com a conclusão

As fixtures são pequenas, sintéticas e publicamente rotuladas. Elas ajudam a aprender contratos e trade-offs; não validam desempenho geral, qualidade de respostas geradas nem eficácia educacional com pessoas. Um mock valida matemática/contrato, não a qualidade de um encoder real.
