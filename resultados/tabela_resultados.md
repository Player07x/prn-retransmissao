# Tabela de resultados

| Teste | Cenário | Geradas | Únicas em C | Duplicatas em C | Taxa de entrega (%) | Envios S | Encaminhamentos R1–R4 | Total de envios | Desc. TTL | Desc. duplicata | Erros formato/remetente | Envios sem recepção | Conferência |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Um caminho | 10 | 10 | 0 | 100.0 | 20 | 20 | 40 | 0 | 0 | 0 | 10 | 6/6 |
| T2 | Dois caminhos | 10 | 10 | 10 | 100.0 | 20 | 40 | 60 | 0 | 0 | 0 | 0 | 7/7 |
| T3 | Falha de R1 | 20 | 20 | 10 | 100.0 | 40 | 60 | 100 | 0 | 0 | 0 | 10 | 6/6 |
| T4 | Falha de R2 | 20 | 20 | 10 | 100.0 | 40 | 70 | 110 | 0 | 0 | 0 | 10 | 7/7 |
| T5 | Dois caminhos interrompidos | 20 | 10 | 10 | 50.0 | 40 | 60 | 100 | 0 | 0 | 0 | 20 | 5/5 |
| T6 | TTL insuficiente | 10 | 0 | 0 | 0.0 | 20 | 20 | 40 | 20 | 0 | 0 | 0 | 5/5 |
| T7 | Pacote repetido | 1 | 1 | 0 | 100.0 | 2 | 2 | 4 | 0 | 1 | 0 | 0 | 6/6 |
| T8 | Extra: validação de pacotes | 1 | 1 | 0 | 100.0 | 9 | 2 | 11 | 0 | 0 | 8 | 0 | 4/4 |

Taxa de entrega = 100 × leituras únicas entregues ÷ leituras geradas. Envios contam apenas os aceitos pelo socket.
