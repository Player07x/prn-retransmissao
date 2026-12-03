# T7 — Pacote repetido

Execução: `T7-20261203-061956`

## Totais

| Métrica | Valor |
|---|---|
| Leituras geradas | 1 |
| Leituras únicas entregues em C | 1 |
| Duplicatas recebidas em C | 0 |
| Taxa de entrega | 100.0% |
| Envios do sensor (aceitos) | 2 |
| Encaminhamentos R1–R4 (aceitos) | 2 |
| Total de envios da rede | 4 |
| Erros de envio | 0 |
| Descartes por TTL | 0 |
| Descartes por duplicata (retransmissores) | 1 |
| Erros de formato | 0 |
| Erros de remetente | 0 |

## Eventos por nó

| Nó | Recepções | Envios tentados | Envios aceitos | Erros de envio | Desc. duplicata | Desc. TTL | Erro formato | Erro remetente | Entregas únicas | Duplicatas |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R1 | 2 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| R2 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## Envios aceitos sem recepção no próximo nó

Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem `recepcao` correspondente no log do receptor (nó desligado).

| Enlace | Envios sem recepção |
|---|---|
| — | 0 |

## Conferência com o enunciado

| Verificação | Esperado | Obtido | OK |
|---|---|---|---|
| Leituras geradas | 1 | 1 | sim |
| Recepções em R1 | 2 | 2 | sim |
| Encaminhamentos de R1 | 1 | 1 | sim |
| Descartes por duplicata em R1 | 1 | 1 | sim |
| Leituras únicas em C | 1 | 1 | sim |
| Duplicatas em C | 0 | 0 | sim |
