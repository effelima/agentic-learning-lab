# Ajuste fino — teoria

## Mecanismos

Supervised fine-tuning (SFT) otimiza o modelo para exemplos entrada→saída; qualidade e cobertura dos rótulos delimitam comportamento aprendido. LoRA congela pesos-base e treina matrizes de baixa ordem; QLoRA combina adaptadores com quantização do modelo-base para reduzir memória, sem eliminar custos de treino e avaliação. DPO ajusta preferências relativas usando pares escolhidos/rejeitados, não transforma julgamento subjetivo em verdade. Divida dados por origem/grupo temporal, deduplique antes de separar e reserve teste intocado. Vazamento e overfitting podem elevar treino/validação sem generalizar; avalie regressão em tarefas antigas. RAG é alternativa quando conhecimento muda frequentemente e precisa de proveniência; prompt/harness podem ser melhores para regras executáveis.

## Exemplo trabalhado

Se exemplos quase duplicados aparecem em treino e teste, um classificador de intenção pode memorizar frases. Agrupe por template/entidade antes do split. Compare baseline sem treino, SFT conceitual e uma regra/harness, medindo erro por classe e regressão; não é necessário GPU para auditar a divisão.

## Trade-offs e limites

SFT exige demonstrações; LoRA reduz parâmetros treináveis, mas ainda depende de base, dados e compute; QLoRA diminui memória com trade-offs de quantização; DPO exige preferências consistentes. RAG mantém fonte atualizável e custo em inferência; ajuste pode compactar comportamento, porém dificulta atribuição e atualização de fatos.

## Equívocos comuns

1. “LoRA treina o modelo inteiro”: tipicamente treina adaptadores e mantém base congelada; confira configuração real.
2. “QLoRA é grátis porque usa menos VRAM”: continua exigindo computação, dados e avaliação.
3. “DPO remove viés”: otimiza preferências observadas, inclusive inconsistentes.
4. “Boa validação prova generalização”: duplicatas e split inadequado contaminam validação.

## Referências primárias

Primary sources: Ouyang et al., Training language models to follow instructions with human feedback, §3, https://arxiv.org/abs/2203.02155 ; Hu et al., LoRA, §§2–4, https://arxiv.org/abs/2106.09685 ; Dettmers et al., QLoRA, §§3–4, https://arxiv.org/abs/2305.14314 ; Rafailov et al., DPO, §§3–4, https://arxiv.org/abs/2305.18290
