"""Mapa da rede PRN: portas UDP fixas, vizinhos permitidos e parâmetros gerais.

Cada nó usa a MESMA porta para enviar e receber. Por isso o receptor consegue
identificar o remetente de cada salto pela porta de origem do datagrama.
"""

HOST = "127.0.0.1"

PORTAS = {
    "S": 5000,
    "R1": 5001,
    "R2": 5002,
    "R3": 5003,
    "R4": 5004,
    "C": 5005,
}

# Porta -> nome do nó (usado para identificar o remetente de cada salto).
PORTA_PARA_NO = {porta: no for no, porta in PORTAS.items()}

# Quem cada nó aceita como remetente (chave: nó atual).
REMETENTES_PERMITIDOS = {
    "S": [],
    "R1": ["S"],
    "R2": ["R1"],
    "R3": ["S"],
    "R4": ["R3"],
    "C": ["R2", "R4"],
}

# Para quem cada nó envia.
DESTINOS = {
    "S": ["R1", "R3"],
    "R1": ["R2"],
    "R2": ["C"],
    "R3": ["R4"],
    "R4": ["C"],
    "C": [],
}

PAPEIS = list(PORTAS)
RETRANSMISSORES = ["R1", "R2", "R3", "R4"]

ORIGEM = "S"
DESTINO_FINAL = "C"

TTL_INICIAL = 3           # TTL do pacote antes do primeiro envio
INTERVALO_LEITURAS = 2.0  # segundos entre leituras do sensor
TAM_BUFFER = 1024         # bytes lidos por recvfrom
TEMP_MIN, TEMP_MAX = 20.0, 35.0
