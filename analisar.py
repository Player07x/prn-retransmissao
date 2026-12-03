#!/usr/bin/env python3
"""Lê os logs de resultados/<teste>/ e gera as contagens, a conferência e o percurso.

Uso:
    python analisar.py                    # todos os testes encontrados
    python analisar.py T2 T4              # só os indicados
    python analisar.py --rastrear T2 5    # percurso da leitura S#5 no teste T2

Gera:
    resultados/tabela_resultados.md e .csv   (uma linha por teste)
    resultados/<teste>/resumo.md             (contagens por nó + conferência)
    resultados/<teste>/percurso_seq<N>.md    (com --rastrear)
"""

import argparse
import csv
import glob
import os
import sys
from collections import Counter

import config

PASTA = os.path.dirname(os.path.abspath(__file__))
RESULTADOS = os.path.join(PASTA, "resultados")

TITULOS = {
    "T1": "Um caminho",
    "T2": "Dois caminhos",
    "T3": "Falha de R1",
    "T4": "Falha de R2",
    "T5": "Dois caminhos interrompidos",
    "T6": "TTL insuficiente",
    "T7": "Pacote repetido",
    "T8": "Extra: validação de pacotes",
}

COLUNAS_NO = [
    ("recepcao", "Recepções"),
    ("envio_tentativa", "Envios tentados"),
    ("envio_aceito", "Envios aceitos"),
    ("envio_erro", "Erros de envio"),
    ("descarte_duplicata", "Desc. duplicata"),
    ("descarte_ttl", "Desc. TTL"),
    ("erro_formato", "Erro formato"),
    ("erro_remetente", "Erro remetente"),
    ("entrega_unica", "Entregas únicas"),
    ("duplicata", "Duplicatas"),
]


# ---------------------------------------------------------------------------
# Leitura dos logs
# ---------------------------------------------------------------------------

