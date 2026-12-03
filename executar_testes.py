#!/usr/bin/env python3
"""Executa os testes T1..T7 (e o extra T8) automaticamente e gera as tabelas.

Para cada teste: limpa resultados/<teste>/, inicia os receptores, inicia o
sensor, faz a pausa e o desligamento de nós quando o teste pede, espera 5 s
pelos pacotes pendentes, encerra os receptores com Ctrl+C (SIGINT) e, no fim,
roda analisar.py.

Uso:
    python executar_testes.py            # todos os testes
    python executar_testes.py T2 T5      # só os indicados
    python executar_testes.py --rapido   # intervalo de 0,2 s (só para conferência)
"""

import argparse
import glob
import os
import signal
import subprocess
import sys
import time
from datetime import datetime

import analisar

PASTA = os.path.dirname(os.path.abspath(__file__))
NO = os.path.join(PASTA, "no.py")
TODOS = ["C", "R1", "R2", "R3", "R4"]
CAMINHO_SUPERIOR = ["C", "R1", "R2"]

TESTES = {
    "T1": dict(titulo="Um caminho", receptores=CAMINHO_SUPERIOR, leituras=10),
    "T2": dict(titulo="Dois caminhos", receptores=TODOS, leituras=10),
    "T3": dict(titulo="Falha de R1", receptores=TODOS, leituras=20, desligar=["R1"]),
    "T4": dict(titulo="Falha de R2", receptores=TODOS, leituras=20, desligar=["R2"]),
    "T5": dict(titulo="Dois caminhos interrompidos", receptores=TODOS, leituras=20,
               desligar=["R2", "R4"]),
    "T6": dict(titulo="TTL insuficiente", receptores=TODOS, leituras=10, ttl=2),
    "T7": dict(titulo="Pacote repetido", receptores=CAMINHO_SUPERIOR, leituras=1,
               modo="repetido"),
    "T8": dict(titulo="Extra: validação de pacotes", receptores=CAMINHO_SUPERIOR,
               leituras=1, modo="invalidos"),
}

ESPERA_BIND = 0.8        # s para os receptores abrirem as portas
ESPERA_EM_TRANSITO = 1.5  # s após a pausa, antes de desligar nós
ESPERA_FINAL = 5.0       # s após a última leitura, antes de encerrar


def iniciar(papel, teste, execucao, extras=(), **popen):
    cmd = [sys.executable, "-u", NO, "--papel", papel, "--teste", teste,
           "--execucao", execucao, "--quieto", *extras]
    return subprocess.Popen(cmd, cwd=PASTA, **popen)


def encerrar(proc, nome):
    if proc.poll() is None:
        proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    print(f"    {nome} encerrado")


def limpar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for arq in glob.glob(os.path.join(pasta, "*")):
        if os.path.isfile(arq):
            os.remove(arq)


def executar(teste, intervalo):
    cfg = TESTES[teste]
    pasta = os.path.join(PASTA, "resultados", teste)
    limpar(pasta)
    execucao = f"{teste}-{datetime.now():%Y%m%d-%H%M%S}"
    print(f"\n=== {teste} — {cfg['titulo']} (execução {execucao}) ===")

    receptores = {}
    for papel in cfg["receptores"]:
        receptores[papel] = iniciar(papel, teste, execucao, stdout=subprocess.DEVNULL)
    time.sleep(ESPERA_BIND)
    for papel, proc in receptores.items():
        if proc.poll() is not None:
            raise SystemExit(f"{papel} não iniciou (porta ocupada?)")
    print(f"    receptores ativos: {' '.join(receptores)}")

    extras = ["--leituras", str(cfg["leituras"]), "--ttl", str(cfg.get("ttl", 3)),
              "--intervalo", str(intervalo), "--modo", cfg.get("modo", "normal")]
    desligar = cfg.get("desligar", [])
    if desligar:
        extras += ["--pausa-em", "10"]
    sensor = iniciar("S", teste, execucao, extras, stdin=subprocess.PIPE,
                     stdout=subprocess.PIPE, text=True)
    print(f"    sensor iniciado: {' '.join(extras)}")

    for linha in sensor.stdout:
        if linha.startswith("[PAUSA]"):
            print("    sensor pausado após a leitura 10; aguardando mensagens em trânsito")
            time.sleep(ESPERA_EM_TRANSITO)
            for papel in desligar:
                encerrar(receptores.pop(papel), f"{papel} (desligado na pausa)")
            sensor.stdin.write(" ".join(desligar) + "\n")
            sensor.stdin.flush()
            print("    sensor retomado a partir da leitura 11")
    sensor.wait()
    print(f"    sensor terminou; aguardando {ESPERA_FINAL:.0f} s pelos pacotes pendentes")
    time.sleep(ESPERA_FINAL)
    for papel, proc in receptores.items():
        encerrar(proc, papel)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("testes", nargs="*", default=list(TESTES), help="ex.: T1 T2")
    p.add_argument("--rapido", action="store_true",
                   help="intervalo de 0,2 s entre leituras (o enunciado pede 2 s)")
    args = p.parse_args()
    desconhecidos = [t for t in args.testes if t not in TESTES]
    if desconhecidos:
        p.error(f"testes desconhecidos: {', '.join(desconhecidos)}")
    intervalo = 0.2 if args.rapido else 2.0
    for teste in args.testes:
        executar(teste, intervalo)
    print()
    analisar.main([])


if __name__ == "__main__":
    main()
