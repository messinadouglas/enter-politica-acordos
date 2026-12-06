# Setup e execução

## Pré-requisitos
- Python 3.10 ou mais novo.
- Um navegador, para o app (`app/`). O app é HTML e JavaScript puro: não precisa de servidor de aplicação nem de chave de API.
- Não há variáveis de ambiente nem `.env`: a solução não chama nenhum serviço externo.

## Instalação
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Dados
Coloque os arquivos do desafio em `data/` (ver [`data/README.md`](data/README.md)):
- `data/sentencas.csv`: as 60 mil sentenças.
- `data/processos_exemplo/`: os 2 processos de exemplo.

Eles **não** estão no repositório, de propósito.

## Execução

**1. Análise e política (notebook)**
```bash
jupyter notebook src/analise_politica.ipynb
```
O notebook roda as partes A a D: leitura dos dados, treino e validação do modelo (70/30), regra de acordo, os 2 processos de exemplo, impacto financeiro e sensibilidade.

**2. Usar a política em código**
```python
import pandas as pd
from src import politica as P   # ou rode de dentro de src/
df = P.carregar("data/sentencas.csv")
pol = P.Politica.treinar(df)
pol.recomendar({"Contrato": 0, "Extrato": 0, "Comprovante de crédito": 1, "Dossiê": 0,
                "Demonstrativo de evolução da dívida": 1, "Laudo referenciado": 1,
                "Sub-assunto": "Golpe", "UF": "AM", "Valor da causa": 25000})
```

**3. App do advogado e painel do banco**
```bash
python src/exportar_app.py          # gera app/modelo.json e app/monitoramento_simulado.json
python3 -m http.server 8767 --directory app
```
Abra http://localhost:8767. Os JSON já estão versionados, então o passo de exportar só é necessário se a política mudar.

- `app/modelo.json` tem só os coeficientes do modelo e os parâmetros da política, sem nenhum dado de processo.
- `app/monitoramento_simulado.json` tem 3 mil decisões **simuladas** de 4 escritórios, só para demonstrar o painel.

## Estrutura do projeto
```
├── app/                         # app do advogado + painel do banco (HTML/JS)
│   ├── index.html
│   ├── modelo.json              # coeficientes exportados
│   └── monitoramento_simulado.json
├── src/
│   ├── politica.py              # a política: modelo, regra e valor
│   ├── analise_politica.ipynb   # análise passo a passo
│   └── exportar_app.py          # gera os JSON do app
├── docs/
│   ├── presentation.md          # apresentação (até 15 min)
│   ├── arquitetura.md           # como as peças se ligam
│   └── roteiro_video.md         # roteiro do vídeo de 2 min
├── data/                        # dados (não versionados)
├── requirements.txt
└── SETUP.md
```
