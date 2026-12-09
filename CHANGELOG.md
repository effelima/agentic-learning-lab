# Changelog

## v0.4.0-alpha candidate

- Preserves the published deterministic A/B/C/D experiment, fixtures, results and baselines.
- Adds agent-native task cards and offline evaluation using a learner's own coding agent; reports are explicitly educational demonstrations when executor isolation cannot be enforced.
- Adds an optional standard-library OpenAI-compatible adapter for local or external `/chat/completions` endpoints, preserving the provider-neutral adapter contract.
- Adds repeated-trial counterbalancing, adapter invocation and provider-call/retry distinction, and token, latency, cost, and cost-per-correct-completion instrumentation where observed.
- Keeps deterministic, agent-native and connected-model reports separate; updates tutor guidance and bilingual activities without adding a curriculum module.
- Tests use synthetic data and mocked HTTP only. No local model or paid/provider trial was run; publication, real-agent execution, and external CI remain pending.

### v0.4.0-alpha (PT-BR)

- Preserva o experimento determinístico A/B/C/D, fixtures, resultados e baselines publicados.
- Acrescenta cartões agent-native e avaliação offline com agente de programação do estudante; os relatórios são demonstrações educacionais quando não é possível impor isolamento do executor.
- Acrescenta adaptador opcional OpenAI-compatible em biblioteca padrão para endpoints locais ou externos `/chat/completions`, preservando o contrato provider-neutral.
- Acrescenta contrabalanceamento de ensaios repetidos, distinção entre invocações do adaptador e chamadas/retries do provedor, além de tokens, latência, custo e custo por conclusão correta quando observáveis.
- Mantém relatórios determinísticos, agent-native e connected separados; atualiza tutor e exercícios bilíngues sem adicionar módulo curricular.
- Os testes usam dados sintéticos e HTTP simulado. Nenhum modelo local nem provedor pago foi executado; validação com agente real, CI externa e publicação continuam pendentes.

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
