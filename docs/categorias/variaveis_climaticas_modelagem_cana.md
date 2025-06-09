# Variáveis Climáticas Chave para Modelagem Preditiva da Cana-de-Açúcar
Atualizado em: 2025-05-12

## Objetivo
Este documento detalha as principais variáveis climáticas e sua importância como entradas (features) para modelos preditivos de produtividade e qualidade na cultura da cana-de-açúcar, com base nos dados disponíveis no projeto `sugarcane_mvp` (ex: `talhoes_matriz_clima.csv`).

## Principais Variáveis Climáticas

### Temperatura
* **`TEMP_MAX_C`**: Temperatura máxima diária ($^{\circ}C$). Extremos de temperatura podem causar estresse térmico.
* **`TEMP_MIN_C`**: Temperatura mínima diária ($^{\circ}C$). Baixas temperaturas podem afetar o desenvolvimento e, em casos extremos, causar danos por geada.
* **`TEMP_MEDIA_C`**: Temperatura média diária ($^{\circ}C$). Influencia diretamente a taxa de processos metabólicos e o desenvolvimento da planta.
* **Graus-dia acumulados**: Calculado a partir das temperaturas base da cultura, é um indicador crucial do desenvolvimento fenológico e acumulação de biomassa.

### Precipitação
* **`PRECIPITACAO_MM`**: Precipitação pluviométrica diária (mm). Principal fonte de água para a cultura em regime de sequeiro.
* **Distribuição e intensidade da chuva**: Tão importante quanto o total acumulado, a forma como a chuva se distribui ao longo do ciclo é crucial. Chuvas intensas podem causar erosão e perdas, enquanto períodos secos prolongados (veranicos) causam estresse hídrico.

### Umidade Relativa
* **`UMIDADE_RELATIVA_PERC`**: Umidade relativa do ar (%). Afeta a taxa de transpiração da planta e a incidência de algumas doenças.

### Radiação Solar
* **`RADIACAO_SOLAR_MJ_M2`**: Radiação solar global incidente ($MJ/m^2/dia$). É a fonte de energia para a fotossíntese. A interceptação de radiação pelo dossel está diretamente relacionada à produção de biomassa.

### Vento
* **`VELOCIDADE_VENTO_M_S`**: Velocidade do vento ($m/s$). Influencia a evapotranspiração e pode causar danos físicos às plantas (acamamento) em velocidades elevadas.

### Evapotranspiração (ET)
* **Evapotranspiração de Referência (ET0)** e **Evapotranspiração da Cultura (ETc)**: Indicam a demanda hídrica da cultura. A ETc é calculada a partir da ET0 e do coeficiente da cultura (Kc), que varia com o estágio fenológico. O balanço entre a precipitação/irrigação e a ETc determina a disponibilidade hídrica para a planta.