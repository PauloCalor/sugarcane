# src/sugarcane_agents/tools/feature_engineering_tool.py
from crewai.tools import tool
import pandas as pd
import logging
from typing import Optional, List, Dict, Union, Any

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Agricultural Data Feature Engineering Tool")
def feature_engineering_tool(
    data: Union[List[Dict[str, Any]], Dict[str, Any]],
    date_conversion_specs: Optional[List[Dict[str, str]]] = None,
    cycle_feature_spec: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:  # Padronizado para sempre retornar um dicionário
    """
    Aplica transformações e cria novas features em um conjunto de dados tabular agrícola.
    Operações suportadas atualmente:
    1. Conversão de colunas para o tipo datetime:
       - Converte colunas especificadas em 'date_conversion_specs' para datetime, usando formatos opcionais.
       - Tenta converter automaticamente colunas com 'data' no nome para datetime se 'date_conversion_specs' não for fornecido.
    2. Criação de feature de duração de ciclo:
       - Calcula a diferença em dias entre uma coluna de data final e uma coluna de data inicial,
         conforme especificado em 'cycle_feature_spec'.

    Args:
        data (Union[List[Dict[str, Any]], Dict[str, Any]]): Os dados de entrada, como uma lista de dicionários (registros)
                                                             ou um dicionário que o pandas possa converter em DataFrame.
        date_conversion_specs (Optional[List[Dict[str, str]]]): Lista de especificações para conversão de colunas de data.
            Cada dicionário na lista deve ter:
            - 'name': nome da coluna a ser convertida.
            - 'format' (opcional): string de formato da data (ex: '%Y-%m-%d %H:%M:%S', '%d/%m/%Y'). Se omitido, o pandas tentará inferir.
            - 'errors' (opcional): política de tratamento de erros do `pd.to_datetime` ('raise', 'coerce', 'ignore'). Default: 'coerce'.
            Exemplo: [{'name': 'DT_PLANTIO', 'format': '%Y-%m-%d'}, {'name': 'DT_COLHEITA'}]
        cycle_feature_spec (Optional[Dict[str, str]]): Dicionário com especificações para criar uma feature de duração de ciclo.
            Deve conter:
            - 'start_col': nome da coluna de data de início do ciclo.
            - 'end_col': nome da coluna de data de fim do ciclo.
            - 'new_name': nome da nova coluna que armazenará a duração do ciclo em dias.
            Exemplo: {'start_col': 'DT_PLANTIO_CONV', 'end_col': 'DT_COLHEITA_CONV', 'new_name': 'DURACAO_CICLO_DIAS'}

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva, e os dados transformados (como lista de dicionários)
                        em caso de sucesso. Em caso de erro na entrada de dados, o campo 'transformed_data' pode estar ausente.
    """
    tool_logger.info(
        f"Iniciando engenharia de features. Specs de data: {date_conversion_specs is not None}, Spec de ciclo: {cycle_feature_spec is not None}")

    if not isinstance(data, (list, dict)) or not data:
        msg = "Erro Crítico: O input 'data' deve ser uma lista de dicionários (ou dicionário) e não pode ser vazio."
        tool_logger.error(msg)
        return {"status": "erro_input_invalido", "message": msg}

    try:
        df = pd.DataFrame(data)
        if df.empty:
            msg = "Aviso: DataFrame vazio após conversão dos dados de entrada. Nenhuma feature será criada."
            tool_logger.warning(msg)
            return {"status": "aviso_dataframe_vazio", "message": msg, "transformed_data": []}

    except ValueError as ve:
        msg = f"Erro Crítico ao converter 'data' para DataFrame: {ve}. Verifique o formato dos dados de entrada."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_conversao_dataframe", "message": msg}
    except Exception as e_df:
        msg = f"Erro Crítico inesperado ao criar DataFrame a partir de 'data': {e_df}."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_dataframe", "message": msg}

    df_transformed = df.copy()  # Trabalhar em uma cópia

    # 🔹 Conversão de colunas de datas
    if date_conversion_specs:
        tool_logger.info(
            f"Processando {len(date_conversion_specs)} especificações de conversão de data.")
        for spec_idx, spec in enumerate(date_conversion_specs):
            col = spec.get('name')
            # Pode ser None, pd.to_datetime tentará inferir
            fmt = spec.get('format')
            # Default para 'coerce' é bom
            errors_policy = spec.get('errors', 'coerce')

            if col and col in df_transformed.columns:
                original_dtype = df_transformed[col].dtype
                try:
                    df_transformed[col] = pd.to_datetime(
                        df_transformed[col], format=fmt, errors=errors_policy)
                    tool_logger.info(
                        f"Coluna '{col}' (spec {spec_idx+1}): Convertida para datetime (formato='{fmt if fmt else 'inferido'}', erros='{errors_policy}'). Dtype anterior: {original_dtype}.")
                    # Se todas viraram NaT mas antes não eram todas NaN
                    if df_transformed[col].isnull().all() and not df[col].isnull().all():
                        tool_logger.warning(
                            f"Coluna '{col}': Todas as datas resultaram em NaT após conversão. Verifique o formato ou os dados originais.")
                except Exception as e:  # Captura erros mais genéricos da conversão
                    tool_logger.error(
                        f"Falha significativa ao converter coluna '{col}' (spec {spec_idx+1}) para datetime: {e}. Coluna mantida como estava ou com NaTs.", exc_info=True)
            else:
                tool_logger.warning(
                    f"Coluna '{col}' (spec {spec_idx+1}) especificada para conversão de data não foi encontrada no DataFrame. Ignorando.")
    else:
        # Conversão automática para colunas que contenham 'data' no nome e ainda não são datetime
        tool_logger.info(
            "Nenhuma especificação de conversão de data fornecida. Tentando conversão automática para colunas contendo 'data' no nome.")
        for col in df_transformed.columns:
            # Evitar re-converter ou converter colunas que não parecem data (ex: 'id_dados')
            if 'data' in col.lower() and df_transformed[col].dtype == 'object':
                if not pd.api.types.is_datetime64_any_dtype(df_transformed[col]):
                    tool_logger.info(
                        f"Tentando conversão automática para a coluna '{col}' (tipo: {df_transformed[col].dtype}).")
                    try:
                        df_transformed[col] = pd.to_datetime(
                            df_transformed[col], errors='coerce')
                        tool_logger.info(
                            f"Coluna '{col}' convertida automaticamente para datetime (erros='coerce').")
                        if df_transformed[col].isnull().all() and not df[col].isnull().all():
                            tool_logger.warning(
                                f"Coluna '{col}': Todas as datas resultaram em NaT após conversão automática. Verifique os dados.")
                    except Exception as e:
                        tool_logger.warning(
                            f"Falha ao converter automaticamente a coluna '{col}' para datetime: {e}")

    # 🔸 Criação da feature de duração de ciclo
    if cycle_feature_spec:
        start_col = cycle_feature_spec.get('start_col')
        end_col = cycle_feature_spec.get('end_col')
        # Default pode ser definido na docstring ou aqui
        new_name = cycle_feature_spec.get('new_name')

        if not new_name:  # Garante um nome para a nova coluna
            new_name = f"duracao_{start_col}_a_{end_col}_dias"
            tool_logger.info(
                f"Nome da nova coluna de ciclo não fornecido, usando default: '{new_name}'")

        if start_col and end_col and new_name:
            if start_col in df_transformed.columns and end_col in df_transformed.columns:
                # Garante que as colunas de data sejam do tipo datetime antes de subtrair
                if not pd.api.types.is_datetime64_any_dtype(df_transformed[start_col]):
                    tool_logger.warning(
                        f"Coluna de início do ciclo '{start_col}' não é datetime. Tentando converter (errors='coerce')...")
                    df_transformed[start_col] = pd.to_datetime(
                        df_transformed[start_col], errors='coerce')
                if not pd.api.types.is_datetime64_any_dtype(df_transformed[end_col]):
                    tool_logger.warning(
                        f"Coluna de fim do ciclo '{end_col}' não é datetime. Tentando converter (errors='coerce')...")
                    df_transformed[end_col] = pd.to_datetime(
                        df_transformed[end_col], errors='coerce')

                # Prossegue apenas se ambas as colunas são datetime agora
                if pd.api.types.is_datetime64_any_dtype(df_transformed[start_col]) and \
                   pd.api.types.is_datetime64_any_dtype(df_transformed[end_col]):
                    try:
                        df_transformed[new_name] = (
                            df_transformed[end_col] - df_transformed[start_col]).dt.days
                        tool_logger.info(
                            f"Feature de ciclo '{new_name}' criada (em dias) a partir de '{end_col}' - '{start_col}'.")
                        nulls_in_cycle = df_transformed[new_name].isnull(
                        ).sum()
                        if nulls_in_cycle > 0:
                            tool_logger.warning(
                                f"A feature de ciclo '{new_name}' contém {nulls_in_cycle} valores nulos (devido a NaT nas colunas de data originais).")
                    except Exception as e:
                        tool_logger.error(
                            f"Erro ao calcular a feature de ciclo '{new_name}': {e}", exc_info=True)
                else:
                    tool_logger.error(
                        f"Não foi possível converter as colunas de ciclo '{start_col}' e/ou '{end_col}' para datetime. Feature '{new_name}' não criada.")
            else:
                missing_cols_msg = []
                if start_col not in df_transformed.columns:
                    missing_cols_msg.append(f"'{start_col}' (início)")
                if end_col not in df_transformed.columns:
                    missing_cols_msg.append(f"'{end_col}' (fim)")
                tool_logger.warning(
                    f"Coluna(s) de data para cálculo de ciclo não encontradas: {', '.join(missing_cols_msg)}. Feature '{new_name}' não foi criada.")
        else:
            tool_logger.warning(
                "Especificação para 'cycle_feature_spec' incompleta (requer 'start_col', 'end_col', 'new_name'). Feature de ciclo não criada.")

    # Aqui você adicionaria outras lógicas de engenharia de features (ex: interações, polinômios, etc.)
    # Exemplo:
    # if interaction_features_specs:
    #     for spec in interaction_features_specs:
    #         # ... lógica para criar features de interação ...
    #         logger_tool.info(f"Feature de interação '{spec['new_name']}' criada.")

    tool_logger.info("Engenharia de features concluída.")
    return {
        "status": "sucesso",
        "message": "Engenharia de features aplicada com sucesso.",
        # Amostra dos dados transformados
        "transformed_data_sample": df_transformed.head().to_dict(orient="records"),
        "transformed_data_shape": {"rows": df_transformed.shape[0], "columns": df_transformed.shape[1]},
        "transformed_columns": df_transformed.columns.tolist()
    }
