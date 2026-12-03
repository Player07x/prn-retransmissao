# Rede PRN com retransmissão (quatro retransmissores)

Emulação de uma Packet Radio Network: um sensor **S** envia leituras fictícias de
temperatura a um coletor **C** por dois caminhos de três saltos,
**S → R1 → R2 → C** e **S → R3 → R4 → C**. Cada nó é um processo Python com um
socket UDP numa porta fixa em `127.0.0.1`. O coletor salva cada leitura uma vez
e registra a outra cópia como duplicata. Os retransmissores validam remetente,
formato e TTL, e descartam identificadores já encaminhados.

Trabalho de Redes Móveis — Engenharia de Software, IFG Câmpus Inhumas, 2026/2.
Prof. Rogério Sousa e Silva.

**Integrantes:** João Antonio A. B. Camilo e João Pedro Neto.

## Requisitos

- Python 3.8 ou superior (testado com **Python 3.14.4** no Linux).
- Só biblioteca padrão (`socket`, `json`, `csv`, `argparse`). Não há dependências
  externas; `requirements.txt` está vazio de propósito.
- Portas UDP **5000 a 5005** livres em `127.0.0.1`.

No Windows, troque `python3` por `python` nos comandos.

## Arquivos

```
prn-retransmissao/
├── config.py            # portas fixas, remetentes permitidos e destinos de cada nó
├── logger.py            # log CSV padronizado por nó + CSV de leituras do coletor
├── no.py                # programa único que executa S, R1, R2, R3, R4 ou C
├── executar_testes.py   # roda T1..T8 automaticamente (pausa e desligamento incluídos)
├── analisar.py          # contagens, conferência com o enunciado e percurso de uma leitura
├── docs/
│   ├── relatorio-tecnico.pdf                   # relatório técnico (5 páginas)
│   ├── planejamento-estrutura-do-projeto.pdf   # etapa de planejamento
│   └── slides/
│       ├── apresentacao.pdf          # slides da apresentação (14 páginas)
│       ├── apresentacao.html         # mesmos slides no navegador, com notas
│       ├── montar_apresentacao.py    # gera o .html a partir de fonte/
│       └── fonte/                    # deck.json, deck.css e um HTML por slide
├── resultados/
│   ├── tabela_resultados.md / .csv   # uma linha por teste
│   └── T1 ... T8/
│       ├── <id>_log_<nó>.csv         # eventos de cada nó
│       ├── <id>_leituras_C.csv       # leituras salvas pelo coletor
│       ├── resumo.md                 # contagens por nó e conferência
│       └── percurso_seq<N>.md        # (opcional) percurso de uma leitura
└── README.md
```

## Topologia, portas e vizinhos

| Nó | Porta UDP | Aceita de | Envia para |
|---|---|---|---|
| S  | 5000 | — | R1 e R3 |
| R1 | 5001 | S | R2 |
| R2 | 5002 | R1 | C |
| R3 | 5003 | S | R4 |
| R4 | 5004 | R3 | C |
| C  | 5005 | R2 e R4 | — |

Cada nó envia e recebe pela **mesma porta**. Assim o receptor identifica o
remetente do salto pela porta de origem do datagrama.

## Pacote

```json
{"origem": "S", "destino": "C", "sequencia": 42, "ttl": 2, "temperatura_c": 27.4}
```

- O TTL inicial é 3. O sensor envia as duas cópias com TTL 2, e cada
  retransmissor reduz uma unidade: R1/R3 recebem 2, R2/R4 recebem 1 e C recebe 0.
- O par `(origem, sequencia)` identifica a leitura. As duas cópias têm o mesmo
  identificador e a mesma temperatura.

## Regras de cada nó

**Sensor S**: a cada 2 s gera uma temperatura entre 20,0 e 35,0 °C e registra
`leitura_gerada` (TTL 3). Envia a mesma cópia a R1 e a R3 (TTL 2) e registra
`envio_tentativa` + `envio_aceito` (ou `envio_erro`) para cada uma.

**Retransmissores R1..R4**, nesta ordem:

