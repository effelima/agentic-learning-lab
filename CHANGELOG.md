# Changelog

## v0.4.0-alpha

- Preserves the published deterministic A/B/C/D experiment, fixtures, results and baselines.
- Adds agent-native task cards and offline evaluation using a learner's own coding agent; reports are explicitly educational demonstrations when executor isolation cannot be enforced.
- Adds an optional standard-library OpenAI-compatible adapter for local or external `/chat/completions` endpoints, preserving the provider-neutral adapter contract.
- Adds repeated-trial counterbalancing, adapter invocation and provider-call/retry distinction, and token, latency, cost, and cost-per-correct-completion instrumentation where observed.
- Keeps deterministic, agent-native and connected-model reports separate; updates tutor guidance and bilingual activities without adding a curriculum module.
- Corrects retry counting and reserves preflight budget for all attempts; any failed attempt with unknown consumption reports null cost/tokens and halts further calls.
- Rejects HTTP redirects for credential-bearing generation and model discovery; preserves tool-call IDs and tool-role messages across turns.
- Regression tests use synthetic data and mocked HTTP only. No local model or paid/provider trial was run; these tests validate protocol and accounting behavior, not model quality.

### v0.4.0-alpha (PT-BR)

- Preserva o experimento determinístico A/B/C/D, fixtures, resultados e baselines publicados.
- Acrescenta cartões agent-native e avaliação offline com agente de programação do estudante; os relatórios são demonstrações educacionais quando não é possível impor isolamento do executor.
- Acrescenta adaptador opcional OpenAI-compatible em biblioteca padrão para endpoints locais ou externos `/chat/completions`, preservando o contrato provider-neutral.
- Acrescenta contrabalanceamento de ensaios repetidos, distinção entre invocações do adaptador e chamadas/retries do provedor, além de tokens, latência, custo e custo por conclusão correta quando observáveis.
- Mantém relatórios determinísticos, agent-native e connected separados; atualiza tutor e exercícios bilíngues sem adicionar módulo curricular.
- Corrige a contagem de retries e reserva no preflight o orçamento para todas as tentativas; falha com consumo desconhecido registra custo/tokens como `null` e interrompe chamadas seguintes.
- Recusa redirecionamentos HTTP em geração com credenciais e descoberta de modelos; preserva IDs de tool calls e mensagens de ferramenta entre turnos.
- Regressões usam dados sintéticos e HTTP simulado. Nenhum modelo local ou serviço pago foi executado; esses testes validam protocolo e contabilização, não a qualidade do modelo.

## Post-release onboarding improvements (after v0.4.0-alpha)

- Clarifies that v0.4.0-alpha is published, aligns the English quickstart language flag with its learning path, and labels the initial comparison as an installation smoke check.
- Makes the Python/command-line requirement explicit for non-programmers, documents partial agent-native protocol practice and compact human output, and adds a direct feedback route.
- Includes both experimental-modality guides in installed wheels and relaxes PR validation wording for documentation-only changes.

### Melhorias de onboarding posteriores à v0.4.0-alpha

- Identifica a v0.4.0-alpha como publicada, alinha a opção de idioma do quickstart em inglês e explica que a comparação inicial só verifica a instalação.
- Explicita os requisitos de Python/linha de comando para quem não programa, documenta uma prática parcial do protocolo agent-native e a saída human resumida, além de incluir um caminho direto para feedback.
- Inclui os dois guias de modalidades experimentais no wheel instalado e flexibiliza a validação de PRs somente documentais.

## v0.3.0-alpha

- Added opt-in local multilingual embeddings with FastEmbed, cosine similarity and persistent corpus/model/config-keyed vector cache.
- Added hybrid lexical/semantic retrieval with configurable Reciprocal Rank Fusion and four-strategy experiment comparisons.
- Recorded real-model results, provenance, cold/warm indexing and retrieval costs, per-query trade-offs and offline validation.
- Expanded the bilingual RAG lesson with observed semantic and hybrid failures and limitations.
- Basic installation remains dependency-free; model download remains an explicit command.

## v0.2.0-alpha

- Reworked package resource installation, local progress schema, retrieval evaluation semantics and explicit strategy extensions.
- Added synthetic v2 practice/transfer retrieval fixtures and minimal module challenge fixtures.
- Expanded the eight-module curriculum, tutor guides, English learning paths and contribution materials.
- This is an experimental release candidate. It has not been independently evaluated by students or across coding-agent providers.

## v0.1.0-alpha

- Initial public alpha: eight-module curriculum and deterministic retrieval reference laboratory with original-order and SQLite FTS5 lexical strategies.
- See the public v0.1.0-alpha release notes for the exact historical snapshot.
