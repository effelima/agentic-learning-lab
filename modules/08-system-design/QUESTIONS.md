# Design de sistemas de IA — revisão

Qual requisito pode ser testado automaticamente e qual exige julgamento?
Que falha leva a abstenção segura?
Onde há dados não confiáveis e efeitos irreversíveis?
Qual consequência de ADR deve ser monitorada após lançamento?

## Equívocos a corrigir

1. “Modelo é a arquitetura”: qualidade do sistema inclui dados, harness, interface, operação e recuperação.
2. “Fallback sempre mantém serviço”: fallback inseguro pode violar requisitos; abstenção é degradação válida.
3. “P95 substitui confiabilidade”: caudas não revelam correção, privacidade nem erros críticos.
4. “Threat model é checklist genérico”: ameaças dependem de ativos, atores, fluxo e fronteira concretos.
