# -*- coding: utf-8 -*-
"""Ponto de entrada do serviço.

O gunicorn, dentro do contêiner, procura exatamente o objeto `app` deste
arquivo (`run:app`) — é o padrão usado nos outros sistemas do Grupo DOP.
Rodar `python run.py` serve apenas para testar na própria máquina.
"""

from painel import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8040, debug=True)
