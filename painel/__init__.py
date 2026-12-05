# -*- coding: utf-8 -*-
"""Painel de Acompanhamento — Francisco Beltrão.

Backend mínimo: serve a página do painel e guarda o que é digitado nela.
Toda a inteligência do painel está no HTML; aqui só existe o necessário
para que o dado fique salvo no servidor e apareça para quem mais abrir.

Rotas:
  GET    /                      a página do painel
  GET    /api/saude             responde se o serviço está no ar
  GET    /api/estado            devolve as seis coleções de uma vez
  PUT    /api/doc/<col>/<id>    salva um documento
  DELETE /api/doc/<col>/<id>    apaga um documento
  GET    /api/historico         últimas alterações registradas
"""

import os
from functools import wraps

from flask import Flask, Response, jsonify, request, send_from_directory

from . import dados

LIMITE_CORPO = 256 * 1024  # 256 KB por documento é folgado para este painel


def exige_senha(f):
    """Proteção opcional. Só entra em ação se PAINEL_SENHA estiver definida."""
    @wraps(f)
    def interna(*a, **kw):
        senha = os.environ.get('PAINEL_SENHA', '')
        if not senha:
            return f(*a, **kw)
        usuario = os.environ.get('PAINEL_USUARIO', 'dop')
        env = request.authorization
        if env and env.username == usuario and env.password == senha:
            return f(*a, **kw)
        return Response(
            'Acesso restrito ao Grupo DOP.', 401,
            {'WWW-Authenticate': 'Basic realm="Painel Grupo DOP"'})
    return interna


def create_app():
    app = Flask(__name__, static_folder='static', static_url_path='/estatico')
    app.config['MAX_CONTENT_LENGTH'] = LIMITE_CORPO

    @app.get('/')
    @exige_senha
    def pagina():
        resposta = send_from_directory(app.static_folder, 'index.html')
        resposta.headers['Cache-Control'] = 'no-store'
        return resposta

    @app.get('/api/saude')
    def saude():
        return jsonify(ok=True)

    @app.get('/api/estado')
    @exige_senha
    def estado():
        return jsonify(dados.estado())

    @app.put('/api/doc/<colecao>/<doc_id>')
    @exige_senha
    def salvar(colecao, doc_id):
        if not dados.colecao_valida(colecao):
            return jsonify(erro='coleção desconhecida'), 404
        if not dados.id_valido(doc_id):
            return jsonify(erro='identificador inválido'), 400
        corpo = request.get_json(silent=True)
        if not isinstance(corpo, dict):
            return jsonify(erro='envie um objeto JSON'), 400
        dados.salvar(colecao, doc_id, corpo)
        return jsonify(ok=True)

    @app.delete('/api/doc/<colecao>/<doc_id>')
    @exige_senha
    def apagar(colecao, doc_id):
        if not dados.colecao_valida(colecao):
            return jsonify(erro='coleção desconhecida'), 404
        if not dados.id_valido(doc_id):
            return jsonify(erro='identificador inválido'), 400
        dados.apagar(colecao, doc_id)
        return jsonify(ok=True)

    @app.get('/api/historico')
    @exige_senha
    def historico():
        return jsonify(dados.historico())

    return app
