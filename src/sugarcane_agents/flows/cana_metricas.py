"""Metricas deterministicas de cana (TCH e ATR).

Regra do projeto: nenhum numero que apareca no relatorio ou no texto do TCC
sai de um modelo de linguagem. Tudo neste modulo e Python puro (biblioteca
padrao), sem LLM, sem rede e sem chave de API.

Entrada: CSV com colunas talhao,tch,atr e, opcionalmente, area_ha.
O arquivo data/raw/base_ficticia_cana.csv e sintetico: existe so para o
esqueleto rodar e nao representa dados reais de usina.
"""
from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass, field
from pathlib import Path

COLUNAS_OBRIGATORIAS = ("talhao", "tch", "atr")


@dataclass
class Registro:
    talhao: str
    tch: float | None
    atr: float | None
    area_ha: float | None = None


@dataclass
class Metricas:
    n_total: int = 0
    n_validos: int = 0
    registros_invalidos: list[str] = field(default_factory=list)
    erros: list[str] = field(default_factory=list)
    tch_medio: float | None = None
    atr_medio: float | None = None
    tch_desvio: float | None = None
    atr_desvio: float | None = None
    outliers_tch: list[str] = field(default_factory=list)
    outliers_atr: list[str] = field(default_factory=list)

    def como_dicionario(self) -> dict:
        return {
            "n_total": self.n_total,
            "n_validos": self.n_validos,
            "registros_invalidos": list(self.registros_invalidos),
            "erros": list(self.erros),
            "tch_medio": self.tch_medio,
            "atr_medio": self.atr_medio,
            "tch_desvio": self.tch_desvio,
            "atr_desvio": self.atr_desvio,
            "outliers_tch": list(self.outliers_tch),
            "outliers_atr": list(self.outliers_atr),
        }


def _para_float(valor: str) -> float | None:
    """Converte texto em float aceitando virgula decimal. Vazio vira None."""
    if valor is None:
        return None
    texto = str(valor).strip().replace(" ", "")
    if not texto:
        return None
    texto = texto.replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def carregar(caminho: str | Path) -> list[Registro]:
    """Le o CSV e devolve os registros, sem julgar validade."""
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Base nao encontrada: {caminho}")
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in (leitor.fieldnames or [])]
        if faltando:
            raise ValueError(f"Colunas obrigatorias ausentes: {', '.join(faltando)}")
        registros = []
        for linha in leitor:
            registros.append(
                Registro(
                    talhao=(linha.get("talhao") or "").strip(),
                    tch=_para_float(linha.get("tch")),
                    atr=_para_float(linha.get("atr")),
                    area_ha=_para_float(linha.get("area_ha")),
                )
            )
    return registros


def validar(registros: list[Registro]) -> tuple[list[Registro], list[str], list[str]]:
    """Separa registros utilizaveis, aponta invalidos e descreve cada erro.

    Criterio: talhao preenchido, TCH e ATR numericos e nao negativos.
    Registro invalido nao entra na media e nao e corrigido por suposicao.
    """
    validos: list[Registro] = []
    invalidos: list[str] = []
    erros: list[str] = []
    for indice, registro in enumerate(registros, start=2):  # linha 1 e o cabecalho
        rotulo = registro.talhao or f"linha {indice}"
        problemas = []
        if not registro.talhao:
            problemas.append("talhao vazio")
        if registro.tch is None:
            problemas.append("TCH ausente ou nao numerico")
        elif registro.tch < 0:
            problemas.append("TCH negativo")
        if registro.atr is None:
            problemas.append("ATR ausente ou nao numerico")
        elif registro.atr < 0:
            problemas.append("ATR negativo")
        if problemas:
            invalidos.append(rotulo)
            erros.append(f"{rotulo}: " + "; ".join(problemas))
        else:
            validos.append(registro)
    return validos, invalidos, erros


def _outliers_iqr(pares: list[tuple[str, float]]) -> list[str]:
    """Marca outliers por intervalo interquartil (regra de Tukey, 1.5 x IQR).

    Escolhido no lugar do z-score porque com poucos talhoes o desvio padrao
    e instavel e o z raramente passa de 2.
    """
    if len(pares) < 4:
        return []
    valores = sorted(valor for _, valor in pares)
    quartis = statistics.quantiles(valores, n=4, method="inclusive")
    q1, q3 = quartis[0], quartis[2]
    iqr = q3 - q1
    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr
    return [
        talhao
        for talhao, valor in pares
        if valor < limite_inferior or valor > limite_superior
    ]


def calcular(caminho: str | Path) -> Metricas:
    """Calcula o pacote de metricas deterministicas de uma base de cana."""
    registros = carregar(caminho)
    validos, invalidos, erros = validar(registros)
    metricas = Metricas(
        n_total=len(registros),
        n_validos=len(validos),
        registros_invalidos=invalidos,
        erros=erros,
    )
    if not validos:
        metricas.erros.append("Nenhum registro valido: nao ha metrica a calcular")
        return metricas

    tch = [registro.tch for registro in validos]
    atr = [registro.atr for registro in validos]
    metricas.tch_medio = round(statistics.fmean(tch), 2)
    metricas.atr_medio = round(statistics.fmean(atr), 2)
    if len(tch) > 1:
        metricas.tch_desvio = round(statistics.stdev(tch), 2)
        metricas.atr_desvio = round(statistics.stdev(atr), 2)
    metricas.outliers_tch = _outliers_iqr([(r.talhao, r.tch) for r in validos])
    metricas.outliers_atr = _outliers_iqr([(r.talhao, r.atr) for r in validos])
    return metricas


def formatar_relatorio(metricas: Metricas) -> str:
    """Relatorio em texto para o revisor e para o log, com os numeros fixos."""
    linhas = [
        "Metricas deterministicas de cana",
        f"Registros lidos: {metricas.n_total}",
        f"Registros validos: {metricas.n_validos}",
    ]
    if metricas.registros_invalidos:
        linhas.append("Registros descartados: " + ", ".join(metricas.registros_invalidos))
    if metricas.tch_medio is not None:
        linhas.append(
            f"TCH medio: {metricas.tch_medio} t/ha"
            + (f" (desvio {metricas.tch_desvio})" if metricas.tch_desvio is not None else "")
        )
        linhas.append(
            f"ATR medio: {metricas.atr_medio} kg/t"
            + (f" (desvio {metricas.atr_desvio})" if metricas.atr_desvio is not None else "")
        )
    linhas.append(
        "Outliers de TCH (IQR): " + (", ".join(metricas.outliers_tch) or "nenhum")
    )
    linhas.append(
        "Outliers de ATR (IQR): " + (", ".join(metricas.outliers_atr) or "nenhum")
    )
    if metricas.erros:
        linhas.append("Erros de validacao:")
        linhas.extend(f"- {erro}" for erro in metricas.erros)
    return "\n".join(linhas)
