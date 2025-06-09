# src/sugarcane_agents/tools/pycaret_tool.py
from crewai.tools import tool
from typing import Optional, List, Dict, Any, Union
import pandas as pd
import pycaret.regression as pyr
import pycaret.classification as pyc
import os
import logging
from datetime import datetime
from pathlib import Path

# Configuração de log
tool_logger = logging.getLogger(__name__)  # Definido como tool_logger
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("PyCaret Model Trainer and Evaluator Tool")
def train_evaluate_pycaret_model_tool(
    input_data_path: str,
    target_column: str,
    pycaret_models_store_path: str,
    model_name_prefix: str,
    model_type: str = 'regression',
    budget_time_minutes: Optional[int] = 5,
    evaluation_metric: Optional[str] = None,
    include_models: Optional[List[str]] = None,
    exclude_models: Optional[List[str]] = None,
    train_size: float = 0.7,
    preprocess: bool = True,
    numeric_imputation: str = 'mean',
    categorical_imputation: str = 'mode',
    fold_strategy: str = 'kfold',
    fold: int = 5
) -> Dict[str, Any]:
    """
    Treina, avalia, otimiza, finaliza e salva modelos de machine learning usando PyCaret.
    Suporta problemas de regressão e classificação. Gera e salva o modelo treinado (.pkl)
    e plots de avaliação relevantes.

    Args:
        input_data_path (str): Caminho para o arquivo CSV contendo os dados de treinamento.
                               Espera-se que use ';' como separador.
        target_column (str): Nome da coluna alvo a ser predita.
        pycaret_models_store_path (str): Diretório base onde o modelo treinado (.pkl) e os plots
                                         de avaliação (PNGs) serão salvos.
        model_name_prefix (str): Um prefixo para os nomes dos arquivos do modelo e plots salvos.
                                 Um timestamp será adicionado para unicidade.
        model_type (str): Tipo de problema de modelagem. Opções: 'regression' (default) ou 'classification'.
        budget_time_minutes (Optional[int]): Orçamento de tempo em minutos para a função 'compare_models' do PyCaret.
                                             Se None, PyCaret usa seu default. Default da tool: 5.
        evaluation_metric (Optional[str]): Métrica a ser usada para ordenar e selecionar o melhor modelo
                                           em 'compare_models'. Se None, usa 'R2' para regressão e 'Accuracy'
                                           para classificação.
        include_models (Optional[List[str]]): Lista de IDs de modelos PyCaret a serem considerados exclusivamente.
        exclude_models (Optional[List[str]]): Lista de IDs de modelos PyCaret a serem ignorados.
        train_size (float): Proporção do dataset a ser usada para treino. Default: 0.7.
        preprocess (bool): Se o PyCaret deve aplicar pré-processamento. Default: True.
        numeric_imputation (str): Estratégia de imputação para features numéricas. Default: 'mean'.
        categorical_imputation (str): Estratégia de imputação para features categóricas. Default: 'mode'.
        fold_strategy (str): Estratégia de validação cruzada. Default: 'kfold'.
        fold (int): Número de folds para validação cruzada. Default: 5.


    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva, o caminho do modelo salvo, o tipo do melhor modelo,
                        e um dicionário com métricas de avaliação e caminhos dos plots gerados.
    """
    tool_logger.info(  # Uso correto de tool_logger
        f"Iniciando pipeline de treinamento PyCaret para target='{target_column}', dados='{input_data_path}', tipo='{model_type}'.")

    try:
        input_file = Path(input_data_path)
        if not input_file.is_file():
            msg = f"Arquivo de dados não encontrado em '{input_data_path}'."
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_arquivo_nao_encontrado", "message": f"Erro Crítico: {msg}"}

        try:
            df = pd.read_csv(input_file, sep=';',
                             encoding='latin1', low_memory=False)
        except UnicodeDecodeError:
            tool_logger.warning(  # Uso correto de tool_logger
                f"Falha ao ler '{input_file}' com latin1. Tentando com utf-8.")
            try:
                df = pd.read_csv(input_file, sep=';',
                                 encoding='utf-8', low_memory=False)
            except Exception as e_utf8:
                msg = f"Erro ao carregar CSV '{input_data_path}' com latin1 e utf-8: {e_utf8}"
                # Uso correto de tool_logger
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_leitura_csv", "message": f"Erro Crítico: {msg}"}

        tool_logger.info(  # Uso correto de tool_logger
            f"Dados carregados de '{input_data_path}'. Shape: {df.shape}")

        if target_column not in df.columns:
            msg = f"Coluna alvo '{target_column}' não encontrada no dataset. Colunas disponíveis: {df.columns.tolist()}"
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_coluna_alvo_ausente", "message": f"Erro Crítico: {msg}"}

        if df[target_column].isnull().all():
            msg = f"Coluna alvo '{target_column}' contém apenas valores nulos. Treinamento não pode prosseguir."
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_coluna_alvo_nula", "message": f"Erro Crítico: {msg}"}

        if model_type.lower() == 'regression':
            exp_module = pyr
            default_metric = evaluation_metric or 'R2'
        elif model_type.lower() == 'classification':
            exp_module = pyc
            default_metric = evaluation_metric or 'Accuracy'
        else:
            msg = f"Tipo de modelo '{model_type}' inválido. Use 'regression' ou 'classification'."
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_tipo_modelo_invalido", "message": f"Erro Crítico: {msg}"}

        store_path = Path(pycaret_models_store_path)
        plots_output_dir = store_path / "plots"
        models_output_dir = store_path / "models"

        plots_output_dir.mkdir(parents=True, exist_ok=True)
        models_output_dir.mkdir(parents=True, exist_ok=True)
        tool_logger.info(  # Uso correto de tool_logger
            f"Diretórios de output criados/verificados: Plots em '{plots_output_dir}', Modelos em '{models_output_dir}'")

        tool_logger.info(  # Uso correto de tool_logger
            f"Configurando ambiente PyCaret para {model_type} com target '{target_column}'.")
        exp_module.setup(
            data=df, target=target_column, session_id=123, log_experiment=False, verbose=False,
            train_size=train_size, preprocess=preprocess, numeric_imputation=numeric_imputation,
            categorical_imputation=categorical_imputation, fold_strategy=fold_strategy, fold=fold
        )
        # Uso correto de tool_logger
        tool_logger.info("Setup do PyCaret concluído.")

        tool_logger.info(  # Uso correto de tool_logger
            f"Comparando modelos. Orçamento de tempo: {budget_time_minutes} min. Métrica de ordenação: {default_metric}.")
        best_model = exp_module.compare_models(
            budget_time=budget_time_minutes if budget_time_minutes is not None else 0.1,
            sort=default_metric, include=include_models, exclude=exclude_models, n_select=1
        )
        tool_logger.info(  # Uso correto de tool_logger
            f"Melhor modelo encontrado por compare_models: {type(best_model).__name__}")

        # Uso correto de tool_logger
        tool_logger.info("Otimizando (tuning) o melhor modelo...")
        tuned_model = exp_module.tune_model(
            best_model, choose_better=True, verbose=False, n_iter=20)
        # Uso correto de tool_logger
        tool_logger.info(f"Modelo otimizado: {type(tuned_model).__name__}")

        tool_logger.info(  # Uso correto de tool_logger
            "Finalizando o modelo otimizado (treinando com dados completos)...")
        final_model = exp_module.finalize_model(tuned_model)
        # Uso correto de tool_logger
        tool_logger.info(f"Modelo finalizado: {type(final_model).__name__}")

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        model_filename_base = f"{model_name_prefix}_{type(final_model).__name__}_{timestamp}"
        model_save_path_full = models_output_dir / model_filename_base

        exp_module.save_model(final_model, str(model_save_path_full))
        model_actual_saved_path = f"{str(model_save_path_full)}.pkl"
        # Uso correto de tool_logger
        tool_logger.info(f"Modelo final salvo em: {model_actual_saved_path}")

        evaluation_results = {}
        try:
            tool_logger.info(  # Uso correto de tool_logger
                "Prevendo no conjunto de hold-out (se existir) e extraindo métricas...")
            if exp_module.get_config('X_test') is not None:
                holdout_pred = exp_module.predict_model(final_model, data=exp_module.get_config(
                    'X_test').join(exp_module.get_config('y_test')))
                evaluation_results['holdout_metrics'] = exp_module.pull(
                    dataframe=holdout_pred).to_dict(orient='records')
            else:
                train_pred = exp_module.predict_model(final_model, data=df)
                evaluation_results['all_data_metrics'] = exp_module.pull(
                    dataframe=train_pred).to_dict(orient='records')

            evaluation_results['best_model_details_str'] = str(final_model)
            # Uso correto de tool_logger
            tool_logger.info(f"Detalhes do modelo final: {str(final_model)}")

            plot_paths_dict = {}
            plot_types_regression = ['residuals',
                                     'feature', 'learning', 'cooks']
            plot_types_classification = [
                'auc', 'confusion_matrix', 'feature', 'class_report']
            selected_plot_types = plot_types_regression if model_type == 'regression' else plot_types_classification

            for plot_type in selected_plot_types:
                try:
                    plot_filename = f"{model_filename_base}_plot_{plot_type}.png"
                    plot_save_path = plots_output_dir / plot_filename
                    exp_module.plot_model(final_model, plot=plot_type, save=str(
                        plot_save_path), verbose=False)

                    saved_plot_actual_path = None
                    for f_name in os.listdir(plots_output_dir):
                        if plot_filename.replace(".png", "") in f_name and f_name.endswith(".png"):
                            saved_plot_actual_path = plots_output_dir / f_name
                            break

                    if saved_plot_actual_path and saved_plot_actual_path.exists():
                        plot_paths_dict[plot_type] = str(
                            saved_plot_actual_path)
                        tool_logger.info(  # Uso correto de tool_logger
                            f"Plot '{plot_type}' salvo em/como: {saved_plot_actual_path}")
                    else:
                        plot_paths_dict[
                            plot_type] = f"Tentativa de salvar em {plot_save_path} (verifique se foi gerado)"
                        tool_logger.warning(  # Uso correto de tool_logger
                            f"Plot '{plot_type}' pode não ter sido salvo corretamente em '{plot_save_path}'. Verifique o diretório.")

                except AttributeError as attr_err:
                    tool_logger.warning(  # <--- CORREÇÃO APLICADA AQUI
                        f"Plot '{plot_type}' não disponível para o modelo '{type(final_model).__name__}': {attr_err}")
                    plot_paths_dict[plot_type] = "Plot não disponível para este tipo de modelo"
                except Exception as e_plot:
                    tool_logger.error(  # <--- CORREÇÃO APLICADA AQUI
                        f"Erro ao gerar/salvar plot '{plot_type}': {e_plot}", exc_info=True)
                    plot_paths_dict[plot_type] = f"Erro ao gerar plot: {e_plot}"
            evaluation_results['plot_paths_generated'] = plot_paths_dict
        except Exception as e_eval:
            tool_logger.error(  # Uso correto de tool_logger
                f"Erro ao extrair métricas finais e plots: {e_eval}", exc_info=True)
            evaluation_results['general_evaluation_error'] = str(e_eval)

        return {
            "status": "sucesso",
            "message": "Pipeline de treinamento e avaliação do PyCaret concluído com sucesso.",
            "model_saved_path": model_actual_saved_path,
            "best_model_type_selected": type(best_model).__name__,
            "tuned_model_type": type(tuned_model).__name__,
            "final_model_type_trained": type(final_model).__name__,
            "evaluation_results": evaluation_results
        }

    except Exception as e:
        msg = f"Erro crítico durante o pipeline de treinamento PyCaret: {e}"
        tool_logger.error(msg, exc_info=True)  # Uso correto de tool_logger
        return {"status": "erro_pipeline_pycaret", "message": msg}


