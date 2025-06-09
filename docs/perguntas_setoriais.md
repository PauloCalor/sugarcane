<!-- TAGS: perguntas por setor, análise técnica, decisões operacionais, subsolagem, plantio, controle de pragas, produtividade, crewAI -->

# Perguntas Setoriais

Este documento reúne **perguntas específicas por setor operacional** das usinas, destinadas a orientar os agentes CrewAI na formulação de análises técnicas, comparações estatísticas e recomendações agronômicas com base no dataset.

Essas perguntas também podem ser utilizadas para construir **dashboards interativos**, **consultas em linguagem natural** e **relatórios setoriais automáticos**.

---

## 📋 Tabela de Perguntas

| Setor                     | Tema                         | Pergunta                                                                 | Observação                                                                 |
|---------------------------|------------------------------|--------------------------------------------------------------------------|---------------------------------------------------------------------------|
| CTT e Preparo de Solo     | Subsolagem                   | Qual o melhor momento para subsolagem?                                   | Considerar dias após chuvas, tipo de solo, topografia. A má escolha do momento pode afetar drasticamente a produtividade. |
| CTT e Preparo de Solo     | Plantio                      | Qual a melhor técnica de plantio (Meiosi / Convencional)?                | Avaliar impacto sobre uniformidade, custo e produtividade.               |
| Tratos Culturais          | Fertirrigação                | Qual a melhor técnica de fertirrigação (Aspersão / Localizada)?          | Analisar ATR, perdas por pisoteio e eficiência de aplicação.             |
| CTT e Preparo de Solo     | Plantio                      | Qual a melhor época de plantio?                                          | Cruzar com pluviometria, variedade e tipo de solo.                       |
| Qualidade                 | Controle de Pragas           | Qual o melhor timing de aplicação para controle de praga (Broca)?        | Considerar fase da cana e histórico de infestação.                       |
| Qualidade                 | Produtividade do Talhão      | Análise de equiparação de performance                                    | Comparar talhões com mesmas condições para avaliar desvios operacionais.|
| Qualidade                 | Produtividade do Talhão      | Qual o impacto das falhas de plantio na produtividade do canavial?       | Relacionar % de falha com TCH e ATR final.                              |

---

## 🧠 Como os Agentes Devem Usar Estas Perguntas

- **CientistaDeDados**: pode automatizar respostas por meio de análise estatística, modelos preditivos e visualizações de impacto.
- **AnalistaDeDados**: pode estruturar dashboards interativos com filtros por tema, setor e variável-chave.
- **AgronomoPerplexity**: pode responder com embasamento técnico extraído de estudos científicos via RAG.

---

**Atualizado em:** 16/04/2025
