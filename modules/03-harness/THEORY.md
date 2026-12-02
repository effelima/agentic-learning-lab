# Engenharia de Harness — teoria

## Mecanismos

O harness é a fronteira executável que transforma pedidos do agente em operações controladas. Um contrato de ferramenta define esquema de entrada, validação, autorização, timeout, limite de chamadas e forma de erro; texto do prompt não impõe esses controles. Orçamento deve ser consumido atomicamente antes do efeito. Idempotência associa chave estável a resultado para que retry após timeout não duplique uma ação; isso não equivale a “tentar de novo sempre”. Isolamento limita arquivos, rede e permissões. Falhas controladas devem revelar se o harness diferencia timeout antes e depois do efeito, erro transitório e erro permanente.

## Exemplo trabalhado

Uma ferramenta “reservar sala” valida data e capacidade, verifica autorização, grava uma chave idempotente e responde com o mesmo resultado em repetição. Se o cliente recebe timeout depois da gravação, repetir sem chave cria duas reservas; repetir com chave consulta o resultado existente.

## Trade-offs e limites

Validação estrita rejeita entradas malformadas cedo, mas pode exigir evolução de schema; retries recuperam transientes, porém ampliam carga e efeitos duplicados se não idempotentes; isolamento reduz impacto, com custo operacional. Registre orçamento, entrada validada, resultado e falha sem guardar segredos.

## Equívocos comuns

1. “O prompt é controle de acesso”: instruções podem ser ignoradas; autorização deve ser checada na ferramenta.
2. “Retry é seguro”: timeout não diz se o efeito ocorreu; use idempotência ou reconciliação.
3. “Schema válido significa ação autorizada”: validade estrutural não substitui autorização e política.
4. “Mock comprova segurança real”: só valida as falhas e limites explicitamente simulados.

## Referências primárias

Primary sources: AWS Builders’ Library, Making retries safe with idempotent APIs, “Making retries safe” and “Idempotency tokens”, https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ ; NIST SP 800-53 Rev. 5, AC-3 and SC-7, https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
