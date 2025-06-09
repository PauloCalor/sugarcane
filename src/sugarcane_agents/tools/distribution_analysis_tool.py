from crewai.tools import tool  # CORRETO!
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats  # Necessário para o teste de Shapiro-Wilk
import os
import logging
from typing import List, Dict, Any, Optional, Union  # Adicionado Dict, Any, Union
from pathlib import Path  # Boa prática para manipulação de caminhos

# Configuração do logger
logger_tool = logging.getLogger(__name__)
if not logger_tool.handlers:
    logger_tool.addHandler(logging.StreamHandler())
    logger_tool.setLevel(logging.INFO)


@tool("Data Distribution Analysis Tool")  # Nome para o agente
def distribution_analysis_tool(  # Nome da função Python
    file_path: str,
    columns_to_analyze: List[str],
    output_report_csv_path: str = "data/relatorios/exploracao_dados/distribuicao_report.csv",  # Default OK
    # Default OK, subpasta visualizacoes
    output_plots_dir: str = "data/relatorios/exploracao_dados/visualizacoes/distribuicoes/"
) -> Union[str, Dict[str, Any]]:  # Padronizando o retorno para dicionário
    """
    Analisa a distribuição de colunas numéricas especificadas em um arquivo CSV.
    Para cada coluna numérica válida, esta ferramenta:
    1. Calcula estatísticas descritivas chave (média, mediana, desvio padrão, min, max, quartis, IQR).
    2. Realiza o teste de normalidade de Shapiro-Wilk para avaliar se os dados seguem uma distribuição normal.
    3. Gera e salva um histograma com uma estimativa de densidade do kernel (KDE) para visualizar a distribuição.
    4. Compila todas as estatísticas e resultados do teste de normalidade em um relatório CSV.
    Os plots são salvos individualmente no diretório de plots especificado.

    Args:
        file_path (str): Caminho do arquivo CSV de entrada a ser analisado.
                         Espera-se que use ';' como separador e encoding 'latin1' (ou inferido pelo pandas).
        columns_to_analyze (List[str]): Uma lista com os nomes das colunas numéricas do CSV
                                        que devem ser analisadas.
        output_report_csv_path (str): Caminho completo onde o relatório CSV consolidado com as
                                      estatísticas de distribuição será salvo.
                                      Default: "data/relatorios/exploracao_dados/distribuicao_report.csv".
        output_plots_dir (str): Diretório onde os gráficos de distribuição (histogramas/KDE)
                                para cada coluna analisada serão salvos.
                                Default: "data/relatorios/exploracao_dados/visualizacoes/distribuicoes/".

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso", "erro", "aviso"),
                        uma mensagem descritiva, e os caminhos para o relatório CSV e o diretório de plots
                        em caso de sucesso.
    """
    logger_tool.info(
        f"Iniciando análise de distribuição para colunas {columns_to_analyze} no arquivo '{file_path}'"
    )

    try:
        input_file = Path(file_path)
        if not input_file.is_file():
            msg = f"Arquivo de entrada não encontrado em '{file_path}'."
            logger_tool.error(msg)
            return {"status": "erro_arquivo_nao_encontrado", "message": f"Erro Crítico: {msg}"}

        # Considerar adicionar encoding='latin1' se for o padrão dos seus CSVs.
        # Se não, o pandas tentará inferir.
        df = pd.read_csv(input_file, sep=';', low_memory=False)
        logger_tool.info(f"Arquivo '{file_path}' carregado. Shape: {df.shape}")

        # Cria diretórios de saída se não existirem
        Path(output_plots_dir).mkdir(parents=True, exist_ok=True)
        Path(output_report_csv_path).parent.mkdir(parents=True, exist_ok=True)

        results_summary = []
        saved_plots_paths = []  # Para rastrear os caminhos dos plots salvos

        if not columns_to_analyze:
            msg = "Nenhuma coluna especificada para análise em 'columns_to_analyze'."
            logger_tool.warning(msg)
            return {"status": "aviso_sem_colunas_para_analise", "message": msg}

        for col in columns_to_analyze:
            if col not in df.columns:
                logger_tool.warning(
                    f"Coluna '{col}' especificada para análise não encontrada no DataFrame. Pulando.")
                results_summary.append(
                    {"coluna": col, "status_analise": "Coluna não encontrada", "normalidade_shapiro_wilk": "N/A"})
                continue

            if not pd.api.types.is_numeric_dtype(df[col]):
                logger_tool.warning(
                    f"Coluna '{col}' não é numérica e será pulada na análise de distribuição.")
                results_summary.append(
                    {"coluna": col, "status_analise": "Não numérica", "normalidade_shapiro_wilk": "N/A"})
                continue

            data_col = df[col].dropna()
            if data_col.empty:
                logger_tool.warning(
                    f"Coluna '{col}' está vazia ou contém apenas NaNs. Pulando análise de distribuição.")
                results_summary.append(
                    {"coluna": col, "status_analise": "Sem dados válidos", "normalidade_shapiro_wilk": "N/A"})
                continue

            # Evitar erro no Shapiro-Wilk para amostras muito pequenas ou com variância zero
            if len(data_col) < 3 or data_col.nunique() < 2:
                logger_tool.warning(
                    f"Coluna '{col}' tem menos de 3 amostras ou variância zero após dropna. Teste de Shapiro não aplicável.")
                shapiro_stat, shapiro_p_value, normality = None, None, "Não aplicável (amostra pequena/variância zero)"
            else:
                try:
                    shapiro_stat, shapiro_p_value = stats.shapiro(data_col)
                    normality = "Normal (p > 0.05)" if shapiro_p_value > 0.05 else "Não Normal (p <= 0.05)"
                except Exception as e_shapiro:  # Captura exceções específicas do shapiro se necessário
                    logger_tool.warning(
                        f"Erro ao executar teste de Shapiro-Wilk para a coluna '{col}': {e_shapiro}")
                    shapiro_stat, shapiro_p_value, normality = None, None, "Erro no teste"

            desc_stats = data_col.describe()
            col_summary = {
                "coluna": col,
                "status_analise": "Analisada",
                "contagem_validos": int(desc_stats.get('count', 0)),
                "media": desc_stats.get('mean'),
                "mediana": data_col.median(),  # describe() já inclui 50% (mediana)
                "desvio_padrao": desc_stats.get('std'),
                "minimo": desc_stats.get('min'),
                "maximo": desc_stats.get('max'),
                "q1_25_percentil": desc_stats.get('25%'),
                "q3_75_percentil": desc_stats.get('75%'),
                "iqr_intervalo_interquartil": desc_stats.get('75%', 0) - desc_stats.get('25%', 0),
                "shapiro_wilk_estatistica": shapiro_stat,
                "shapiro_wilk_p_valor": shapiro_p_value,
                "normalidade_shapiro_wilk": normality
            }
            results_summary.append(col_summary)

            # Geração e salvamento dos plots
            # Sanitiza o nome da coluna para usar em nome de arquivo
            sanitized_col_name = "".join(
                c if c.isalnum() else "_" for c in col)
            plot_file_name = f"{sanitized_col_name}_distribuicao.png"
            plot_path = Path(output_plots_dir) / plot_file_name

            plt.figure(figsize=(10, 6))
            # 'auto' para escolha automática de bins
            sns.histplot(data_col, kde=True, bins='auto')
            plt.title(f'Distribuição e KDE - {col}', fontsize=14)
            plt.xlabel(col, fontsize=12)
            plt.ylabel('Frequência', fontsize=12)
            plt.tight_layout()
            try:
                plt.savefig(plot_path, dpi=100)
                saved_plots_paths.append(str(plot_path))
                logger_tool.info(
                    f"Plot de distribuição para '{col}' salvo em '{plot_path}'")
            except Exception as e_save_plot:
                logger_tool.error(
                    f"Erro ao salvar plot para '{col}' em '{plot_path}': {e_save_plot}", exc_info=True)
            finally:
                plt.close()  # Sempre fechar a figura

        if not results_summary:  # Se nenhuma coluna pôde ser analisada
            msg = "Nenhuma coluna válida para análise de distribuição foi processada."
            logger_tool.warning(msg)
            return {"status": "aviso_nenhuma_coluna_analisada", "message": msg}

        summary_df = pd.DataFrame(results_summary)
        summary_df.to_csv(output_report_csv_path, sep=';',
                          decimal='.', index=False, encoding='utf-8')
        logger_tool.info(
            f"Relatório de análise de distribuição salvo em '{output_report_csv_path}'")

        success_msg = (f"Análise de distribuição concluída para {len(saved_plots_paths)} colunas. "
                       f"Relatório CSV salvo em: '{output_report_csv_path}'. "
                       f"Plots salvos no diretório: '{output_plots_dir}'.")
        return {
            "status": "sucesso",
            "message": success_msg,
            "report_csv_path": output_report_csv_path,
            "plots_directory": output_plots_dir,
            "plots_generated_paths": saved_plots_paths
        }

    except pd.errors.EmptyDataError:
        msg = f"O arquivo CSV '{file_path}' está vazio."
        logger_tool.error(msg)
        return {"status": "erro_arquivo_vazio", "message": f"Erro Crítico: {msg}"}
    except Exception as e:
        msg = f"Erro inesperado ao analisar distribuição em '{file_path}': {e}"
        logger_tool.error(msg, exc_info=True)
        return {"status": "erro_inesperado", "message": f"Erro Crítico: {msg}"}
