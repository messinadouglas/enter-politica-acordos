# Arquitetura

```
data/sentencas.csv (60 mil sentenças, não versionado)
        │
        ▼
src/politica.py ── treina a regressão logística (subsídios + sub-assunto + UF)
        │            e define a regra (falta Contrato ou Extrato → acordo)
        │            e o valor (70% da perda esperada, faixa de 60% a 80%)
        ├──► src/analise_politica.ipynb  (análise, validação 70/30, exemplos, impacto)
        │
        ▼
src/exportar_app.py ──► app/modelo.json (só coeficientes e parâmetros)
                    └─► app/monitoramento_simulado.json (decisões simuladas para a demo)
        │
        ▼
app/index.html
  ├─ Aba "Advogado": calcula a recomendação no navegador e grava Seguir/Divergir (localStorage)
  └─ Aba "Painel do banco": aderência, aceitação, custo por processo, êxito nas defesas, motivos
```

## Em produção (proposta)
| Peça | Demo | Produção |
|---|---|---|
| Subsídios do processo | Marcados à mão | Extraídos dos autos por LLM e checados quanto à qualidade |
| Recomendação | JavaScript no navegador | Serviço (API) chamado pelo card do processo no EnterOS |
| Decisões do advogado | localStorage | Banco de dados, com escritório, valor ofertado e resultado |
| Painel | JSON simulado | Consulta às decisões reais, atualizada toda semana |
| Modelo | Treinado uma vez | Retreino mensal, com o grupo de controle como referência |

## Por que essa escolha
- **Regressão logística, não um modelo mais complexo.** Ela acerta bem (AUC 0,92) e é calibrada, que é o que importa para calcular o valor. Os pesos também são explicáveis ao advogado e ao jurídico do banco.
- **Previsão no navegador na demo.** Zero infraestrutura, e nenhum dado de processo sai da máquina.
