from crewai.tools import tool  # CORRETO!
import pandas as pd
import numpy as np
from datetime import datetime, timedelta  # CORRETO!
import logging
# Adicionado Dict, Any, List para o tipo de retorno
from typing import Union, Dict, Any, List

# Configuração do logger
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


# Nome mais descritivo para o agente
@tool("Agricultural Machinery Maintenance Data Simulator")
def maintenance_data_simulator_tool(  # Nome da função Python
    num_maquinas: int = 15,
    num_dias_historico: int = 90,
    min_registros_por_maquina: int = 1,
    max_registros_por_maquina: int = 10
) -> Dict[str, Any]:  # Padronizado para retornar um dicionário
    """
    Gera um conjunto de dados simulados de manutenção para máquinas agrícolas.
    Os dados incluem informações como ID da máquina, tipo de máquina, modelo, ano de fabricação,
    data da manutenção, tipo de manutenção (com probabilidades realistas), componente afetado,
    custo da manutenção, tempo de inatividade, e horas de uso.

    Esta ferramenta é útil para criar datasets para testes de fluxos de análise de manutenção,
    desenvolvimento de modelos preditivos de falhas, ou para demonstrações quando dados reais
    não estão disponíveis.

    Args:
        num_maquinas (int): Número total de máquinas distintas para simular. Default: 15.
        num_dias_historico (int): Período em dias no passado para o qual os registros de
                                  manutenção serão gerados. Default: 90.
        min_registros_por_maquina (int): Número mínimo de registros de manutenção a serem
                                         gerados para cada máquina. Default: 1.
        max_registros_por_maquina (int): Número máximo de registros de manutenção a serem
                                         gerados para cada máquina. Default: 10.

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva, e os dados simulados (como lista de dicionários
                        no formato 'records' sob a chave 'simulated_data') em caso de sucesso.
    """
    tool_logger.info(
        f"Iniciando simulação de dados de manutenção para {num_maquinas} máquinas ao longo de {num_dias_historico} dias."
    )

    # Validação dos parâmetros de entrada
    if not (isinstance(num_maquinas, int) and num_maquinas > 0):
        msg = "Erro Crítico: 'num_maquinas' deve ser um inteiro positivo."
        tool_logger.error(msg)
        return {"status": "erro_parametro", "message": msg}
    if not (isinstance(num_dias_historico, int) and num_dias_historico > 0):
        msg = "Erro Crítico: 'num_dias_historico' deve ser um inteiro positivo."
        tool_logger.error(msg)
        return {"status": "erro_parametro", "message": msg}
    # Permitir 0 para máquinas sem manutenção
    if not (isinstance(min_registros_por_maquina, int) and min_registros_por_maquina >= 0):
        msg = "Erro Crítico: 'min_registros_por_maquina' deve ser um inteiro não negativo."
        tool_logger.error(msg)
        return {"status": "erro_parametro", "message": msg}
    if not (isinstance(max_registros_por_maquina, int) and max_registros_por_maquina >= min_registros_por_maquina):
        msg = "Erro Crítico: 'max_registros_por_maquina' deve ser um inteiro maior ou igual a 'min_registros_por_maquina'."
        tool_logger.error(msg)
        return {"status": "erro_parametro", "message": msg}

    try:
        tipos_maquinas = [
            "Colhedora", "Trator", "Plantadora", "Pulverizador",
            "Carregadora", "Transbordo", "Caminhão"
        ]
        tipos_manutencao = ["Preventiva",
                            "Corretiva", "Preditiva", "Emergencial"]
        # Probabilidades devem somar 1
        prob_tipos_manutencao = [0.55, 0.25, 0.15, 0.05]
        componentes = [
            "Motor", "Transmissão", "Sistema Hidráulico", "Sistema Elétrico",
            "Esteiras/Pneus", "Sistema de Corte", "Estrutura",
            "Sistema de Alimentação", "Software/Sensores", "Bomba Injetora", "Filtros"
        ]

        registros: List[Dict[str, Any]] = []  # Tipagem explícita
        data_referencia_atual = datetime.now()

        for id_maquina_num in range(1, num_maquinas + 1):
            id_maquina_str = f"MAQ{id_maquina_num:03d}"
            tipo_maquina_sel = np.random.choice(tipos_maquinas)
            modelo_maquina = f"Modelo {np.random.choice(['Alpha', 'Beta', 'Gamma', 'Delta'])}-{np.random.randint(100, 999)}"
            ano_fabricacao = np.random.randint(
                2010, data_referencia_atual.year + 1)  # Até o ano atual
            horas_uso_total_maquina_base = np.random.randint(
                500, 15000)  # Horas base da máquina

            num_registros_manutencao = np.random.randint(
                min_registros_por_maquina, max_registros_por_maquina + 1
            )

            # Simula uma progressão de horas de uso para os registros de uma máquina
            horas_uso_eventos_maquina = sorted(np.random.choice(range(
                50, horas_uso_total_maquina_base), size=num_registros_manutencao, replace=False), reverse=True)

            dias_passados_eventos = sorted(np.random.choice(range(
                1, num_dias_historico + 1), size=num_registros_manutencao, replace=False), reverse=True)

            for i in range(num_registros_manutencao):
                # dias_passados = np.random.randint(0, num_dias_historico + 1) # De 0 a num_dias_historico
                data_manutencao_dt = data_referencia_atual - \
                    timedelta(days=int(dias_passados_eventos[i]))

                tipo_manutencao_sel = np.random.choice(
                    tipos_manutencao, p=prob_tipos_manutencao
                )
                componente_sel = np.random.choice(componentes)

                custo_ranges = {
                    "Preventiva": (200, 2000), "Corretiva": (1000, 8000),
                    "Preditiva": (150, 1500), "Emergencial": (3000, 20000),
                }
                custo_min, custo_max = custo_ranges[tipo_manutencao_sel]
                custo_manutencao = np.random.uniform(custo_min, custo_max)

                tempo_inatividade_ranges = {
                    # Ajustado corretiva
                    "Preventiva": (1, 8), "Corretiva": (4, 72),
                    # Ajustado emergencial
                    "Preditiva": (0.5, 4), "Emergencial": (8, 120),
                }
                inat_min, inat_max = tempo_inatividade_ranges[tipo_manutencao_sel]
                tempo_inatividade_horas = np.random.uniform(inat_min, inat_max)

                # Garante que horas de uso no momento da manutenção seja menor que as horas base e decresça
                horas_uso_total_snapshot = horas_uso_total_maquina_base - (horas_uso_total_maquina_base * (
                    dias_passados_eventos[i] / (num_dias_historico * 1.5)))  # Simula desgaste ao longo do tempo
                horas_uso_total_snapshot = max(
                    0, int(horas_uso_total_snapshot))

                # horas_uso_desde_ultima pode ser mais complexo de simular realisticamente sem um histórico real
                # Por ora, um valor aleatório razoável
                horas_uso_desde_ultima = np.random.randint(10, max(50, int(
                    horas_uso_total_snapshot * 0.1))) if horas_uso_total_snapshot > 50 else np.random.randint(1, 50)

                registros.append({
                    'id_maquina': id_maquina_str,
                    'tipo_maquina': tipo_maquina_sel,
                    'modelo_maquina': modelo_maquina,
                    'ano_fabricacao': int(ano_fabricacao),  # Garante int
                    # Adiciona hora para mais granularidade se desejado
                    'data_manutencao': data_manutencao_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    'tipo_manutencao': tipo_manutencao_sel,
                    'componente_afetado': componente_sel,
                    'custo_manutencao_brl': round(custo_manutencao, 2),
                    'tempo_inatividade_horas': round(tempo_inatividade_horas, 1),
                    'horas_uso_desde_ultima_manutencao': int(horas_uso_desde_ultima),
                    'horas_uso_total_no_momento': int(horas_uso_total_snapshot),
                })

        if not registros:
            tool_logger.warning(
                "Nenhum registro de manutenção foi gerado com os parâmetros fornecidos.")
            return {"status": "aviso_sem_dados_gerados", "message": "Nenhum dado foi gerado."}

        df_final_manutencao = pd.DataFrame(registros)
        # Assegura que a coluna de data é datetime antes de ordenar
        df_final_manutencao['data_manutencao'] = pd.to_datetime(
            df_final_manutencao['data_manutencao'])
        df_final_manutencao = df_final_manutencao.sort_values(
            by=['id_maquina', 'data_manutencao']).reset_index(drop=True)

        tool_logger.info(
            f"Simulação de dados de manutenção concluída. Total de {len(df_final_manutencao)} registros gerados."
        )
        # Retorna os dados como lista de dicionários para o agente
        return {
            "status": "sucesso",
            "message": f"Simulação de dados de manutenção concluída. {len(df_final_manutencao)} registros gerados.",
            "simulated_data": df_final_manutencao.to_dict(orient='records'),
            "num_maquinas_simuladas": num_maquinas,
            "periodo_historico_dias": num_dias_historico
        }

    except Exception as e:
        tool_logger.error(
            f"Erro ao simular dados de manutenção: {e}", exc_info=True)
        return {"status": "erro_inesperado_simulacao", "message": f"Erro Crítico ao simular dados: {str(e)}"}
