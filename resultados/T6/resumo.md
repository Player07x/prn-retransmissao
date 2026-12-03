# T6 — TTL insuficiente

Execução: `T6-20261203-061932`

## Totais

| Métrica | Valor |
|---|---|
| Leituras geradas | 10 |
| Leituras únicas entregues em C | 0 |
| Duplicatas recebidas em C | 0 |
| Taxa de entrega | 0.0% |
| Envios do sensor (aceitos) | 20 |
| Encaminhamentos R1–R4 (aceitos) | 20 |
| Total de envios da rede | 40 |
| Erros de envio | 0 |
| Descartes por TTL | 20 |
| Descartes por duplicata (retransmissores) | 0 |
| Erros de formato | 0 |
| Erros de remetente | 0 |

## Eventos por nó

| Nó | Recepções | Envios tentados | Envios aceitos | Erros de envio | Desc. duplicata | Desc. TTL | Erro formato | Erro remetente | Entregas únicas | Duplicatas |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 0 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R1 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R2 | 10 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 |
| R3 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R4 | 10 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 |
| C | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Envios aceitos sem recepção no próximo nó

Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem `recepcao` correspondente no log do receptor (nó desligado).

| Enlace | Envios sem recepção |
|---|---|
| — | 0 |

## Conferência com o enunciado

| Verificação | Esperado | Obtido | OK |
|---|---|---|---|
| Leituras geradas | 10 | 10 | sim |
| Leituras únicas em C | 0 | 0 | sim |
| Descartes por TTL em R2 | 10 | 10 | sim |
| Descartes por TTL em R4 | 10 | 10 | sim |
| Recepções em C | 0 | 0 | sim |
