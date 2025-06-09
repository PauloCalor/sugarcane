<!-- TAGS: agentes inteligentes, CrewAI, dataset agrícola, TCH, ATR, usinas, cana-de-açúcar, análise automatizada, RAG -->

# Documentação de Uso do Dataset com Agentes CrewAI

## Objetivo

Orientar o time técnico e de operação sobre como utilizar os agentes CrewAI para consultar, analisar e extrair insights a partir do dataset final de talhões agrícolas. Este dataset representa informações completas sobre áreas produtivas em usinas de cana-de-açúcar, preparado para garantir eficiência, confiabilidade e interpretação inteligente pelos agentes.

---

## Estrutura do Dataset

- Total de colunas: **63**
- Tipos de dados: numéricos, categóricos, datas e descrições
- Informações cobrem: identificação da usina, propriedade, talhão, tipo de solo, cultura, produtividade (TCH, ATR), área colhida, estimativas, eventos (plantio, colheita), e status atual.

📥 Consulte o dicionário completo em: [Dicionário de Dados](./book_dados.md)

---

## Como os Agentes CrewAI Interpretam os Dados

Os agentes possuem as seguintes capacidades ao usar o dataset:

| Função                          | O que fazem os agentes |
|-------------------------------|------------------------|
| 🔍 **Consulta por filtro**     | "Liste os talhões encerrados em 2024." |
| 📈 **Análise de produtividade** | "Qual a média de TCH por variedade em talhões produtivos?" |
| 📊 **Comparações operacionais**| "Compare ATR realizado por cidade." |
| 🧠 **Geração de insights**      | "Identifique talhões com TCH abaixo da mediana da variedade." |
| 📅 **Monitoramento por data**   | "Quais talhões foram colhidos na última semana?" |

---

## Campos-Chave Relevantes para as Consultas

| Coluna               | Uso Típico nos Agentes                         |
|----------------------|------------------------------------------------|
| `CD_EMPRESA` / `DS_EMPRESA` | Filtro por usina                      |
| `CD_TALHAO`           | Consulta específica por área                  |
| `DS_VARIEDADE`        | Comparações e agrupamentos agronômicos       |
| `QT_TCHREALIZADO`     | Avaliação de produtividade final             |
| `QT_PRODUCAOREALIZADA`| Resultado operacional                         |
| `DT_COLHEITA`         | Ordenação temporal de atividades             |
| `FG_ENCERRADO`        | Filtragem por status final do talhão         |
| `DS_SITUACAOTALHAO`   | Compreensão da situação agronômica           |
| `CL_ATRREALIZADO`     | Qualidade industrial (açúcar total recuperável) |

---

## Boas Práticas para o Time

1. **Evite perguntas genéricas**, como:  
   ❌ "Como foi a produção?"  
   ✅ Prefira: *"Como foi o TCH médio dos talhões da cidade X, no 2º corte, com variedade RB867515?"*

2. **Utilize colunas padronizadas**, como `DS_EMPRESA`, `DS_VARIEDADE`, `DS_CIDADE`, `FG_ENCERRADO`.

3. **Seja específico com datas**, usando colunas como `DT_PLANTIO`, `DT_COLHEITA`, `DT_OCORRENCIA`.

4. **Valide outliers com a equipe técnica.** Os agentes destacam desvios, mas decisões finais devem considerar o contexto agronômico.

---

## Exemplos de Uso

#### Consulta direta:
> "Quais talhões foram encerrados entre janeiro e fevereiro de 2024?"

#### Insight técnico:
> "Qual variedade apresentou o maior ATR médio nos talhões de formação?"

#### Análise operacional:
> "Quais cidades têm a maior média de TCH realizado em áreas com sistema de plantio MPB?"

---

## Conclusão

Este dataset foi preparado para ser **inteligente, limpo e otimizado para respostas rápidas** dos agentes. Toda a estrutura visa **agilidade na tomada de decisão agrícola e industrial** por meio de consultas estruturadas, linguagem natural e dashboards integrados.

Para suporte ou ajustes nos dados:
- Consulte o [Dicionário de Dados](./book_dados.md)
- Fale com o responsável técnico do projeto de dados

---

**Atualizado em:** 16/04/2025