def _num(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return valor


def carregar(teste):
    """Retorna (id_execucao, eventos) da execução mais recente do teste."""
    pasta = os.path.join(RESULTADOS, teste)
    arquivos = glob.glob(os.path.join(pasta, "*_log_*.csv"))
    if not arquivos:
        return None, []
    por_execucao = {}
    for arq in arquivos:
        execucao = os.path.basename(arq).split("_log_")[0]
        por_execucao.setdefault(execucao, []).append(arq)
    execucao = max(por_execucao, key=lambda e: max(os.path.getmtime(a) for a in por_execucao[e]))
    eventos = []
    for arq in por_execucao[execucao]:
        with open(arq, newline="", encoding="utf-8") as f:
            for linha in csv.DictReader(f):
                linha["sequencia"] = _num(linha["sequencia"])
                linha["ttl"] = _num(linha["ttl"])
                eventos.append(linha)
    eventos.sort(key=lambda e: e["horario"])
    return execucao, eventos


# ---------------------------------------------------------------------------
# Contagens
# ---------------------------------------------------------------------------

def resumir(eventos):
    por_no = Counter((e["no"], e["acao"]) for e in eventos)

    def n(no, acao):
        return por_no[(no, acao)]

    def total(acao):
        return sum(v for (no, a), v in por_no.items() if a == acao)

    # Envio aceito sem recepção correspondente no log do próximo nó.
    enviados = Counter((e["remetente_salto"], e["proximo_no"], e["origem"], e["sequencia"])
                       for e in eventos if e["acao"] == "envio_aceito")
    recebidos = Counter((e["remetente_salto"], e["no"], e["origem"], e["sequencia"])
                        for e in eventos if e["acao"] == "recepcao")
    sem_recepcao = Counter()
    for chave, qtd in enviados.items():
        falta = qtd - recebidos[chave]
        if falta > 0:
            sem_recepcao[f"{chave[0]}→{chave[1]}"] += falta

    pausa = next((e["sequencia"] for e in eventos if e["acao"] == "pausa"), None)
    entregas = [e for e in eventos if e["no"] == "C" and e["acao"] == "entrega_unica"]
    corte = pausa or 10**9
    antes = [e for e in entregas if isinstance(e["sequencia"], int) and e["sequencia"] <= corte]
    depois = [e for e in entregas if isinstance(e["sequencia"], int) and e["sequencia"] > corte]

    geradas = n("S", "leitura_gerada")
    unicas = n("C", "entrega_unica")
    envios_s = n("S", "envio_aceito")
    encaminhamentos = sum(n(r, "envio_aceito") for r in config.RETRANSMISSORES)
    return {
        "n": n,
        "por_no": por_no,
        "geradas": geradas,
        "unicas": unicas,
        "duplicatas": n("C", "duplicata"),
        "taxa": (100.0 * unicas / geradas) if geradas else 0.0,
        "envios_s": envios_s,
        "encaminhamentos": encaminhamentos,
        "total_envios": envios_s + encaminhamentos,
        "envio_erro": total("envio_erro"),
        "descarte_ttl": total("descarte_ttl"),
        "descarte_duplicata": total("descarte_duplicata"),
        "erro_formato": total("erro_formato"),
        "erro_remetente": total("erro_remetente"),
        "sem_recepcao": sem_recepcao,
        "pausa": pausa,
        "interrupcao": next((e["detalhe"] for e in eventos if e["acao"] == "interrupcao"), ""),
        "antes_por": Counter(e["remetente_salto"] for e in antes),
        "depois_por": Counter(e["remetente_salto"] for e in depois),
        "depois": len(depois),
    }


def conferir(teste, m):
    """Lista (descrição, esperado, obtido) com o que o enunciado espera de cada teste."""
    n = m["n"]
    sr = m["sem_recepcao"]
    regras = {
        "T1": [
            ("Leituras geradas", 10, m["geradas"]),
            ("Leituras únicas em C", 10, m["unicas"]),
            ("Duplicatas em C", 0, m["duplicatas"]),
            ("Encaminhamentos de R1", 10, n("R1", "envio_aceito")),
            ("Encaminhamentos de R2", 10, n("R2", "envio_aceito")),
            ("Envios S→R3 sem recepção (R3 desligado)", 10, sr["S→R3"]),
        ],
        "T2": [
            ("Leituras geradas", 10, m["geradas"]),
            ("Leituras únicas em C", 10, m["unicas"]),
            ("Duplicatas em C", 10, m["duplicatas"]),
            ("Encaminhamentos nos 4 retransmissores", 40, m["encaminhamentos"]),
            ("Envios do sensor", 20, m["envios_s"]),
            ("Total de envios da rede", 60, m["total_envios"]),
            ("Envios sem recepção", 0, sum(sr.values())),
        ],
        "T3": [
            ("Leituras geradas", 20, m["geradas"]),
            ("Leituras únicas em C", 20, m["unicas"]),
            ("Duplicatas em C (só leituras 1–10)", 10, m["duplicatas"]),
            ("Recepções em R1 (antes da falha)", 10, n("R1", "recepcao")),
            ("Leituras 11–20 entregues via R4", 10, m["depois_por"]["R4"]),
            ("Envios S→R1 sem recepção", 10, sr["S→R1"]),
        ],
        "T4": [
            ("Leituras geradas", 20, m["geradas"]),
            ("Leituras únicas em C", 20, m["unicas"]),
            ("Duplicatas em C (só leituras 1–10)", 10, m["duplicatas"]),
            ("Envios aceitos de R1 (continua tentando R2)", 20, n("R1", "envio_aceito")),
            ("Recepções em R2 (antes da falha)", 10, n("R2", "recepcao")),
            ("Envios R1→R2 sem recepção", 10, sr["R1→R2"]),
            ("Leituras 11–20 entregues via R4", 10, m["depois_por"]["R4"]),
        ],
        "T5": [
            ("Leituras geradas", 20, m["geradas"]),
            ("Leituras únicas em C", 10, m["unicas"]),
            ("Duplicatas em C", 10, m["duplicatas"]),
            ("Leituras 11–20 entregues", 0, m["depois"]),
            ("Taxa de entrega (%)", 50.0, round(m["taxa"], 1)),
        ],
        "T6": [
            ("Leituras geradas", 10, m["geradas"]),
            ("Leituras únicas em C", 0, m["unicas"]),
            ("Descartes por TTL em R2", 10, n("R2", "descarte_ttl")),
            ("Descartes por TTL em R4", 10, n("R4", "descarte_ttl")),
            ("Recepções em C", 0, n("C", "recepcao")),
        ],
        "T7": [
            ("Leituras geradas", 1, m["geradas"]),
            ("Recepções em R1", 2, n("R1", "recepcao")),
            ("Encaminhamentos de R1", 1, n("R1", "envio_aceito")),
            ("Descartes por duplicata em R1", 1, n("R1", "descarte_duplicata")),
            ("Leituras únicas em C", 1, m["unicas"]),
            ("Duplicatas em C", 0, m["duplicatas"]),
        ],
        "T8": [
            ("Erros de formato em R1", 6, n("R1", "erro_formato")),
            ("Erros de remetente em R1 (porta estranha)", 1, n("R1", "erro_remetente")),
            ("Erros de remetente em C (S direto)", 1, n("C", "erro_remetente")),
            ("Leituras únicas em C (só o pacote válido)", 1, m["unicas"]),
        ],
    }
    return regras.get(teste, [])


# ---------------------------------------------------------------------------
# Saída
# ---------------------------------------------------------------------------

def tabela_md(cabecalho, linhas):
    out = ["| " + " | ".join(cabecalho) + " |",
           "|" + "|".join("---" for _ in cabecalho) + "|"]
    out += ["| " + " | ".join(str(c) for c in linha) + " |" for linha in linhas]
    return "\n".join(out)


def escrever_resumo(teste, execucao, m, checagens):
    nos = [no for no in config.PAPEIS if any(k[0] == no for k in m["por_no"])]
    linhas = [[no] + [m["por_no"][(no, acao)] for acao, _ in COLUNAS_NO] for no in nos]
    partes = [
        f"# {teste} — {TITULOS.get(teste, '')}",
        f"Execução: `{execucao}`",
        "## Totais",
        tabela_md(["Métrica", "Valor"], [
            ["Leituras geradas", m["geradas"]],
            ["Leituras únicas entregues em C", m["unicas"]],
            ["Duplicatas recebidas em C", m["duplicatas"]],
            ["Taxa de entrega", f"{m['taxa']:.1f}%"],
            ["Envios do sensor (aceitos)", m["envios_s"]],
            ["Encaminhamentos R1–R4 (aceitos)", m["encaminhamentos"]],
            ["Total de envios da rede", m["total_envios"]],
            ["Erros de envio", m["envio_erro"]],
            ["Descartes por TTL", m["descarte_ttl"]],
            ["Descartes por duplicata (retransmissores)", m["descarte_duplicata"]],
            ["Erros de formato", m["erro_formato"]],
            ["Erros de remetente", m["erro_remetente"]],
        ]),
        "## Eventos por nó",
        tabela_md(["Nó"] + [t for _, t in COLUNAS_NO], linhas),
        "## Envios aceitos sem recepção no próximo nó",
        "Um envio UDP aceito pelo socket não prova a chegada. Aqui estão os envios sem "
        "`recepcao` correspondente no log do receptor (nó desligado).",
        tabela_md(["Enlace", "Envios sem recepção"],
                  sorted(m["sem_recepcao"].items()) or [["—", 0]]),
    ]
    if m["pausa"]:
        partes += [
            "## Antes e depois da interrupção",
            f"Pausa após a leitura {m['pausa']}. {m['interrupcao'][:1].upper()}"
            f"{m['interrupcao'][1:]}.",
            tabela_md(["Período", "Entregas únicas via R2", "Entregas únicas via R4"], [
                [f"Leituras 1–{m['pausa']}", m["antes_por"]["R2"], m["antes_por"]["R4"]],
                [f"Leituras {m['pausa'] + 1}–{m['geradas']}", m["depois_por"]["R2"],
                 m["depois_por"]["R4"]],
            ]),
        ]
    if checagens:
        partes += ["## Conferência com o enunciado",
                   tabela_md(["Verificação", "Esperado", "Obtido", "OK"],
                             [[d, e, o, "sim" if e == o else "NÃO"] for d, e, o in checagens])]
    caminho = os.path.join(RESULTADOS, teste, "resumo.md")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n\n".join(partes) + "\n")
    return caminho


CAB_TABELA = ["Teste", "Cenário", "Geradas", "Únicas em C", "Duplicatas em C",
              "Taxa de entrega (%)", "Envios S", "Encaminhamentos R1–R4",
              "Total de envios", "Desc. TTL", "Desc. duplicata",
              "Erros formato/remetente", "Envios sem recepção", "Conferência"]


def linha_tabela(teste, m, checagens):
    ok = sum(1 for _, e, o in checagens if e == o)
    return [teste, TITULOS.get(teste, ""), m["geradas"], m["unicas"], m["duplicatas"],
            f"{m['taxa']:.1f}", m["envios_s"], m["encaminhamentos"], m["total_envios"],
            m["descarte_ttl"], m["descarte_duplicata"],
            m["erro_formato"] + m["erro_remetente"], sum(m["sem_recepcao"].values()),
            f"{ok}/{len(checagens)}"]


def rastrear(teste, sequencia):
    execucao, eventos = carregar(teste)
    if not eventos:
        raise SystemExit(f"sem logs em resultados/{teste}")
    # Eventos no mesmo milissegundo ficam na ordem dos saltos (S, R1/R3, R2/R4, C).
    salto = {"S": 0, "R1": 1, "R3": 1, "R2": 2, "R4": 2, "C": 3}
    sel = sorted((e for e in eventos
                  if e["origem"] == config.ORIGEM and e["sequencia"] == sequencia),
                 key=lambda e: (e["horario"], salto.get(e["no"], 9)))
    linhas = [[e["horario"][11:], e["no"], e["acao"],
               f"{e['remetente_salto']}→{e['proximo_no']}" if e["proximo_no"]
               else (e["remetente_salto"] or "—"),
               e["ttl"], e["temperatura_c"]] for e in sel]
    cab = ["Horário", "Nó", "Ação", "Salto", "TTL", "Temp. (°C)"]
    texto = (f"# Percurso da leitura S#{sequencia} — {teste}\n\nExecução: `{execucao}`\n\n"
             + tabela_md(cab, linhas) + "\n")
    caminho = os.path.join(RESULTADOS, teste, f"percurso_seq{sequencia}.md")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)
    print(texto)
    print(f"(salvo em {os.path.relpath(caminho, PASTA)})")


