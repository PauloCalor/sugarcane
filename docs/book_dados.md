<!-- TAGS: dicionário de dados, dataset agrícola, cana-de-açúcar, TCH, ATR, CrewAI, EngenheiroDeDados, CientistaDeDados, variáveis do dataset, usina -->

# Dicionário de Dados – Dataset Final para Agentes CrewAI

Este dicionário descreve cada coluna disponível no dataset final, com objetivo de orientar os agentes na geração de análises, respostas e insights de forma contextualizada e confiável.

## Estrutura Geral

- **Total de colunas:** 63  
- **Tipos de dados:** Numéricos, categóricos, datas e texto livre  
- **Cobertura:** Identificação de usina, propriedade, talhão, solo, cultura, produtividade (TCH, ATR), área colhida, eventos agrícolas e status final.

📥 Consulte também: [Documentação de Uso dos Agentes](./documentacao_uso_agentes.md)

---

## Tabela de Campos do Dataset

| Coluna | Tipo de Dado | Valores Únicos | % Nulos | Descrição para os agentes |
|--------|---------------|----------------|---------|----------------------------|
| `CD_EMPRESA` | Numérico Inteiro | 3 | 0.0% | Identificação da usina responsável pelo talhão. |
| `DS_EMPRESA` | Texto Livre | 3 | 0.0% | Nome da usina responsável pelo talhão. |
| `CD_SAFRA` | Numérico Inteiro | 10 | 0.0% | Identificador do ano-safra (ex.: 2023, 2024). |
| `DT_INICIOSAFRA` | Texto Livre | 10 | 0.0% | Data de início da safra para a usina ou grupo de talhões. |
| `DT_FINALSAFRA` | Texto Livre | 10 | 0.0% | Data de encerramento da safra para referência. |
| `CD_PROP` / `DS_PROP` | Numérico / Texto Livre | 3722 | 0.0% | Código ou nome da propriedade onde está localizado o talhão. |
| `CD_TALHAO` | Numérico Inteiro | 26980 | 0.0% | Identificador único do talhão. |
| `CD_TIPOPROPRIEDADE` / `DS_TIPOPROPRIEDADE` | Numérico / Texto Livre | 6 | 0.0% | Tipo de propriedade (ex.: própria, arrendada). |
| `CD_TIPOSOLO` / `DS_TIPOSOLO` | Numérico / Texto Livre | 218 / 211 | 0.0% | Tipo de solo (argiloso, arenoso, misto, etc.). |
| `CD_VARIEDADE` / `DS_VARIEDADE` | Numérico / Texto Livre | 134 | 0.0% | Variedade de cana cultivada (ex.: RB867515). |
| `CD_GRUPOESTAGIO` / `DS_GRUPOESTAGIO` | Numérico / Texto Livre | 8 | 0.0% | Fase da planta (ex.: perfilhamento, maturação). |
| `CD_ESTAGIO` / `DS_ESTAGIO` | Numérico / Texto Livre | 35 | 0.0% | Estágio detalhado de desenvolvimento. |
| `NO_CORTE` | Numérico Inteiro | 20 | 0.0% | Quantidade de cortes já realizados no talhão. |
| `CD_AMBIENTE` | Texto Livre | 7 | 0.0% | Ambiente de produção (ex.: A, B, C), conforme zoneamento. |
| `CD_CIDADE` / `DS_CIDADE` | Numérico / Texto Livre | 49 | 0.0% | Município onde o talhão está localizado. |
| `CD_POSTOMETEO` / `DS_POSTOMETEO` | Numérico / Texto Livre | 41 | 0.0% | Posto meteorológico vinculado para análise climática. |
| `CD_SISTEMAPLANTIO` / `DS_SISTEMAPLANTIO` | Numérico / Texto Livre | 14 | 0.0% | Tipo de plantio (ex.: MPB, cavalo, reforma). |
| `CD_CICLODESENV` / `DS_CICLODESENV` | Numérico / Texto Livre | 4 | 0.0% | Ciclo da variedade (curto, médio, longo). |
| `QT_KMDISTANCIA` a `QT_IDADEVEGETATIVA` | Numérico Decimal | Vários | 0.0% | Medidas de área, distância e tempo de desenvolvimento. |
| `QT_PRODUCAOESTIMADA` / `QT_PRODUCAOREALIZADA` | Numérico Decimal | Altos volumes | 0.0% | Estimativa x produção efetiva (em toneladas). |
| `QT_TCHREALIZADO` / `QT_TCHESTIMADO` | Numérico Decimal | Altos volumes | 0.0% | Toneladas de Cana por Hectare (realizado vs. estimado). |
| `QT_ATRREALIZADO` | Numérico Decimal | 6927 | 0.0% | Açúcar total recuperável por tonelada. |
| `QT_FIBRA`, `QT_BRIX`, `QT_PEX`, `QT_CARGA`, `QT_CARGAANALISADA` | Numérico Decimal | Vários | 0.0% | Parâmetros industriais de qualidade da cana. |
| `DT_PLANTIO`, `DT_COLHEITA`, `DT_ENCERRAMENTO`, `DT_OCORRENCIA` | Texto Livre | Vários | 0–65% nulos | Datas dos eventos relevantes por ciclo. |
| `CL_TCH`, `CL_ATRREALIZADO` | Numérico Decimal | 6–8915 | 0.0%–29.92% | Cálculo complementar de indicadores operacionais. |
| `FG_ENCERRADO`, `FG_PRODUTIVEL` | Texto Livre | 2 | 0.0% | Flags de encerramento e produtividade do talhão. |
| `CD_OCORRENCIA` / `DS_OCORRENCIA` | Texto Livre | 7 | 0.0% | Tipo de ocorrência agrícola registrada. |
| `DS_SITUACAOTALHAO` | Texto Livre | 7 | 0.0% | Situação agronômica do talhão atual. |

---

## Integração com os Agentes

- **EngenheiroDeDados**: utiliza esse dicionário para preparar e validar as variáveis com foco em integridade, preenchimento e padronização.
- **CientistaDeDados**: apoia-se nessa estrutura para definir variáveis preditoras (ex.: `QT_TCHREALIZADO`, `DS_VARIEDADE`, `QT_IDADEVEGETATIVA`) e alvos de modelagem.
- **AnalistaDeDados / AgronomoPerplexity**: usam como referência para cruzamento de colunas, geração de insights e filtros em análises com linguagem natural.

🧠 Para responder perguntas complexas sobre produção, clima, produtividade ou perfil de solo, os agentes devem sempre consultar o dicionário antes de gerar hipóteses ou análises.

---

**Atualizado em:** 16/04/2025
