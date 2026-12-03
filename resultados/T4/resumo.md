# T4 — Falha de R2

Execução: `T4-20261203-061805`

## Totais

| Métrica | Valor |
|---|---|
| Leituras geradas | 20 |
| Leituras únicas entregues em C | 20 |
| Duplicatas recebidas em C | 10 |
| Taxa de entrega | 100.0% |
| Envios do sensor (aceitos) | 40 |
| Encaminhamentos R1–R4 (aceitos) | 70 |
| Total de envios da rede | 110 |
| Erros de envio | 0 |
| Descartes por TTL | 0 |
| Descartes por duplicata (retransmissores) | 0 |
| Erros de formato | 0 |
| Erros de remetente | 0 |

## Eventos por nó

| Nó | Recepções | Envios tentados | Envios aceitos | Erros de envio | Desc. duplicata | Desc. TTL | Erro formato | Erro remetente | Entregas únicas | Duplicatas |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 0 | 40 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R1 | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R2 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R3 | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R4 | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | 30 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 10 |

## Envios aceitos sem recepção no próximo nó

Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem `recepcao` correspondente no log do receptor (nó desligado).

| Enlace | Envios sem recepção |
|---|---|
| R1→R2 | 10 |

## Antes e depois da interrupção

Pausa após a leitura 10. Nós desligados durante a pausa: R2.

| Período | Entregas únicas via R2 | Entregas únicas via R4 |
|---|---|---|
| Leituras 1–10 | 8 | 2 |
| Leituras 11–20 | 0 | 10 |

## Conferência com o enunciado

| Verificação | Esperado | Obtido | OK |
|---|---|---|---|
| Leituras geradas | 20 | 20 | sim |
| Leituras únicas em C | 20 | 20 | sim |
| Duplicatas em C (só leituras 1–10) | 10 | 10 | sim |
| Envios aceitos de R1 (continua tentando R2) | 20 | 20 | sim |
| Recepções em R2 (antes da falha) | 10 | 10 | sim |
| Envios R1→R2 sem recepção | 10 | 10 | sim |
| Leituras 11–20 entregues via R4 | 10 | 10 | sim |
