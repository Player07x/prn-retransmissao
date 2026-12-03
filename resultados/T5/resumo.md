# T5 — Dois caminhos interrompidos

Execução: `T5-20261203-061848`

## Totais

| Métrica | Valor |
|---|---|
| Leituras geradas | 20 |
| Leituras únicas entregues em C | 10 |
| Duplicatas recebidas em C | 10 |
| Taxa de entrega | 50.0% |
| Envios do sensor (aceitos) | 40 |
| Encaminhamentos R1–R4 (aceitos) | 60 |
| Total de envios da rede | 100 |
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
| R4 | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 |

## Envios aceitos sem recepção no próximo nó

Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem `recepcao` correspondente no log do receptor (nó desligado).

| Enlace | Envios sem recepção |
|---|---|
| R1→R2 | 10 |
| R3→R4 | 10 |

## Antes e depois da interrupção

Pausa após a leitura 10. Nós desligados durante a pausa: R2 R4.

| Período | Entregas únicas via R2 | Entregas únicas via R4 |
|---|---|---|
| Leituras 1–10 | 8 | 2 |
| Leituras 11–20 | 0 | 0 |

## Conferência com o enunciado

| Verificação | Esperado | Obtido | OK |
|---|---|---|---|
| Leituras geradas | 20 | 20 | sim |
| Leituras únicas em C | 10 | 10 | sim |
| Duplicatas em C | 10 | 10 | sim |
| Leituras 11–20 entregues | 0 | 0 | sim |
| Taxa de entrega (%) | 50.0 | 50.0 | sim |
