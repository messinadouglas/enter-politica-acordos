# Política de acordos com IA · Banco UFMG

*Apresentação, até 15 minutos. Douglas Messina.*

---

## 1. O problema (1 min)
- São ~5 mil processos por mês de **empréstimo não reconhecido**. Em cada um, o advogado decide: defender ou propor acordo?
- Hoje o custo é de **~R$ 23,4 mi/mês** (condenações + custo de defender).
- O banco perde **30%** dos processos e já pagou **R$ 193 mi** nas 60 mil sentenças analisadas.

## 2. O que os dados mostram (3 min)
- **Dois documentos decidem o caso: Contrato e Extrato.**

| Subsídios do banco | Chance de perder |
|---|---|
| Tem Contrato e Extrato | ~7% |
| Falta um dos dois | ~72% |
| Tem os 6 documentos | 4% |
| Tem 0 ou 1 documento | ~98% |

- O Comprovante de crédito pesa menos. O Demonstrativo pesa pouco.
- **Dossiê e Laudo não mudam nada.** Isso muda até a prioridade de quem junta os subsídios.
- Alegação de golpe perde o dobro do genérico (36% contra 17%). AM e AP perdem ~48%; MA e PI ~21%.
- O valor da causa não muda a chance de perder, só o tamanho da conta: quando o banco perde, paga ~71% do valor da causa.

## 3. A política (3 min)
> **Faltou o Contrato ou o Extrato → proponha acordo. Tem os dois → defenda.**

- **Por que uma regra e não só o modelo?** O advogado entende, segue e explica ao cliente, e o banco consegue auditar. Na base de teste, ela também economiza mais que o modelo puro com corte em 50% (R$ 3,3 mi contra R$ 2,8 mi por mês).
- **Onde entra a IA: no valor.** Uma regressão logística (subsídios, sub-assunto e UF) estima a chance de perder.
  - Validação: AUC 0,92 na base de teste e boa calibração (quando diz 90%, perde ~89%).
  - **Valor sugerido = 70% × chance de perder × 71% do valor da causa.**
  - O advogado pode negociar entre 60% e 80%.

**Os 2 processos de exemplo**

| Processo | Situação | Recomendação |
|---|---|---|
| São Luís/MA, causa de R$ 20 mil | Tem os 6 subsídios; chance de perder de 1% | 🛡️ **Defesa** |
| Manaus/AM, causa de R$ 25 mil, alega golpe | Sem Contrato, Extrato e Dossiê; chance de perder de 98% | 🤝 **Acordo de ~R$ 12,1 mil** (faixa de R$ 10,4 mil a R$ 13,9 mil). Defender custaria ~R$ 18,8 mil esperados |

## 4. Quanto vale (2 min)
- **~R$ 3,3 mi por mês (14% do custo), ou ~R$ 40 mi por ano.** Cenário base: 50% dos autores aceitam e defender custa R$ 1.500.
- Sensibilidade (economia por mês):

| Aceitação | Defesa R$ 800 | Defesa R$ 1.500 | Defesa R$ 2.500 |
|---|---|---|---|
| 30% | R$ 1,6 mi | R$ 2,0 mi | R$ 2,5 mi |
| 50% | R$ 2,7 mi | **R$ 3,3 mi** | R$ 4,2 mi |
| 70% | R$ 3,7 mi | R$ 4,6 mi | R$ 5,9 mi |

- **Honestidade:** em ~29% dos acordos o banco teria ganhado se defendesse. Mesmo assim vale a pena: nesse grupo o banco perde 71% das vezes, com condenação média de R$ 7.515, contra uma oferta média de R$ 5.335.

## 5. Como o advogado usa (2 min, demo do app)
- Ele abre o processo. Os subsídios já vêm marcados.
- O card mostra o selo **ACORDO** ou **DEFESA**, o motivo em uma linha, a chance de perder, o valor sugerido e a faixa.
- Ele tem dois botões: **Seguir a recomendação** ou **Divergir**. Para divergir, precisa dar um motivo.
- Depois da negociação, ele registra se o autor aceitou e por quanto. Isso alimenta o painel.

## 6. Como o banco monitora (2 min, demo do painel)
| Indicador | Tipo | Frequência | Gatilho |
|---|---|---|---|
| % de decisões que seguem a recomendação, por escritório | Aderência | Semanal | < 80% por 2 semanas → conversa com o escritório |
| % de acordos dentro da faixa | Aderência | Semanal | > 20% fora da faixa |
| Motivos de divergência | Aderência | Mensal | Motivo recorrente vira ajuste na regra |
| Taxa de aceitação | Efetividade | Mensal | < 30% → subir a oferta; > 70% → testar oferta menor |
| Custo médio por processo (hoje ~R$ 4,7 mil) | Efetividade | Mensal | Não cair em 3 meses |
| Êxito nas defesas (~93% esperado) | Efetividade | Mensal | < 85% → a regra está mandando defender caso fraco |
| Novas ações por mês | Efetividade | Mensal | Subida após os acordos |

- **Grupo de controle:** 10% dos casos ficam no fluxo antigo por 3 meses, para provar o ganho com dado, não com premissa.
- O painel da demo usa decisões **simuladas**. Ele mostra o Escritório C com 74% de aderência e o alerta que isso gera.

## 7. Arquitetura (1 min)
- O modelo é treinado em Python (`src/politica.py`) e exportado em JSON (`app/modelo.json`, só coeficientes). O app roda a previsão no navegador.
- Em produção, o mesmo cálculo viraria um serviço chamado pelo card do processo na plataforma da Enter. As decisões gravadas alimentariam o painel. Detalhes em [`arquitetura.md`](arquitetura.md).

## 8. Limitações e próximo mês (1 min)
**Limitações**
- A base diz **se** o documento existe, não **se ele é bom**.
- Aceitação e custo de defesa são premissas.
- A base não tem datas, então não dá para ver tendência.
- Acordos em massa podem incentivar novas ações.

**Com mais 1 mês**
1. Usar um LLM para **ler os subsídios** e checar a qualidade de cada um (assinatura, conta de crédito, datas).
2. Fazer um teste A/B de valores de oferta, para medir a curva real de aceitação.
3. Rodar um piloto com 1 ou 2 escritórios, com o card e o painel no ar.
