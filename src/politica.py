"""Política de acordos do Banco UFMG para processos de empréstimo não reconhecido.

Regra híbrida:
- DECISÃO (simples, para o advogado seguir): se faltar o Contrato OU o Extrato nos subsídios, propor acordo.
  Caso contrário, defender.
- VALOR (preciso, caso a caso): 70% da perda esperada, em que
  perda esperada = chance de perder (modelo treinado nas 60 mil sentenças) x 71% do valor da causa
  (71% é quanto a condenação representa do valor da causa, em média, quando o banco perde).

Premissas (não estão na base): defender custa R$ 1.500 por processo e 50% dos autores aceitam o acordo.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression

SUBSIDIOS = ["Contrato", "Extrato", "Comprovante de crédito", "Dossiê",
             "Demonstrativo de evolução da dívida", "Laudo referenciado"]
COND = "Valor da condenação/indenização"
CAUSA = "Valor da causa"

CUSTO_DEFESA = 1500.0      # premissa
ACEITACAO = 0.50           # premissa
FRACAO_OFERTA = 0.70       # oferta = 70% da perda esperada
FAIXA_NEGOCIACAO = (0.60, 0.80)  # o advogado pode negociar entre 60% e 80% da perda esperada


def carregar(caminho: str | Path) -> pd.DataFrame:
    df = pd.read_csv(caminho)
    df = df[df["Resultado micro"] != "Acordo"].copy()   # acordos não dizem o que o juiz faria
    df["perdeu"] = df["Resultado macro"].eq("Não Êxito")
    return df


def _features(df: pd.DataFrame, colunas: list[str] | None = None) -> pd.DataFrame:
    X = pd.get_dummies(df[SUBSIDIOS + ["Sub-assunto", "UF"]].astype({"UF": str, "Sub-assunto": str}),
                       columns=["Sub-assunto", "UF"]).astype(float)
    return X.reindex(columns=colunas, fill_value=0.0) if colunas is not None else X


@dataclass
class Politica:
    modelo: LogisticRegression
    colunas: list[str]
    razao_condenacao: float  # condenação / valor da causa, quando o banco perde

    @classmethod
    def treinar(cls, df: pd.DataFrame) -> "Politica":
        X = _features(df)
        modelo = LogisticRegression(max_iter=2000).fit(X, df["perdeu"])
        perdidos = df[df["perdeu"]]
        razao = float((perdidos[COND] / perdidos[CAUSA]).mean())
        return cls(modelo, list(X.columns), razao)

    def chance_de_perder(self, df: pd.DataFrame) -> pd.Series:
        return pd.Series(self.modelo.predict_proba(_features(df, self.colunas))[:, 1], index=df.index)

    def recomendar(self, processo: dict) -> dict:
        """processo: {'Contrato': 0/1, ..., 'Sub-assunto': 'Golpe'|'Genérico', 'UF': 'MA', 'Valor da causa': 15000.0}"""
        df = pd.DataFrame([processo])
        p = float(self.chance_de_perder(df).iloc[0])
        perda_esperada = p * self.razao_condenacao * float(processo[CAUSA])
        faltam = [s for s in ("Contrato", "Extrato") if not processo.get(s)]
        if faltam:
            return {
                "decisao": "acordo",
                "valor_sugerido": round(FRACAO_OFERTA * perda_esperada, 2),
                "faixa": tuple(round(f * perda_esperada, 2) for f in FAIXA_NEGOCIACAO),
                "chance_de_perder": round(p, 3),
                "custo_esperado_defesa": round(perda_esperada + CUSTO_DEFESA, 2),
                "motivo": f"Falta {' e '.join(faltam)}: sem esses documentos o banco perde ~72% dos casos.",
            }
        return {
            "decisao": "defesa",
            "valor_sugerido": None,
            "faixa": None,
            "chance_de_perder": round(p, 3),
            "custo_esperado_defesa": round(perda_esperada + CUSTO_DEFESA, 2),
            "motivo": "Contrato e Extrato presentes: com eles o banco perde só ~7% dos casos.",
        }
