# Design de sistemas de IA — teoria

## Mecanismos

Design começa por requisitos mensuráveis e classes de falha, não pela escolha de modelo. Decompõe fluxo em ingestão, recuperação, decisão, ferramenta, persistência e observabilidade, com fronteiras de confiança explícitas. Confiabilidade exige budgets, timeouts, fallback, idempotência e comportamento degradado; segurança cobre dados, instruções não confiáveis, autorização e efeitos. Métricas operacionais incluem latência p50/p95, taxa de erro, custo por tarefa e qualidade por segmento; nenhuma substitui a outra. Um ADR registra contexto, alternativas, decisão e consequências revisáveis. Threat model identifica ativo, ator, fronteira e mitigação testável. Custos devem considerar chamadas, tokens, índice, armazenamento, revisão humana e falhas.

## Exemplo trabalhado

Sistema fictício responde política de reembolso. Requisitos: citar fonte vigente, abster-se se faltar evidência, p95 abaixo de limite declarado e nunca executar reembolso sem confirmação. Fluxo: autenticação → retrieval versionado → resposta citada → confirmação humana → ferramenta idempotente. Falha do índice deve degradar para abstenção, não inventar regra.

## Trade-offs e limites

Modelo maior pode elevar qualidade mas custo/latência; retrieval local melhora controle e atualização, mas exige dados e avaliação; aprovação humana reduz efeitos irreversíveis e aumenta latência; cache economiza custo e arrisca obsolescência. Decisões dependem da criticidade e dos requisitos declarados.

## Equívocos comuns

1. “Modelo é a arquitetura”: qualidade do sistema inclui dados, harness, interface, operação e recuperação.
2. “Fallback sempre mantém serviço”: fallback inseguro pode violar requisitos; abstenção é degradação válida.
3. “P95 substitui confiabilidade”: caudas não revelam correção, privacidade nem erros críticos.
4. “Threat model é checklist genérico”: ameaças dependem de ativos, atores, fluxo e fronteira concretos.

## Referências primárias

Primary sources: NIST AI RMF 1.0, §§5–6 (Govern/Map/Measure/Manage), https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf ; NIST SP 800-218, SSDF practices, https://csrc.nist.gov/pubs/sp/800/218/final ; Google SRE Book, “Service Level Objectives”, https://sre.google/sre-book/service-level-objectives/
