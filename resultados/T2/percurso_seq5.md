# Percurso da leitura S#5 — T2

Execução: `T2-20261203-061657`

| Horário | Nó | Ação | Salto | TTL | Temp. (°C) |
|---|---|---|---|---|---|
| 06:17:06.584 | S | leitura_gerada | — | 3 | 27.0 |
| 06:17:06.584 | S | envio_tentativa | S→R1 | 2 | 27.0 |
| 06:17:06.584 | S | envio_aceito | S→R1 | 2 | 27.0 |
| 06:17:06.584 | S | envio_tentativa | S→R3 | 2 | 27.0 |
| 06:17:06.584 | S | envio_aceito | S→R3 | 2 | 27.0 |
| 06:17:06.585 | R1 | recepcao | S | 2 | 27.0 |
| 06:17:06.585 | R1 | envio_tentativa | R1→R2 | 1 | 27.0 |
| 06:17:06.585 | R1 | envio_aceito | R1→R2 | 1 | 27.0 |
| 06:17:06.585 | R3 | recepcao | S | 2 | 27.0 |
| 06:17:06.585 | R3 | envio_tentativa | R3→R4 | 1 | 27.0 |
| 06:17:06.585 | R3 | envio_aceito | R3→R4 | 1 | 27.0 |
| 06:17:06.585 | R4 | recepcao | R3 | 1 | 27.0 |
| 06:17:06.585 | R4 | envio_tentativa | R4→C | 0 | 27.0 |
| 06:17:06.585 | R4 | envio_aceito | R4→C | 0 | 27.0 |
| 06:17:06.585 | R2 | recepcao | R1 | 1 | 27.0 |
| 06:17:06.585 | R2 | envio_tentativa | R2→C | 0 | 27.0 |
| 06:17:06.585 | R2 | envio_aceito | R2→C | 0 | 27.0 |
| 06:17:06.585 | C | recepcao | R2 | 0 | 27.0 |
| 06:17:06.585 | C | entrega_unica | R2 | 0 | 27.0 |
| 06:17:06.585 | C | recepcao | R4 | 0 | 27.0 |
| 06:17:06.585 | C | duplicata | R4 | 0 | 27.0 |
