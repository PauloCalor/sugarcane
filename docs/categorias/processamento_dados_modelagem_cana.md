# Coleta, Preparação e Análise de Dados para Modelagem Preditiva
Atualizado em: 2025-05-12

## Objetivo
Este documento descreve as etapas essenciais do pipeline de dados para o desenvolvimento de modelos preditivos agrícolas, abrangendo desde a coleta até a seleção de variáveis, com foco na cultura da cana-de-açúcar.

## 1. Fontes e Coleta de Dados
A construção de modelos preditivos robustos inicia-se com a coleta de dados de alta qualidade de diversas fontes:
* **Registros de Campo**: Dados de talhões, variedades, datas de plantio/colheita, práticas de manejo (fertilização, irrigação), histórico da área. (Ex: `talhoes_matriz_final_para_agentes.csv`).
* **Estações Meteorológicas**: Dados diários ou horários de temperatura, precipitação, umidade, radiação solar, vento. (Ex: `talhoes_matriz_clima.csv`).
* **Análises Laboratoriais**: Análises de solo (químicas e físicas), análises de tecido vegetal (foliares).
* **Máquinas Agrícolas com Telemetria**: Dados de colhedoras (produtividade em tempo real, velocidade), tratores e implementos (taxa de aplicação de insumos).
* **Sensoriamento Remoto**: Imagens de satélite (Landsat, Sentinel, Planet) e drones (multiespectrais, termais, LiDAR).
* **Sistemas de Gestão Agrícola (ERP Agrícola)**: Concentram muitos dos dados de manejo e operacionais.
* **Dados Industriais**: Resultados de ATR, Pol, fibra da cana processada por talhão.

## 2. Preparação e Limpeza de Dados (Pré-processamento)
Esta é uma etapa crítica e frequentemente a mais demorada.
* **Integração de Dados**: Unir dados de diferentes fontes (e.g., juntar dados climáticos aos dados do talhão por ID e período).
* **Tratamento de Dados Ausentes (Missing Values)**:
    * Identificar a causa (erro de coleta, não aplicável).
    * Estratégias: remoção (de linhas ou colunas, com cautela), imputação (pela média, mediana, moda, algoritmos como KNN Imputer, ou modelos preditivos).
* **Tratamento de Outliers (Valores Atípicos)**:
    * Identificar (visualmente por boxplots, histogramas; estatisticamente por Z-score, IQR).
    * Decidir se são erros de medição (corrigir ou remover) ou valores extremos válidos (manter ou transformar).
* **Verificação de Consistência e Erros**: Checar se os valores estão dentro de faixas esperadas (e.g., pH do solo entre 3 e 9), se datas são lógicas.
* **Transformação de Dados**:
    * **Normalização/Padronização**: Colocar variáveis numéricas em escalas comparáveis (e.g., Min-Max scaling, Z-score standardization), importante para algoritmos sensíveis à escala (SVM, Redes Neurais).
    * **Encoding de Variáveis Categóricas**: Converter variáveis textuais/categóricas em formato numérico (e.g., One-Hot Encoding, Label Encoding, Target Encoding). Ex: `COD_VARIEDADE`, `TEXTURA_SOLO`.
* **Formatação de Datas**: Assegurar que datas (`DATA_PLANTIO`, `DATA_COLHEITA_REALIZADA`) estejam em formato consistente e, se necessário, extrair features como mês, dia da semana, etc.

## 3. Engenharia de Atributos (Feature Engineering)
Criação de novas variáveis (features) mais informativas a partir das existentes, o que pode melhorar significativamente a performance do modelo.
* **Cálculo de variáveis acumuladas**: Soma de precipitação ou graus-dia em janelas temporais específicas (e.g., durante fases críticas da cultura).
* **Criação de índices**: Índice de estresse hídrico (Balanço Hídrico Climatológico), índices de vegetação a partir de bandas espectrais.
* **Interação entre variáveis**: Produtos ou razões entre variáveis (e.g., relação N/K).
* **Lag de variáveis**: Usar valores de variáveis de períodos anteriores (e.g., TCH da safra anterior como preditor).
* **Agregação de dados temporais**: Calcular médias, medianas, desvios padrão de dados climáticos mensais ou quinzenais para o ciclo da cultura.

## 4. Análise Exploratória de Dados (EDA)
Visualização e análise estatística dos dados para:
* Entender a distribuição de cada variável (histogramas, densidade).
* Identificar relações entre pares de variáveis (scatter plots, correlação).
* Detectar padrões, tendências e anomalias.
* Formular hipóteses iniciais sobre quais variáveis são mais importantes.
* Guiar as etapas de pré-processamento e engenharia de features.

## 5. Seleção de Variáveis (Feature Selection)
Identificar e selecionar o subconjunto de variáveis de entrada (features) mais relevante para o modelo, visando:
* Reduzir a dimensionalidade (combater a "maldição da dimensionalidade").
* Melhorar a performance do modelo (removendo ruído e redundância).
* Reduzir o tempo de treinamento.
* Aumentar a interpretabilidade do modelo.
* **Métodos de Seleção**:
    * **Filtros**: Avaliam as features com base em suas características estatísticas intrínsecas (e.g., correlação com a variável alvo, variância, ANOVA, Qui-quadrado) independentemente do modelo.
    * **Wrappers**: Usam um modelo preditivo para avaliar subconjuntos de features (e.g., Recursive Feature Elimination - RFE, Forward/Backward Selection). Computacionalmente mais caros.
    * **Métodos Embarcados (Embedded)**: A seleção de features é parte do processo de treinamento do modelo (e.g., regularização L1 - LASSO, feature importance de árvores de decisão).