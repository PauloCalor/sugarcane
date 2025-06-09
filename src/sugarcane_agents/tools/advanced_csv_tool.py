from crewai.tools import tool
import pandas as pd
from pathlib import Path
import os
import logging
from typing import Optional, List, Dict, Any, Union

# Logger configurado
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


# Nome que o agente usará para se referir à ferramenta
@tool("Advanced CSV Data Tool")
def advanced_csv_tool(  # Nome da função Python para importação e uso na lista de tools do agente
    file_path: str,
    operation: str,  # Ex: "get_summary", "filter_data", "get_unique_values", "export_data"
    output_path: Optional[str] = None,
    # Ex: "coluna_A > 10 and coluna_B == 'valor'"
    filter_query: Optional[str] = None,
    # Para 'get_unique_values' de uma coluna específica
    column_name: Optional[str] = None,
    # Para 'get_summary'
    include_value_counts_for_columns: Optional[List[str]] = None,
    max_unique_for_value_counts: int = 20,  # Para 'get_summary'
    top_n_rows_sample: int = 5  # Para 'get_summary'
) -> Union[str, Dict[str, Any]]:  # Boa prática retornar um dicionário estruturado ou string de erro
    """
    Executa operações avançadas em arquivos CSV.
    Operações disponíveis:
    - 'get_summary': Retorna um resumo do CSV (shape, colunas, dtypes, amostra, valores faltantes, contagem de valores únicos opcionais).
    - 'filter_data': Filtra o CSV baseado em uma query pandas e opcionalmente salva o resultado. Requer 'filter_query'.
    - 'get_unique_values': Retorna os valores únicos de uma 'column_name' específica ou a contagem de únicos por coluna se 'column_name' não for fornecida.
    - 'export_data': Salva o DataFrame carregado (potencialmente após outras operações se esta ferramenta fosse mais complexa ou encadeada) em um novo CSV. Requer 'output_path'.
    """

    def load_df(path: str) -> Union[pd.DataFrame, str]:
        try:
            # Considerar adicionar um try-except para diferentes separadores se ';' falhar
            df_loaded = pd.read_csv(
                path, sep=';', encoding='latin1', low_memory=False)
            tool_logger.info(
                f"CSV carregado: {path}, Shape: {df_loaded.shape}")
            return df_loaded
        except FileNotFoundError:
            tool_logger.error(f"Arquivo não encontrado: {path}")
            return f"Erro Crítico: Arquivo CSV não encontrado em '{path}'."
        except pd.errors.EmptyDataError:
            tool_logger.error(f"Arquivo CSV vazio: {path}")
            return f"Erro Crítico: O arquivo CSV '{path}' está vazio."
        except Exception as e:
            tool_logger.error(
                f"Erro ao carregar CSV {path}: {e}", exc_info=True)
            return f"Erro Crítico ao carregar CSV: {str(e)}"

    # Renomeado para df_to_save para clareza
    def save_df(df_to_save: pd.DataFrame, path: str) -> str:
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            # Consistência no encoding de saída
            df_to_save.to_csv(path, sep=';', index=False, encoding='latin1')
            tool_logger.info(f"CSV salvo em {path}")
            return f"Sucesso: CSV salvo em {path}"
        except Exception as e:
            tool_logger.error(f"Erro ao salvar CSV {path}: {e}", exc_info=True)
            return f"Erro Crítico ao salvar CSV: {str(e)}"

    # Carregamento inicial do DataFrame para todas as operações
    df_or_error = load_df(file_path)
    if isinstance(df_or_error, str):  # Se load_df retornou uma string de erro
        # Retorna um dicionário padronizado para erro no carregamento
        return {"status": "erro_ao_carregar", "message": df_or_error, "operation_attempted": operation}

    df = df_or_error  # Agora df é definitivamente um DataFrame

    # Operações
    if operation == "get_summary":
        try:
            summary = {
                "file": os.path.basename(file_path),
                "shape": {"rows": df.shape[0], "columns": df.shape[1]},
                "columns": df.columns.tolist(),
                "dtypes": df.dtypes.apply(lambda x: x.name).to_dict(),
                "missing_values_count": df.isnull().sum().apply(lambda x: int(x) if pd.notnull(x) else 0).to_dict(),  # Garante int
                "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
                "sample_data": df.head(top_n_rows_sample).to_dict(orient='records')
            }
            if include_value_counts_for_columns:
                summary["value_counts_per_column"] = {}
                for col in include_value_counts_for_columns:
                    if col in df.columns:
                        unique_count = df[col].nunique()
                        if unique_count <= max_unique_for_value_counts:
                            summary["value_counts_per_column"][col] = df[col].value_counts(
                                dropna=False).apply(lambda x: int(x)).to_dict()  # Garante int
                        else:
                            summary["value_counts_per_column"][
                                col] = f"{unique_count} valores únicos (excede o máximo de {max_unique_for_value_counts} para detalhar)."
                    else:
                        summary["value_counts_per_column"][col] = "Coluna não encontrada no DataFrame."
            tool_logger.info(f"Resumo gerado para {file_path}")
            return {"status": "sucesso", "operation": "get_summary", "summary_details": summary}
        except Exception as e:
            tool_logger.error(
                f"Erro em get_summary para {file_path}: {e}", exc_info=True)
            return {"status": "erro", "operation": "get_summary", "message": f"Erro ao gerar resumo: {str(e)}"}

    elif operation == "filter_data":
        if not filter_query:
            return {"status": "erro", "operation": "filter_data", "message": "Argumento 'filter_query' é obrigatório para a operação 'filter_data'."}
        try:
            # engine='python' é mais flexível mas pode ser mais lento
            filtered_df = df.query(filter_query, engine='python')
            tool_logger.info(
                f"Dados filtrados de {file_path} com query: '{filter_query}'. Shape original: {df.shape}, Shape filtrado: {filtered_df.shape}")
            result_payload = {
                "original_shape": {"rows": df.shape[0], "columns": df.shape[1]},
                "filtered_shape": {"rows": filtered_df.shape[0], "columns": filtered_df.shape[1]},
                "filter_query_applied": filter_query
            }
            if output_path:
                save_message = save_df(filtered_df, output_path)
                if "Erro Crítico" in save_message:  # Verifica se houve erro ao salvar
                    return {"status": "erro_ao_salvar", "operation": "filter_data", "message": save_message, **result_payload}
                result_payload["output_file_path"] = output_path
                result_payload["save_status_message"] = save_message
            else:
                result_payload["message"] = "Dados filtrados com sucesso (não foram salvos em arquivo)."
                # Opcional: retornar uma amostra do df filtrado se não for salvar
                result_payload["filtered_sample_data"] = filtered_df.head(
                    top_n_rows_sample).to_dict(orient='records')

            return {"status": "sucesso", "operation": "filter_data", **result_payload}
        except Exception as e:
            tool_logger.error(
                f"Erro em filter_data para {file_path} com query '{filter_query}': {e}", exc_info=True)
            return {"status": "erro", "operation": "filter_data", "message": f"Erro ao filtrar dados: {str(e)}"}

    elif operation == "get_unique_values":
        try:
            if column_name:
                if column_name not in df.columns:
                    return {"status": "erro", "operation": "get_unique_values", "message": f"Coluna '{column_name}' não encontrada no DataFrame."}
                unique_vals = df[column_name].dropna().unique().tolist()
                tool_logger.info(
                    f"Valores únicos para a coluna '{column_name}' em {file_path} extraídos.")
                return {
                    "status": "sucesso",
                    "operation": "get_unique_values",
                    "column_name": column_name,
                    "unique_values_list": unique_vals,  # Nome mais descritivo
                    "unique_values_count": len(unique_vals)
                }
            else:  # Retorna contagem de únicos para todas as colunas
                unique_counts_per_column = df.nunique().apply(
                    lambda x: int(x)).to_dict()  # Garante int
                tool_logger.info(
                    f"Contagem de valores únicos por coluna para {file_path} extraída.")
                return {
                    "status": "sucesso",
                    "operation": "get_unique_values",
                    "all_columns_unique_counts": unique_counts_per_column
                }
        except Exception as e:
            tool_logger.error(
                f"Erro em get_unique_values para {file_path}: {e}", exc_info=True)
            return {"status": "erro", "operation": "get_unique_values", "message": f"Erro ao obter valores únicos: {str(e)}"}

    elif operation == "export_data":
        if not output_path:
            return {"status": "erro", "operation": "export_data", "message": "Argumento 'output_path' é obrigatório para a operação 'export_data'."}

        # Usa o DataFrame original carregado
        save_message = save_df(df, output_path)
        if "Erro Crítico" in save_message:
            return {"status": "erro_ao_salvar", "operation": "export_data", "message": save_message}
        tool_logger.info(
            f"DataFrame de {file_path} exportado para {output_path}")
        return {"status": "sucesso", "operation": "export_data", "output_file_path": output_path, "message": save_message}

    else:
        tool_logger.warning(
            f"Operação não reconhecida '{operation}' solicitada para {file_path}")
        return {"status": "erro", "message": f"Operação '{operation}' não é reconhecida pela ferramenta."}
