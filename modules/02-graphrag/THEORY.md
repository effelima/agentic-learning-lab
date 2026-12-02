# GraphRAG — teoria

## Mecanismos

Um grafo representa entidades como nós e relações tipadas como arestas; cada afirmação deve conservar a fonte, trecho e intervalo temporal. Construção envolve extração, normalização de entidades, resolução de aliases e validação: erros se propagam para muitos caminhos. Recuperação pode localizar vizinhos ou responder consulta multi-hop, mas o caminho encontrado não prova causalidade. GraphRAG em corpus amplo também pode resumir comunidades; não é sinônimo de qualquer traversal. Busca documental é forte quando a evidência está explicitamente em um trecho; grafos ajudam quando a pergunta compõe relações estruturadas. Custos incluem extração, atualização, resolução de entidades e explicabilidade dos caminhos.

## Exemplo trabalhado

Grafo sintético: “A equipe A adotou cache” (fonte s1, vigente em março) e “cache reduziu latência no serviço X” (s2, abril). Uma pergunta multi-hop liga equipe→cache→serviço. Se s2 contradiz a relação em maio, a consulta precisa respeitar validade e mostrar ambas as fontes, não fundir fatos.

## Trade-offs e limites

Trade-offs: grafo explicita relações e caminhos, mas a construção é custosa e sujeita a erro de extração; documentos preservam formulação e contexto, mas exigem composição de evidência. Proveniência por aresta facilita auditoria; temporalidade sem intervalos confiáveis cria falsa atualidade. Traversal limitada controla explosão de vizinhos.

## Equívocos comuns

1. “Caminho prova causalidade”: aresta e sequência só codificam relações declaradas; causalidade exige desenho de evidência próprio.
2. “Entidades com mesmo nome são iguais”: aliases e homônimos requerem resolução contextual e confiança explícita.
3. “GraphRAG é sempre melhor em perguntas globais”: sumarização de comunidades custa e pode omitir exceções; compare com corpus e consulta fixos.
4. “Mais hops dão mais contexto”: também ampliam ruído e combinações espúrias.

## Referências primárias

Primary sources: Edge et al., From Local to Global: A Graph RAG Approach to Query-Focused Summarization, §§2–3, https://arxiv.org/abs/2404.16130 ; Hogan et al., Knowledge Graphs, §2, https://arxiv.org/abs/2003.02320
