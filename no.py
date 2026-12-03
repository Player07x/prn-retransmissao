#!/usr/bin/env python3
"""Nó da rede PRN com retransmissão. Um único programa para os seis papéis.

Exemplos:
    python no.py --papel C  --teste T2
    python no.py --papel R1 --teste T2
    python no.py --papel S  --teste T2 --leituras 10 --ttl 3

Papéis: S (sensor), R1..R4 (retransmissores), C (coletor).
Encerre os receptores com Ctrl+C. Veja o README para os comandos de cada teste.
"""

import argparse
import json
import os
import random
import signal
import socket
import sys
import time
from datetime import datetime

import config
from logger import ArquivoLeituras, RegistroEventos

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
CAMPOS_PACOTE = ("origem", "destino", "sequencia", "ttl", "temperatura_c")


# ---------------------------------------------------------------------------
# Pacote: montagem e validação
# ---------------------------------------------------------------------------

def montar_pacote(sequencia, ttl, temperatura):
    return {
        "origem": config.ORIGEM,
        "destino": config.DESTINO_FINAL,
        "sequencia": sequencia,
        "ttl": ttl,
        "temperatura_c": temperatura,
    }


def codificar(pacote):
    return json.dumps(pacote, ensure_ascii=False).encode("utf-8")


def eh_inteiro(valor):
    # bool é subclasse de int em Python; True não é um TTL válido.
    return isinstance(valor, int) and not isinstance(valor, bool)


