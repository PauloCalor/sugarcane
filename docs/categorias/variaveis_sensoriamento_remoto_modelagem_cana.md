# Variáveis de Sensoriamento Remoto para Modelagem Preditiva da Cana-de-Açúcar
Atualizado em: 2025-05-12

## Objetivo
Este documento explora o uso de variáveis derivadas de técnicas de sensoriamento remoto como entradas potenciais e valiosas para modelos preditivos na cultura da cana-de-açúcar, visando a agricultura de precisão.

## Introdução ao Sensoriamento Remoto na Agricultura
O sensoriamento remoto (SR) refere-se à obtenção de informações sobre alvos na superfície terrestre sem contato físico direto, utilizando sensores a bordo de satélites, aeronaves (incluindo VANTs/Drones) ou plataformas terrestres. Na agricultura, o SR permite monitorar a saúde e o desenvolvimento das culturas em larga escala e com alta frequência temporal.

## Principais Variáveis Derivadas de SR

### Índices de Vegetação (IVs)
São combinações matemáticas de diferentes bandas espectrais (geralmente no visível e infravermelho próximo) que realçam características da vegetação.
* **NDVI (Normalized Difference Vegetation Index)**: Um dos IVs mais comuns, correlaciona-se com a densidade da cobertura vegetal, vigor e atividade fotossintética.
    * Fórmula: $NDVI = (NIR - Red) / (NIR + Red)$
* **EVI (Enhanced Vegetation Index)**: Similar ao NDVI, mas com correções para influências atmosféricas e do solo, sendo mais sensível em áreas de alta biomassa.
* **SAVI (Soil Adjusted Vegetation Index)**: Minimiza os efeitos do brilho do solo em áreas com dossel vegetal esparso.
* **Outros IVs**: Existem diversos outros índices específicos para estimar clorofila (e.g., MCARI, TCARI), conteúdo de água na vegetação (e.g., NDWI, MSI), entre outros.
    * **Aplicação**: Séries temporais de IVs podem ser usadas para monitorar a curva de crescimento da cana, identificar anomalias, estimar biomassa e, consequentemente, TCH.

### Temperatura da Superfície do Dossel (LST - Land Surface Temperature)
Medida através de sensores termais, a LST do dossel vegetal pode indicar:
* **Estresse Hídrico**: Plantas sob estresse hídrico tendem a fechar seus estômatos, reduzindo a transpiração e aumentando a temperatura da folha.
* **Variabilidade espacial**: Ajuda a identificar zonas de manejo com diferentes condições hídricas.

### Dados de Radar (SAR - Synthetic Aperture Radar)
Sensores de radar ativos emitem micro-ondas e medem o sinal retroespalhado.
* **Vantagens**: Capacidade de operar sob quaisquer condições atmosféricas (dia/noite, com ou sem nuvens).
* **Aplicações**:
    * Estimativa de **biomassa** e altura da cultura.
    * Monitoramento da **umidade do solo** e da vegetação.
    * Identificação de áreas com acamamento.

### Dados de LiDAR (Light Detection and Ranging)
Tecnologia ativa que emite pulsos de laser para medir distâncias e criar modelos tridimensionais precisos.
* **Aplicações**:
    * Estimativa precisa de **altura de plantas** e **estrutura do dossel**.
    * Criação de Modelos Digitais de Terreno (MDT) e Superfície (MDS) de alta resolução.
    * Estimativa de biomassa.

## Integração em Modelos Preditivos
As variáveis de SR podem ser integradas como features em modelos de machine learning:
* **Como médias ou valores pontuais**: Valor de NDVI em uma data específica ou média durante um período crítico.
* **Como séries temporais**: Sequência de valores de IVs ao longo do ciclo da cultura, analisadas por modelos como LSTMs ou RNNs.
* **Combinadas com dados de campo**: Para calibrar e validar os modelos.

O uso de SR oferece um grande potencial para enriquecer os modelos preditivos com informações espacialmente explícitas e temporalmente densas sobre o estado da cultura.