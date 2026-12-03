"""Registro padronizado de eventos (log CSV por nó) e arquivo de leituras do coletor.

Cada evento tem: id da execução, horário, nó, origem, sequência, remetente do
salto, próximo nó, TTL e ação (+ temperatura e detalhe, para facilitar a leitura).

Convenção de "remetente_salto":
  - recepção / descarte / entrega: o nó que enviou o datagrama recebido;
  - envio_*: o próprio nó que está enviando (e "proximo_no" é o destino do salto).
"""

import csv
import os
from datetime import datetime

CAMPOS_LOG = [
    "id_execucao", "horario", "no", "origem", "sequencia", "remetente_salto",
    "proximo_no", "ttl", "acao", "temperatura_c", "detalhe",
]

CAMPOS_LEITURAS = [
    "id_execucao", "horario_recebimento", "origem", "sequencia",
    "temperatura_c", "ttl_recebido", "ultimo_retransmissor",
]

# Ações registradas (todas distintas, para a contagem no relatório).
ACOES = {
    "inicio": "nó iniciado e escutando na sua porta",
    "encerramento": "nó encerrado (fim normal ou Ctrl+C)",
    "leitura_gerada": "sensor gerou uma leitura (TTL inicial)",
    "envio_tentativa": "nó vai chamar sendto() para o próximo nó",
    "envio_aceito": "sendto() aceitou o datagrama (não prova a chegada)",
    "envio_erro": "sendto() falhou",
    "recepcao": "datagrama recebido (antes das validações)",
    "erro_remetente": "descarte: remetente não permitido para este nó",
    "erro_formato": "descarte: JSON, campos, tipos, destino ou TTL negativo inválidos",
    "descarte_duplicata": "descarte: identificador já encaminhado por este retransmissor",
    "descarte_ttl": "descarte: TTL recebido igual a 0 (limite de saltos)",
    "entrega_unica": "coletor salvou a primeira cópia da leitura",
    "duplicata": "coletor recebeu outra cópia de leitura já salva",
    "aviso_socket": "erro assíncrono do socket (ex.: ICMP no Windows); o nó continua",
    "pausa": "sensor pausado (testes T3–T5)",
    "interrupcao": "nós desligados durante a pausa",
    "retomada": "sensor retomou o envio",
}


def agora():
    return datetime.now().isoformat(timespec="milliseconds")


class RegistroEventos:
    """Grava um CSV por nó: resultados/<teste>/<id>_log_<no>.csv."""

    def __init__(self, pasta, id_execucao, no, eco=True):
        os.makedirs(pasta, exist_ok=True)
        self.id_execucao = id_execucao
        self.no = no
        self.eco = eco
        self.caminho = os.path.join(pasta, f"{id_execucao}_log_{no}.csv")
        self._arquivo = open(self.caminho, "w", newline="", encoding="utf-8")
        self._csv = csv.DictWriter(self._arquivo, fieldnames=CAMPOS_LOG)
        self._csv.writeheader()
        self._arquivo.flush()

    def registrar(self, acao, origem="", sequencia="", remetente="", proximo="",
                  ttl="", temperatura="", detalhe=""):
        if acao not in ACOES:
            raise ValueError(f"ação desconhecida: {acao}")
        linha = {
            "id_execucao": self.id_execucao,
            "horario": agora(),
            "no": self.no,
            "origem": origem,
            "sequencia": sequencia,
            "remetente_salto": remetente,
            "proximo_no": proximo,
            "ttl": ttl,
            "acao": acao,
            "temperatura_c": temperatura,
            "detalhe": detalhe,
        }
        self._csv.writerow(linha)
        self._arquivo.flush()  # garante o registro mesmo se o nó for derrubado
        if self.eco:
            self._imprimir(linha)

    def _imprimir(self, l):
        hora = l["horario"][11:]
        partes = [f"{hora} [{self.no:>2}] {l['acao']:<18}"]
        if l["origem"] or l["sequencia"] != "":
            partes.append(f"{l['origem']}#{l['sequencia']}")
        if l["ttl"] != "":
            partes.append(f"ttl={l['ttl']}")
        if l["remetente_salto"] or l["proximo_no"]:
            partes.append(f"{l['remetente_salto'] or '?'}->{l['proximo_no'] or self.no}")
        if l["temperatura_c"] != "":
            partes.append(f"{l['temperatura_c']}°C")
        if l["detalhe"]:
            partes.append(f"({l['detalhe']})")
        print(" ".join(str(p) for p in partes), flush=True)

    def fechar(self):
        if not self._arquivo.closed:
            self._arquivo.close()


class ArquivoLeituras:
    """CSV do coletor com uma linha por leitura única: <id>_leituras_C.csv."""

    def __init__(self, pasta, id_execucao):
        os.makedirs(pasta, exist_ok=True)
        self.id_execucao = id_execucao
        self.caminho = os.path.join(pasta, f"{id_execucao}_leituras_C.csv")
        self._arquivo = open(self.caminho, "w", newline="", encoding="utf-8")
        self._csv = csv.DictWriter(self._arquivo, fieldnames=CAMPOS_LEITURAS)
        self._csv.writeheader()
        self._arquivo.flush()

    def salvar(self, pacote, ultimo_retransmissor):
        self._csv.writerow({
            "id_execucao": self.id_execucao,
            "horario_recebimento": agora(),
            "origem": pacote["origem"],
            "sequencia": pacote["sequencia"],
            "temperatura_c": pacote["temperatura_c"],
            "ttl_recebido": pacote["ttl"],
            "ultimo_retransmissor": ultimo_retransmissor,
        })
        self._arquivo.flush()

    def fechar(self):
        if not self._arquivo.closed:
            self._arquivo.close()