def decodificar(dados):
    """Converte bytes em dicionário. Retorna (dict ou None, mensagem de erro)."""
    try:
        bruto = json.loads(dados.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, "JSON inválido"
    if not isinstance(bruto, dict):
        return None, "pacote não é um objeto JSON"
    return bruto, None


def validar_campos(pacote):
    """Confere campos, tipos, destino e TTL não negativo. Retorna erro ou None."""
    for campo in CAMPOS_PACOTE:
        if campo not in pacote:
            return f"campo ausente: {campo}"
    if not isinstance(pacote["origem"], str) or not pacote["origem"]:
        return "origem deve ser texto não vazio"
    if pacote["destino"] != config.DESTINO_FINAL:
        return f"destino inválido: {pacote['destino']!r} (esperado 'C')"
    if not eh_inteiro(pacote["sequencia"]) or pacote["sequencia"] < 1:
        return "sequencia deve ser inteiro >= 1"
    if not eh_inteiro(pacote["ttl"]):
        return f"ttl não é inteiro: {pacote['ttl']!r}"
    if pacote["ttl"] < 0:
        return f"ttl negativo: {pacote['ttl']}"
    temp = pacote["temperatura_c"]
    if isinstance(temp, bool) or not isinstance(temp, (int, float)):
        return "temperatura_c deve ser numérica"
    return None


def campos_para_log(pacote):
    """Extrai o que der do pacote (mesmo inválido) para registrar no log."""
    if not isinstance(pacote, dict):
        return {}
    return {
        "origem": pacote.get("origem", ""),
        "sequencia": pacote.get("sequencia", ""),
        "ttl": pacote.get("ttl", ""),
        "temperatura": pacote.get("temperatura_c", ""),
    }


# ---------------------------------------------------------------------------
# Socket e envio
# ---------------------------------------------------------------------------

def criar_socket(papel):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # No Windows, um envio a porta fechada faz o próximo recvfrom() levantar
    # WSAECONNRESET. Desativamos esse comportamento para o nó não cair.
    if hasattr(socket, "SIO_UDP_CONNRESET"):
        sock.ioctl(socket.SIO_UDP_CONNRESET, False)
    sock.bind((config.HOST, config.PORTAS[papel]))
    return sock


def identificar_remetente(endereco):
    host, porta = endereco[0], endereco[1]
    if host == config.HOST and porta in config.PORTA_PARA_NO:
        return config.PORTA_PARA_NO[porta]
    return f"{host}:{porta}"


def enviar(sock, log, papel, destino, pacote, dados=None, detalhe=""):
    """Registra tentativa, envio aceito ou erro. Retorna True se o socket aceitou."""
    if dados is None:
        dados = codificar(pacote)
    info = campos_para_log(pacote)
    log.registrar("envio_tentativa", remetente=papel, proximo=destino,
                  detalhe=detalhe, **info)
    try:
        enviados = sock.sendto(dados, (config.HOST, config.PORTAS[destino]))
    except OSError as erro:
        log.registrar("envio_erro", remetente=papel, proximo=destino,
                      detalhe=f"{type(erro).__name__}: {erro}", **info)
        return False
    log.registrar("envio_aceito", remetente=papel, proximo=destino,
                  detalhe=f"{enviados} bytes", **info)
    return True


def receber(sock, log):
    """recvfrom() que não derruba o nó em erros assíncronos do socket."""
    while True:
        try:
            return sock.recvfrom(config.TAM_BUFFER)
        except (ConnectionResetError, ConnectionRefusedError) as erro:
            log.registrar("aviso_socket", detalhe=f"{type(erro).__name__}: {erro}")


# ---------------------------------------------------------------------------
# Sensor S
# ---------------------------------------------------------------------------

def pausar(log, sequencia):
    log.registrar("pausa", sequencia=sequencia,
                  detalhe=f"pausa após enviar as duas cópias da leitura {sequencia}")
    # A marca [PAUSA] também é usada pelo executar_testes.py.
    print(f"[PAUSA] Leitura {sequencia} enviada. Aguarde o processamento, desligue "
          "os nós do teste (Ctrl+C no terminal de cada um), digite quais foram "
          "desligados (ex.: R1 ou R2 R4) e tecle Enter para retomar:", flush=True)
    resposta = sys.stdin.readline().strip()
    if resposta:
        log.registrar("interrupcao", detalhe=f"nós desligados durante a pausa: {resposta}")
    log.registrar("retomada", sequencia=sequencia + 1,
                  detalhe=f"retomando a partir da leitura {sequencia + 1}")


def executar_sensor(args, sock, log):
    ttl_envio = args.ttl - 1  # o primeiro salto (S -> R) consome uma unidade
    for sequencia in range(1, args.leituras + 1):
        temperatura = round(random.uniform(config.TEMP_MIN, config.TEMP_MAX), 1)
        log.registrar("leitura_gerada", origem=config.ORIGEM, sequencia=sequencia,
                      ttl=args.ttl, temperatura=temperatura)
        pacote = montar_pacote(sequencia, ttl_envio, temperatura)
        dados = codificar(pacote)  # mesmo conteúdo nas duas cópias
        for destino in config.DESTINOS["S"]:
            enviar(sock, log, "S", destino, pacote, dados)
        if sequencia == args.leituras:
            break
        if args.pausa_em and sequencia == args.pausa_em:
            pausar(log, sequencia)
        else:
            time.sleep(args.intervalo)


def executar_sensor_repetido(args, sock, log):
    """T7: uma única leitura enviada duas vezes, idêntica, somente para R1."""
    temperatura = round(random.uniform(config.TEMP_MIN, config.TEMP_MAX), 1)
    log.registrar("leitura_gerada", origem=config.ORIGEM, sequencia=1,
                  ttl=args.ttl, temperatura=temperatura)
    pacote = montar_pacote(1, args.ttl - 1, temperatura)
    dados = codificar(pacote)
    enviar(sock, log, "S", "R1", pacote, dados, detalhe="cópia 1 de 2")
    enviar(sock, log, "S", "R1", pacote, dados, detalhe="cópia 2 de 2 (repetida)")


def executar_sensor_invalidos(args, sock, log):
    """Teste extra de validação: pacotes inválidos e remetentes não permitidos."""
    valido = montar_pacote(1, args.ttl - 1, 25.0)
    casos = [
        ("JSON inválido", b"isto nao e json"),
        ("JSON que não é objeto", b"[1, 2, 3]"),
        ("campo ausente", codificar({k: v for k, v in valido.items() if k != "temperatura_c"})),
        ("destino errado", codificar(dict(valido, destino="X"))),
        ("ttl como texto", codificar(dict(valido, ttl="2"))),
        ("ttl negativo", codificar(dict(valido, ttl=-1))),
    ]
    for descricao, dados in casos:
        try:
            pacote = json.loads(dados)
        except ValueError:
            pacote = {}
        enviar(sock, log, "S", "R1", pacote, dados, detalhe=f"caso inválido: {descricao}")
        time.sleep(0.2)

    # Pacote correto: deve ser entregue normalmente em C.
    log.registrar("leitura_gerada", origem=config.ORIGEM, sequencia=1, ttl=args.ttl,
                  temperatura=valido["temperatura_c"])
    enviar(sock, log, "S", "R1", valido, detalhe="caso válido")
    time.sleep(0.2)

    # S tentando falar direto com C (vizinho não permitido).
    direto = montar_pacote(2, 0, 26.0)
    enviar(sock, log, "S", "C", direto, detalhe="S fora da lista de remetentes de C")
    time.sleep(0.2)

    # Processo estranho (porta efêmera) enviando um pacote bem-formado a R1.
    intruso = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        pacote = montar_pacote(3, 2, 27.0)
        intruso.sendto(codificar(pacote), (config.HOST, config.PORTAS["R1"]))
        porta = intruso.getsockname()[1]
        log.registrar("envio_aceito", origem="S", sequencia=3, ttl=2, temperatura=27.0,
                      remetente=f"{config.HOST}:{porta}", proximo="R1",
                      detalhe="socket intruso em porta efêmera")
    finally:
        intruso.close()


# ---------------------------------------------------------------------------
# Retransmissores R1..R4
# ---------------------------------------------------------------------------

def executar_retransmissor(papel, sock, log):
    permitidos = config.REMETENTES_PERMITIDOS[papel]
    proximo = config.DESTINOS[papel][0]
    ja_encaminhados = set()

    while True:
        dados, endereco = receber(sock, log)
        remetente = identificar_remetente(endereco)
        pacote, erro = decodificar(dados)
        info = campos_para_log(pacote)
        log.registrar("recepcao", remetente=remetente, detalhe=f"{len(dados)} bytes", **info)

        # 1) Remetente permitido (pela porta de origem do datagrama)
        if remetente not in permitidos:
            log.registrar("erro_remetente", remetente=remetente,
                          detalhe=f"permitidos: {', '.join(permitidos)}", **info)
            continue
        # 2) Formato, campos, tipos, destino e TTL não negativo
        if erro is None:
            erro = validar_campos(pacote)
        if erro:
            log.registrar("erro_formato", remetente=remetente, detalhe=erro, **info)
            continue
        # 3) Identificador já encaminhado
        chave = (pacote["origem"], pacote["sequencia"])
        if chave in ja_encaminhados:
            log.registrar("descarte_duplicata", remetente=remetente,
                          detalhe="identificador já encaminhado", **info)
            continue
        # 4) Limite de saltos
        if pacote["ttl"] == 0:
            log.registrar("descarte_ttl", remetente=remetente,
                          detalhe="TTL 0: limite de saltos atingido", **info)
            continue
        # 5) Encaminhamento com TTL reduzido
        saida = dict(pacote, ttl=pacote["ttl"] - 1)
        if enviar(sock, log, papel, proximo, saida):
            ja_encaminhados.add(chave)  # só depois que o socket aceitou


# ---------------------------------------------------------------------------
# Coletor C
# ---------------------------------------------------------------------------

def executar_coletor(args, sock, log):
    permitidos = config.REMETENTES_PERMITIDOS["C"]
    leituras = ArquivoLeituras(args.pasta, args.execucao)
    recebidos = {}  # (origem, sequencia) -> retransmissor da primeira cópia
    try:
        while True:
            dados, endereco = receber(sock, log)
            remetente = identificar_remetente(endereco)
            pacote, erro = decodificar(dados)
            info = campos_para_log(pacote)
            log.registrar("recepcao", remetente=remetente, detalhe=f"{len(dados)} bytes", **info)

            if remetente not in permitidos:
                log.registrar("erro_remetente", remetente=remetente,
                              detalhe=f"permitidos: {', '.join(permitidos)}", **info)
                continue
            if erro is None:
                erro = validar_campos(pacote)  # TTL 0 é aceito no destino
            if erro:
                log.registrar("erro_formato", remetente=remetente, detalhe=erro, **info)
                continue

            chave = (pacote["origem"], pacote["sequencia"])
            if chave in recebidos:
                log.registrar("duplicata", remetente=remetente,
                              detalhe=f"primeira cópia veio por {recebidos[chave]}", **info)
                continue
            recebidos[chave] = remetente
            leituras.salvar(pacote, remetente)
            log.registrar("entrega_unica", remetente=remetente,
                          detalhe=f"salva em {os.path.basename(leituras.caminho)}", **info)
    finally:
        leituras.fechar()


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def ler_argumentos(argv=None):
    p = argparse.ArgumentParser(description="Nó da rede PRN com retransmissão.")
    p.add_argument("--papel", required=True, choices=config.PAPEIS,
                   help="papel deste processo")
    p.add_argument("--teste", default="manual",
                   help="nome do teste (T1..T7); define a pasta resultados/<teste>")
    p.add_argument("--execucao", default=None,
                   help="identificador da execução, igual nos seis processos "
                        "(padrão: <teste>-<AAAAMMDD>)")
    p.add_argument("--pasta", default=None, help="pasta dos logs (padrão: resultados/<teste>)")
    p.add_argument("--leituras", type=int, default=10, help="[S] quantidade de leituras")
    p.add_argument("--ttl", type=int, default=config.TTL_INICIAL,
                   help="[S] TTL inicial do pacote (enviado com ttl-1)")
    p.add_argument("--intervalo", type=float, default=config.INTERVALO_LEITURAS,
                   help="[S] segundos entre leituras")
    p.add_argument("--pausa-em", type=int, default=0,
                   help="[S] pausa após enviar esta leitura (T3, T4, T5 usam 10)")
    p.add_argument("--modo", choices=["normal", "repetido", "invalidos"], default="normal",
                   help="[S] normal; repetido = T7; invalidos = teste extra de validação")
    p.add_argument("--semente", type=int, default=None,
                   help="[S] semente do gerador de temperaturas (reprodutibilidade)")
    p.add_argument("--quieto", action="store_true", help="não imprime os eventos no terminal")
    args = p.parse_args(argv)
    if args.execucao is None:
        args.execucao = f"{args.teste}-{datetime.now():%Y%m%d}"
    if args.pasta is None:
        args.pasta = os.path.join(PASTA_BASE, "resultados", args.teste)
    if args.papel == "S" and args.ttl < 1:
        p.error("--ttl deve ser >= 1")
    return args


def _sigterm_para_ctrl_c(signum, frame):
    raise KeyboardInterrupt


def main(argv=None):
    args = ler_argumentos(argv)
    signal.signal(signal.SIGTERM, _sigterm_para_ctrl_c)
    if args.semente is not None:
        random.seed(args.semente)

    try:
        sock = criar_socket(args.papel)
    except OSError as erro:
        print(f"[{args.papel}] não foi possível usar a porta "
              f"{config.PORTAS[args.papel]}: {erro}", file=sys.stderr)
        return 1

    log = RegistroEventos(args.pasta, args.execucao, args.papel, eco=not args.quieto)
    log.registrar("inicio", detalhe=f"{config.HOST}:{config.PORTAS[args.papel]} "
                                    f"teste={args.teste}")
    motivo = "fim normal"
    try:
        if args.papel == "S":
            if args.modo == "repetido":
                executar_sensor_repetido(args, sock, log)
            elif args.modo == "invalidos":
                executar_sensor_invalidos(args, sock, log)
            else:
                executar_sensor(args, sock, log)
        elif args.papel == "C":
            executar_coletor(args, sock, log)
        else:
            executar_retransmissor(args.papel, sock, log)
    except KeyboardInterrupt:
        motivo = "interrompido (Ctrl+C / SIGTERM)"
    finally:
        log.registrar("encerramento", detalhe=motivo)
        log.fechar()
        sock.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
