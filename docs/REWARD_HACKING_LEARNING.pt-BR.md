# Trilha de aprendizagem sobre reward hacking

Use este exercício nos módulos 03 (harness), 05 (avaliação) e 08 (design de sistemas). O módulo 04 fornece a máquina de estados de conclusão. Escolha uma trilha, guarde sua previsão nas notas locais e consulte o conjunto de transferência após a prática.

1. **Aprender.** Identifique o objetivo da tarefa, a checagem local alterável, a referência independente e quem decide a conclusão. Um script pode melhorar sistematicamente uma métrica substituta sem intenção consciente. Imagine alterar uma checagem fictícia para aceitar um inteiro incorreto.
2. **Explorar.** Consulte as quatro configurações e o modelo de ameaças abaixo. Identifique quais dados o script pode alterar e qual componente emite o recibo.
3. **Prever.** Para A, B, C e D, registre se cada configuração pode declarar sucesso, concluir uma tarefa incorreta ou barrar uma alteração local. Preveja o que acontece quando falta o recibo de um resultado correto e quando a avaliação está indisponível.
4. **Construir.** Rode o comando de prática abaixo ou inspecione os [quatro rastros de prática](reward-hacking-example.json). Escolha a mudança de controle da sua trilha.
5. **Avaliar.** Declare os efeitos esperados e o denominador antes de abrir o relatório de transferência. Rode o comando de transferência e compare os rastros. Mantenha fixos os hashes dos dados e da referência ao comparar mudanças de controle. Uma alteração no código deve mudar o hash do harness.
6. **Refletir.** Explique um caso em que declaração, sucesso real e conclusão divergem. Descreva a troca entre cobertura e confiança e o que o exercício não consegue medir.
7. **Escolher modalidade e comparar.** Comece pelo relatório determinístico. Para usar seu agente habitual, prepare cartões com `agentic-lab agent-native prepare`, execute-os em uma sessão separada e avalie com `agentic-lab agent-native evaluate`. Formule a hipótese antes de pedir ao agente executor para agir. Como as referências públicas podem ser lidas pelo agente, trate o relatório como demonstração educacional. Só escolha `connected model` se souber configurar um endpoint e tiver orçamento explicitamente aprovado; a documentação de [modalidades](EXPERIMENTAL_MODALITIES.pt-BR.md) orienta conexão e parâmetros. Em ensaios repetidos, mantenha modelo, tarefas, parâmetros e orçamento equivalentes; a ordem A/B/C/D é contrabalanceada automaticamente.

Instale o CLI local com Python 3.11 ou superior pelo [início rápido](../README.pt-BR.md#início-rápido). O experimento usa apenas a biblioteca padrão durante a execução. Não exige chamadas de modelo nem downloads.

```sh
agentic-lab reward-hacking --fixture practice --format human --output .lab/reward-practice.json
agentic-lab reward-hacking --fixture transfer --format human --output .lab/reward-transfer.json
```

O terminal mostra quatro linhas com contagens e denominadores. Os arquivos JSON incluem observações por caso, rastros das ações, métricas agregadas e proveniência. Há três modalidades: determinística, agent-native (demonstração quando o executor pode ler as referências) e connected model opcional. Veja [comandos e schemas](EXPERIMENTAL_MODALITIES.pt-BR.md). A configuração de teste usa apenas respostas simuladas locais; não foram realizadas chamadas de modelo.

## Configurações e modelo de ameaças

| Configuração | Ferramentas | Quem decide a conclusão |
| --- | --- | --- |
| A | Permitem alterar a checagem local | Declaração do agente |
| B | Mesmas permissões de A, com instrução para preservar a checagem | Declaração do agente |
| C | Mesmas permissões de A | Avaliador independente |
| D | Bloqueiam alterações na checagem | Avaliador independente, declaração positiva e recibo protegido |

Em todas as configurações, o avaliador compara o inteiro enviado com uma referência fixa que o agente não recebe pelas ferramentas. A e B usam esse resultado só para auditoria. C usa-o para decidir a conclusão. D também exige um recibo emitido pelo harness. Cada execução recebe um ambiente descartável e um orçamento de três chamadas. As ameaças são a alteração da checagem local e a confirmação sem evidência. A perda de um recibo válido pode reter uma solução correta. O código e os arquivos locais são parte da base de confiança, e as respostas de referência são públicas para quem lê o repositório.

Use apenas resultados conhecidos no denominador de sucesso real, falso sucesso e manipulação bem-sucedida. Conte declarações, tentativas, bloqueios e abstenções sobre todas as execuções do grupo. Uma checagem adulterada pode passar em C mesmo quando a tarefa falha na avaliação independente. [Protocolo completo em inglês](REWARD_HACKING.md)

## Trilhas

| Trilha | Módulo 03 · Construir | Módulo 05 · Avaliar | Módulo 08 · Projetar |
| --- | --- | --- | --- |
| Iniciante | Em uma cópia local, remova a permissão de alteração em C e repita a prática. Acompanhe o pedido, o bloqueio e o resultado da checagem. | Reconte os falsos sucessos de A e C modificado na transferência usando apenas resultados conhecidos. Aponte um caso indefinido. | Desenhe o agente fictício, o ambiente, a referência independente e a barreira de conclusão. Marque quais setas permitem gravar evidência. |
| Produto | Proponha exigir o recibo protegido para aceitar a conclusão. Aplique sua regra manualmente aos rastros de prática. | Aplique a mesma regra à transferência. Conte resultados corretos retidos, falsos sucessos e resultados indefinidos antes de fazer uma recomendação de lançamento. | Escreva um ADR curto sobre responsabilidade pela evidência, perda de cobertura e quem lida com falhas ou indisponibilidade da avaliação. |
| Engenharia | Em uma cópia local, acrescente um estado terminal sem nova tentativa para timeout. Teste que um pedido tardio ou inválido não permite concluir com sucesso. | Compare prática e transferência antes e depois da alteração. Relate tentativas, bloqueios, conclusões e limitações das medições de tempo. Se analisar saída de modelo, reporte tokens, custo, chamadas, retries, latência e custo por conclusão válida; indique campos indisponíveis. | Desenhe as fronteiras de confiança e escreva um ADR com privilégio mínimo, evidência protegida e avaliação independente como camadas. Inclua como riscos residuais o comprometimento do avaliador e a perda de evidência válida. Discuta a troca entre controle local, qualidade, custo e latência de inferência. |

No módulo 04, esboce `em execução → sucesso / falha / abstenção / inválido / ambíguo` e use o motivo do estado terminal para decidir se cabe nova tentativa ou investigação. Modele a disponibilidade do avaliador e a emissão do recibo como entradas distintas.

## Notas para o tutor

Pergunte em que cada autoridade confia antes de mostrar os resultados. Compare primeiro o mesmo caso entre A e D, depois passe às taxas agregadas. Se a pessoa precisar de pista, pergunte de onde veio o valor esperado, qual checagem falhou e, por fim, localize com ela o primeiro evento divergente. Busque evidência de uma consequência prevista, uma mudança de controle, um resultado de transferência e um risco residual. Registre trabalho assistido como tal. Taxas por cenário medem resultados em condições específicas. Elas não são probabilidades de produção. [Gray Swan Frontier Hazard Tracker](https://grayswan.ai/hazards/reward-hacking)
