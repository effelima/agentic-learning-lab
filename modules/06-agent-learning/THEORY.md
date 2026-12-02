# Memória e aprendizado experiencial — teoria

## Mecanismos

Memória episódica registra uma experiência situada (tarefa, estado, ação, resultado e contexto); memória semântica consolida padrões mais gerais. Retrieval escolhe registros por relevância e validade, mas semelhante não significa aplicável. Consolidação precisa resumir sem remover exceções críticas; esquecimento ou expiração reduz uso de informação obsoleta, porém pode apagar exceções. Aprendizado experiencial em runtime muda contexto ou política de seleção sem alterar pesos do modelo; fine-tuning altera parâmetros. Para testar transferência, separe experiências de treino e tarefas inéditas por conceito/família, inclua baseline sem memória e meça transferência negativa, citações indevidas e custo de retrieval.

## Exemplo trabalhado

Uma experiência “cache ajudou consulta repetida no catálogo X” tem escopo e data. Para consulta inédita no serviço Y, memória deve recuperar isso como hipótese, não regra. O tutor pede teste independente e mede se a sugestão melhora ou piora em relação ao baseline sem memória.

## Trade-offs e limites

Memória episódica preserva detalhe e proveniência, mas cresce; memória semântica reduz volume, mas pode apagar contexto; janelas recentes são simples, porém limitadas; busca vetorial pode recuperar associação espúria. Privacidade, expiração e correção/remoção devem ser parte do desenho.

## Equívocos comuns

1. “Agente aprendeu porque lembrou”: recuperar texto não demonstra mudança de capacidade nem transferência.
2. “Memória semântica é sempre verdadeira”: é uma consolidação com perda e pode herdar erro.
3. “Mais memória melhora”: obsolescência, conflito e distração podem causar transferência negativa.
4. “Experiência de teste pode entrar na memória”: isso contamina a avaliação de generalização.

## Referências primárias

Primary sources: Park et al., Generative Agents, §§4–5 (memory stream, retrieval, reflection), https://arxiv.org/abs/2304.03442 ; Packer et al., MemGPT, §§3–4, https://arxiv.org/abs/2310.08560 ; Sutton & Barto, Reinforcement Learning, §1.1, http://incompleteideas.net/book/RLbook2020.pdf
