# -*- coding: utf-8 -*-
"""Gera painel/static/index.html a partir de fonte/painel.html.

Por que existem dois arquivos:

  fonte/painel.html        é a FONTE ÚNICA. É o mesmo arquivo publicado como
                           artefato no Claude, por isso não tem <html>, <head>
                           nem <body> — lá o Claude coloca essa moldura.
  painel/static/index.html é o que o contêiner serve. É a fonte acima com a
                           moldura HTML completa, para funcionar em qualquer
                           navegador, fora do Claude.

Toda alteração no painel é feita em fonte/painel.html. Depois rode:

    python ferramentas/gerar_static.py

e faça o commit dos dois arquivos.
"""

import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, 'fonte', 'painel.html')
DESTINO = os.path.join(RAIZ, 'painel', 'static', 'index.html')

# Mesma base mínima que o visualizador de artefatos aplica, para a página
# ficar idêntica dentro e fora do Claude.
BASE = '''<style>
:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);
      padding-bottom:env(safe-area-inset-bottom,0px)}
body{margin:0;font:14px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
img{max-width:100%}
[hidden]{display:none!important}
</style>'''


def main():
    with open(FONTE, encoding='utf-8') as f:
        fonte = f.read()

    achado = re.search(r'<title>(.*?)</title>', fonte, re.S)
    titulo = achado.group(1).strip() if achado else 'Painel Grupo DOP'
    corpo = re.sub(r'<title>.*?</title>', '', fonte, count=1, flags=re.S).lstrip()

    pagina = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{titulo}</title>
{BASE}
</head>
<body>
{corpo}
</body>
</html>
'''

    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    with open(DESTINO, 'w', encoding='utf-8') as f:
        f.write(pagina)

    print(f'gerado: {DESTINO} ({len(pagina) / 1024:.0f} KB) — título "{titulo}"')


if __name__ == '__main__':
    main()
