# GraphRAG — guia do tutor

## Diagnóstico

Peça que o estudante desenhe uma afirmação até sua fonte. Inspecione tipos, proveniência e tempo antes de aceitar uma conclusão multi-hop.

## Condução

Use Learn → Explore → Predict → Build → Evaluate → Reflect. Para este módulo, centre a conversa em: Um grafo representa entidades como nós e relações tipadas como arestas; cada afirmação deve conservar a fonte, trecho e intervalo temporal. Construção envolve extração, normalização de entidades, resolução de aliases e validação: erros se propagam para muitos caminhos. Recuperação pode localizar vizinhos ou responder consulta multi-hop, mas o caminho encontr…

## Evidência e avaliação

Avalie tipagem, proveniência, resolução de entidade, tratamento temporal, limite de hops, comparação com baseline documental e distinção entre associação e causalidade.

## Perguntas e transferência

Que campos permitem auditar uma aresta até a fonte original?
Como tratar duas relações contraditórias com períodos distintos?
Quando retrieval documental é uma baseline mais apropriada?
Qual erro de extração se propaga mais no seu grafo?

Proponha o desafio de transferência em EXERCISES.md após discutir o caso principal. Verifique no código, fixture ou fonte primária qualquer afirmação que mude a interpretação do experimento.
