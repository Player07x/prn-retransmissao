# T8 — Extra: validação de pacotes

Execução: `T8-20261203-062002`

## Totais

| Métrica | Valor |
|---|---|
| Leituras geradas | 1 |
| Leituras únicas entregues em C | 1 |
| Duplicatas recebidas em C | 0 |
| Taxa de entrega | 100.0% |
| Envios do sensor (aceitos) | 9 |
| Encaminhamentos R1–R4 (aceitos) | 2 |
| Total de envios da rede | 11 |
| Erros de envio | 0 |
| Descartes por TTL | 0 |
| Descartes por duplicata (retransmissores) | 0 |
| Erros de formato | 6 |
| Erros de remetente | 2 |

## Eventos por nó

| Nó | Recepções | Envios tentados | Envios aceitos | Erros de envio | Desc. duplicata | Desc. TTL | Erro formato | Erro remetente | Entregas únicas | Duplicatas |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 0 | 8 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| R1 | 8 | 1 | 1 | 0 | 0 | 0 | 6 | 1 | 0 | 0 |
| R2 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |

## Envios aceitos sem recepção no próximo nó

Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem `recepcao` correspondente no log do receptor (nó desligado).

| Enlace | Envios sem recepção |
|---|---|
| — | 0 |

## Conferência com o enunciado

| Verificação | Esperado | Obtido | OK |
|---|---|---|---|
| Erros de formato em R1 | 6 | 6 | sim |
| Erros de remetente em R1 (porta estranha) | 1 | 1 | sim |
| Erros de remetente em C (S direto) | 1 | 1 | sim |
| Leituras únicas em C (só o pacote válido) | 1 | 1 | sim |
