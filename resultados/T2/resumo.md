# T2 — Dois caminhos

Execução: `T2-20261203-061657`

## Totais

| Métrica | Valor |
|---|---|
| Leituras geradas | 10 |
| Leituras únicas entregues em C | 10 |
| Duplicatas recebidas em C | 10 |
| Taxa de entrega | 100.0% |
| Envios do sensor (aceitos) | 20 |
| Encaminhamentos R1–R4 (aceitos) | 40 |
| Total de envios da rede | 60 |
| Erros de envio | 0 |
| Descartes por TTL | 0 |
| Descartes por duplicata (retransmissores) | 0 |
| Erros de formato | 0 |
| Erros de remetente | 0 |

## Eventos por nó

| Nó | Recepções | Envios tentados | Envios aceitos | Erros de envio | Desc. duplicata | Desc. TTL | Erro formato | Erro remetente | Entregas únicas | Duplicatas |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 0 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R1 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R2 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R3 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R4 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 |

## Envios aceitos sem recepção no próximo nó

Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem `recepcao` correspondente no log do receptor (nó desligado).

| Enlace | Envios sem recepção |
|---|---|
| — | 0 |

## Conferência com o enunciado

| Verificação | Esperado | Obtido | OK |
|---|---|---|---|
| Leituras geradas | 10 | 10 | sim |
| Leituras únicas em C | 10 | 10 | sim |
| Duplicatas em C | 10 | 10 | sim |
| Encaminhamentos nos 4 retransmissores | 40 | 40 | sim |
| Envios do sensor | 20 | 20 | sim |
| Total de envios da rede | 60 | 60 | sim |
| Envios sem recepção | 0 | 0 | sim |
