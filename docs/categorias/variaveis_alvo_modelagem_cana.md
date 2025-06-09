# Variáveis Alvo (Targets) para Modelagem Preditiva na Cana-de-Açúcar
Atualizado em: 2025-05-12

## Objetivo
Este documento define os principais indicadores de produtividade e qualidade da cana-de-açúcar que são tipicamente os alvos (variáveis dependentes ou outputs) em modelos preditivos desenvolvidos para o setor sucroenergético, conforme observado em `talhoes_matriz_final_para_agentes.csv`.

## Principais Variáveis Alvo

Os modelos preditivos na cultura da cana-de-açúcar visam estimar um ou mais dos seguintes indicadores-chave:

1.  **Produtividade Agrícola (TCH - Toneladas de Cana por Hectare)**
    * **Definição**: Representa a massa de colmos de cana-de-açúcar colhida por unidade de área (geralmente expressa em toneladas por hectare).
    * **Variáveis no Projeto**:
        * `PRODUTIVIDADE_ESTIMADA_TCH`: Valor de TCH previsto por modelos ou estimativas agronômicas.
        * `PRODUTIVIDADE_REALIZADA_TCH`: Valor de TCH efetivamente medido após a colheita. É o principal alvo para modelos de previsão de produtividade.
    * **Importância**: É o indicador fundamental da eficiência produtiva da lavoura.

2.  **Qualidade da Matéria-Prima (ATR - Açúcares Totais Recuperáveis)**
    * **Definição**: Indica a quantidade total de açúcares (principalmente sacarose) que pode ser teoricamente recuperada da cana no processo industrial. É expresso em kg de ATR por tonelada de cana (kg ATR/ton cana).
    * **Variáveis no Projeto**:
        * `ATR_ESTIMADO`: Valor de ATR previsto.
        * `ATR_REALIZADO`: Valor de ATR medido na indústria a partir das amostras de cana recebidas do talhão. É o principal alvo para modelos de previsão de qualidade.
    * **Componentes**: O cálculo do ATR geralmente considera a Pol (sacarose aparente), o Brix (sólidos solúveis totais) e a fibra da cana.
    * **Importância**: Impacta diretamente o rendimento industrial de açúcar e/ou etanol.

3.  **Produtividade Industrial (TAH - Toneladas de ATR por Hectare)**
    * **Definição**: É o produto da produtividade agrícola (TCH) pela qualidade da matéria-prima (ATR), geralmente expresso em toneladas de ATR por hectare (TAH = TCH * ATR / 1000).
    * **Variáveis no Projeto**:
        * `TAH_ESTIMADO`: Valor de TAH previsto.
        * `TAH_REALIZADO`: Valor de TAH calculado a partir do TCH e ATR realizados.
    * **Importância**: Representa a quantidade de açúcar recuperável por unidade de área, sendo um indicador composto crucial para a rentabilidade da produção.

4.  **Outros Indicadores de Qualidade (menos comuns como alvos diretos de modelos complexos, mas importantes)**
    * **Pol (% cana)**: Percentagem de sacarose aparente na cana.
    * **Fibra (% cana)**: Conteúdo de material lignocelulósico na cana. Impacta a moagem e a cogeração de energia a partir do bagaço.
    * **Pureza do caldo**: Relação entre Pol e Brix do caldo, indica a proporção de sacarose nos sólidos solúveis.

A escolha da variável alvo principal dependerá dos objetivos específicos do modelo preditivo. Em muitos casos, modelos separados podem ser desenvolvidos para TCH e ATR, e o TAH pode ser calculado a partir dessas previsões.