import pandas as pd
from crewai.tools import tool
from typing import Union, Dict, Any, List, Optional
import logging

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Productivity and Climate Data Join Tool")
def productivity_join_tool(
    talhoes_data: Union[List[Dict[str, Any]], Dict[str, Any]],
    clima_agrupado_data: Union[List[Dict[str, Any]], Dict[str, Any]],
    modo_join: str = 'ano',
    col_estacao_talhoes: str = 'CD_POSTOMETEO',
    col_safra_talhoes: str = 'CD_SAFRA',
    col_estacao_clima: str = 'CD_POSTOMETEO',
    col_ano_clima: str = 'ANO'
) -> Dict[str, Any]:
    """
    Realiza a junção (left merge) entre dados de produtividade de talhões e dados
    climáticos agregados. Os dados de entrada devem ser fornecidos como uma lista
    de dicionários. A ferramenta cria DataFrames internamente, realiza a junção e
    retorna o resultado como uma lista de dicionários.
    """
    tool_logger.info(f"Iniciando junção de dados. Modo: '{modo_join}'.")

    def _validate_and_get_dataframe(data_input: Any, name: str) -> Optional[pd.DataFrame]:
        if not data_input:
            tool_logger.error(f"Input '{name}' está vazio ou é None.")
            return None
        try:
            df = pd.DataFrame(data_input)
            if df.empty:
                tool_logger.warning(
                    f"DataFrame '{name}' está vazio após conversão.")
            return df
        except Exception as e:
            tool_logger.error(
                f"Erro ao converter '{name}' para DataFrame: {e}", exc_info=True)
            return None

    talhoes_df = _validate_and_get_dataframe(talhoes_data, "talhoes_data")
    clima_agrupado_df = _validate_and_get_dataframe(
        clima_agrupado_data, "clima_agrupado_data")

    if talhoes_df is None or talhoes_df.empty:
        return {"status": "erro_input_talhoes", "message": "Dados de talhões inválidos ou vazios."}

    if clima_agrupado_df is None or clima_agrupado_df.empty:
        tool_logger.warning(
            "DataFrame de clima agrupado está vazio. A junção não adicionará novas colunas.")
        return {
            "status": "aviso_clima_vazio",
            "message": "Dados de clima estavam vazios. Retornando dados de talhões originais sem junção.",
            "joined_data": talhoes_df.to_dict(orient='records'),
            "join_details": {"message": "Nenhuma junção realizada por falta de dados climáticos."}
        }

    original_shape_talhoes = talhoes_df.shape
    original_shape_clima = clima_agrupado_df.shape

    try:
        keys_on = []
        clima_df_processed = clima_agrupado_df.copy()

        # Verifica a existência das colunas ANTES de tentar a junção
        if modo_join == 'ano':
            required_cols_talhoes = [col_estacao_talhoes, col_safra_talhoes]
            required_cols_clima = [col_estacao_clima, col_ano_clima]

            missing_talhoes = [
                c for c in required_cols_talhoes if c not in talhoes_df.columns]
            missing_clima = [
                c for c in required_cols_clima if c not in clima_df_processed.columns]

            if missing_talhoes:
                return {"status": "erro_coluna_faltando_talhoes", "message": f"Colunas de junção ausentes nos dados dos talhões: {missing_talhoes}"}
            if missing_clima:
                return {"status": "erro_coluna_faltando_clima", "message": f"Colunas de junção ausentes nos dados climáticos: {missing_clima}"}

            # Lógica de renomeação
            rename_map = {}
            if col_ano_clima != col_safra_talhoes:
                rename_map[col_ano_clima] = col_safra_talhoes
            if col_estacao_clima != col_estacao_talhoes:
                rename_map[col_estacao_clima] = col_estacao_talhoes

            if rename_map:
                clima_df_processed.rename(columns=rename_map, inplace=True)
                tool_logger.info(
                    f"Renomeando colunas do clima para junção: {rename_map}")

            keys_on = [col_estacao_talhoes, col_safra_talhoes]

        elif modo_join == 'estacao_apenas':
            if col_estacao_clima not in clima_df_processed.columns:
                return {"status": "erro_coluna_faltando_clima", "message": f"Coluna de estação '{col_estacao_clima}' ausente nos dados climáticos."}
            if col_estacao_talhoes not in talhoes_df.columns:
                return {"status": "erro_coluna_faltando_talhoes", "message": f"Coluna de estação '{col_estacao_talhoes}' ausente nos dados de talhões."}

            if col_estacao_clima != col_estacao_talhoes:
                clima_df_processed.rename(
                    columns={col_estacao_clima: col_estacao_talhoes}, inplace=True)

            keys_on = [col_estacao_talhoes]

        else:
            return {"status": "erro_parametro_modo", "message": f"Modo de junção '{modo_join}' inválido. Use 'ano' ou 'estacao_apenas'."}

        tool_logger.info(f"Realizando left merge usando as chaves: {keys_on}")
        df_joined = pd.merge(
            talhoes_df,
            clima_df_processed,
            how='left',
            on=keys_on,
            suffixes=('', '_clima')
        )

        if len(df_joined) > len(talhoes_df):
            tool_logger.warning(
                "A junção gerou mais linhas que o esperado. Verifique a unicidade das chaves.")

        return {
            "status": "sucesso",
            "message": "Junção de dados de produtividade e clima concluída com sucesso.",
            "joined_data": df_joined.to_dict(orient='records'),
            "join_details": {
                "modo_join": modo_join,
                "chaves_usadas": keys_on,
                "shape_talhoes_original": list(original_shape_talhoes),
                "shape_clima_original": list(original_shape_clima),
                "shape_resultado_juncao": list(df_joined.shape)
            }
        }
    except Exception as e:
        tool_logger.error(
            f"Erro inesperado durante a junção: {e}", exc_info=True)
        return {"status": "erro_inesperado_juncao", "message": str(e)}
