# Engenharia de loops e grafos — revisão

Quais estados e transições levam à abstenção?
O que precisa estar no checkpoint para retomar sem repetir efeitos?
Como o limite de passos interage com retries?
Qual evento do rastro diferencia retry de replanejamento?

## Equívocos a corrigir

1. “Condição de parada é apenas resposta final”: timeout, limite, abstenção e cancelamento também são terminais diferentes.
2. “Checkpoint torna tudo exatamente uma vez”: efeitos externos e checkpoint podem divergir; reconciliação/idempotência continua necessária.
3. “Retry resolve qualquer falha”: erros permanentes e evidência ausente não melhoram por repetição.
4. “Grafo impede ciclos”: ciclos explícitos ainda podem não terminar sem limite.
