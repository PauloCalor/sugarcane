# Esqueleto de Flow (CrewAI 1.x) - analise de cana

Branch `feat/esqueleto-flows-crewai1`. Nao altera `main` nem o codigo atual em
crewai 0.121.1: convive com ele ate a migracao das 14 analises.

## O que e

Um esqueleto executavel do desenho aprovado: um Flow do CrewAI 1.x que calcula
as metricas de cana de forma deterministica e so depois chama dois agentes
(analista e revisor de evidencia).

| Arquivo | Papel |
| --- | --- |
| `src/sugarcane_agents/flows/cana_metricas.py` | TCH/ATR, validacao e outliers em Python puro. Sem LLM, sem rede. |
| `src/sugarcane_agents/flows/cana_analise_flow.py` | Flow (`start` -> `listen`), os dois agentes e a ferramenta deterministica. |
| `tests/test_cana_metricas.py` | 5 testes da parte deterministica. Rodam sem CrewAI e sem chave. |
| `data/raw/base_ficticia_cana.csv` | Base sintetica de 6 talhoes (um outlier de TCH, um registro sem TCH). Nao e dado de usina. |
| `.env.example` | So os nomes das variaveis. O `.env` esta no `.gitignore`. |
| `requirements-flows.txt` | `crewai==1.15.49` (versao publicada no PyPI em 29/12/2026), isolado do `pyproject.toml`. |

## Decisoes

1. CrewAI 1.x com Flow como espinha dorsal. O Flow garante ordem e estado; a
   reprodutibilidade dos numeros vem de `cana_metricas.py`, nao do Flow.
2. Nenhum numero sai do agente. TCH, ATR, outliers e validacao sao calculados
   em codigo; o agente interpreta, cita o numero recebido e aponta o limite.
3. Dois agentes, nao sete: analista e revisor de evidencia, com no maximo duas
   rodadas de revisao. O revisor responde APROVADO ou CORRIGIR.

## O que roda hoje

- Sem chave de API: `python tests/test_cana_metricas.py` -> 5/5. E
  `python src/sugarcane_agents/flows/cana_analise_flow.py` calcula as metricas e
  para com `status: sem_chave_openai`.
- Com `OPENAI_API_KEY` no `.env`: o Flow roda analista -> revisor e devolve o
  texto aprovado ou a correcao.

## O que nao esta aqui

- As outras 13 analises. Elas ficam no repositorio `sugarcane_mvp_completo` e
  entram uma por vez, cada uma com seu teste deterministico.
- A avaliacao em tres cenarios (sem IA / um agente / dois agentes com revisao):
  esta desenhada, nao aprovada, nao implementada.
- Nenhuma execucao com LLM foi feita ate agora. Falta a chave.

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-flows.txt
python tests/test_cana_metricas.py
python src/sugarcane_agents/flows/cana_analise_flow.py
```

## Chaves

Copie `.env.example` para `.env` e preencha. O `.env` ja esta ignorado pelo Git.
Nunca comite o `.env` e nunca cole chave em chat, issue, PR ou print de tela.
