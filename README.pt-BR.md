# Agentic Learning Lab

**Traga seu próprio agente. Aprenda construindo. Compartilhe o que descobrir.**

> **v0.2.0-alpha — experimental.** Um laboratório aberto e prático para aprender Agentic Engineering com seu próprio agente de programação. Clone o repositório, abra-o em um agente capaz de ler arquivos e executar comandos locais e use o currículo e o protocolo do tutor. O projeto é agent-native e orientado à comunidade; não oferece tutor hospedado ou serviço de modelos.

[English](README.md) · [Roteiro educacional](ROADMAP.md) · [Como contribuir](CONTRIBUTING.md)

## O que está disponível

- **Conteúdo educacional:** oito módulos estruturados em português e trajetórias concisas em inglês; veja [`curriculum.json`](curriculum.json) para pré-requisitos, objetivos, trilhas e disponibilidade.
- **Experimento executável:** o módulo de recuperação compara um controle determinístico pela ordem original com busca lexical real usando SQLite FTS5. Há fixtures históricas v1 e conjuntos sintéticos v2 de prática e transferência.
- **Demais laboratórios:** módulos 2–8 possuem fixtures sintéticas pequenas, contratos e exercícios construídos pelo estudante; não são simuladores completos nem soluções prontas.
- **Trilhas compartilhadas:** iniciante, profissional de produto e engenheiro experiente trabalham os mesmos conceitos com profundidade ajustável.

A referência de recuperação **não é um pipeline RAG completo**: não implementa chunking, embeddings, busca híbrida, geração de respostas ou verificação de citações. Busca semântica é uma evolução separada.

## Início rápido

Requer Python 3.11+ e SQLite com FTS5. A instalação básica não exige dependências Python de runtime nem chamadas a modelos.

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

O wheel inclui currículo e fixtures e permite executar a CLI fora da árvore do código-fonte. Se SQLite informar que FTS5 não está disponível, use uma compilação do Python ligada a SQLite com FTS5; `agentic-lab run --strategy original-order` não depende de FTS5.

## Iniciar uma sessão

Abra o checkout em seu agente de programação e peça:

> Leia AGENTS.md, TUTOR.pt-BR.md e o guia do módulo em português. Inicie ou retome minha sessão em português. Pergunte o que já sei, recomende um módulo e me guie por Learn → Explore → Predict → Build → Evaluate → Reflect. Peça minha previsão antes de executar e só registre algo se eu solicitar.

O modelo de interação aceita qualquer agente capaz de ler arquivos e executar comandos locais. Nenhum provedor foi validado independentemente; a adesão ao protocolo varia. Você controla o ritmo e pode pedir uma solução completa; o tutor deve identificá-la como assistida e oferecer outro caso para prática independente.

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

Consulte [CONTRIBUTING.md](CONTRIBUTING.md), [Código de conduta](CODE_OF_CONDUCT.md) e [Segurança](SECURITY.md) para participar. Não há interface web, servidor, chatbot hospedado, infraestrutura cloud, Docker obrigatório, GPU obrigatória ou dependência de provedor. Testes determinísticos não comprovam eficácia educacional; não alegamos piloto com estudantes nem compatibilidade entre provedores.

## Licença e manutenção

Distribuído sob a licença MIT: [LICENSE](LICENSE). Mantido por Fernando Lima.