1. Remetente fora da lista → `erro_remetente`.
2. JSON inválido, campo ausente, tipo errado, `destino != "C"` ou TTL negativo → `erro_formato`.
3. `(origem, sequencia)` já encaminhado → `descarte_duplicata`.
4. TTL recebido igual a 0 → `descarte_ttl`.
5. Caso contrário, envia ao próximo nó com TTL − 1 (`envio_tentativa`, depois
   `envio_aceito` ou `envio_erro`). O identificador só é guardado como
   encaminhado **depois** que o socket aceita o envio.

**Coletor C**: valida remetente (R2/R4), formato e TTL ≥ 0 (TTL 0 é aceito no
destino). A primeira cópia vira `entrega_unica` e é gravada em
`<id>_leituras_C.csv` com horário, temperatura e último retransmissor. As
demais cópias viram `duplicata`.

## Logs

Cada nó grava `resultados/<teste>/<id>_log_<nó>.csv` com as colunas:

`id_execucao, horario, no, origem, sequencia, remetente_salto, proximo_no, ttl, acao, temperatura_c, detalhe`

| Ação | Significado |
|---|---|
| `inicio` / `encerramento` | nó iniciado / encerrado (fim normal ou Ctrl+C) |
| `leitura_gerada` | S gerou uma leitura |
| `envio_tentativa` / `envio_aceito` / `envio_erro` | antes do `sendto`, `sendto` aceito, `sendto` falhou |
| `recepcao` | datagrama recebido, antes das validações |
| `erro_remetente` / `erro_formato` | descarte por remetente não permitido / pacote inválido |
| `descarte_duplicata` / `descarte_ttl` | descarte por identificador repetido / TTL 0 |
| `entrega_unica` / `duplicata` | C salvou a leitura / C recebeu outra cópia |
| `pausa` / `interrupcao` / `retomada` | pausa do sensor e nós desligados (T3–T5) |
| `aviso_socket` | erro assíncrono do socket; o nó continua |

`remetente_salto` é quem enviou o salto: o nó anterior nas recepções e o
próprio nó nos envios. Nos envios, `proximo_no` é o destino.

**Envio aceito não é entrega.** No UDP, `sendto` aceita o datagrama mesmo quando
o próximo nó está desligado. A chegada é confirmada pela `recepcao` no log do
receptor. O `analisar.py` cruza os dois logs e conta os "envios sem recepção"
por enlace.

## Como executar

### Opção 1: todos os testes automaticamente

```bash
python3 executar_testes.py
```

O script leva cerca de 4 minutos e usa intervalo de 2 s, como pede o enunciado.
Ele limpa `resultados/<teste>/` e inicia os receptores antes do sensor. Em
T3–T5 pausa após a leitura 10 e desliga os nós com SIGINT (equivale ao Ctrl+C).
Ao final espera 5 s e gera `resultados/tabela_resultados.md`. Para rodar só
alguns testes: `python3 executar_testes.py T2 T5`.

### Opção 2: manualmente, em vários terminais

Sempre inicie os receptores **antes** do sensor. Use o mesmo `--teste` em todos
os processos: o identificador da execução padrão é `<teste>-<AAAAMMDD>`, ou passe
`--execucao` igual em todos. Apague `resultados/<teste>/` antes de repetir um
teste. Ao final, espere ao menos 5 s e encerre os receptores com **Ctrl+C**.

**T1 — Um caminho** (só S, R1, R2 e C)

```bash
python3 no.py --papel C  --teste T1
python3 no.py --papel R1 --teste T1
python3 no.py --papel R2 --teste T1
python3 no.py --papel S  --teste T1 --leituras 10
```

**T2 — Dois caminhos** (os seis nós)

```bash
python3 no.py --papel C  --teste T2
python3 no.py --papel R1 --teste T2
python3 no.py --papel R2 --teste T2
python3 no.py --papel R3 --teste T2
python3 no.py --papel R4 --teste T2
python3 no.py --papel S  --teste T2 --leituras 10 --ttl 3
```

**T3 / T4 / T5 — Falhas** (os seis nós, 20 leituras, pausa após a 10ª)

Inicie C, R1, R2, R3 e R4 com `--teste T3` (ou T4, T5) e depois:

```bash
python3 no.py --papel S --teste T3 --leituras 20 --pausa-em 10
```