def main(argv=None):
    p = argparse.ArgumentParser(description="Analisa os logs dos testes.")
    p.add_argument("testes", nargs="*", help="ex.: T1 T2 (padrão: todos encontrados)")
    p.add_argument("--rastrear", nargs=2, metavar=("TESTE", "SEQ"),
                   help="mostra o percurso de uma leitura")
    args = p.parse_args(argv)

    if args.rastrear:
        rastrear(args.rastrear[0], int(args.rastrear[1]))
        return

    testes = args.testes
    if not testes and os.path.isdir(RESULTADOS):
        testes = sorted(d for d in os.listdir(RESULTADOS)
                        if os.path.isdir(os.path.join(RESULTADOS, d)))
    linhas = []
    for teste in testes:
        execucao, eventos = carregar(teste)
        if not eventos:
            continue
        m = resumir(eventos)
        checagens = conferir(teste, m)
        escrever_resumo(teste, execucao, m, checagens)
        linhas.append(linha_tabela(teste, m, checagens))
        falhas = [d for d, e, o in checagens if e != o]
        estado = "ok" if not falhas else "DIVERGE: " + "; ".join(falhas)
        print(f"{teste}: geradas={m['geradas']} únicas={m['unicas']} "
              f"duplicatas={m['duplicatas']} taxa={m['taxa']:.1f}% "
              f"envios={m['total_envios']} → {estado}")

    if not linhas:
        print("Nenhum log encontrado em resultados/.")
        return
    with open(os.path.join(RESULTADOS, "tabela_resultados.md"), "w", encoding="utf-8") as f:
        f.write("# Tabela de resultados\n\n" + tabela_md(CAB_TABELA, linhas) + "\n\n"
                "Taxa de entrega = 100 × leituras únicas entregues ÷ leituras geradas. "
                "Envios contam apenas os aceitos pelo socket.\n")
    with open(os.path.join(RESULTADOS, "tabela_resultados.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(CAB_TABELA)
        w.writerows(linhas)
    print("\nTabela salva em resultados/tabela_resultados.md e .csv")


if __name__ == "__main__":
    main(sys.argv[1:])
