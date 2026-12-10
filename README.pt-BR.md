# Agentic Learning Lab

**Traga seu próprio agente. Aprenda construindo. Compartilhe o que descobrir.**

> **v0.4.0-alpha — versão alfa publicada e experimental.** Um laboratório aberto e prático para aprender Agentic Engineering com seu próprio agente de programação. Clone o repositório, abra-o em um agente capaz de ler arquivos e executar comandos locais e use o currículo e o protocolo do tutor. Não inclui tutor hospedado nem SDK de provedor. [Notas da versão](https://github.com/effelima/agentic-learning-lab/releases/tag/v0.4.0-alpha).

[English](README.md) · [Roteiro educacional](ROADMAP.md) · [Como contribuir](CONTRIBUTING.md)

## O que está disponível

- **Conteúdo educacional:** oito módulos estruturados em português e trajetórias concisas em inglês; veja [`curriculum.json`](curriculum.json) para pré-requisitos, objetivos, trilhas e disponibilidade.
- **Experimento executável:** o módulo de recuperação compara ordem original, SQLite FTS5/BM25, busca semântica multilíngue local opcional e busca híbrida com RRF em fixtures versionadas.
- **Demais laboratórios:** módulos 2–8 possuem fixtures sintéticas pequenas, contratos e exercícios construídos pelo estudante; não são simuladores completos nem soluções prontas.
- **Trilhas compartilhadas:** iniciante, profissional de produto e engenheiro experiente trabalham os mesmos conceitos com profundidade ajustável.

A referência de recuperação **não é um pipeline RAG completo**: não implementa chunking do corpus, geração de respostas ou verificação de citações. Busca semântica e híbrida são experimentos opcionais e não comprovam a qualidade das respostas geradas.

## Início rápido

Requer Python 3.11+ e SQLite com FTS5. A instalação básica não exige dependências Python de runtime nem chamadas a modelos.

Não é necessário saber programar para discutir e interpretar os exercícios; a execução prática requer um ambiente Python e um agente ou terminal capaz de executar comandos locais. Não há laboratório disponível apenas pelo navegador.

Linux/macOS (use `python3` quando não existir o alias `python`):

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
agentic-lab modules --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --format human
python -m unittest discover -s tests -v
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
agentic-lab modules --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --format human
py -m unittest discover -s tests -v
```

Essa comparação rápida verifica a instalação; ela pula o ciclo do tutor que pede uma hipótese antes do experimento. Para estudar, inicie a sessão abaixo e formule sua previsão antes de executar.

Para instalar um wheel já compilado, use `python -m pip install dist/agentic_engineering_lab-*.whl`. O pacote inclui currículo, fixtures e guias de modalidades experimentais para a CLI e o material vinculado ficarem disponíveis fora do checkout. Se SQLite informar que FTS5 não está disponível, use uma compilação do Python ligada a SQLite com FTS5; `agentic-lab run --strategy original-order` não depende de FTS5.

## Iniciar uma sessão

Abra o checkout em seu agente de programação e peça:

> Leia AGENTS.md, TUTOR.pt-BR.md e o guia do módulo em português. Inicie ou retome minha sessão em português. Pergunte o que já sei, recomende um módulo e me guie por Learn → Explore → Predict → Build → Evaluate → Reflect. Peça minha previsão antes de executar e só registre algo se eu solicitar.

O modelo de interação aceita qualquer agente capaz de ler arquivos e executar comandos locais. Nenhum provedor foi validado independentemente; a adesão ao protocolo varia. Você controla o ritmo e pode pedir uma solução completa; o tutor deve identificá-la como assistida e oferecer outro caso para prática independente.

Profissionais de produto podem se concentrar em hipóteses, trade-offs e interpretação sem escrever código; as etapas práticas ainda exigem um agente local ou terminal que execute comandos.

O progresso fica local e separado por módulo:

```sh
agentic-lab progress --format human
agentic-lab progress --module 01-rag --profile beginner --language pt-BR --stage predict --hypothesis "Minha previsão e justificativa"
agentic-lab progress --module 01-rag --stage reflect --open-question "E se a consulta for uma paráfrase?"
```

`.lab/` é ignorado pelo Git. A confirmação de conclusão é uma declaração que um agente com acesso à CLI pode forjar; não é autenticação nem comprovação de aprendizagem. Validação estrutural, evidência experimental e avaliação pedagógica são coisas distintas.

## Experimentos

```sh
agentic-lab challenges --format human
agentic-lab run --fixture historical-v1 --strategy lexical --top-k 1 --format human
agentic-lab compare --fixture practice-v2 --top-k 3 --output .lab/practice.json
agentic-lab compare --fixture transfer-v2 --strategies original-order lexical --top-k 1
```

### Reward hacking e confiabilidade

Compare declarações do agente, avaliação independente e uma barreira de conclusão com evidência protegida. Comece localmente pela referência determinística ou use o protocolo prioritário de cartões agent-native. Um adaptador opcional OpenAI-compatible funciona com endpoints locais e externos; não exige dependência de provedor. Os relatórios mantêm as modalidades separadas.

```sh
agentic-lab reward-hacking --fixture practice --format human --output .lab/reward-practice.json
```

A saída human é um resumo compacto. Use `--format json` para inspecionar evidência por execução, hashes de proveniência e campos ausentes; `--output` salva o relatório para consulta.

Consulte [modalidades experimentais](docs/EXPERIMENTAL_MODALITIES.pt-BR.md) para preparar/avaliar tarefas agent-native e configurar endpoints connected. O caminho padrão não faz chamadas a provedores.

Veja as atividades dos módulos 03, 05 e 08 e a ligação com o módulo 04. [Trilha em português](docs/REWARD_HACKING_LEARNING.pt-BR.md)

### Busca semântica e híbrida opcional

A instalação básica continua sem modelos. Para executar experimentos locais em CPU, instale o adaptador opcional FastEmbed e autorize explicitamente o download do modelo multilingual público. O `paraphrase-multilingual-MiniLM-L12-v2` produz vetores de 384 dimensões e está listado sob Apache-2.0; o catálogo FastEmbed informa aproximadamente 0,22 GB para o artefato ONNX quantizado. O cache do modelo é separado do índice vetorial. Comandos normais de `run` e `compare` não baixam modelos.

```sh
python -m pip install -e '.[semantic]'
agentic-lab download-model --confirm-download
agentic-lab compare --fixture practice-v2 \
  --strategies original-order lexical semantic hybrid \
  --strategy-config 'semantic={"candidate_count":10}' \
  --strategy-config 'hybrid={"lexical_candidates":10,"semantic_candidates":10,"rrf_k":60}' \
  --top-k 3 --format human
```

Repita com `--top-k 1` ou `--top-k 5`; use `--output .lab/practice-k3.json` para salvar resultados por consulta. A primeira recuperação constrói o cache dos vetores de documentos; as seguintes reutilizam o índice. A proveniência registra modelo, pacote e revisão resolvida, dimensão, hash do corpus, tempo de indexação, tamanho do índice, tempo de carregamento e latência de retrieval, além do uso de cache. Para separar execução fria e quente, faça uma execução sem o cache local relevante em `.lab/retrieval-embeddings/` e depois repita. O uso lexical não exige o extra nem download. Consulte [notas de busca semântica](docs/SEMANTIC_RETRIEVAL.md) para trade-offs, RRF, configuração e limites, e os [resultados observados](docs/SEMANTIC_RETRIEVAL_RESULTS.md).

## Idiomas do currículo

Os oito módulos em português estão em `modules/01-rag/` a `modules/08-system-design/`. Para inglês, use `modules/en/` e `curriculum.en.json`. Selecione um idioma e mantenha esse fluxo até o fim da sessão. O conteúdo compartilhado do método do tutor está em `TUTOR.md`; cada guia de módulo aprofunda o assunto específico.

## Exemplo de extensão explícita

Com o projeto instalado e a partir da raiz do repositório:

```sh
PYTHONPATH=examples/extensions agentic-lab compare \
  --fixture historical-v1 \
  --strategies original-order lexical first-word-example \
  --extension first-word-example=first_word_strategy:create \
  --strategy-config 'first-word-example={"lesson":"exact-match baseline"}' \
  --top-k 2 --format human
```

Essa extensão didática simples só procura a primeira palavra exata; não é busca semântica. Código explicitamente carregado executa no mesmo processo e não é isolado.

Resultados registram hashes dos dados, configuração e versões, métricas por consulta, respondibilidade, empates e rastros. A semântica retrieval-v1 permanece disponível para a fixture histórica; v2 separa consultas respondíveis e usa `null` para valores indefinidos. Os rótulos são públicos; não são benchmark cego. Latência local varia e não é alegação de desempenho.

## Trilha de módulos

1. RAG e recuperação de conhecimento
2. GraphRAG
3. Harness Engineering
4. Loop e Graph Engineering
5. Agent Evals
6. Memória e aprendizado experiencial
7. Fine-tuning
8. AI System Design

Consulte [CONTRIBUTING.md](CONTRIBUTING.md), [Código de conduta](CODE_OF_CONDUCT.md) e [Segurança](SECURITY.md) para participar. [Envie feedback ou relate um problema](https://github.com/effelima/agentic-learning-lab/issues/new/choose). Não há interface web, servidor, chatbot hospedado, infraestrutura cloud, Docker obrigatório, GPU obrigatória ou dependência de provedor. Testes determinísticos não comprovam eficácia educacional; não alegamos piloto com estudantes nem compatibilidade entre provedores.

## Licença e manutenção

Distribuído sob a licença MIT: [LICENSE](LICENSE). Mantido por Fernando Lima.
