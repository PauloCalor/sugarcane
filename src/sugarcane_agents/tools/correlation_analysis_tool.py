# src/sugarcane_agents/tools/correlation_analysis_tool.py
from crewai.tools import tool
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
import logging
from typing import Dict, Any

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Correlation Analysis Tool")
def correlation_analysis_tool(
    input_csv_path: str,
    output_csv_path: str = "data/relatorios/exploracao_dados/matriz_correlacao.csv",
    output_img_path: str = "data/relatorios/exploracao_dados/visualizacoes/correlacao_heatmap.png"
) -> Dict[str, Any]:
    """
    Gera uma matriz de correlação (Pearson) e um heatmap para as colunas numéricas de um
    dataset CSV. Salva a matriz em CSV e o heatmap como uma imagem PNG. Retorna um
    dicionário com os caminhos dos arquivos gerados.
    """
    tool_logger.info(f"Iniciando análise de correlação para: {input_csv_path}")
    try:
        input_file = Path(input_csv_path)
        if not input_file.is_file():  # Melhor usar is_file() para arquivos
            msg = f"Erro Crítico: Arquivo de entrada não encontrado em '{input_csv_path}'."
            tool_logger.error(msg)
            return msg

        # low_memory=False é uma boa prática
        df = pd.read_csv(input_file, sep=';',
                         encoding='latin1', low_memory=False)
        tool_logger.info(
            f"Arquivo '{input_csv_path}' carregado. Shape: {df.shape}")

        # Seleciona apenas colunas numéricas para a análise de correlação
        df_numeric = df.select_dtypes(include='number')

        if df_numeric.empty or df_numeric.shape[1] < 2:
            msg = (
                f"Aviso: Não há colunas numéricas suficientes (mínimo 2) "
                f"no dataset '{input_csv_path}' para gerar uma matriz de correlação significativa. "
                f"Colunas numéricas encontradas: {df_numeric.columns.tolist()}"
            )
            tool_logger.warning(msg)
            return msg

        tool_logger.info(
            f"Calculando matriz de correlação de Pearson para {len(df_numeric.columns)} colunas numéricas.")
        corr_matrix = df_numeric.corr(method='pearson')

        # Salvar a matriz de correlação em CSV
        output_csv_file = Path(output_csv_path)
        output_csv_file.parent.mkdir(parents=True, exist_ok=True)
        # Ao salvar CSV com decimais, é comum usar '.' como separador decimal para portabilidade
        # Se precisar de ',', ajuste aqui, mas pode complicar a leitura em outros softwares/locales.
        corr_matrix.to_csv(output_csv_file, sep=';', decimal='.',
                           encoding='utf-8')  # Sugestão: utf-8 para CSV
        tool_logger.info(f"Matriz de correlação salva em: {output_csv_file}")

        # Gerar e salvar o heatmap
        output_img_file = Path(output_img_path)
        output_img_file.parent.mkdir(parents=True, exist_ok=True)

        plt.figure(figsize=(max(10, len(df_numeric.columns)*0.8),
                   max(8, len(df_numeric.columns)*0.6)))  # Tamanho dinâmico
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f",
                    linewidths=.5, vmin=-1, vmax=1)  # vmin/vmax para escala completa
        plt.title(
            f'Matriz de Correlação (Pearson)\nArquivo: {input_file.name}', fontsize=14)
        # Melhorar legibilidade dos rótulos
        plt.xticks(rotation=45, ha='right', fontsize=10)
        plt.yticks(rotation=0, fontsize=10)
        plt.tight_layout()  # Ajusta o layout para não cortar os rótulos

        try:
            plt.savefig(output_img_file, dpi=150)  # dpi para melhor resolução
            tool_logger.info(
                f"Heatmap da correlação salvo em: {output_img_file}")
        except Exception as e_save_fig:
            tool_logger.error(
                f"Erro ao salvar o heatmap em '{output_img_file}': {e_save_fig}", exc_info=True)
            return f"Erro Crítico: Análise de correlação concluída, matriz CSV salva, mas falha ao salvar imagem do heatmap: {e_save_fig}"
        finally:
            plt.close()  # Sempre fechar a figura para liberar memória

        return (
            f"Sucesso: Análise de correlação concluída.\n"
            f"Matriz de correlação (CSV) salva em: {str(output_csv_file)}\n"
            f"Heatmap da correlação (PNG) salvo em: {str(output_img_file)}"
        )

    except pd.errors.EmptyDataError:
        msg = f"Erro Crítico: O arquivo CSV '{input_csv_path}' está vazio."
        tool_logger.error(msg)
        return msg
    except Exception as e:
        msg = f"Erro inesperado durante a análise de correlação: {e}"
        tool_logger.error(msg, exc_info=True)
        return f"Erro Crítico: {msg}"
