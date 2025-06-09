import pandas as pd
import numpy as np  # Não usado diretamente, mas matplotlib/scipy podem depender
# from datetime import datetime, timedelta # Não usado diretamente
from scipy.stats import linregress  # Importado e usado!
from typing import Dict, Any, List, Union, Optional, Literal  # Corrigido para ter todos e adiciona Literal
import logging
import os  # os.path.exists e os.path.dirname são usados
from pathlib import Path  # Boa prática para manipulação de caminhos
import matplotlib.pyplot as plt  # Import necessário para plt

from crewai.tools import tool  # CORRETO!

tool_logger = logging.getLogger(__name__)  # Consistente
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool(
    name="Simple Annual Time Series Trend Tool",  # Nome mais explícito
    description=(
        "Analisa tendências temporais simples em séries de dados anuais a partir de um dataset CSV. "
        "Primeiro, agrega os dados especificados ('value_columns') por ano, utilizando média ('mean') ou soma ('sum'). "
        "Em seguida, calcula uma linha de tendência linear (regressão linear) para cada série anual agregada. "
        "Gera gráficos de linha mostrando os dados anuais e a linha de tendência, e salva um relatório CSV "
        "com os parâmetros da regressão (slope, intercept, r_squared, p_value) e uma descrição da tendência."
    )
)
def simple_time_series_trend_tool(  # Nome da função Python
    file_path: str,
    date_column: str,
    # Lista de colunas numéricas para analisar a tendência
    value_columns: List[str],
    # Restringir a 'mean' ou 'sum'
    aggregation_method: Literal['mean', 'sum'] = 'mean',
    output_report_csv_path: str = "data/relatorios/exploracao_dados/tendencias_temporais_report.csv",  # Default OK
    # Default OK, subpasta
    output_plots_dir: str = "data/relatorios/exploracao_dados/visualizacoes/series_temporais/"
) -> Dict[str, Any]:  # Padronizado para retornar um dicionário
    """
    Analisa e visualiza tendências temporais anuais simples para múltiplas colunas de valor
    de um arquivo CSV, após agregá-las por ano (média ou soma).

    Args:
        file_path (str): Caminho do arquivo CSV de entrada. Espera-se que use ';' como separador.
        date_column (str): Nome da coluna no CSV que contém as informações de data/timestamp.
        value_columns (List[str]): Lista dos nomes das colunas numéricas para as quais a tendência anual
                                   será analisada.
        aggregation_method (Literal['mean', 'sum']): Método para agregar os dados anualmente
                                                    ('mean' para média, 'sum' para soma). Default: 'mean'.
        output_report_csv_path (str): Caminho para salvar o relatório CSV com os resultados da análise de tendência.
                                      Default: "data/relatorios/exploracao_dados/tendencias_temporais_report.csv".
        output_plots_dir (str): Diretório para salvar os gráficos de linha da tendência anual para cada value_column.
                                Default: "data/relatorios/exploracao_dados/visualizacoes/series_temporais/".

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro", "aviso"),
                        uma mensagem descritiva, o caminho do relatório CSV e uma lista com informações
                        dos plots gerados em caso de sucesso.
    """
    tool_logger.info(
        f"Iniciando análise de tendência temporal para arquivo: '{file_path}'. Colunas: {value_columns}, Método: {aggregation_method}.")

    try:
        input_file = Path(file_path)
        if not input_file.is_file():
            msg = f"Arquivo de entrada não encontrado em '{file_path}'."
            tool_logger.error(msg)
            return {"status": "erro_arquivo_nao_encontrado", "message": f"Erro Crítico: {msg}"}
    except Exception as e:
        msg = f"Erro ao verificar o arquivo de entrada: {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_verificacao_arquivo", "message": f"Erro Crítico: {msg}"}

        try:
            df = pd.read_csv(input_file, sep=';',
                             low_memory=False, encoding='latin1')
        except UnicodeDecodeError:
            tool_logger.warning(
                f"Falha ao ler '{input_file}' com latin1. Tentando com utf-8.")
            try:
                df = pd.read_csv(input_file, sep=';',
                                 low_memory=False, encoding='utf-8')
            except Exception as e_utf8:
                msg = f"Erro ao carregar CSV '{input_file}' com latin1 e utf-8: {e_utf8}"
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_leitura_csv", "message": f"Erro Crítico: {msg}"}

        tool_logger.info(f"Arquivo '{file_path}' carregado. Shape: {df.shape}")
        if df.empty:
            msg = "DataFrame vazio após carregamento. Análise de tendência não pode prosseguir."
            tool_logger.error(msg)
            return {"status": "erro_dataframe_vazio", "message": f"Erro Crítico: {msg}"}

        if date_column not in df.columns:
            msg = f"Coluna de data '{date_column}' não encontrada no dataset. Colunas disponíveis: {df.columns.tolist()}"
            tool_logger.error(msg)
            return {"status": "erro_coluna_data_ausente", "message": f"Erro Crítico: {msg}"}

        df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
        if df[date_column].isnull().all():
            msg = f"Todos os valores na coluna de data '{date_column}' são inválidos ou nulos após conversão."
            tool_logger.error(msg)
            return {"status": "erro_datas_invalidas", "message": f"Erro Crítico: {msg}"}

        df['year'] = df[date_column].dt.year  # Extrai o ano

        # Cria diretórios de saída
        plots_dir_path = Path(output_plots_dir)
        report_path_obj = Path(output_report_csv_path)
        plots_dir_path.mkdir(parents=True, exist_ok=True)
        report_path_obj.parent.mkdir(parents=True, exist_ok=True)
        tool_logger.info(
            f"Diretórios de output verificados/criados: Plots em '{plots_dir_path}', Relatório em '{report_path_obj.parent}'.")

        trend_analysis_results = []
        saved_plots_info_list: List[Dict[str, str]] = []

        if not value_columns:
            msg = "Nenhuma 'value_columns' especificada para análise de tendência."
            tool_logger.warning(msg)
            return {"status": "aviso_sem_value_columns", "message": msg}

        for value_col_name in value_columns:
            current_col_results = {
                "coluna_valor": value_col_name, "status_analise": "Pendente"}
            if value_col_name not in df.columns:
                current_col_results["status_analise"] = "Coluna de valor não encontrada"
                tool_logger.warning(
                    f"Coluna de valor '{value_col_name}' não encontrada. Pulando.")
                trend_analysis_results.append(current_col_results)
                continue

            if not pd.api.types.is_numeric_dtype(df[value_col_name]):
                current_col_results["status_analise"] = "Coluna de valor não é numérica"
                tool_logger.warning(
                    f"Coluna de valor '{value_col_name}' não é numérica. Pulando.")
                trend_analysis_results.append(current_col_results)
                continue

            # Agregação anual
            # Remove NaNs antes de agrupar para evitar erros
            df_col_no_na = df.dropna(subset=['year', value_col_name])
            if aggregation_method == 'sum':
                yearly_aggregated_data = df_col_no_na.groupby(
                    'year')[value_col_name].sum()
            elif aggregation_method == 'mean':
                yearly_aggregated_data = df_col_no_na.groupby(
                    'year')[value_col_name].mean()
            else:
                current_col_results[
                    "status_analise"] = f"Método de agregação '{aggregation_method}' inválido"
                tool_logger.error(
                    f"Método de agregação '{aggregation_method}' inválido para coluna '{value_col_name}'. Use 'mean' ou 'sum'.")
                trend_analysis_results.append(current_col_results)
                continue

            # yearly_aggregated_data já é uma Series com 'year' como índice.
            # linregress precisa de pelo menos 2 pontos
            if yearly_aggregated_data.empty or len(yearly_aggregated_data) < 2:
                current_col_results["status_analise"] = "Dados insuficientes para análise de tendência após agregação/dropna"
                tool_logger.warning(
                    f"Dados insuficientes para análise de tendência da coluna '{value_col_name}'.")
                trend_analysis_results.append(current_col_results)
                continue

            # Análise de regressão linear
            # X são os anos (índice de yearly_aggregated_data), Y são os valores agregados
            years_for_regression = yearly_aggregated_data.index.values.astype(
                float)  # Garante que seja float para linregress
            values_for_regression = yearly_aggregated_data.values

            slope, intercept, r_value, p_value, std_err = linregress(
                years_for_regression, values_for_regression)

            trend_description = "Estável"
            if p_value < 0.05:  # Verifica significância estatística da tendência
                trend_description = "⬆️ Crescimento Significativo" if slope > 0 else "⬇️ Queda Significativa"
            elif p_value < 0.10:  # Tendência marginal
                trend_description = "↗️ Tendência Marginal de Crescimento" if slope > 0 else "↘️ Tendência Marginal de Queda"

            current_col_results.update({
                "aggregation_method_used": aggregation_method,
                # Lista dos anos efetivamente usados
                "anos_analisados": years_for_regression.tolist(),
                "slope_coef_angular": round(slope, 4),
                "intercept": round(intercept, 4),
                "r_squared_determinacao": round(r_value**2, 4),
                "p_value_significancia": round(p_value, 4),
                "std_err_erro_padrao_slope": round(std_err, 4),
                "trend_description_interpretada": trend_description,
                "status_analise": "Analisada com Sucesso"
            })
            trend_analysis_results.append(current_col_results)

            # Geração do Plot
            sanitized_col_name = "".join(
                c if c.isalnum() else "_" for c in value_col_name)
            plot_filename = f"{sanitized_col_name}_tendencia_anual_{aggregation_method}.png"
            plot_full_path = plots_dir_path / plot_filename

            plt.figure(figsize=(12, 7))
            plt.plot(yearly_aggregated_data.index, yearly_aggregated_data.values, marker='o',
                     linestyle='-', label=f'{value_col_name} ({aggregation_method.capitalize()} Anual)')
            plt.plot(yearly_aggregated_data.index, intercept + slope *
                     yearly_aggregated_data.index, "r--", label=f"Linha de Tendência (p={p_value:.3f})")

            plt.title(
                f"Tendência Anual de '{value_col_name}' (Agregação por {aggregation_method.capitalize()})", fontsize=14)
            plt.xlabel("Ano", fontsize=12)
            plt.ylabel(f"Valor Agregado({aggregation_method.capitalize()}) de {value_col_name}", fontsize=12)
            plt.legend()
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()
            try:
                plt.savefig(plot_full_path, dpi=100)
                tool_logger.info(
                    f"Plot de tendência para '{value_col_name}' salvo em: {plot_full_path}")
                saved_plots_info_list.append(
                    {"coluna_analisada": value_col_name, "caminho_plot": str(plot_full_path)})
            except Exception as e_save_plot:
                tool_logger.error(
                    f"Erro ao salvar plot de tendência para '{value_col_name}': {e_save_plot}", exc_info=True)
            finally:
                plt.close()

        if not trend_analysis_results:  # Se nenhuma coluna foi processada com sucesso
            msg = "Nenhuma coluna pôde ser analisada para tendência."
            tool_logger.error(msg)
            return {"status": "erro_nenhuma_coluna_analisada", "message": msg}

        # Salvar relatório CSV
        summary_df = pd.DataFrame(trend_analysis_results)
        summary_df.to_csv(report_path_obj, sep=';',
                          decimal='.', index=False, encoding='utf-8')
        tool_logger.info(
            f"Relatório de análise de tendência salvo em '{report_path_obj}'")

        final_message = (
            f"Análise de tendência temporal concluída para {len(value_columns)} coluna(s) solicitada(s). "
            f"Relatório CSV salvo em: '{str(report_path_obj)}'. "
            f"{len(saved_plots_info_list)} plots gerados em: '{str(plots_dir_path)}'."
        )
        return {
            "status": "sucesso",
            "message": final_message,
            "report_csv_path": str(report_path_obj),
            "plots_directory": str(plots_dir_path),
            "plots_generated_details": saved_plots_info_list
        }

    except pd.errors.EmptyDataError:
        msg = f"O arquivo CSV '{file_path}' está vazio."
        tool_logger.error(msg)
        return {"status": "erro_arquivo_vazio", "message": f"Erro Crítico: {msg}"}
    except Exception as e:
        msg = f"Erro inesperado durante a análise de tendência temporal para '{file_path}': {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_tendencia", "message": f"Erro Crítico: {msg}"}
