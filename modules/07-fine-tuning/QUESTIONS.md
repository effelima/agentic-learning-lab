# Ajuste fino — revisão

Qual mudança de comportamento requer pesos em vez de contexto recuperado?
Como evitar que grupos semelhantes atravessem splits?
Que tarefas antigas detectariam esquecimento?
Quais custos permanecem em QLoRA?

## Equívocos a corrigir

1. “LoRA treina o modelo inteiro”: tipicamente treina adaptadores e mantém base congelada; confira configuração real.
2. “QLoRA é grátis porque usa menos VRAM”: continua exigindo computação, dados e avaliação.
3. “DPO remove viés”: otimiza preferências observadas, inclusive inconsistentes.
4. “Boa validação prova generalização”: duplicatas e split inadequado contaminam validação.
