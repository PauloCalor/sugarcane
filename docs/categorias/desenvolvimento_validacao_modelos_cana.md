# Desenvolvimento e Validação de Modelos Preditivos para Cana-de-Açúcar
Atualizado em: 2025-05-12

## Objetivo
Este documento detalha o processo de desenvolvimento, treinamento e validação de modelos preditivos para a cultura da cana-de-açúcar, incluindo a escolha de métricas de avaliação apropriadas e técnicas para garantir a generalização e robustez dos modelos.

## 1. Divisão dos Dados (Splitting)
Antes de treinar qualquer modelo, o conjunto de dados preparado deve ser dividido para permitir uma avaliação imparcial da sua capacidade de generalização para dados não vistos.
* **Conjunto de Treinamento (Train Set)**: Usado para ajustar os parâmetros do modelo (treinar o modelo). Geralmente, a maior parte dos dados (e.g., 70-80%).
* **Conjunto de Validação (Validation Set)**: Usado para ajustar os hiperparâmetros do modelo (e.g., número de árvores em um Random Forest, taxa de aprendizado em Gradient Boosting) e para seleção de modelos. Ajuda a evitar o overfitting no conjunto de treino.
* **Conjunto de Teste (Test Set)**: Usado para fornecer uma avaliação final e imparcial da performance do modelo treinado e validado. Este conjunto não deve ser usado de forma alguma durante o treinamento ou ajuste de hiperparâmetros. (e.g., 10-20% dos dados).
    * **Considerações Temporais**: Para dados com componente temporal (e.g., safras anuais), a divisão deve respeitar a ordem cronológica (e.g., treinar com dados mais antigos e testar com os mais recentes) para simular um cenário de previsão real.

## 2. Escolha e Treinamento do Modelo
Com base na natureza do problema (regressão para TCH/ATR, classificação para detecção de estresse), nas características dos dados e nos resultados da EDA, um ou mais algoritmos de modelagem são selecionados (conforme descrito em `tipos_modelos_preditivos_cana.md`).
* O modelo é treinado usando o conjunto de treinamento.
* Durante esta fase, o modelo "aprende" os padrões e relações entre as features de entrada e a variável alvo.

## 3. Ajuste de Hiperparâmetros (Hyperparameter Tuning)
Muitos modelos de machine learning possuem hiperparâmetros que não são aprendidos diretamente dos dados, mas configurados antes do treinamento.
* **Exemplos**: Número de vizinhos em KNN, profundidade máxima de uma árvore de decisão, taxa de aprendizado em redes neurais ou gradient boosting.
* **Técnicas de Ajuste**:
    * **Grid Search**: Testa exaustivamente todas as combinações de hiperparâmetros especificados.
    * **Random Search**: Testa combinações aleatórias de hiperparâmetros, frequentemente mais eficiente que Grid Search.
    * **Otimização Bayesiana**: Usa resultados de avaliações anteriores para escolher os próximos hiperparâmetros a serem testados.
* O conjunto de validação é usado para avaliar a performance do modelo com diferentes conjuntos de hiperparâmetros.

## 4. Validação Cruzada (Cross-Validation)
Técnica para avaliar a performance do modelo de forma mais robusta e estimar melhor sua capacidade de generalização, especialmente útil quando o volume de dados é limitado.
* **k-Fold Cross-Validation**: O conjunto de treinamento é dividido em 'k' subconjuntos (folds). O modelo é treinado 'k' vezes, cada vez usando k-1 folds para treino e 1 fold para validação. A métrica de performance final é a média das 'k' avaliações.
    * Ajuda a reduzir a variância da estimativa de performance e a garantir que o resultado não dependa de uma única divisão treino/validação.

## 5. Métricas de Avaliação de Performance
A escolha das métricas corretas é crucial para avaliar se o modelo está atingindo os objetivos.

### Para Problemas de Regressão (e.g., prever TCH, ATR):
* **Erro Absoluto Médio (MAE - Mean Absolute Error)**: Média das diferenças absolutas entre os valores previstos e reais. Interpretável na mesma unidade da variável alvo.
    * $MAE = \frac{1}{n} \sum_{i=1}^{n} |y_i - \hat{y}_i|$
* **Raiz do Erro Quadrático Médio (RMSE - Root Mean Square Error)**: Similar ao MAE, mas penaliza mais os erros maiores devido ao termo quadrático. Também na unidade da variável alvo.
    * $RMSE = \sqrt{\frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2}$
* **Coeficiente de Determinação ($R^2$)**: Proporção da variância na variável dependente que é previsível a partir das variáveis independentes. Varia de 0 a 1 (ou $-\infty$ a 1). Valores mais próximos de 1 indicam melhor ajuste.
    * $R^2 = 1 - \frac{\sum_{i=1}^{n} (y_i - \hat{y}_i)^2}{\sum_{i=1}^{n} (y_i - \bar{y})^2}$
* **Erro Percentual Absoluto Médio (MAPE - Mean Absolute Percentage Error)**: Expressa o erro como uma porcentagem do valor real. Útil para comparar performance entre datasets com diferentes escalas.

### Para Problemas de Classificação (e.g., detectar se um talhão terá alta/baixa produtividade, ou presença/ausência de doença):
* **Acurácia (Accuracy)**: Proporção de predições corretas. Pode ser enganosa em datasets desbalanceados.
* **Matriz de Confusão**: Tabela que resume as predições corretas e incorretas por classe (Verdadeiros Positivos, Falsos Positivos, Verdadeiros Negativos, Falsos Negativos).
* **Precisão (Precision)**: Dos preditos como positivos, quantos realmente são positivos. $(TP / (TP + FP))$
* **Recall (Sensibilidade ou Taxa de Verdadeiros Positivos)**: Dos que são realmente positivos, quantos foram preditos corretamente. $(TP / (TP + FN))$
* **F1-Score**: Média harmônica entre Precisão e Recall. Útil para datasets desbalanceados.
* **Curva ROC (Receiver Operating Characteristic) e AUC (Area Under the Curve)**: A curva ROC plota a taxa de verdadeiros positivos contra a taxa de falsos positivos para diferentes limiares de classificação. A AUC representa a capacidade geral do modelo de discriminar entre as classes.

## 6. Interpretabilidade de Modelos
Entender *como* o modelo chega às suas previsões é importante para:
* Ganhar confiança no modelo.
* Identificar possíveis vieses ou problemas.
* Extrair insights agronômicos.
* **Técnicas**:
    * **Importância de Features (Feature Importance)**: Muitos modelos baseados em árvores (Random Forest, XGBoost) fornecem uma pontuação de importância para cada feature.
    * **SHAP (SHapley Additive exPlanations)**: Baseado na teoria dos jogos, calcula a contribuição de cada feature para uma predição individual.
    * **LIME (Local Interpretable Model-agnostic Explanations)**: Explica predições individuais aproximando o modelo complexo por um modelo interpretável localmente.
    * **Partial Dependence Plots (PDP)**: Mostram o efeito marginal de uma ou duas features na predição do modelo.

A avaliação final do modelo deve ser feita no conjunto de teste, que foi mantido separado durante todo o processo de desenvolvimento e ajuste.