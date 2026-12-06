"""Gera os arquivos que o app web (pasta app/) usa.

- app/modelo.json: coeficientes do modelo e parâmetros da política (sem nenhum dado de processo).
- app/monitoramento_simulado.json: 3 meses de decisões SIMULADAS de 4 escritórios, para demonstrar o painel.

Uso (na raiz do repositório): python src/exportar_app.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import politica as P

RAIZ = Path(__file__).resolve().parents[1]
APP = RAIZ / "app"


def exportar_modelo(pol: P.Politica, df: pd.DataFrame) -> dict:
    coef = dict(zip(pol.colunas, pol.modelo.coef_[0].round(6).tolist()))
    custo_atual = float((df[P.COND] + P.CUSTO_DEFESA).mean())
    return {
        "intercepto": float(pol.modelo.intercept_[0]),
        "coeficientes": coef,
        "razao_condenacao": round(pol.razao_condenacao, 6),
        "fracao_oferta": P.FRACAO_OFERTA,
        "faixa": list(P.FAIXA_NEGOCIACAO),
        "custo_defesa": P.CUSTO_DEFESA,
        "ufs": sorted(df["UF"].unique().tolist()),
        "linha_de_base": {
            "custo_medio_por_processo": round(custo_atual, 2),
            "taxa_perda": round(float(df["perdeu"].mean()), 4),
            "perda_com_contrato_e_extrato": round(float(df.loc[(df.Contrato == 1) & (df.Extrato == 1), "perdeu"].mean()), 4),
            "perda_sem_contrato_ou_extrato": round(float(df.loc[(df.Contrato == 0) | (df.Extrato == 0), "perdeu"].mean()), 4),
        },
    }


def simular_monitoramento(pol: P.Politica, df: pd.DataFrame, seed: int = 7) -> list[dict]:
    """Simula decisões de advogados para demonstrar o painel. NÃO são dados reais."""
    rng = np.random.default_rng(seed)
    escritorios = {"Escritório A": 0.95, "Escritório B": 0.90, "Escritório C": 0.72, "Escritório D": 0.88}
    motivos = ["Documento juntado depois", "Autor pediu valor maior", "Orientação do cliente", "Outro"]
    meses = ["2026-09", "2026-10", "2026-11"]
    amostra = df.sample(n=3000, random_state=seed).copy()
    amostra["p"] = pol.chance_de_perder(amostra)
    amostra["perda_esperada"] = amostra["p"] * pol.razao_condenacao * amostra[P.CAUSA]
    linhas = []
    for i, (_, r) in enumerate(amostra.iterrows()):
        mes = meses[i % 3]
        esc = list(escritorios)[i % 4]
        recomendado = "acordo" if (r["Contrato"] == 0 or r["Extrato"] == 0) else "defesa"
        seguiu = rng.random() < escritorios[esc] + (0.03 * meses.index(mes) if esc == "Escritório C" else 0)
        decisao = recomendado if seguiu else ("defesa" if recomendado == "acordo" else "acordo")
        valor_ofertado = None
        aceitou = None
        custo = None
        if decisao == "acordo":
            fracao = float(np.clip(rng.normal(0.70 if seguiu else 0.85, 0.06), 0.4, 1.1))
            valor_ofertado = round(fracao * r["perda_esperada"], 2)
            aceitou = bool(rng.random() < min(0.95, 0.15 + 0.5 * fracao))
        if aceitou:
            custo = valor_ofertado
        else:
            custo = float(r[P.COND]) + P.CUSTO_DEFESA
        linhas.append({
            "mes": mes, "escritorio": esc, "recomendado": recomendado, "decisao": decisao,
            "seguiu": bool(seguiu), "motivo": None if seguiu else motivos[int(rng.integers(len(motivos)))],
            "valor_sugerido": round(P.FRACAO_OFERTA * r["perda_esperada"], 2) if recomendado == "acordo" else None,
            "valor_ofertado": valor_ofertado, "aceitou": aceitou,
            "defesa_ganhou": None if aceitou else bool(not r["perdeu"]),
            "custo": round(custo, 2),
        })
    return linhas


def main() -> None:
    df = P.carregar(RAIZ / "data" / "sentencas.csv")
    pol = P.Politica.treinar(df)
    APP.mkdir(exist_ok=True)
    (APP / "modelo.json").write_text(json.dumps(exportar_modelo(pol, df), ensure_ascii=False, indent=1), encoding="utf-8")
    (APP / "monitoramento_simulado.json").write_text(
        json.dumps(simular_monitoramento(pol, df), ensure_ascii=False), encoding="utf-8")
    print("Gerados app/modelo.json e app/monitoramento_simulado.json")


if __name__ == "__main__":
    main()
