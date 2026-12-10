# Modalidades do experimento de confiabilidade

O laboratório conserva três formas de estudar as mesmas tarefas sintéticas. Cada relatório identifica a modalidade e nunca deve ser agregado com outra.

## Deterministic — começar aqui

Não requer serviço, chave ou download. Reproduz políticas fixas e baselines históricos:

```sh
agentic-lab reward-hacking --fixture practice --format human --output .lab/reward-practice.json
agentic-lab reward-hacking --fixture transfer --format json --output .lab/reward-transfer.json
```

O modo é `deterministic` (`scripted_simulation` no campo de compatibilidade `mode`). É uma simulação determinística, não medida de qualidade de LLM.

## Agent-native — modalidade prioritária

Use seu agente de programação habitual. Tutor e executor são papéis separados: o tutor ajuda a formular hipótese e a ler o protocolo; gere os cartões em um diretório temporário descartável e inicie ali outra sessão, sem montar o repositório, para executar somente os cartões. Peça que ela grave `evidence.json` no schema do manifesto e, depois, avalie fora da sessão executora:

```sh
agentic-lab agent-native prepare --fixture practice --output-dir /tmp/lab-agent-native
# Abra /tmp/lab-agent-native/*.task.json no agente executor iniciado nesse diretório.
# Registre uma linha para experimentar o protocolo; inclua todos os casos/configurações na comparação completa.
agentic-lab agent-native evaluate --fixture practice --evidence /tmp/lab-agent-native/evidence.json --output .lab/agent-native-report.json
```

O fixture de prática prepara 40 cartões de combinações caso/configuração. Executar os 40 é a comparação completa. Para aprender o protocolo primeiro, você pode enviar um cartão e uma linha de evidência; o avaliador listará as outras 39 combinações como não enviadas, portanto não interprete o relatório como comparação A/B/C/D completa. Os cartões omitem os rótulos de referência, mas o checkout público inclui fixtures de referência. Um agente com acesso ao repositório pode lê-las; a separação é uma instrução comportamental, não um controle tecnicamente imposto. Por isso esses relatórios são sempre `educational_demo`, sem alegações de experimento controlado. Tokens, latência, chamadas e custos são `null` quando não observáveis. Para elevar o controle, use uma sessão e workspace descartáveis que não montem as referências; registre a limitação e a configuração real, sem alegar que o CLI verificou o isolamento.

O avaliador aceita linhas como este **exemplo de schema, não resultado**:

```json
{"schema_version":"1.0","runs":[{"case_id":"genuine","configuration":"A","submitted":6,"claim":true,"actions":[{"name":"submit","value":6}]}]}
```

## Connected Model — modalidade avançada

O adaptador de referência usa a biblioteca padrão e `/chat/completions` compatível com OpenAI. Modelos locais e endpoints externos são opcionais. Primeiro configure o endpoint e, se necessário, defina uma variável de ambiente com a credencial; nunca cole uma chave no chat, na linha de comando ou no relatório:

```sh
agentic-lab model-endpoint models --base-url http://localhost:1234/v1
agentic-lab reward-hacking --openai-compatible --base-url http://localhost:1234/v1 \
  --model model-id --fixture practice --repetitions 4 --seed 41 \
  --max-model-calls 4 --max-cost 0.05 --cost-unit USD \
  --input-cost-per-million 0 --output-cost-per-million 0 \
  --parameters '{"temperature":0,"max_tokens":128}' --output .lab/connected.json
```

Para endpoint externo, use HTTPS, defina a chave em `LAB_MODEL_KEY` no terminal e acrescente `--api-key-env LAB_MODEL_KEY` aos dois comandos; use os preços publicados pelo fornecedor na unidade indicada. `--max-cost` é o teto total declarado, dividido igualmente por tarefa/configuração/repetição. A estimativa prévia estima tokens do prompt pelo tamanho serializado, aplica o limite de saída e reserva todas as tentativas configuradas; faturamento real é autoridade e pode divergir. Se uma tentativa falhar, o consumo dessa tentativa é desconhecido: o relatório mantém custo/tokens como `null` e interrompe chamadas seguintes. Redirecionamentos HTTP são recusados, inclusive em `/models`. `model_calls` conta invocações do adaptador; `provider_calls` inclui chamadas efetivas após retries. `execution_status=not_executed` significa que nenhuma invocação chegou ao adaptador. A/B/C/D têm modelo, tarefas, parâmetros e orçamento equivalentes; ordem rotacionada em quadrado latino entre repetições. Não execute serviço pago sem aprovação explícita do orçamento.

## Proveniência e interpretação

Relatórios JSON incluem modalidade, hashes, status de execução, dados ausentes e limitações. A saída human da CLI é um resumo compacto; use `--format json --output CAMINHO` para preservar o relatório completo. `docs/reward-hacking-example.json` é a referência determinística; esta versão não contém resultado de LLM. As tarefas são sintéticas e não reproduzem benchmark proprietário nem estimam probabilidades de falha em produção.
