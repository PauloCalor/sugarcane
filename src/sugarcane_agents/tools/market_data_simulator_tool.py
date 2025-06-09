# src/sugarcane_agents/tools/market_data_simulator_tool.py
from crewai.tools import tool
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, Any, List

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Market Data Simulator Tool")
def market_data_simulator_tool(num_dias_historico: int = 365) -> Dict[str, Any]:
    """
    Simula dados históricos de mercado (preços nacionais/internacionais, volumes) e
    notícias de impacto para as commodities Açúcar e Etanol. Retorna um dicionário
    contendo dois dataframes (como listas de dicionários): df_precos_simulados e
    df_noticias_simuladas.
    """


def market_data_simulator_tool(  # Nome da função Python
    num_dias_historico: int = 365
) -> Dict[str, Any]:  # Padronizado para retornar um dicionário com status e dados
    """
    Gera DataFrames Pandas com dados simulados de mercado para as commodities Açúcar e Etanol.
    Inclui séries temporais de preços nacionais e internacionais, volumes negociados,
    e um conjunto de notícias simuladas com potencial impacto.

    A simulação de preços incorpora uma tendência base, componente de sazonalidade e ruído aleatório.
    Os preços internacionais são derivados dos preços nacionais com um fator de conversão e variabilidade.
    As notícias são selecionadas de uma lista predefinida e distribuídas aleatoriamente ao longo do período.

    Args:
        num_dias_historico (int): Número de dias no passado para os quais os dados de mercado
                                  serão simulados. Default: 365.

    Returns:
        Dict[str, Any]: Um dicionário contendo:
            - "status" (str): "sucesso" ou "erro_simulacao".
            - "message" (str): Mensagem descritiva do resultado.
            - "df_precos_simulados" (pd.DataFrame): DataFrame com os dados de preços simulados.
                                                    Vazio em caso de erro.
            - "df_noticias_simuladas" (pd.DataFrame): DataFrame com as notícias simuladas.
                                                     Vazio em caso de erro.
    """
    try:
        tool_logger.info(
            f"Iniciando simulação de dados de mercado para {num_dias_historico} dias.")

        if not (isinstance(num_dias_historico, int) and num_dias_historico > 0):
            msg = "'num_dias_historico' deve ser um inteiro positivo."
            tool_logger.error(msg)
            return {"status": "erro_parametro", "message": f"Erro Crítico: {msg}", "df_precos_simulados": pd.DataFrame(), "df_noticias_simuladas": pd.DataFrame()}

        data_final = datetime.now()
        # -1 para incluir data_final no range de num_dias_historico
        data_inicial = data_final - timedelta(days=num_dias_historico - 1)
        datas = pd.date_range(start=data_inicial, end=data_final, freq="D")

        # Configurações iniciais para simulação de preços
        # Preço inicial ou uma média de referência
        preco_base = {"Açúcar": 21.50, "Etanol": 3.20}
        # Pequeno fator de tendência diária
        tendencia_diaria = {"Açúcar": 0.00015, "Etanol": 0.00025}
        # Amplitude da sazonalidade como % do preço
        amplitude_sazonal = {"Açúcar": 0.03, "Etanol": 0.05}
        # Mês de referência para o pico da sazonalidade
        fase_sazonal_mes = {"Açúcar": 4, "Etanol": 1.5}
        # Desvio padrão do ruído como % do preço
        volatilidade_ruido = {"Açúcar": 0.015, "Etanol": 0.02}

        np.random.seed(int(data_final.timestamp()) % (2**32 - 1))

        registros_precos = []

        for commodity in ["Açúcar", "Etanol"]:
            preco_dia_anterior = preco_base[commodity]
            for data_atual in datas:
                dia_do_ano = data_atual.timetuple().tm_yday

                # Componente de tendência
                fator_tendencia = (
                    data_atual - data_inicial).days * tendencia_diaria[commodity]

                # Componente de sazonalidade (onda senoidal mais suave)
                sazonal = amplitude_sazonal[commodity] * np.sin(2 * np.pi * (
                    dia_do_ano / 365.25 - fase_sazonal_mes[commodity] / 12))

                # Componente de ruído
                ruido = np.random.normal(0, volatilidade_ruido[commodity])

                # Cálculo do preço
                preco_atual_calculado = preco_dia_anterior * \
                    (1 + fator_tendencia + sazonal + ruido)
                # Garante um piso para o preço (ex: não muito abaixo do inicial)
                preco_atual_calculado = max(
                    preco_atual_calculado, preco_base[commodity] * 0.7)
                preco_dia_anterior = preco_atual_calculado  # Atualiza para o próximo dia

                volume = (
                    np.random.randint(800, 6000) if commodity == "Açúcar"
                    else np.random.randint(4000, 25000)
                )

                registros_precos.append({
                    "data": data_atual,
                    "commodity": commodity,
                    "preco_nacional": round(preco_atual_calculado, 2),
                    "unidade_nacional": "R$/saca_50kg" if commodity == "Açúcar" else "R$/litro",
                    "volume_negociado_dia": int(volume)  # Garante int
                })

        df_precos = pd.DataFrame(registros_precos)
        df_precos['data'] = pd.to_datetime(
            df_precos['data'])  # Garante o tipo correto

        # Simulação de Preços Internacionais (baseado no nacional com alguma variação)
        def simular_preco_internacional(row):
            taxa_cambio_simulada = np.random.uniform(
                4.8, 5.2)  # Simula flutuação cambial
            if row["commodity"] == "Açúcar":  # R$/saca_50kg para USD_cents/lb
                # 1 saca = 50 kg; 1 kg = 2.20462 lbs; 1 saca = 110.231 lbs
                # Preço em R$/lb = preco_nacional / 110.231
                # Preço em USD/lb = (preco_nacional / 110.231) / taxa_cambio_simulada
                # Preço em USD_cents/lb = ((preco_nacional / 110.231) / taxa_cambio_simulada) * 100
                preco_usd_cents_lb = (
                    row["preco_nacional"] / 110.231 / taxa_cambio_simulada) * 100
                # Adiciona pequena variação
                return round(preco_usd_cents_lb * np.random.uniform(0.95, 1.05), 2)
            elif row["commodity"] == "Etanol":  # R$/litro para USD/galão
                # 1 galão = 3.78541 litros
                # Preço em R$/galão = preco_nacional * 3.78541
                # Preço em USD/galão = (preco_nacional * 3.78541) / taxa_cambio_simulada
                preco_usd_galao = (row["preco_nacional"]
                                   * 3.78541 / taxa_cambio_simulada)
                # Adiciona pequena variação
                return round(preco_usd_galao * np.random.uniform(0.95, 1.05), 2)
            return None

        df_precos["preco_internacional"] = df_precos.apply(
            simular_preco_internacional, axis=1)
        df_precos["unidade_internacional"] = df_precos["commodity"].apply(
            lambda c: "USD_cents/lb" if c == "Açúcar" else "USD/galão"
        )

        # Simulação de Notícias
        noticias_base = {
            "Açúcar": [
                ("Alta demanda asiática impulsiona cotações do açúcar.", "Positivo"),
                ("Estimativa de supersafra na Índia pressiona os preços globais.", "Negativo"),
                ("Condições climáticas favoráveis no Brasil melhoram perspectiva da safra.", "Positivo"),
                ("Relatório indica aumento do consumo global de açúcar.", "Positivo"),
                ("Índia anuncia restrições à exportação de açúcar.", "Positivo"),
                ("Seca prolongada no Centro-Sul do Brasil pode reduzir a oferta.", "Positivo"),
                ("Estoques globais de açúcar atingem nível mais alto em 3 anos.", "Negativo"),
                ("Subsídios à produção de beterraba na Europa podem afetar mercado.", "Neutro"),
                ("Aumento do preço do petróleo pode tornar o etanol mais competitivo, desviando cana do açúcar.",
                 "Positivo para Etanol, Negativo para Açúcar"),
            ],
            "Etanol": [
                ("Aumento no preço da gasolina eleva paridade a favor do etanol.", "Positivo"),
                ("Governo anuncia aumento da mistura de etanol na gasolina.", "Positivo"),
                ("Entressafra da cana limita produção e oferta de etanol hidratado.",
                 "Positivo para Preço"),
                ("Forte produção de etanol de milho nos EUA aumenta oferta global.",
                 "Negativo para Preço"),
                ("Demanda por etanol para fins industriais e sanitizantes permanece aquecida.", "Positivo"),
                ("Usinas maximizam produção de açúcar em detrimento do etanol devido a prêmios no mercado externo.",
                 "Negativo para Oferta de Etanol"),
                ("Avanços tecnológicos reduzem custo de produção do etanol celulósico.",
                 "Neutro a longo prazo, pode aumentar oferta"),
                ("Crise econômica global reduz consumo de combustíveis.", "Negativo"),
            ]
        }
        noticias_registros = []
        # Garante que o número de notícias não exceda os dias disponíveis ou o total de notícias base
        num_noticias_por_commodity = min(
            len(datas) // len(noticias_base.keys()), np.random.randint(5, 15))

        for commodity, lista_noticias_impactos in noticias_base.items():
            if not lista_noticias_impactos:
                continue

            # Seleciona um subconjunto aleatório de datas para as notícias desta commodity
            datas_para_noticias_commodity = np.random.choice(
                datas, size=min(num_noticias_por_commodity, len(datas)), replace=False)

            for data_noticia in datas_para_noticias_commodity:
                noticia_texto, impacto_declarado = np.random.choice(
                    lista_noticias_impactos)  # Escolhe uma notícia e seu impacto da lista
                noticias_registros.append({
                    "data": data_noticia,
                    "commodity": commodity,
                    "noticia": noticia_texto,
                    "impacto_potencial": impacto_declarado  # Usa o impacto predefinido
                })

        df_noticias = pd.DataFrame(noticias_registros)
        if not df_noticias.empty:
            df_noticias['data'] = pd.to_datetime(df_noticias['data'])
            df_noticias = df_noticias.sort_values(
                by="data").reset_index(drop=True)
        else:  # Cria DataFrame vazio com colunas se nenhuma notícia foi gerada
            df_noticias = pd.DataFrame(
                columns=['data', 'commodity', 'noticia', 'impacto_potencial'])

        tool_logger.info(
            f"Simulação concluída. {len(df_precos)} registros de preços e {len(df_noticias)} notícias geradas."
        )
        return {
            "status": "sucesso",
            "message": f"Simulação de dados de mercado concluída. {len(df_precos)} registros de preços e {len(df_noticias)} notícias geradas.",
            # Retorna como lista de dicts
            "df_precos_simulados": df_precos.to_dict(orient='records'),
            # Retorna como lista de dicts
            "df_noticias_simuladas": df_noticias.to_dict(orient='records')
        }

    except Exception as e:
        tool_logger.error(
            f"Erro na simulação de dados de mercado: {e}", exc_info=True)
        return {
            "status": "erro_simulacao",
            "message": f"Erro crítico na simulação: {str(e)}",
            "df_precos_simulados": [],  # Retorna lista vazia em caso de erro
            "df_noticias_simuladas": []  # Retorna lista vazia em caso de erro
        }