@tool("PyCaret Model Predictor Tool")
def predict_with_pycaret_model_tool(
    model_pipeline_path_with_pkl: str,
    new_data_input: Union[str, pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]],
    input_data_type: str = 'path'
) -> Dict[str, Any]:
    """
    Realiza predições utilizando um pipeline de modelo PyCaret treinado e salvo (.pkl).
    # ... (resto da docstring, já estava boa) ...
    """
    tool_logger.info(  # Uso correto de tool_logger
        f"Iniciando predição com modelo PyCaret de '{model_pipeline_path_with_pkl}'. Tipo de input de dados: '{input_data_type}'.")

    model_file = Path(model_pipeline_path_with_pkl)
    if not model_file.is_file():
        msg = f"Arquivo do modelo PyCaret (.pkl) não encontrado em '{model_pipeline_path_with_pkl}'."
        tool_logger.error(msg)  # Uso correto de tool_logger
        return {"status": "erro_modelo_nao_encontrado", "message": f"Erro Crítico: {msg}"}

    try:
        model_loaded = None
        exp_module_loaded = None
        try:
            model_loaded = pyr.load_model(str(model_file.stem), verbose=False)
            exp_module_loaded = pyr
            # Uso correto de tool_logger
            tool_logger.info(
                "Modelo PyCaret carregado como pipeline de REGRESSÃO.")
        except Exception:
            try:
                model_loaded = pyc.load_model(
                    str(model_file.stem), verbose=False)
                exp_module_loaded = pyc
                # Uso correto de tool_logger
                tool_logger.info(
                    "Modelo PyCaret carregado como pipeline de CLASSIFICAÇÃO.")
            except Exception as e_load:
                msg = f"Falha ao carregar o modelo PyCaret de '{model_pipeline_path_with_pkl}' como regressão ou classificação: {e_load}"
                # Uso correto de tool_logger
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_carregar_modelo", "message": f"Erro Crítico: {msg}"}

        if model_loaded is None or exp_module_loaded is None:
            msg = f"Modelo não pôde ser carregado corretamente de '{model_pipeline_path_with_pkl}'."
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_carregar_modelo", "message": f"Erro Crítico: {msg}"}

        new_df = None
        if input_data_type == 'path':
            if not isinstance(new_data_input, str) or not Path(new_data_input).is_file():
                msg = f"Para input_data_type='path', 'new_data_input' deve ser um caminho válido para um arquivo CSV. Recebido: '{new_data_input}'"
                tool_logger.error(msg)  # Uso correto de tool_logger
                return {"status": "erro_input_predicao", "message": f"Erro Crítico: {msg}"}
            try:
                new_df = pd.read_csv(
                    new_data_input, sep=';', encoding='latin1', low_memory=False)
            except Exception as e_csv_pred:
                msg = f"Erro ao carregar CSV de predição de '{new_data_input}': {e_csv_pred}"
                # Uso correto de tool_logger
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_leitura_csv_predicao", "message": f"Erro Crítico: {msg}"}
        elif input_data_type == 'dataframe':
            if not isinstance(new_data_input, pd.DataFrame):
                msg = "Para input_data_type='dataframe', 'new_data_input' deve ser um DataFrame pandas."
                tool_logger.error(msg)  # Uso correto de tool_logger
                return {"status": "erro_input_predicao", "message": f"Erro Crítico: {msg}"}
            new_df = new_data_input.copy()
        elif input_data_type in ['list_of_dicts', 'dict_of_lists']:
            try:
                new_df = pd.DataFrame(new_data_input)
            except Exception as e_conv_pred:
                msg = f"Erro ao converter 'new_data_input' (tipo: {input_data_type}) para DataFrame: {e_conv_pred}"
                # Uso correto de tool_logger
                tool_logger.error(msg, exc_info=True)
                return {"status": "erro_conversao_dataframe_predicao", "message": f"Erro Crítico: {msg}"}
        else:
            msg = f"Tipo de input de dados '{input_data_type}' não reconhecido. Use 'path', 'dataframe', 'list_of_dicts', ou 'dict_of_lists'."
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_input_predicao_tipo", "message": f"Erro Crítico: {msg}"}

        if new_df is None or new_df.empty:
            msg = "Nenhum dado válido fornecido ou gerado para predição."
            tool_logger.error(msg)  # Uso correto de tool_logger
            return {"status": "erro_dados_predicao_vazios", "message": f"Erro Crítico: {msg}"}

        tool_logger.info(  # Uso correto de tool_logger
            f"Dados para predição carregados/processados. Shape: {new_df.shape}")

        predictions_df = exp_module_loaded.predict_model(
            estimator=model_loaded, data=new_df, verbose=False)
        tool_logger.info(  # Uso correto de tool_logger
            f"Predições geradas. Shape do DataFrame com predições: {predictions_df.shape}")

        prediction_output_column = 'prediction_label'
        if prediction_output_column not in predictions_df.columns:
            original_target_col = exp_module_loaded.get_config('target_param')
            if original_target_col in predictions_df.columns:
                prediction_output_column = original_target_col
            else:
                tool_logger.warning(  # Uso correto de tool_logger
                    f"'prediction_label' e coluna target original '{original_target_col}' não encontradas. Usando a última coluna como output.")
                prediction_output_column = predictions_df.columns[-1]

        predictions_list_of_dicts = predictions_df[[prediction_output_column]].rename(
            columns={prediction_output_column: "prediction"}
        ).to_dict(orient='records')

        return {
            "status": "sucesso",
            "message": "Predições realizadas com sucesso.",
            "predictions_output": predictions_list_of_dicts,
            "predictions_dataframe_sample": predictions_df.head().to_dict(orient='records')
        }

    except Exception as e:
        msg = f"Erro inesperado durante a predição com PyCaret: {e}"
        tool_logger.error(msg, exc_info=True)  # Uso correto de tool_logger
        return {"status": "erro_inesperado_predicao", "message": f"Erro Crítico: {msg}"}
