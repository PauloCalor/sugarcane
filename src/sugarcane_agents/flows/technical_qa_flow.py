import os
import json  # Importado e usado
import logging
from datetime import datetime
from crewai import Agent, Task, Crew, Process  # Process importado
from textwrap import dedent  # Importado e usado
# Optional e Union podem ser úteis
from typing import Dict, List, Any, Union, Optional
from pathlib import Path  # Importar pathlib

# Importa a CLASSE que DEFINE as tarefas de consulta técnica
from sugarcane_agents.tasks.task_consulta_tecnica_especializada import TechnicalQueryTasks
# A JSONSaverTool não está sendo usada neste arquivo diretamente, mas o método _salvar_resultado_consulta faz algo similar.
# Se você tiver uma json_saver_tool padronizada, poderia usá-la em _salvar_resultado_consulta.

# Configuração do logger para este flow
flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:  # Evitar adicionar handlers múltiplos
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class TechnicalQAFlow:
    def __init__(self,
                 # Dicionário de todas as instâncias de agente
                 agents_pool: Dict[str, Agent],
                 # Chave do agente gerente no pool
                 default_manager_agent_key: str = 'gestor_agronomico'
                 ):
        """
        Inicializa o Flow de Consulta Técnica Especializada.
        Este fluxo utiliza um processo hierárquico onde um agente gerente (manager)
        recebe uma pergunta técnica, seleciona os agentes especialistas adequados
        com base na categoria da pergunta, e delega a tarefa para que eles colaborem
        na formulação de uma resposta.

        Args:
            agents_pool (Dict[str, Agent]): Um dicionário onde as chaves são strings identificadoras
                                            (ex: 'cientista_dados', 'agronomo_perplexity') e os
                                            valores são as instâncias de Agent correspondentes.
            default_manager_agent_key (str): A chave no 'agents_pool' que identifica o agente
                                             que atuará como gerente padrão para este fluxo.
                                             Este agente deve ter 'allow_delegation=True'.
        """
        self.agents_pool = agents_pool
        self.default_manager_agent = self.agents_pool.get(
            default_manager_agent_key)

        if not self.default_manager_agent:
            flow_logger.error(  # Alterado para error, pois é crítico para o modo hierárquico
                f"Agente gerente padrão com chave '{default_manager_agent_key}' não encontrado no agents_pool fornecido! O fluxo não funcionará corretamente.")
            # Poderia levantar uma exceção aqui para impedir a instanciação do flow
            # raise ValueError(f"Agente gerente padrão '{default_manager_agent_key}' não encontrado.")
        elif not self.default_manager_agent.allow_delegation:
            flow_logger.warning(
                f"Agente gerente padrão '{self.default_manager_agent.role}' não tem 'allow_delegation=True'. O processo hierárquico pode não funcionar como esperado."
            )

        self.query_tasks_definitions = TechnicalQueryTasks()  # Renomeado para clareza
        self.base_output_dir = Path(
            "data/relatorios/consultas_tecnicas")  # Usando pathlib
        # Garante que o diretório base exista
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"TechnicalQAFlow inicializado. Manager default: '{self.default_manager_agent.role if self.default_manager_agent else 'NÃO ENCONTRADO'}'. Outputs em: {self.base_output_dir}")

    def _selecionar_agentes_para_consulta(self, categoria: str) -> List[Agent]:
        """
        Seleciona dinamicamente os agentes especialistas relevantes com base na categoria da pergunta.
        O agente gerente (default_manager_agent) é sempre incluído para liderar a equipe.
        """
        flow_logger.info(
            f"Selecionando agentes especialistas para a categoria: '{categoria}'")

        # Mapeamento de categorias para chaves de agentes no agents_pool
        mapa_categoria_chaves_agente = {
            'Agronômico': ['agronomo_perplexity', 'cientista_dados', 'engenheiro_dados'],
            'Técnico': ['engenheiro_dados', 'cientista_dados', 'especialista_maquinas'],
            'Produtividade': ['analista_dados', 'cientista_dados', 'agronomo_perplexity'],
            'Mercado': ['agente_economico', 'analista_dados'],
            # Gestor já é o manager
            'Operacional': ['engenheiro_dados', 'especialista_maquinas'],
            'Clima': ['agronomo_perplexity', 'cientista_dados', 'analista_dados'],
            # Se for geral, um especialista em pesquisa pode ser suficiente além do gestor
            'Geral': ['agronomo_perplexity']
        }

        # Chaves dos agentes especialistas selecionados com base na categoria
        chaves_especialistas_selecionados = mapa_categoria_chaves_agente.get(
            categoria.capitalize(), mapa_categoria_chaves_agente['Geral'])

        agentes_selecionados_para_crew: List[Agent] = []

        # Adiciona o manager SEMPRE (se ele existir)
        if self.default_manager_agent:
            agentes_selecionados_para_crew.append(self.default_manager_agent)
        else:  # Se não há manager, o fluxo não pode ser hierárquico como planejado
            flow_logger.error(
                "Manager padrão não definido. Não é possível formar a equipe para processo hierárquico.")
            return []

        # Adiciona os especialistas, garantindo que não sejam o próprio manager (se ele for um especialista também)
        for chave_role in chaves_especialistas_selecionados:
            agente = self.agents_pool.get(chave_role)
            if agente and agente != self.default_manager_agent:  # Evita duplicar o manager
                agentes_selecionados_para_crew.append(agente)
            elif not agente:
                flow_logger.warning(
                    f"Agente com role/chave '{chave_role}' não encontrado no pool.")

        # Garante que a lista de agentes para a crew não tenha duplicatas (caso o manager também esteja na lista de especialistas)
        agentes_selecionados_para_crew = list(
            dict.fromkeys(agentes_selecionados_para_crew))

        # Se só o manager foi selecionado, ou nenhum especialista
        if len(agentes_selecionados_para_crew) <= 1 and self.default_manager_agent not in agentes_selecionados_para_crew:
            flow_logger.warning(
                f"Nenhum agente especialista adicional selecionado para a categoria '{categoria}' além do manager. A consulta será processada primariamente pelo manager.")
        elif not agentes_selecionados_para_crew:
            flow_logger.error(
                f"Falha crítica: Nenhum agente (nem mesmo manager) pôde ser selecionado para a categoria '{categoria}'.")
            return []

        flow_logger.info(
            f"Agentes finais para a Crew ({categoria}): {[a.role for a in agentes_selecionados_para_crew]}")
        return agentes_selecionados_para_crew

    def _salvar_resultado_consulta(self, resultado_formatado_dict: Dict[str, Any]) -> Optional[str]:
        """
        Salva o resultado formatado da consulta (um dicionário) em um arquivo JSON.
        Retorna o caminho do arquivo salvo ou None em caso de erro.
        """
        try:
            # Usa o base_output_dir definido no __init__
            pergunta_original = resultado_formatado_dict.get(
                'pergunta', 'consulta_desconhecida')
            pergunta_safe_name = "".join(c if c.isalnum(
            ) else "_" for c in pergunta_original[:40]).strip('_')  # Limita e sanitiza

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            arquivo_saida_obj = self.base_output_dir / \
                f"consulta_{pergunta_safe_name}_{timestamp}.json"

            with open(arquivo_saida_obj, 'w', encoding='utf-8') as f:
                json.dump(resultado_formatado_dict, f,
                          ensure_ascii=False, indent=4, default=str)

            msg_salvo = f"Resultado da consulta técnica salvo com sucesso em: {str(arquivo_saida_obj)}"
            flow_logger.info(msg_salvo)
            return str(arquivo_saida_obj)
        except Exception as e:
            flow_logger.error(
                f"Erro crítico ao salvar resultado da consulta JSON: {e}", exc_info=True)
            return None

    def run(self, pergunta: str, categoria: str = "Geral", contexto_adicional: Optional[str] = None) -> Dict[str, Any]:
        """
        Executa o fluxo de consulta técnica.

        Args:
            pergunta (str): A pergunta técnica a ser respondida.
            categoria (str): A categoria da pergunta para ajudar a selecionar os agentes especialistas. Default: "Geral".
            contexto_adicional (Optional[str]): Qualquer informação de contexto adicional a ser fornecida aos agentes.

        Returns:
            Dict[str, Any]: Um dicionário contendo a pergunta, categoria, contexto, a resposta gerada,
                            timestamp, agentes envolvidos e o caminho do arquivo onde o resultado foi salvo.
        """
        flow_logger.info(
            f"Iniciando TechnicalQAFlow. Pergunta: '{pergunta[:60]}...', Categoria: '{categoria}', Contexto Adicional: {'Sim' if contexto_adicional else 'Não'}")

        if not self.default_manager_agent:  # Checagem crítica
            msg_erro_manager = "Erro Crítico: Agente gerente padrão não está configurado para o TechnicalQAFlow. Não é possível prosseguir."
            flow_logger.error(msg_erro_manager)
            return {"status": "erro_configuracao_flow", "message": msg_erro_manager, "pergunta": pergunta, "resposta": None}

        agentes_da_crew = self._selecionar_agentes_para_consulta(categoria)

        if not agentes_da_crew:  # Se _selecionar_agentes retornou lista vazia por erro
            msg_erro_selecao = "Não foi possível selecionar agentes para responder à consulta devido a erro interno ou falta de manager."
            flow_logger.error(msg_erro_selecao)
            return {"status": "erro_selecao_agentes", "message": msg_erro_selecao, "pergunta": pergunta, "resposta": None}

        # A task principal é atribuída ao manager, que a delegará.
        task_principal_consulta = self.query_tasks_definitions.responder_pergunta_tecnica(
            agent=self.default_manager_agent,  # A task é dada ao manager
            pergunta=pergunta,
            categoria=categoria,
            contexto_adicional=contexto_adicional,
            # Informar ao manager quais especialistas ele tem à disposição para esta task
            # A descrição da task deve orientá-lo a usar esses especialistas.
            # Exemplo de como adicionar à descrição:
            # especialistas_disponiveis_roles = [a.role for a in agentes_da_crew if a != self.default_manager_agent]
            # descricao_extra_contexto = f" Consulte os seguintes especialistas se necessário: {', '.join(especialistas_disponiveis_roles)}."
            # (Isso precisaria ser adicionado na definição da task em TechnicalQueryTasks)
        )
        flow_logger.info(
            f"Task principal de consulta definida para o manager: {self.default_manager_agent.role}")

        consulta_crew = Crew(
            agents=agentes_da_crew,  # Inclui o manager e os especialistas selecionados
            # Apenas a task de alto nível para o manager
            tasks=[task_principal_consulta],
            process=Process.hierarchical,
            # Usa o LLM do manager para o processo de gerenciamento
            manager_llm=self.default_manager_agent.llm,
            # manager_agent=self.default_manager_agent # Redundante se o manager for o primeiro na lista de agents ou o agente da task
            verbose=2,
            memory=True  # Memória para o manager e para os agentes delegados
        )

        flow_logger.info(
            f"Executando Crew hierárquica. Manager: '{self.default_manager_agent.role}'. Equipe potencial: {[a.role for a in agentes_da_crew if a != self.default_manager_agent]}")

        resposta_final_crew = "Não foi possível obter uma resposta da equipe."  # Default
        try:
            # O kickoff para processo hierárquico com uma task para o manager geralmente não precisa de inputs
            # se a task já tem toda a informação.
            kickoff_result = consulta_crew.kickoff(inputs={})

            # O resultado de um kickoff hierárquico é o output da task final do manager
            if kickoff_result:
                # O output da task do manager
                resposta_final_crew = str(kickoff_result)
            flow_logger.info(
                f"Resposta (bruta) da Crew: {resposta_final_crew[:500]}...")
            if consulta_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {consulta_crew.usage_metrics}")

        except Exception as e:
            flow_logger.error(
                f"Exceção durante o kickoff da Crew hierárquica: {e}", exc_info=True)
            resposta_final_crew = f"Erro durante a execução da equipe de agentes: {str(e)}"

        resultado_formatado_para_salvar = {
            'pergunta_original': pergunta,
            'categoria_fornecida': categoria,
            'contexto_adicional_fornecido': contexto_adicional if contexto_adicional else "Nenhum",
            'resposta_gerada_pela_crew': resposta_final_crew,
            'timestamp_consulta': datetime.now().isoformat(),
            'agentes_potencialmente_envolvidos': [a.role for a in agentes_da_crew],
            'manager_da_consulta': self.default_manager_agent.role,
            'metricas_uso_crew': consulta_crew.usage_metrics if hasattr(consulta_crew, 'usage_metrics') else {}
        }

        caminho_arquivo_salvo = self._salvar_resultado_consulta(
            resultado_formatado_para_salvar)

        # O retorno do Flow para o chamador (ex: main.py)
        return_payload = {
            "status": "sucesso" if "erro" not in resposta_final_crew.lower() and caminho_arquivo_salvo else "concluido_com_erros_ou_avisos",
            "message": "Consulta técnica processada.",
            "pergunta": pergunta,
            "categoria": categoria,
            "resposta": resposta_final_crew,  # A resposta principal para o usuário
            "arquivo_detalhes_consulta_json": caminho_arquivo_salvo if caminho_arquivo_salvo else "Falha ao salvar detalhes.",
        }
        flow_logger.info(
            f"Resultado final do TechnicalQAFlow: {return_payload}")
        return return_payload
