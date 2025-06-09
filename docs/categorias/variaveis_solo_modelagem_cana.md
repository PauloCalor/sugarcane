# Variáveis do Solo Chave para Modelagem Preditiva da Cana-de-Açúcar
Atualizado em: 2025-05-12

## Objetivo
Este documento descreve as características e variáveis do solo que são relevantes para a modelagem preditiva da produtividade e qualidade da cana-de-açúcar, referenciando dados como os de `talhoes_matriz_final_para_agentes.csv`.

## Principais Variáveis do Solo

### Tipo e Textura do Solo
* **`TEXTURA_SOLO`**: Refere-se à proporção relativa das partículas de areia, silte e argila no solo (e.g., argiloso, arenoso, franco-argiloso). A textura influencia diretamente:
    * **Capacidade de Retenção de Água (CRA)**: Solos argilosos geralmente retêm mais água que solos arenosos.
    * **Aeração**: Solos arenosos tendem a ser mais bem aerados.
    * **Capacidade de Troca Catiônica (CTC)**: Influencia a disponibilidade de nutrientes.
    * **Susceptibilidade à compactação e erosão**.

### Ambiente de Produção
* **`AMBIENTE_PRODUCAO`**: Classificação da capacidade produtiva intrínseca de uma área ou talhão. Esta classificação geralmente embute uma combinação de fatores como:
    * **Fertilidade natural do solo**: Teores de matéria orgânica, macronutrientes (N, P, K) e micronutrientes.
    * **Profundidade efetiva do solo**: Espaço disponível para o desenvolvimento radicular.
    * **Declividade e relevo**: Impactam o manejo, a erosão e a drenagem.
    * **Impedimentos físicos ou químicos**: Presença de camadas compactadas, acidez elevada, salinidade, etc.
    Os ambientes são frequentemente categorizados (e.g., A, B, C, D, E) para orientar o manejo varietal e as práticas agronômicas.

### Propriedades Químicas (geralmente de análises laboratoriais)
* **pH do solo**: Indica a acidez ou alcalinidade, afetando a disponibilidade de nutrientes e a atividade microbiana.
* **Matéria Orgânica (MO)**: Contribui para a estrutura do solo, retenção de água e nutrientes, e atividade biológica.
* **Macronutrientes**: Teores disponíveis de Nitrogênio (N), Fósforo (P), Potássio (K), Cálcio (Ca), Magnésio (Mg) e Enxofre (S).
* **Micronutrientes**: Teores disponíveis de Boro (B), Cobre (Cu), Ferro (Fe), Manganês (Mn), Molibdênio (Mo) e Zinco (Zn).

### Propriedades Físicas (além da textura)
* **Densidade do solo**: Pode indicar níveis de compactação.
* **Porosidade**: Espaço poroso disponível para água e ar.
* **Condutividade hidráulica**: Capacidade do solo de transmitir água.
* **Umidade atual do solo**: Conteúdo de água no solo em um determinado momento, crucial para o manejo da irrigação e para entender o status hídrico da planta.