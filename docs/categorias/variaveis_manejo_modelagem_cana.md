# Variáveis de Manejo Chave para Modelagem Preditiva da Cana-de-Açúcar
Atualizado em: 2025-05-12

## Objetivo
Este documento apresenta as principais variáveis de manejo agronômico que impactam significativamente a produtividade e a qualidade da cana-de-açúcar e são, portanto, cruciais como entradas para modelos preditivos. As referências são baseadas em dados como os de `talhoes_matriz_final_para_agentes.csv`.

## Principais Variáveis de Manejo

### Material Genético (Variedade)
* **`COD_VARIEDADE`**: Código ou nome que identifica a variedade de cana-de-açúcar cultivada.
* **`CICLO_VARIEDADE`**: Classificação do ciclo de maturação da variedade (e.g., precoce, média, tardia).
    * **Impacto**: Diferentes variedades possuem distintos potenciais produtivos, perfis de acumulação de sacarose, tolerância a estresses (doenças, pragas, seca), adaptação a diferentes ambientes de produção e exigências nutricionais. A escolha da variedade é uma decisão de manejo fundamental.

### Plantio e Estabelecimento do Canavial
* **`SISTEMA_PLANTIO`**: Método utilizado para o plantio (e.g., plantio convencional manual ou mecanizado, plantio de mudas pré-brotadas - MPB, Meiosi).
* **`ESPAÇAMENTO_PLANTIO`**: Distância entre os sulcos de plantio e, em alguns sistemas, entre as mudas dentro do sulco. Afeta a densidade populacional e a competição interplantas.
* **`DATA_PLANTIO`**: Data em que o canavial foi implantado. Juntamente com a data de colheita, define a idade da planta no primeiro ciclo.

### Ciclo e Idade do Canavial
* **`SAFRA`**: Refere-se ao ano agrícola da colheita.
* **`DATA_ULTIMO_CORTE`**: Data em que ocorreu a colheita anterior (para cana soca).
* **`NUM_CORTE`**: Número do corte do canavial (e.g., 0 para cana-planta, 1 para primeira soca, 2 para segunda soca, etc.).
    * **Impacto**: A produtividade e, por vezes, o ATR tendem a variar com o número de cortes (idade da soqueira), geralmente diminuindo em cortes mais avançados devido ao esgotamento do sistema radicular e maior incidência de falhas e pragas de solo.
* **Idade da cana no corte (meses)**: Calculada entre o plantio/corte anterior e a data da colheita atual. É uma variável crucial, pois o acúmulo de biomassa e sacarose é função do tempo e das condições ambientais durante o ciclo.

### Nutrição e Irrigação
* **`IRRIGACAO`**: Indica se o talhão recebe irrigação suplementar (Sim/Não ou o tipo de sistema de irrigação: aspersão, gotejamento, pivô central, sulco).
* **`FERTIRRIGAÇAO`**: Prática de aplicar fertilizantes dissolvidos na água de irrigação.
* **Adubação (Fertilização)**: Doses, fontes e épocas de aplicação de macronutrientes (N, P, K) e micronutrientes. Detalhes específicos sobre adubação de plantio e cobertura (adubação nitrogenada em soqueiras, por exemplo) são fundamentais.
    * **Impacto**: A nutrição adequada é vital para o crescimento, desenvolvimento e produção de sacarose. A irrigação visa suprir o déficit hídrico, especialmente em regiões com má distribuição de chuvas.

### Tratos Culturais e Fitossanidade
* **Controle de plantas daninhas**: Métodos (químico, mecânico) e épocas de controle.
* **Controle de pragas**: Principais pragas (e.g., broca-da-cana, sphenophorus, cigarrinha) e estratégias de controle (químico, biológico).
* **Controle de doenças**: Principais doenças (e.g., ferrugem, carvão, escaldadura) e estratégias de controle (variedades resistentes, fungicidas).
* **Uso de maturadores**: Aplicação de produtos químicos para induzir ou acelerar a maturação e o acúmulo de sacarose no final do ciclo.

### Colheita
* **`DATA_COLHEITA_PREVISTA`**: Data planejada para a realização da colheita.
* **`DATA_COLHEITA_REALIZADA`**: Data em que a colheita efetivamente ocorreu.
* **Tipo de colheita**: Manual ou mecanizada (crua ou queimada, embora a queima esteja em desuso).

### Histórico da Área
* Práticas culturais de safras anteriores, como rotação de culturas (e.g., com soja, amendoim) ou cultivo de adubos verdes, podem influenciar a saúde do solo e a produtividade da cana subsequente.