"""Esqueleto do Flow de analise de cana em CrewAI 1.x.

Desenho (tres decisoes, registradas em docs/esqueleto_flows_crewai1.md):

1. CrewAI 1.x com Flow como espinha dorsal. O Flow garante a ordem e o estado;
   a reprodutibilidade dos numeros vem de cana_metricas.py, nao do Flow.
2. Nenhum numero sai do agente. TCH, ATR, outliers e validacao sao calculados
   em Python deterministico; o agente interpreta, cita e aponta limite.
3. Dois agentes: um analista e um revisor de evidencia que aprova ou manda
   corrigir, com no maximo duas rodadas.

Importar este modulo exige crewai 1.x instalado (requirements-flows.txt).
A parte deterministica, que e a que tem numero, roda sem CrewAI e sem chave.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from pydantic import BaseModel, Field

from crewai import Agent, Crew, Process, Task
from crewai.flow.flow import Flow, listen, start
from crewai.tools import tool

from cana_metricas import calcular, formatar_relatorio

RAIZ = Path(__file__).resolve().parents[3]
BASE_PADRAO = RAIZ / "data" / "raw" / "base_ficticia_cana.csv"
MAX_RODADAS_DE_REVISAO = 2


@tool("Metricas de cana (TCH e ATR)")
def ferramenta_metricas(caminho_csv: str) -> str:
    """Calcula TCH medio, ATR medio, desvios, outliers e erros de validacao.

    Recebe o caminho de um CSV com colunas talhao,tch,atr. Devolve JSON com os
    numeros ja calculados. Nao interpreta nem sugere causa: so mede.
    """
    metricas = calcular(caminho_csv)
    return json.dumps(metricas.como_dicionario(), ensure_ascii=False, indent=2)


def agente_analista() -> Agent:
    return Agent(
        role="Analista agronomico de cana-de-acucar",
        goal=(
            "Interpretar as metricas de TCH e ATR que recebeu, dizendo o que elas "
            "indicam para o manejo, citando sempre o numero exato recebido e "
            "apontando o limite da conclusao."
        ),
        backstory=(
            "Engenheiro agronomo com vinte anos em usina. Sabe que TCH e ATR sao "
            "medidos, nao estimados por conversa, e que uma media sozinha nao "
            "explica um talhao. Nunca cita numero que nao esteja no relatorio "
            "deterministico que recebeu."
        ),
        tools=[ferramenta_metricas],
        verbose=False,
        allow_delegation=False,
        max_iter=3,
    )


def agente_revisor() -> Agent:
    return Agent(
        role="Revisor de evidencia",
        goal=(
            "Conferir frase por frase se a interpretacao do analista esta "
            "sustentada pelos numeros do relatorio deterministico. Aprovar o "
            "que tem base, corrigir ou remover o que nao tem."
        ),
        backstory=(
            "Revisor metodologico. Trata afirmacao sem numero de apoio como erro, "
            "inclusive quando soa plausivel. Prefere um relatorio curto e "
            "defensavel a um relatorio completo e especulativo."
        ),
        verbose=False,
        allow_delegation=False,
        max_iter=3,
    )


class EstadoAnalise(BaseModel):
    caminho_base: str = str(BASE_PADRAO)
    relatorio_deterministico: str = ""
    metricas: dict = Field(default_factory=dict)
    interpretacao: str = ""
    revisao: str = ""
    status: str = "iniciado"


class AnaliseCanaFlow(Flow[EstadoAnalise]):
    """Etapa 1 calcula, etapa 2 interpreta, etapa 3 revisa."""

    @start()
    def calcular_metricas(self) -> str:
        metricas = calcular(self.state.caminho_base)
        self.state.metricas = metricas.como_dicionario()
        self.state.relatorio_deterministico = formatar_relatorio(metricas)
        self.state.status = "metricas_calculadas"
        return self.state.relatorio_deterministico

    @listen(calcular_metricas)
    def interpretar_e_revisar(self) -> str:
        if not os.getenv("OPENAI_API_KEY"):
            self.state.status = "sem_chave_openai"
            self.state.revisao = (
                "Etapa de LLM nao executada: OPENAI_API_KEY ausente. "
                "A parte deterministica acima ja esta completa."
            )
            return self.state.revisao

        for rodada in range(1, MAX_RODADAS_DE_REVISAO + 1):
            tarefa_analise = Task(
                description=(
                    "Relatorio deterministico recebido:\n"
                    f"{self.state.relatorio_deterministico}\n\n"
                    "Escreva uma interpretacao agronomica de no maximo 8 frases. "
                    "Cada frase que cite numero deve citar um numero do relatorio, "
                    "sem arredondar diferente e sem criar valor novo. Termine com "
                    "uma frase sobre o limite da conclusao."
                ),
                expected_output=(
                    "Interpretacao em portugues, ate 8 frases, cada afirmacao "
                    "ancorada em um numero do relatorio."
                ),
                agent=agente_analista(),
            )
            tarefa_revisao = Task(
                description=(
                    "Relatorio deterministico:\n"
                    f"{self.state.relatorio_deterministico}\n\n"
                    "Interpretacao a revisar:\n"
                    f"{self.state.interpretacao or '(primeira rodada)'}\n\n"
                    "Confira cada frase. Responda com uma linha de veredito "
                    "(APROVADO ou CORRIGIR) e, se corrigir, a lista de frases "
                    "sem base e a versao corrigida."
                ),
                expected_output=(
                    "Veredito APROVADO ou CORRIGIR, seguido das correcoes "
                    "necessarias e da versao final do texto."
                ),
                agent=agente_revisor(),
                context=[tarefa_analise],
            )
            tripulacao = Crew(
                agents=[tarefa_analise.agent, tarefa_revisao.agent],
                tasks=[tarefa_analise, tarefa_revisao],
                process=Process.sequential,
                verbose=False,
            )
            resultado = tripulacao.kickoff()
            self.state.interpretacao = str(tarefa_analise.output)
            self.state.revisao = str(tarefa_revisao.output or resultado)
            if "APROVADO" in self.state.revisao.upper():
                self.state.status = f"aprovado_na_rodada_{rodada}"
                return self.state.revisao

        self.state.status = "revisao_nao_aprovada"
        return self.state.revisao


def executar(caminho_base: str | None = None) -> EstadoAnalise:
    flow = AnaliseCanaFlow()
    if caminho_base:
        flow.state.caminho_base = caminho_base
    flow.kickoff()
    return flow.state


if __name__ == "__main__":
    estado = executar()
    print(estado.relatorio_deterministico)
    print(f"\nstatus: {estado.status}")
    if estado.revisao:
        print(f"\nrevisao:\n{estado.revisao}")