Na pausa, espere 1 a 2 s e dê **Ctrl+C** no terminal do nó a desligar:

| Teste | Desligar |
|---|---|
| T3 | R1 |
| T4 | R2 |
| T5 | R2 e R4 |

Depois digite no terminal do sensor quais nós foram desligados (ex.: `R2 R4`) e
tecle Enter. A interrupção fica registrada no log do sensor.

**T6 — TTL insuficiente** (os seis nós)

```bash
python3 no.py --papel S --teste T6 --leituras 10 --ttl 2
```

**T7 — Pacote repetido** (só S, R1, R2 e C)

```bash
python3 no.py --papel S --teste T7 --modo repetido
```

**T8 — Extra: validação** (só S, R1, R2 e C)

O sensor envia a R1 seis pacotes inválidos, um válido, um direto a C (remetente
não permitido) e um de uma porta estranha.

```bash
python3 no.py --papel S --teste T8 --modo invalidos
```

### Analisar os resultados

```bash
python3 analisar.py
```

```bash
python3 analisar.py --rastrear T2 5
```

O primeiro comando gera a tabela geral e o `resumo.md` de cada teste. O segundo
mostra o percurso da leitura S#5 do T2 em todos os nós.

## Resultados esperados

| Teste | Esperado |
|---|---|
| T1 | 10 leituras entregues pelos três saltos de cima. Os envios a R3 (desligado) ficam sem recepção. |
| T2 | 10 únicas e 10 duplicatas em C. 40 encaminhamentos, 20 envios do sensor, 60 envios na rede. |
| T3 | Leituras 11–20 chegam só via R3 → R4. 20 únicas e 10 duplicatas. |
| T4 | R1 continua enviando a R2 (aceito, sem recepção). R3 → R4 entrega 11–20. |
| T5 | Leituras 11–20 não chegam a C. 10 únicas, taxa de 50%. |
| T6 | R2 e R4 recebem TTL 0 e descartam. Nenhuma leitura chega a C. |
| T7 | R1 encaminha uma cópia e descarta a repetição. C recebe 1 leitura. |

Os valores medidos estão em [`resultados/tabela_resultados.md`](resultados/tabela_resultados.md).

## Relatório e apresentação

O relatório técnico está em [`docs/relatorio-tecnico.pdf`](docs/relatorio-tecnico.pdf).
Os slides estão em [`docs/slides/apresentacao.pdf`](docs/slides/apresentacao.pdf).
A versão [`docs/slides/apresentacao.html`](docs/slides/apresentacao.html) abre em
qualquer navegador: **→** ou espaço avança, **←** volta, **N** mostra as notas do
apresentador e **F** liga a tela cheia. Ela carrega as fontes do Google Fonts;
sem internet, o navegador usa Arial.

Para regenerar o HTML depois de editar `docs/slides/fonte/`:

```bash
python3 docs/slides/montar_apresentacao.py
```

## Etapas do desenvolvimento

1. **Planejamento** — [`docs/planejamento-estrutura-do-projeto.pdf`](docs/planejamento-estrutura-do-projeto.pdf):
   portas fixas, tabela de vizinhos, papéis dos nós e organização dos arquivos.
   Ele propõe um único `no.py` para os seis papéis.
2. **Implementação** — o código seguiu essa estrutura e foi ampliado onde o
   enunciado pede mais: registro separado de tentativa, envio aceito e erro;
   identificador guardado só após o envio aceito; modo do T7; registro da
   interrupção; id da execução nos arquivos.
3. **Validação** — testes T1 a T7 e o extra T8, com conferência automática
   (`analisar.py`) dos valores esperados pelo enunciado.

## Limitações da emulação

- Todos os nós estão no mesmo computador. Alcance, interferência, perda e
  atraso de rádio não são simulados; a lista de vizinhos representa a
  conectividade.
- Os vizinhos são fixos: não há descoberta de rotas nem confirmação/retransmissão
  automática.
- O remetente é identificado pela porta de origem, o que só vale porque cada nó
  tem porta fixa em `127.0.0.1`.
- Os registros de duplicatas ficam em memória e são reiniciados a cada execução.
