# -*- coding: utf-8 -*-
"""Armazenamento do painel.

O painel guarda pouca coisa: seis coleções de documentos, todas pequenas.
Em vez de um banco de dados, usamos um único arquivo JSON dentro do volume
do contêiner, com uma trava para não haver duas gravações ao mesmo tempo, e
um arquivo de histórico que só cresce (nunca é reescrito) para ser possível
auditar depois quem mudou o quê e quando.

Coleções:
  cfg    configuração do mês (metas, folgas)       — id = AAAA-MM
  dias   lançamento de cada dia                    — id = AAAA-MM-DD
  chk    checklist de cada dia                     — id = AAAA-MM-DD
  acoes  plano de ação                             — id = gerado no painel
  qual   registros qualitativos                    — id = gerado no painel
  aval   avaliação da supervisão no mês            — id = AAAA-MM
"""

import json
import os
import re
import threading
from datetime import datetime, timezone

COLECOES = ('cfg', 'dias', 'chk', 'acoes', 'qual', 'aval')
ID_VALIDO = re.compile(r'^[A-Za-z0-9_-]{1,64}$')

PASTA = os.environ.get('PAINEL_DADOS', '/code/data')
ARQUIVO = os.path.join(PASTA, 'painel.json')
HISTORICO = os.path.join(PASTA, 'historico.jsonl')

# Na primeira vez que o contêiner sobe, o volume está vazio. Em vez de abrir o
# painel sem nada, carregamos semente.json — as metas de dezembro e os dias já
# lançados. A semente só é usada enquanto painel.json não existir; a partir da
# primeira gravação, quem manda é o volume.
SEMENTE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       'semente.json')

_trava = threading.Lock()


def _vazio():
    return {c: {} for c in COLECOES}


def _ler():
    caminho = ARQUIVO if os.path.exists(ARQUIVO) else SEMENTE
    if not os.path.exists(caminho):
        return _vazio()
    try:
        with open(caminho, encoding='utf-8') as f:
            bruto = json.load(f)
    except (ValueError, OSError):
        return _vazio()
    estado = _vazio()
    if isinstance(bruto, dict):
        for c in COLECOES:
            if isinstance(bruto.get(c), dict):
                estado[c] = bruto[c]
    return estado


def _gravar(estado):
    os.makedirs(PASTA, exist_ok=True)
    temporario = ARQUIVO + '.tmp'
    with open(temporario, 'w', encoding='utf-8') as f:
        json.dump(estado, f, ensure_ascii=False)
    os.replace(temporario, ARQUIVO)


def _anotar(acao, colecao, doc_id, conteudo):
    """Acrescenta uma linha ao histórico. Esse arquivo nunca é reescrito."""
    linha = {
        'quando': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'acao': acao,
        'colecao': colecao,
        'id': doc_id,
        'conteudo': conteudo,
    }
    try:
        os.makedirs(PASTA, exist_ok=True)
        with open(HISTORICO, 'a', encoding='utf-8') as f:
            f.write(json.dumps(linha, ensure_ascii=False) + '\n')
    except OSError:
        pass


def estado():
    with _trava:
        return _ler()


def salvar(colecao, doc_id, conteudo):
    with _trava:
        atual = _ler()
        atual[colecao][doc_id] = conteudo
        _gravar(atual)
    _anotar('salvou', colecao, doc_id, conteudo)


def apagar(colecao, doc_id):
    with _trava:
        atual = _ler()
        anterior = atual[colecao].pop(doc_id, None)
        _gravar(atual)
    _anotar('apagou', colecao, doc_id, anterior)


def historico(limite=500):
    """Últimas linhas do histórico, da mais recente para a mais antiga."""
    if not os.path.exists(HISTORICO):
        return []
    try:
        with open(HISTORICO, encoding='utf-8') as f:
            linhas = f.readlines()[-limite:]
    except OSError:
        return []
    saida = []
    for linha in reversed(linhas):
        try:
            saida.append(json.loads(linha))
        except ValueError:
            continue
    return saida


def colecao_valida(colecao):
    return colecao in COLECOES


def id_valido(doc_id):
    return bool(doc_id) and bool(ID_VALIDO.match(doc_id))
