from crewai.tools import tool  # CORRETO!
import pandas as pd
import json  # Importado, CORRETO!
import os
import logging
from typing import Dict, Any, Union, List  # Adicionado List
from datetime import datetime
from pathlib import Path  # Boa prática para manipulação de caminhos

# Configuração do logger
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Maintenance Data and Analysis Saver Tool")  # Nome para o agente
def maintenance_data_saver_tool(  # Nome da função Python
    # Alterado para aceitar dados que podem ser convertidos em DataFrame
    # Se df_manutencao já é um DataFrame passado por uma task anterior, ótimo.
    # Se vier de um LLM, provavelmente será List[Dict] ou Dict.
    df_manutencao_data: Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]],
    resultados_analise: Dict[str, Any],
    output_dir: str = "data/relatorios/manutencao/dados_processados",
    df_filename_prefix: str = "dados_manutencao_processados",
    analysis_filename_prefix: str = "analise_manutencao_resultados"
) -> Dict[str, Any]:  # Padronizando o retorno para um dicionário
    """
    Salva um conjunto de dados de manutenção (preferencialmente como DataFrame pandas ou
    estrutura que possa ser convertida para ele) em um arquivo CSV e um dicionário
    contendo resultados de análise em um arquivo JSON. Ambos os arquivos são nomeados
    com um prefixo e um timestamp para evitar sobrescritas e facilitar o versionamento.

    Args:
        df_manutencao_data (Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]]):
            Os dados de manutenção. Idealmente um DataFrame pandas. Se for uma lista de dicionários
            ou um dicionário, será tentada a conversão para DataFrame.
        resultados_analise (Dict[str, Any]): Um dicionário Python contendo os resultados
                                            da análise de manutenção a serem salvos em JSON.
        output_dir (str): Caminho do diretório base onde os subdiretórios e arquivos CSV e JSON
                          serão salvos. Default: "data/relatorios/manutencao/dados_processados".
        df_filename_prefix (str): Prefixo para o nome do arquivo CSV dos dados de manutenção.
                                  Default: "dados_manutencao_processados".
        analysis_filename_prefix (str): Prefixo para o nome do arquivo JSON dos resultados da análise.
                                        Default: "analise_manutencao_resultados".

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva, e os caminhos dos arquivos CSV e JSON salvos
                        em caso de sucesso.
    """
    tool_logger.info(
        f"Iniciando salvamento de dados e análises de manutenção no diretório base: {output_dir}")

    # Validação inicial dos inputs
    if df_manutencao_data is None:  # Adicionado para cobrir caso de None
        msg = "Input 'df_manutencao_data' não pode ser Nulo."
        tool_logger.error(msg)
        return {"status": "erro_input_invalido", "message": f"Erro Crítico: {msg}"}

    if not isinstance(resultados_analise, dict):
        msg = "Input 'resultados_analise' deve ser um dicionário Python."
        tool_logger.error(msg)
        return {"status": "erro_input_invalido", "message": f"Erro Crítico: {msg}"}

    try:
        # Tenta converter para DataFrame se não for um
        if not isinstance(df_manutencao_data, pd.DataFrame):
            tool_logger.info(
                f"Convertendo 'df_manutencao_data' (tipo: {type(df_manutencao_data)}) para DataFrame pandas.")
            try:
                df_manutencao = pd.DataFrame(df_manutencao_data)
            except ValueError as ve:
                msg = f"Falha ao converter 'df_manutencao_data' para DataFrame: {ve}. Verifique o formato."
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_conversao_dataframe", "message": f"Erro Crítico: {msg}"}
        else:
            df_manutencao = df_manutencao_data  # Já é um DataFrame

        if df_manutencao.empty:
            tool_logger.warning(
                "O DataFrame de manutenção fornecido está vazio. O arquivo CSV salvo estará vazio.")
            # Pode-se optar por não salvar ou salvar vazio, dependendo do requisito.

        # Cria o diretório de saída e subdiretórios se não existirem usando pathlib
        base_path = Path(output_dir)
        csv_output_dir = base_path / "csv"
        json_output_dir = base_path / "json"

        csv_output_dir.mkdir(parents=True, exist_ok=True)
        json_output_dir.mkdir(parents=True, exist_ok=True)
        tool_logger.info(
            f"Diretórios de saída verificados/criados: '{csv_output_dir}' e '{json_output_dir}'")

        timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Caminho e salvamento do CSV
        path_dados_csv = csv_output_dir / \
            f"{df_filename_prefix}_{timestamp_str}.csv"
        df_manutencao.to_csv(path_dados_csv, index=False,
                             sep=';', encoding='utf-8')  # Sugestão: utf-8
        tool_logger.info(f"DataFrame de manutenção salvo em: {path_dados_csv}")

        # Caminho e salvamento do JSON
        path_analise_json = json_output_dir / \
            f"{analysis_filename_prefix}_{timestamp_str}.json"
        with open(path_analise_json, 'w', encoding='utf-8') as f:
            json.dump(resultados_analise, f,
                      ensure_ascii=False, indent=4, default=str)
        tool_logger.info(
            f"Resultados da análise (JSON) salvos em: {path_analise_json}")

        return {
            "status": "sucesso",
            "message": f"Dados e análises de manutenção salvos com sucesso nos diretórios '{csv_output_dir}' e '{json_output_dir}'.",
            "path_dados_csv_salvos": str(path_dados_csv),
            "path_analise_json_salva": str(path_analise_json)
        }

    except Exception as e:
        tool_logger.error(
            f"Erro ao salvar dados e análises de manutenção: {e}", exc_info=True)
        return {"status": "erro_inesperado_salvar", "message": f"Erro Crítico ao salvar resultados: {str(e)}"}
