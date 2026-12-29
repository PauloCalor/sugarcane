"""Testes da parte deterministica (rodam sem CrewAI, sem chave e sem rede).

    python tests/test_cana_metricas.py
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "sugarcane_agents" / "flows"))

from cana_metricas import calcular, formatar_relatorio  # noqa: E402

BASE = RAIZ / "data" / "raw" / "base_ficticia_cana.csv"


def test_metricas_da_base_ficticia():
    metricas = calcular(BASE)
    assert metricas.n_total == 6, metricas.n_total
    assert metricas.n_validos == 5, metricas.n_validos
    assert metricas.tch_medio == 79.0, metricas.tch_medio
    assert metricas.atr_medio == 143.0, metricas.atr_medio


def test_registro_sem_tch_e_descartado_e_apontado():
    metricas = calcular(BASE)
    assert metricas.registros_invalidos == ["A5"], metricas.registros_invalidos
    assert any("TCH ausente" in erro for erro in metricas.erros), metricas.erros


def test_outlier_de_tch_marcado_por_iqr():
    metricas = calcular(BASE)
    assert metricas.outliers_tch == ["A4"], metricas.outliers_tch
    assert metricas.outliers_atr == [], metricas.outliers_atr


def test_relatorio_traz_os_numeros_calculados():
    texto = formatar_relatorio(calcular(BASE))
    assert "TCH medio: 79.0" in texto
    assert "ATR medio: 143.0" in texto
    assert "A4" in texto


def test_base_sem_registro_valido_nao_inventa_media():
    import tempfile

    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta) / "vazia.csv"
        caminho.write_text("talhao,tch,atr\nB1,,\n", encoding="utf-8")
        metricas = calcular(caminho)
    assert metricas.tch_medio is None
    assert metricas.atr_medio is None
    assert any("Nenhum registro valido" in erro for erro in metricas.erros), metricas.erros


if __name__ == "__main__":
    testes = [valor for nome, valor in sorted(globals().items()) if nome.startswith("test_")]
    for teste in testes:
        teste()
        print(f"ok  {teste.__name__}")
    print(f"{len(testes)} testes passaram")
