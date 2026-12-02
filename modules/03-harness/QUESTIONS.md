# Engenharia de Harness — revisão

Em que ponto o orçamento é decrementado para evitar concorrência?
Como distinguir timeout antes e depois do side effect?
Qual entrada deve ser rejeitada antes da ferramenta?
O que o mock não permite concluir sobre isolamento?

## Equívocos a corrigir

1. “O prompt é controle de acesso”: instruções podem ser ignoradas; autorização deve ser checada na ferramenta.
2. “Retry é seguro”: timeout não diz se o efeito ocorreu; use idempotência ou reconciliação.
3. “Schema válido significa ação autorizada”: validade estrutural não substitui autorização e política.
4. “Mock comprova segurança real”: só valida as falhas e limites explicitamente simulados.
