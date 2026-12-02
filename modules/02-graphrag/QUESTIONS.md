# GraphRAG — revisão

Que campos permitem auditar uma aresta até a fonte original?
Como tratar duas relações contraditórias com períodos distintos?
Quando retrieval documental é uma baseline mais apropriada?
Qual erro de extração se propaga mais no seu grafo?

## Equívocos a corrigir

1. “Caminho prova causalidade”: aresta e sequência só codificam relações declaradas; causalidade exige desenho de evidência próprio.
2. “Entidades com mesmo nome são iguais”: aliases e homônimos requerem resolução contextual e confiança explícita.
3. “GraphRAG é sempre melhor em perguntas globais”: sumarização de comunidades custa e pode omitir exceções; compare com corpus e consulta fixos.
4. “Mais hops dão mais contexto”: também ampliam ruído e combinações espúrias.
