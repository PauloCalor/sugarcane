# src/sugarcane_agents/tools/agricultural_plotting_tool.py
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Literal, Optional, Dict, Any, Union
from crewai.tools import tool
import logging

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Agricultural Data Plotting Tool")
def agricultural_plotting_tool(
    plot_type: Literal["scatter", "boxplot", "histogram"],
    data_input_path: str,
    output_folder: str,
    y_column: Optional[str] = None,
    x_columns: Optional[List[str]] = None,
    hue_column: Optional[str] = None,
    chart_title_prefix: Optional[str] = ""
) -> Dict[str, Any]:
    """
    Gera e salva gráficos (scatter plot, boxplot ou histograma) a partir de um arquivo CSV
    de dados agrícolas. Requer o tipo de gráfico, caminho do arquivo, colunas para os eixos
    e pasta de saída. Salva os gráficos em formato PNG e retorna um dicionário com os
    detalhes dos plots gerados.
    """


def agricultural_plotting_tool(  # Nome da função Python
    plot_type: Literal["scatter", "boxplot", "histogram"],
    data_input_path: str,
    output_folder: str,  # Ex: "data/relatorios/exploracao_dados/visualizacoes"
    y_column: Optional[str] = None,  # Obrigatório para scatter, boxplot
    # Obrigatório para scatter, histogram; para boxplot é a coluna categórica (pode ser uma string)
    x_columns: Optional[List[str]] = None,
    # category_columns foi removido, x_columns pode ser usado para o eixo categórico do boxplot se for uma única coluna.
    # Ou podemos adicionar um argumento específico para o eixo X do boxplot se x_columns for para múltiplas colunas de histograma/scatter.
    # Por ora, vou assumir que para boxplot, x_columns conterá a única coluna categórica.
    # Adicionado para dar cor por categoria em scatter e boxplot
    hue_column: Optional[str] = None,
    # Para adicionar um prefixo customizado ao título
    chart_title_prefix: Optional[str] = ""
) -> Dict[str, Any]:  # Padronizado para retornar um dicionário
    """
    Gera e salva visualizações gráficas (scatter plot, boxplot ou histograma)
    a partir de um arquivo CSV de dados agrícolas.

    Args:
        plot_type (Literal["scatter", "boxplot", "histogram"]): O tipo de gráfico a ser gerado.
        data_input_path (str): Caminho para o arquivo CSV contendo os dados.
                               Espera-se que use ';' como separador e encoding 'latin1' (ou inferido).
        output_folder (str): Diretório onde os arquivos PNG dos gráficos serão salvos.
                             Será criado se não existir.
        y_column (Optional[str]): Nome da coluna a ser usada no eixo Y.
                                  Obrigatório para 'scatter' e 'boxplot'.
        x_columns (Optional[List[str]]): Lista de nomes de colunas a serem usadas no eixo X.
                                         Para 'scatter', gera um gráfico para cada x_column vs y_column.
                                         Para 'histogram', gera um histograma para cada coluna na lista.
                                         Para 'boxplot', espera-se UMA coluna nesta lista para ser o eixo categórico X.
                                         Obrigatório para 'scatter' e 'histogram'.
        hue_column (Optional[str]): Nome da coluna para usar como variável de agrupamento por cor (hue)
                                    em scatter plots e boxplots.
        chart_title_prefix (Optional[str]): Um prefixo opcional a ser adicionado ao título de cada gráfico.

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro", "aviso"),
                        uma mensagem descritiva, e uma lista 'plots_gerados_info' com detalhes
                        de cada plot gerado (tipo, descrição, caminho do arquivo).
    """
    tool_logger.info(
        f"Iniciando geração de plot tipo '{plot_type}' para dados de '{data_input_path}'. Outputs em: '{output_folder}'")

    try:
        input_file = Path(data_input_path)
        if not input_file.is_file():
            msg = f"Arquivo de entrada não encontrado: '{data_input_path}'"
            tool_logger.error(msg)
            return {"status": "erro_arquivo_nao_encontrado", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}

        # Tentar ler com latin1, mas utf-8 é mais robusto se possível
        try:
            df = pd.read_csv(input_file, sep=';',
                             encoding='latin1', low_memory=False)
        except UnicodeDecodeError:
            tool_logger.warning(
                f"Falha ao ler {input_file} com latin1. Tentando com utf-8.")
            try:
                df = pd.read_csv(input_file, sep=';',
                                 encoding='utf-8', low_memory=False)
            except Exception as e_utf8:
                msg = f"Erro ao carregar CSV de '{data_input_path}' com latin1 e utf-8: {e_utf8}"
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_leitura_csv", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}

        tool_logger.info(
            f"Arquivo '{data_input_path}' carregado. Shape: {df.shape}")

        if df.empty:
            msg = "O DataFrame carregado está vazio. Nenhum plot será gerado."
            tool_logger.warning(msg)
            return {"status": "aviso_dataframe_vazio", "message": msg, "plots_gerados_info": []}

        output_path_obj = Path(output_folder)
        output_path_obj.mkdir(parents=True, exist_ok=True)
        tool_logger.info(
            f"Diretório de saída '{output_path_obj}' verificado/criado.")

        saved_plots_info: List[Dict[str, Any]] = []

        def _validate_and_get_columns(df_ref: pd.DataFrame, cols_needed: List[Optional[str]]) -> Union[List[str], None]:
            actual_cols_needed = [
                col for col in cols_needed if col is not None]
            missing = [
                col for col in actual_cols_needed if col not in df_ref.columns]
            if missing:
                tool_logger.error(
                    f"Colunas obrigatórias ausentes no DataFrame: {', '.join(missing)}. Colunas disponíveis: {df_ref.columns.tolist()}")
                return None
            return actual_cols_needed

        # Sanitizar prefixo para nome de arquivo
        safe_title_prefix_fn = "".join(c if c.isalnum(
        ) else "_" for c in chart_title_prefix.strip()) if chart_title_prefix else ""
        if safe_title_prefix_fn and not safe_title_prefix_fn.endswith('_'):
            safe_title_prefix_fn += "_"

        if plot_type == "scatter":
            if not x_columns or not y_column:
                return {"status": "erro_parametro", "message": "Para 'scatter' plot, 'x_columns' (lista) e 'y_column' (string) são obrigatórios.", "plots_gerados_info": []}

            cols_to_check = x_columns + [y_column]
            if hue_column:
                cols_to_check.append(hue_column)
            valid_cols = _validate_and_get_columns(df, cols_to_check)
            if not valid_cols:
                return {"status": "erro_colunas_invalidas", "message": "Uma ou mais colunas necessárias para scatter plot não existem.", "plots_gerados_info": []}

            for x_col_name in x_columns:
                plt.figure(figsize=(10, 6))
                sns.scatterplot(data=df, x=x_col_name, y=y_column,
                                hue=hue_column if hue_column in valid_cols else None, alpha=0.7)
                title = f"{chart_title_prefix}Scatter Plot: {y_column} vs {x_col_name}"
                plt.title(title, fontsize=14)
                plt.xlabel(x_col_name, fontsize=12)
                plt.ylabel(y_column, fontsize=12)
                plt.grid(True, linestyle='--', alpha=0.6)
                plt.tight_layout()
                filename = output_path_obj / \
                    f"{safe_title_prefix_fn}scatter_{y_column}_vs_{x_col_name}.png"
                try:
                    plt.savefig(filename, dpi=100)
                    tool_logger.info(f"Plot salvo: {filename}")
                    saved_plots_info.append(
                        {"tipo_plot": "scatter", "descricao": title, "caminho_arquivo": str(filename)})
                except Exception as e_save:
                    tool_logger.error(
                        f"Erro ao salvar scatter plot {filename}: {e_save}", exc_info=True)
                finally:
                    plt.close()

        elif plot_type == "boxplot":
            # Para boxplot, x_columns deve conter UMA coluna categórica. y_column é a numérica.
            if not x_columns or not isinstance(x_columns, list) or len(x_columns) != 1 or not y_column:
                return {"status": "erro_parametro", "message": "Para 'boxplot', 'x_columns' deve ser uma lista com UMA coluna categórica e 'y_column' (numérica) é obrigatório.", "plots_gerados_info": []}

            cat_col_name = x_columns[0]
            cols_to_check = [cat_col_name, y_column]
            if hue_column:
                cols_to_check.append(hue_column)
            valid_cols = _validate_and_get_columns(df, cols_to_check)
            if not valid_cols:
                return {"status": "erro_colunas_invalidas", "message": "Uma ou mais colunas necessárias para boxplot não existem.", "plots_gerados_info": []}

            if not pd.api.types.is_numeric_dtype(df[y_column]):
                msg = f"Para boxplot, a y_column ('{y_column}') deve ser numérica."
                tool_logger.error(msg)
                return {"status": "erro_tipo_coluna", "message": msg, "plots_gerados_info": []}

            plt.figure(figsize=(12, 7))
            sns.boxplot(data=df, x=cat_col_name, y=y_column,
                        hue=hue_column if hue_column in valid_cols else None, palette="viridis")
            title = f"{chart_title_prefix}Boxplot: {y_column} por {cat_col_name}"
            plt.title(title, fontsize=14)
            plt.xlabel(cat_col_name, fontsize=12)
            plt.ylabel(y_column, fontsize=12)
            plt.xticks(rotation=45, ha='right')
            plt.grid(True, linestyle='--', alpha=0.6, axis='y')
            plt.tight_layout()
            filename = output_path_obj / \
                f"{safe_title_prefix_fn}boxplot_{y_column}_por_{cat_col_name}.png"
            try:
                plt.savefig(filename, dpi=100)
                tool_logger.info(f"Plot salvo: {filename}")
                saved_plots_info.append(
                    {"tipo_plot": "boxplot", "descricao": title, "caminho_arquivo": str(filename)})
            except Exception as e_save:
                tool_logger.error(
                    f"Erro ao salvar boxplot {filename}: {e_save}", exc_info=True)
            finally:
                plt.close()

        elif plot_type == "histogram":
            if not x_columns:
                return {"status": "erro_parametro", "message": "Para 'histogram', 'x_columns' (lista de colunas numéricas) é obrigatório.", "plots_gerados_info": []}

            valid_cols = _validate_and_get_columns(df, x_columns)
            if not valid_cols:  # valid_cols aqui conteria apenas as colunas válidas de x_columns
                return {"status": "erro_colunas_invalidas", "message": "Uma ou mais colunas especificadas para histograma não existem.", "plots_gerados_info": []}

            for col_name in valid_cols:  # Itera apenas sobre as colunas válidas de x_columns
                if pd.api.types.is_numeric_dtype(df[col_name]):
                    plt.figure(figsize=(10, 6))
                    sns.histplot(data=df, x=col_name, kde=True, bins='auto')
                    title = f"{chart_title_prefix}Histograma de {col_name}"
                    plt.title(title, fontsize=14)
                    plt.xlabel(col_name, fontsize=12)
                    plt.ylabel("Frequência", fontsize=12)
                    plt.grid(True, linestyle='--', alpha=0.6, axis='y')
                    plt.tight_layout()
                    filename = output_path_obj / \
                        f"{safe_title_prefix_fn}histograma_{col_name}.png"
                    try:
                        plt.savefig(filename, dpi=100)
                        tool_logger.info(f"Plot salvo: {filename}")
                        saved_plots_info.append(
                            {"tipo_plot": "histogram", "descricao": title, "caminho_arquivo": str(filename)})
                    except Exception as e_save:
                        tool_logger.error(
                            f"Erro ao salvar histograma {filename}: {e_save}", exc_info=True)
                    finally:
                        plt.close()
                else:
                    tool_logger.warning(
                        f"Coluna '{col_name}' não é numérica. Histograma não gerado para esta coluna.")
        else:
            msg = f"Tipo de gráfico '{plot_type}' não suportado. Use 'scatter', 'boxplot' ou 'histogram'."
            tool_logger.error(msg)
            return {"status": "erro_tipo_plot_invalido", "message": msg, "plots_gerados_info": []}

        if saved_plots_info:
            final_message = f"Visualizações do tipo '{plot_type}' geradas com sucesso em '{str(output_path_obj)}'."
            tool_logger.info(final_message)
            return {"status": "sucesso", "message": final_message, "plots_gerados_info": saved_plots_info}
        else:
            warn_msg = f"Nenhum gráfico foi efetivamente gerado para o tipo '{plot_type}'. Verifique os parâmetros, os dados e os logs para avisos."
            tool_logger.warning(warn_msg)
            return {"status": "aviso_nenhum_plot_gerado", "message": warn_msg, "plots_gerados_info": []}

    except Exception as e:
        tool_logger.error(
            f"Erro inesperado ao gerar gráficos: {e}", exc_info=True)
        return {"status": "erro_inesperado_plots", "message": f"Erro Crítico ao gerar visualizações: {str(e)}", "plots_gerados_info": []}
