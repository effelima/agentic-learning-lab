# Engenharia de loops e grafos — teoria

## Mecanismos

Um agente iterativo pode ser modelado como estado + entrada + transição + evento de saída. O loop repete enquanto uma condição observável permitir; sem limite de passos, orçamento e condição terminal, ciclos consomem recursos indefinidamente. Grafos de execução tornam ramificações e checkpoints explícitos; estados tipados facilitam validação, mas aumentam custo de desenho. Checkpoint salva estado suficiente para retomar; evento externo em andamento pode exigir reconciliação. Retry repete operação equivalente; replanejamento altera plano. “Evidência insuficiente” deve ser resultado válido e terminal, não uma justificativa para loop infinito.

## Exemplo trabalhado

Estados: buscar → validar → (responder | reformular | abster-se). Ao atingir 4 passos, o controlador salva consulta, candidatos e contador. Se reiniciar, retoma no estado salvo sem repetir uma escrita externa. Um ciclo validar→buscar precisa consumir passo e respeitar orçamento.

## Trade-offs e limites

Loop simples é legível para fluxo linear; grafo explícito atende ramificações e retomada; ambos precisam limites. Checkpoint frequente reduz trabalho perdido, mas adiciona I/O e compatibilidade de schema. A recuperação deve diferenciar estado confirmado de ação externa incerta.

## Equívocos comuns

1. “Condição de parada é apenas resposta final”: timeout, limite, abstenção e cancelamento também são terminais diferentes.
2. “Checkpoint torna tudo exatamente uma vez”: efeitos externos e checkpoint podem divergir; reconciliação/idempotência continua necessária.
3. “Retry resolve qualquer falha”: erros permanentes e evidência ausente não melhoram por repetição.
4. “Grafo impede ciclos”: ciclos explícitos ainda podem não terminar sem limite.

## Referências primárias

Primary sources: LangGraph Persistence, “Threads”, “Checkpoints” and “Durability”, https://docs.langchain.com/oss/python/langgraph/persistence ; Python asyncio, “Timeouts”, https://docs.python.org/3/library/asyncio-task.html#timeouts ; Harel, Statecharts, §2, https://doi.org/10.1016/0167-6423(87)90035-9
