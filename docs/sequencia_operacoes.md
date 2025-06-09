<!-- TAGS: operações agrícolas, cronograma, plantio, cenários produtivos, manejo, cana-de-açúcar, automação, crewAI -->

# Sequência de Operações

Este documento descreve a **sequência lógica de operações agrícolas** necessárias para o plantio, cultivo e colheita da cana-de-açúcar, com variações conforme o **cenário de início da safra**, tipo de rotação de cultura e práticas de manejo adotadas.

Essa estrutura é usada por agentes e especialistas para **simular cronogramas de produção**, identificar etapas críticas, gerar alertas operacionais ou adaptar a estratégia conforme contexto agronômico.

---

## 📊 Tabela de Cenários

| Etapa                          | Cenário 1 (Início em Dezembro) | Cenário 2 (Início em Fevereiro) | Cenário 3 | Cenário 4 |
|--------------------------------|--------------------------------|---------------------------------|-----------|-----------|
| Dessecação                     | X                              | X                               | X         | X         |
| Terraceamento                  | X                              | X                               | X         | X         |
| Eliminação de Soqueira         | X                              | X                               | X         | X         |
| Corretivo                      | X                              | X                               | X         | X         |
| Catação de grama seda          |                                |                                 |           | X         |
| Gradagem                       |                                | X                               | X         |           |
| Amendoim                       |                                | X                               |           |           |
| Subsolagem                     | X                              | X                               | X         | X         |
| Soja                           |                                |                                 | X         |           |
| Aplicação de composto pré-plantio | X                           | X                               | X         | X         |
| Plantio                        | X                              | X                               | X         | X         |
| Herbicida                      | X                              | X                               | X         | X         |
| Aplicação de composto pós-plantio | X                           | X                               | X         | X         |
| Quebra Lombo                   | X                              | X                               | X         | X         |
| Aplicação de foliar/inseticida | X                              | X                               | X         | X         |
| Controle biológico             | X                              | X                               | X         | X         |
| Aplicação de maturador         | X                              | X                               | X         | X         |
| Colheita                       | X                              | X                               | X         | X         |

---

## 🧠 Notas para os Agentes

- Os **cenários são utilizados como referência para planejamento automatizado**, avaliação de aderência de operações e análise de desvios.
- A lógica pode ser combinada com variáveis do dataset como: `DT_PLANTIO`, `DS_VARIEDADE`, `CD_TIPOSOLO`, `DS_SITUACAOTALHAO`.
- Pode ser incorporada a **modelos de simulação agrícola** e lógica de recomendação temporal por IA.

---

## 📝 Descrição dos Cenários

- **Cenário 1**: Plantio iniciado em **dezembro**, sem rotação com soja ou amendoim.
- **Cenário 2**: Plantio em **fevereiro**, com **rotação de amendoim**.
- **Cenário 3**: Inclui **rotação com soja** em áreas específicas.
- **Cenário 4**: Inclui **catação de grama seda**, sem uso de rotação.

---

**Atualizado em:** 16/04/2025
