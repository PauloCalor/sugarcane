from crewai.tools import tool  # CORRETO!
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os  # os.path.join é usado
import logging
from typing import List, Dict, Any, Union, Optional  # Adicionado Union
from pathlib import Path  # Boa prática para manipulação de caminhos

# Configuração do logger
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Maintenance Data Plotting Tool")  # Nome para o agente
def maintenance_plotting_tool(  # Nome da função Python
    # Alterado para aceitar dados que podem ser convertidos em DataFrame
    df_manutencao_data: Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]],
    # Para dados já agregados, como a análise temporal
    resultados_analise: Optional[Dict[str, Any]] = None,
    output_dir: str = "data/relatorios/manutencao/visualizacoes"
) -> Dict[str, Any]:  # Padronizado para retornar um dicionário
    """
    Gera um conjunto de visualizações padrão para análise de dados de manutenção de máquinas agrícolas.
    Os plots são salvos como arquivos de imagem (PNG) no diretório especificado.

    Args:
        df_manutencao_data (Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]]):
            Os dados de manutenção. Idealmente um DataFrame pandas. Se for uma lista de dicionários
            ou um dicionário, será tentada a conversão para DataFrame.
            Colunas essenciais esperadas (se df_manutencao_data for o DataFrame bruto):
            'tipo_manutencao', 'custo_manutencao_brl', 'tipo_maquina',
            'tempo_inatividade_horas', 'componente_afetado', 'data_manutencao',
            'horas_uso_desde_ultima_manutencao'.
        resultados_analise (Optional[Dict[str, Any]]):
            Resultados pré-agregados opcionais (como os gerados pela MaintenanceAnalysisTool).
            Atualmente usado para o gráfico de evolução temporal dos custos, se a chave
            'analise_temporal_mensal' estiver presente com os dados corretos.
        output_dir (str): Diretório base onde os plots serão salvos.
                          Default: "data/relatorios/manutencao/visualizacoes".

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva, e uma lista com detalhes dos plots gerados
                        (tipo, descrição, caminho do arquivo) em caso de sucesso.
    """
    tool_logger.info(
        f"Iniciando geração de visualizações de manutenção. Outputs em: {output_dir}")

    # Validação e conversão do input principal
    if df_manutencao_data is None:
        msg = "Input 'df_manutencao_data' não pode ser Nulo."
        tool_logger.error(msg)
        return {"status": "erro_input_invalido", "message": f"Erro Crítico: {msg}", "plots_gerados": []}

    try:
        if not isinstance(df_manutencao_data, pd.DataFrame):
            tool_logger.info(
                f"Convertendo 'df_manutencao_data' (tipo: {type(df_manutencao_data)}) para DataFrame pandas.")
            try:
                df_manutencao = pd.DataFrame(df_manutencao_data)
            except ValueError as ve:
                msg = f"Falha ao converter 'df_manutencao_data' para DataFrame: {ve}. Verifique o formato."
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_conversao_dataframe", "message": f"Erro Crítico: {msg}", "plots_gerados": []}
        else:
            # Usar uma cópia para evitar modificar o original
            df_manutencao = df_manutencao_data.copy()

        if df_manutencao.empty:
            msg = "DataFrame de manutenção fornecido está vazio. Nenhum plot será gerado."
            tool_logger.warning(msg)
            return {"status": "aviso_dataframe_vazio", "message": msg, "plots_gerados": []}

    except Exception as e_df:
        msg = f"Erro inesperado ao processar 'df_manutencao_data': {e_df}."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_dataframe", "message": f"Erro Crítico: {msg}", "plots_gerados": []}

    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        visualizacoes_geradas: List[Dict[str, Any]] = []

        # Colunas necessárias para os plots padrão. Validar sua existência.
        colunas_necessarias_para_plots = {
            'boxplot_custos': ['tipo_manutencao', 'custo_manutencao_brl'],
            'barplot_inatividade': ['tipo_maquina', 'tempo_inatividade_horas'],
            'barplot_componentes': ['componente_afetado'],
            'scatterplot_uso_custo': ['horas_uso_desde_ultima_manutencao', 'custo_manutencao_brl', 'tipo_manutencao', 'tempo_inatividade_horas']
            # 'data_manutencao' é usada para o plot temporal, mas esse vem de resultados_analise
        }

        # Função auxiliar para plotar e salvar
        def plot_and_save(plot_func_ref, plot_args_dict, title_str, xlabel_str, ylabel_str, filename_suffix_str, rotation_val=45, is_lineplot=False):
            plt.figure(figsize=(12, 7))
            if is_lineplot:  # Tratamento especial para plt.plot
                if 'x' in plot_args_dict and 'y' in plot_args_dict:
                    plt.plot(
                        plot_args_dict['x'], plot_args_dict['y'], marker='o', linestyle='-')
                else:
                    tool_logger.error(
                        f"Argumentos 'x' e 'y' ausentes para lineplot: {title_str}")
                    plt.close()  # Fecha a figura criada
                    return None  # Retorna None se não puder plotar
            else:  # Para plots seaborn
                plot_func_ref(**plot_args_dict)

            plt.title(title_str, fontsize=15)
            plt.xlabel(xlabel_str, fontsize=12)
            plt.ylabel(ylabel_str, fontsize=12)
            if rotation_val is not None:  # Permite desabilitar rotação passando None
                plt.xticks(rotation=rotation_val,
                           ha='right' if rotation_val != 0 else 'center')
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()

            # Sanitiza o filename_suffix para evitar problemas com caracteres inválidos
            safe_filename_suffix = "".join(
                c if c.isalnum() else "_" for c in filename_suffix_str)
            full_path = Path(output_dir) / f"{safe_filename_suffix}.png"

            try:
                plt.savefig(full_path, dpi=100)
                tool_logger.info(
                    f"Gráfico '{title_str}' salvo em: {full_path}")
                return {
                    "tipo_plot": plot_func_ref.__name__ if not is_lineplot else "lineplot",
                    "descricao_plot": title_str,
                    "caminho_arquivo_plot": str(full_path)
                }
            except Exception as e_save:
                tool_logger.error(
                    f"Erro ao salvar gráfico '{title_str}' em '{full_path}': {e_save}", exc_info=True)
                return {"tipo_plot": plot_func_ref.__name__ if not is_lineplot else "lineplot",
                        "descricao_plot": title_str,
                        "caminho_arquivo_plot": None,
                        "erro_salvamento": str(e_save)}
            finally:
                plt.close()  # Garante que a figura seja fechada

        # --- Geração dos Plots ---

        # 1. Boxplot - Custos por Tipo de Manutenção
        if all(col in df_manutencao.columns for col in colunas_necessarias_para_plots['boxplot_custos']):
            plot_info = plot_and_save(
                sns.boxplot,
                {'x': 'tipo_manutencao', 'y': 'custo_manutencao_brl',
                    'data': df_manutencao, 'palette': 'viridis'},
                'Distribuição de Custos por Tipo de Manutenção',
                'Tipo de Manutenção', 'Custo (R$)',
                'custos_por_tipo_manutencao'
            )
            if plot_info:
                visualizacoes_geradas.append(plot_info)
        else:
            tool_logger.warning(
                "Colunas faltando para 'Boxplot - Custos por Tipo de Manutenção'. Plot não gerado.")

        # 2. Barplot - Tempo Médio de Inatividade por Tipo de Máquina
        if all(col in df_manutencao.columns for col in colunas_necessarias_para_plots['barplot_inatividade']):
            plot_info = plot_and_save(
                sns.barplot,
                {'x': 'tipo_maquina', 'y': 'tempo_inatividade_horas', 'data': df_manutencao,
                 'estimator': pd.Series.mean, 'palette': 'magma', 'errorbar': None},  # Usar pd.Series.mean para evitar warnings futuros
                'Tempo Médio de Inatividade por Tipo de Máquina',
                'Tipo de Máquina', 'Tempo Médio de Inatividade (horas)',
                'inatividade_media_por_tipo_maquina'
            )
            if plot_info:
                visualizacoes_geradas.append(plot_info)
        else:
            tool_logger.warning(
                "Colunas faltando para 'Barplot - Tempo Médio de Inatividade'. Plot não gerado.")

        # 3. Barplot - Frequência de Manutenção por Componente (Top 10)
        if colunas_necessarias_para_plots['barplot_componentes'][0] in df_manutencao.columns:
            componentes_count = df_manutencao['componente_afetado'].value_counts(
            ).nlargest(10).reset_index()
            componentes_count.columns = [
                'componente_afetado', 'quantidade']  # Renomeia para clareza
            plot_info = plot_and_save(
                sns.barplot,
                {'x': 'componente_afetado', 'y': 'quantidade',
                    'data': componentes_count, 'palette': 'crest'},
                'Top 10 Componentes por Frequência de Manutenção',
                'Componente Afetado', 'Quantidade de Manutenções',
                'frequencia_manutencao_por_componente'
            )
            if plot_info:
                visualizacoes_geradas.append(plot_info)
        else:
            tool_logger.warning(
                "Coluna 'componente_afetado' faltando para 'Barplot - Frequência por Componente'. Plot não gerado.")

        # 4. Lineplot - Evolução Mensal dos Custos Totais (usando resultados_analise)
        if resultados_analise and isinstance(resultados_analise.get('analise_temporal_mensal'), list) \
           and resultados_analise['analise_temporal_mensal']:
            df_temporal = pd.DataFrame(
                resultados_analise['analise_temporal_mensal'])
            if 'mes_ano_manutencao' in df_temporal.columns and 'custo_total_brl' in df_temporal.columns:
                df_temporal = df_temporal.sort_values(by='mes_ano_manutencao')
                plot_info = plot_and_save(
                    plt.plot,  # Passa a função plt.plot diretamente
                    {'x': df_temporal['mes_ano_manutencao'],
                        'y': df_temporal['custo_total_brl']},
                    'Evolução Mensal dos Custos Totais de Manutenção',
                    'Mês-Ano', 'Custo Total (R$)',
                    "evolucao_mensal_custos_manutencao",
                    is_lineplot=True  # Flag para tratar plt.plot
                )
                if plot_info:
                    visualizacoes_geradas.append(plot_info)
            else:
                tool_logger.warning(
                    "Dados para plot temporal ('analise_temporal_mensal' com 'mes_ano_manutencao' e 'custo_total_brl') não estão no formato esperado ou colunas ausentes.")
        else:
            tool_logger.info(
                "Dados para plot temporal não fornecidos ou vazios em 'resultados_analise[analise_temporal_mensal]'.")

        # 5. Scatterplot - Horas de Uso vs. Custo
        if all(col in df_manutencao.columns for col in colunas_necessarias_para_plots['scatterplot_uso_custo']):
            plot_info = plot_and_save(
                sns.scatterplot,
                {'x': 'horas_uso_desde_ultima_manutencao', 'y': 'custo_manutencao_brl',
                 'hue': 'tipo_manutencao', 'data': df_manutencao, 'alpha': 0.7,
                 'size': 'tempo_inatividade_horas', 'sizes': (20, 200)},
                'Horas de Uso Desde Última Manutenção vs. Custo de Manutenção',
                'Horas de Uso Desde Última Manutenção', 'Custo Manutenção (R$)',
                'horas_uso_vs_custo_manutencao',
                rotation_val=0  # Rotação 0 para eixos numéricos
            )
            if plot_info:
                visualizacoes_geradas.append(plot_info)
        else:
            tool_logger.warning(
                "Colunas faltando para 'Scatterplot - Horas de Uso vs. Custo'. Plot não gerado.")

        tool_logger.info(
            f"Geração de visualizações de manutenção concluída. {len(visualizacoes_geradas)} plots potencialmente gerados."
        )
        return {
            "status": "sucesso",
            "message": f"Geração de visualizações concluída. {len(visualizacoes_geradas)} plots solicitados. Verifique os logs para detalhes de salvamento.",
            "plots_gerados_info": visualizacoes_geradas
        }

    except Exception as e:
        tool_logger.error(
            f"Erro inesperado ao gerar visualizações de manutenção: {e}", exc_info=True)
        return {"status": "erro_inesperado_plots", "message": f"Erro Crítico ao gerar visualizações: {str(e)}", "plots_gerados": []}
