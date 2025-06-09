# src/sugarcane_agents/tools/financial_calculator_tool.py
import numpy_financial as npf
import numpy as np
from typing import List, Dict, Any
import logging
from crewai.tools import tool

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Financial Investment Analysis Tool")
def financial_calculator_tool(
    cash_flows: List[float],
    discount_rate: float,
    initial_investment_is_first_flow: bool = True
) -> Dict[str, Any]:
    """
    Calcula VPL, TIR, Payback Simples, Payback Descontado e Índice de Lucratividade
    para uma série de fluxos de caixa e uma taxa de desconto.

    Args:
        cash_flows (List[float]): Uma lista de fluxos de caixa ao longo do tempo.
                                  O primeiro valor (cash_flows[0]) é tipicamente o investimento
                                  inicial (um valor negativo). Os fluxos subsequentes são os
                                  retornos esperados em cada período. Deve haver pelo menos um fluxo positivo.
        discount_rate (float): A taxa de desconto anual a ser usada para calcular o VPL
                               e o Payback Descontado (ex: 0.10 para 10%).
        initial_investment_is_first_flow (bool, optional): Se True (default), assume que cash_flows[0]
                                                 é o investimento inicial (negativo). Se False,
                                                 assume que todos os cash_flows são entradas e o
                                                 investimento inicial é 0 (ou deve ser fornecido
                                                 de outra forma, não suportado diretamente aqui).

    Returns:
        Dict[str, Any]: Um dicionário contendo:
            - "status" (str): "sucesso" ou tipo de erro.
            - "message" (str): Mensagem descritiva.
            - "metrics" (Optional[Dict[str, Union[float, str, int]]]): Dicionário com as métricas
              calculadas (VPL, TIR, Payback Simples, Payback Descontado, IL).
              TIR pode ser uma string indicando erro ou não aplicabilidade.
              Payback pode ser uma string indicando que não ocorre no período.
    """
    tool_logger.info(
        f"Iniciando cálculos financeiros. Fluxos: {len(cash_flows)} períodos, Taxa: {discount_rate:.2%}")

    if not isinstance(cash_flows, list) or not all(isinstance(cf, (int, float)) for cf in cash_flows):
        msg = "Input 'cash_flows' deve ser uma lista de números (int ou float)."
        tool_logger.error(msg)
        return {"status": "erro_input_cash_flows", "message": f"Erro Crítico: {msg}"}

    # Taxa de desconto razoável
    if not isinstance(discount_rate, float) or not (0 < discount_rate < 1):
        msg = "Input 'discount_rate' deve ser um float entre 0 e 1 (ex: 0.10 para 10%)."
        tool_logger.error(msg)
        return {"status": "erro_input_discount_rate", "message": f"Erro Crítico: {msg}"}

    if not cash_flows:
        msg = "Lista de 'cash_flows' está vazia."
        tool_logger.error(msg)
        return {"status": "erro_cash_flows_vazio", "message": f"Erro Crítico: {msg}"}

    initial_investment = 0.0
    operational_cash_flows = list(cash_flows)  # Cria uma cópia

    if initial_investment_is_first_flow:
        if cash_flows[0] >= 0:
            msg = "Se 'initial_investment_is_first_flow' é True, o primeiro fluxo de caixa (cash_flows[0]) deve ser negativo (representando o investimento inicial)."
            tool_logger.warning(msg)
            # Pode-se optar por erro ou aviso. Por ora, aviso e continua, mas o Payback e IL podem ser afetados.
        # Assume que é o valor absoluto do primeiro fluxo
        initial_investment = abs(cash_flows[0])
        # operational_cash_flows = cash_flows[1:] # Fluxos operacionais para alguns cálculos de payback

    # VPL (NPV)
    # npf.npv espera que o primeiro fluxo seja o do período 0, o segundo do período 1, etc.
    # Se cash_flows[0] é o investimento no tempo 0, ele já está no valor presente.
    # Os demais fluxos (a partir de cash_flows[1]) são descontados.
    try:
        # npf.npv inclui o cash_flows[0] no cálculo, descontando todos os fluxos a partir do primeiro.
        # Se cash_flows[0] é o investimento inicial no tempo 0, ele não deveria ser descontado.
        # Uma forma comum é: NPV = cash_flows[0] + npf.npv(rate, cash_flows[1:])
        if initial_investment_is_first_flow and len(cash_flows) > 1:
            vpl = cash_flows[0] + npf.npv(discount_rate, cash_flows[1:])
        # Apenas investimento inicial
        elif initial_investment_is_first_flow and len(cash_flows) == 1:
            vpl = cash_flows[0]
        else:  # Todos os fluxos são operacionais, ou investimento não está no primeiro fluxo
            # Assume que o primeiro fluxo já é C1
            vpl = npf.npv(discount_rate, cash_flows)
        vpl = float(round(vpl, 2))
        tool_logger.info(f"VPL calculado: {vpl}")
    except Exception as e_vpl:
        tool_logger.error(f"Erro ao calcular VPL: {e_vpl}", exc_info=True)
        vpl = "Erro no cálculo"

    # TIR (IRR)
    # npf.irr espera a lista completa de fluxos, incluindo o investimento inicial (negativo)
    try:
        tir_calculada = npf.irr(cash_flows)
        # Verifica se o resultado é um número real e não NaN ou Inf
        if isinstance(tir_calculada, float) and not (np.isnan(tir_calculada) or np.isinf(tir_calculada)):
            tir = f"{tir_calculada:.2%}"  # Formata como porcentagem
        else:
            tir = "Não aplicável ou múltiplos resultados"  # Ou erro se não convergir
        tool_logger.info(f"TIR calculada: {tir}")
    except Exception as e_tir:  # npf.irr pode levantar exceção se não convergir
        tool_logger.warning(
            f"Não foi possível calcular a TIR: {e_tir}. Pode não haver TIR única ou os fluxos não permitem cálculo.")
        tir = "Não foi possível calcular (ex: fluxos não cruzam o eixo zero)"

    # Payback Simples
    payback_simples_anos = "Não ocorre no período"
    cumulative_cash_flow = 0
    # Usa a lista completa de fluxos, incluindo o investimento inicial cash_flows[0]
    for i, cf in enumerate(cash_flows):
        cumulative_cash_flow += cf
        if cumulative_cash_flow >= 0:
            if i == 0:  # Payback imediato (raro, a menos que CF0 seja >=0)
                payback_simples_anos = "Imediato (Período 0)" if cf >= 0 else f"{i + (abs(cumulative_cash_flow - cf) / cf if cf != 0 else 0):.2f} anos"
            else:  # Interpolação para encontrar o ponto exato dentro do ano
                payback_simples_anos = f"{i + (abs(cumulative_cash_flow - cf) / cf if cf != 0 else 0):.2f} anos"
            break
    tool_logger.info(f"Payback Simples: {payback_simples_anos}")

    # Payback Descontado
    payback_descontado_anos = "Não ocorre no período"
    cumulative_discounted_cash_flow = 0
    discounted_flows = []
    for i, cf in enumerate(cash_flows):
        discounted_cf = cf / ((1 + discount_rate) ** i)
        discounted_flows.append(discounted_cf)
        cumulative_discounted_cash_flow += discounted_cf
        if cumulative_discounted_cash_flow >= 0:
            if i == 0:
                payback_descontado_anos = "Imediato (Período 0)" if discounted_cf >= 0 else f"{i + (abs(cumulative_discounted_cash_flow - discounted_cf) / discounted_cf if discounted_cf != 0 else 0):.2f} anos"
            else:  # Interpolação
                payback_descontado_anos = f"{i + (abs(cumulative_discounted_cash_flow - discounted_cf) / discounted_cf if discounted_cf != 0 else 0):.2f} anos"
            break
    tool_logger.info(f"Payback Descontado: {payback_descontado_anos}")

    # Índice de Lucratividade (IL)
    # IL = (VPL + Investimento Inicial Absoluto) / Investimento Inicial Absoluto
    # Ou IL = Soma dos VPLs dos fluxos positivos / Investimento Inicial Absoluto
    # Usaremos a primeira abordagem se vpl já considera o investimento inicial
    il = "N/A"
    if initial_investment > 0:  # Só calcula se houver investimento inicial
        # Se VPL foi calculado como CF0 + NPV(CF1...), então VPL já é o valor líquido sobre o investimento
        # IL = (VPL / Investimento Inicial) + 1
        # Ou, mais comumente: IL = Soma dos VPLs dos Fluxos de Caixa Futuros / Investimento Inicial
        if len(cash_flows) > 1:
            vpl_fluxos_futuros = npf.npv(discount_rate, cash_flows[1:])
            if initial_investment != 0:  # Evita divisão por zero
                il_calc = vpl_fluxos_futuros / initial_investment
                il = float(round(il_calc, 2))
        # Se VPL é apenas CF0 (investimento) e não houve erro
        elif vpl != "Erro no cálculo":
            # IL = (VPL + initial_investment) / initial_investment (se VPL já inclui o investimento)
            # Esta fórmula pode ser confusa dependendo da definição de VPL.
            # A fórmula mais segura é (Soma dos VPL dos fluxos positivos) / (Soma dos VPL dos fluxos negativos)
            # ou (VPL + Investimento) / Investimento
            if initial_investment != 0:  # Evita divisão por zero
                il_calc = (vpl + initial_investment) / \
                    initial_investment if isinstance(
                        vpl, (int, float)) else "Erro no VPL"
                il = float(round(il_calc, 2)) if isinstance(
                    il_calc, (int, float)) else il_calc

    tool_logger.info(f"Índice de Lucratividade: {il}")

    metrics = {
        "vpl_valor_presente_liquido": vpl,
        "tir_taxa_interna_retorno_pct": tir,
        "payback_simples_anos": payback_simples_anos,
        "payback_descontado_anos": payback_descontado_anos,
        "il_indice_lucratividade": il,
        "taxa_desconto_utilizada_pct": f"{discount_rate:.2%}",
        "numero_periodos_fluxo_caixa": len(cash_flows)
    }

    return {
        "status": "sucesso",
        "message": "Cálculos financeiros concluídos.",
        "metrics": metrics
    }
# Exemplo de uso:
# result = financial_calculator_tool(
#     discount_rate=0.1,
#     initial_investment=100000,
#     cash_flows=[10000, 20000, 30000, 40000, 50000]
# )
