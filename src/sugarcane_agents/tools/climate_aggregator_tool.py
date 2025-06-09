# src/sugarcane_agents/tools/climate_aggregator_tool.py
from typing import Optional, Literal, List, Dict, Any
from crewai.tools import tool
import pandas as pd
from datetime import datetime
from pathlib import Path
import logging

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Climate Data Aggregator Tool")
def climate_aggregator_tool(
    csv_file_path: str,
    modo: Literal['ano', 'intervalo'] = 'ano',
    dt_inicio: Optional[str] = None,
    dt_fim: Optional[str] = None
) -> Dict[str, Any]:
    """
    Agrega dados climáticos diários por estação meteorológica e por ano ou intervalo de datas.
    Calcula médias e somatórios para variáveis climáticas e salva o resultado em um novo
    arquivo CSV, retornando um dicionário com o status e o caminho do arquivo.
    """
    # --- Função auxiliar para salvar DataFrame ---
    def save_df(df_to_save: pd.DataFrame, path: str) -> Dict[str, str]:
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            # Consistência no encoding
            df_to_save.to_csv(path, sep=';', index=False, encoding='latin1')
            tool_logger.info(f"CSV salvo em {path}")
            return {"status": "sucesso_ao_salvar", "message": f"CSV salvo em {path}", "file_path": path}
        except Exception as e:
            tool_logger.error(f"Erro ao salvar CSV {path}: {e}", exc_info=True)
            return {"status": "erro_ao_salvar", "message": f"Erro Crítico ao salvar CSV: {str(e)}"}
    # --- Fim da função auxiliar ---

    try:
        if not Path(csv_file_path).is_file():
            msg = f"Arquivo de entrada não encontrado em '{csv_file_path}'."
            tool_logger.error(msg)
            return {"status": "erro_critico", "message": msg}

        df = pd.read_csv(csv_file_path, sep=";",
                         encoding="latin1", low_memory=False)
        tool_logger.info(
            f"Arquivo '{csv_file_path}' carregado. Shape: {df.shape}")

    except pd.errors.EmptyDataError:
        msg = f"O arquivo CSV '{csv_file_path}' está vazio."
        tool_logger.error(msg)
        return {"status": "erro_critico", "message": msg}
    except Exception as e:
        msg = f"Erro Crítico ao carregar o CSV '{csv_file_path}': {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_critico", "message": msg}

    required_cols = ['DT_MOVIMENTO', 'CD_POSTOMETEO']
    for req_col in required_cols:
        if req_col not in df.columns:
            msg = f"A coluna obrigatória '{req_col}' não foi encontrada no dataset."
            tool_logger.error(msg)
            return {"status": "erro_critico", "message": msg}

    try:
        df['DT_MOVIMENTO'] = pd.to_datetime(
            df['DT_MOVIMENTO'], dayfirst=True, errors='coerce')
        if df['DT_MOVIMENTO'].isnull().any():
            msg = "Algumas datas na coluna 'DT_MOVIMENTO' não puderam ser convertidas ou são nulas. Verifique o formato (esperado DD/MM/YYYY)."
            tool_logger.error(msg)
            return {"status": "erro_critico_dados", "message": msg}

        colunas_numericas_para_agregar = [
            'VL_PRECIPITACAO', 'VL_TEMPERATURAMIN', 'VL_TEMPERATURAMAX', 'VL_TEMPERATURAMED',
            'VL_UMIDADEMIN', 'VL_UMIDADEMAX', 'VL_UMIDADEMED',
            'VL_PRESSAOATMMIN', 'VL_PRESSAOATMMAX', 'VL_PRESSAOATMMED',
            'VL_VELOCIDADEVENTOMED', 'VL_LUMINOSIDADEMED', 'VL_EVAPOTRANSPIRACAO'
        ]

        colunas_numericas_presentes = []
        for col in colunas_numericas_para_agregar:
            if col in df.columns:
                if df[col].dtype == 'object':  # Tenta conversão apenas se for string
                    df[col] = df[col].astype(str).str.replace(
                        ',', '.', regex=False)
                df[col] = pd.to_numeric(df[col], errors='coerce')
                # Adiciona apenas se a coluna não ficou inteiramente NaN após conversão
                if not df[col].isnull().all():
                    colunas_numericas_presentes.append(col)
                else:
                    tool_logger.warning(
                        f"Aviso: Coluna '{col}' ficou inteiramente nula após tentativa de conversão para numérico. Será ignorada.")
            else:
                tool_logger.warning(
                    f"Aviso: Coluna de agregação esperada '{col}' não encontrada. Será ignorada.")

        if not colunas_numericas_presentes:
            msg = "Nenhuma das colunas numéricas esperadas para agregação foi encontrada ou pôde ser utilizada."
            tool_logger.error(msg)
            return {"status": "erro_critico_dados", "message": msg}

        agrupado = None
        group_by_cols = ['CD_POSTOMETEO']

        if modo == 'ano':
            df['ANO'] = df['DT_MOVIMENTO'].dt.year
            group_by_cols.append('ANO')
            agrupado = df.groupby(group_by_cols, observed=False)[
                colunas_numericas_presentes].agg(['mean', 'sum'])
            tool_logger.info(f"Agregação por ANO e CD_POSTOMETEO concluída.")
        elif modo == 'intervalo':
            if not dt_inicio or not dt_fim:
                msg = "As datas dt_inicio e dt_fim (formato YYYY-MM-DD) são obrigatórias no modo 'intervalo'."
                tool_logger.error(msg)
                return {"status": "erro_parametro", "message": msg}
            try:
                dt_inicio_parsed = pd.to_datetime(dt_inicio, errors='coerce')
                dt_fim_parsed = pd.to_datetime(dt_fim, errors='coerce')
                if pd.NaT in [dt_inicio_parsed, dt_fim_parsed]:
                    raise ValueError(
                        "Formato de data inválido para dt_inicio ou dt_fim.")
            except ValueError as ve:
                msg = f"Formato de data inválido para dt_inicio ou dt_fim. Use YYYY-MM-DD. Detalhe: {ve}"
                tool_logger.error(msg)
                return {"status": "erro_parametro", "message": msg}

            df_filtrado = df[(df['DT_MOVIMENTO'] >= dt_inicio_parsed) & (
                df['DT_MOVIMENTO'] <= dt_fim_parsed)]
            if df_filtrado.empty:
                msg = f"Nenhum dado encontrado para o intervalo de {dt_inicio} a {dt_fim}."
                tool_logger.warning(msg)
                return {"status": "aviso_sem_dados", "message": msg}

            agrupado = df_filtrado.groupby(group_by_cols, observed=False)[
                colunas_numericas_presentes].agg(['mean', 'sum'])
            tool_logger.info(
                f"Agregação por CD_POSTOMETEO para o intervalo {dt_inicio}-{dt_fim} concluída.")
        else:
            msg = "Modo de agregação inválido. Use 'ano' ou 'intervalo'."
            tool_logger.error(msg)
            return {"status": "erro_parametro", "message": msg}

        if agrupado is None or agrupado.empty:
            msg = f"Nenhum dado para agregar após filtros e agrupamento (Modo: {modo})."
            tool_logger.warning(msg)
            return {"status": "aviso_sem_dados_para_agregar", "message": msg}

        agrupado.columns = ['_'.join(col).strip()
                            for col in agrupado.columns.values]
        agrupado = agrupado.reset_index()

        output_folder = "data/processed"
        Path(output_folder).mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        period_identifier = f"{dt_inicio_parsed.strftime('%Y%m%d')}_a_{dt_fim_parsed.strftime('%Y%m%d')}" if modo == 'intervalo' else ""
        file_suffix = f"_{period_identifier.replace('-', '')}" if modo == 'intervalo' and period_identifier else ""
        output_file_name = f"climate_aggregated_{modo}{file_suffix}_{timestamp}.csv"
        output_file_path = Path(output_folder) / output_file_name

        # Chama a função auxiliar save_df
        save_result = save_df(agrupado, str(output_file_path))

        if save_result["status"] == "erro_ao_salvar":
            return save_result  # Retorna o dicionário de erro do save_df

        tool_logger.info(
            f"Arquivo agregado salvo com sucesso: {output_file_path}")
        return {
            "status": "sucesso",
            "message": f"Arquivo de dados climáticos agregados gerado e salvo em: {str(output_file_path)}",
            "output_file_path": str(output_file_path)
        }

    except Exception as e:
        msg = f"Erro inesperado no processamento da agregação climática: {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_critico_inesperado", "message": msg}
