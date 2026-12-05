# Acompanhamento Francisco Beltrão

Painel de rotina e resultado da unidade de Francisco Beltrão — AmorSaúde ·
Grupo DOP. A supervisão lança o dia, marca a rotina, registra o plano de ação;
a Assessoria de Performance acompanha a execução e a evolução mês a mês.

O painel roda em contêiner próprio na VPS da DOP, atrás do Traefik, no mesmo
padrão dos outros sistemas (Cofre, Tesouraria, Simulador, Handoff).

---

## 1. O que tem dentro

| Arquivo | Para que serve |
|---|---|
| `fonte/painel.html` | **A fonte única do painel.** Todo o visual e toda a conta estão aqui. É o mesmo arquivo publicado como artefato no Claude. |
| `ferramentas/gerar_static.py` | Gera a página servida pelo contêiner a partir da fonte acima. |
| `painel/static/index.html` | O resultado do script acima. Não edite este arquivo à mão. |
| `painel/__init__.py` | O backend: serve a página e expõe a API que salva os dados. |
| `painel/dados.py` | Onde os dados são guardados e o histórico de alterações é registrado. |
| `run.py` | Ponto de entrada que o gunicorn procura (`run:app`). |
| `semente.json` | Dados iniciais (metas de dezembro e os dias já lançados), usados só enquanto o volume estiver vazio. |
| `Dockerfile` | Imagem: `python:3.11-slim`, código em `/code`, gunicorn na porta interna **8040**. |
| `docker-compose.yml` | Rótulos do Traefik, rede `root_default`, volume `beltrao_data`. |
| `.env.example` | Variáveis opcionais (senha de acesso). |
| `docs/MANUAL_DO_PAINEL.md` | Manual de uso, para a supervisão e a coordenação. |

---

## 2. Confira duas linhas antes de subir

Só duas informações são específicas deste projeto. Estão marcadas com
comentário no `docker-compose.yml`:

1. **O domínio.** Está como `beltrao.grupodop.com`, em quatro rótulos. Se for
   outro, troque nos quatro.
2. **A porta interna: 8040.** Está no `Dockerfile` (`EXPOSE` e o `--bind` do
   gunicorn) e no rótulo `loadbalancer.server.port`. Os três precisam ser o
   mesmo número, e esse número não pode colidir com os sistemas que já rodam
   na VPS (Cofre 6010, Tesouraria 2003, Simulador 3500, Handoff 8030).

O DNS do domínio escolhido precisa apontar para o IP da VPS (`72.60.3.78`)
**antes** de subir — o Traefik só consegue emitir o certificado depois que o
domínio já resolve para o servidor.

---

## 3. Subir o código no GitHub da DOP

> **Nunca use a conta `equipe-dop` para commit ou push.** Use a sua conta
> pessoal, adicionada como colaboradora do repositório. Isso é o que mantém o
> histórico mostrando quem fez cada alteração.

```bash
# dentro da pasta do projeto
git init
git add .
git commit -m "Painel de acompanhamento de Francisco Beltrão"
git branch -M main
git remote add origin https://github.com/<organizacao-dop>/acompanhamento-beltrao.git
git push -u origin main
```

---

## 4. Implantar na Hostinger

No painel da Hostinger, Gerenciador Docker:

1. Copie o link do repositório no GitHub.
2. Cole no Gerenciador Docker.
3. **Confira o nome do projeto** — ele vem automaticamente do nome do
   repositório e não pode repetir um projeto que já existe no servidor.
4. Clique em implantar.

A rede `root_default` já existe no servidor; o compose apenas se conecta a ela
(`external: true`). O Traefik cuida da rota e do certificado — por isso o
compose não publica nenhuma porta.

Para conferir se subiu, sem depender do domínio:

```bash
ssh root@72.60.3.78
docker ps | grep beltrao
docker logs -f acompanhamento-beltrao
```

---

## 5. Atualizar depois

**O push no GitHub não publica sozinho.** A imagem precisa ser refeita na VPS:

1. Faça a alteração em `fonte/painel.html`.
2. Rode `python ferramentas/gerar_static.py`.
3. `git add .` · `git commit` · `git push` (com a sua conta).
4. Na VPS, apague a imagem antiga e refaça o compose, como no passo a passo do
   handoff ("Deploy / atualizar um sistema").

O volume `beltrao_data` **não** é apagado nesse processo: os lançamentos, o
plano de ação e o histórico continuam lá.

---

## 6. Onde ficam os dados

Dentro do volume `beltrao_data`, montado em `/code/data`:

- `painel.json` — o estado atual do painel (metas, dias, checklist, ações,
  qualitativos, avaliações).
- `historico.jsonl` — uma linha por alteração, com data e hora em UTC. Esse
  arquivo **só cresce**, nunca é reescrito. É ele que permite reconstruir
  depois o que foi registrado, quando, e o que mudou.

Backup (rode de tempos em tempos, ou antes de uma atualização grande):

```bash
docker cp acompanhamento-beltrao:/code/data ./backup-beltrao-$(date +%F)
```

---

## 7. Senha de acesso (opcional)

Por padrão o painel abre para quem tiver o link. Para pedir usuário e senha,
descomente as duas linhas `PAINEL_USUARIO` e `PAINEL_SENHA` no
`docker-compose.yml` e refaça o compose. O navegador passa a pedir as
credenciais na primeira vez.

---

## 8. Rodar na própria máquina, para testar

```bash
pip install -r requirements.txt
python ferramentas/gerar_static.py
PAINEL_DADOS=./data python run.py
# abre em http://127.0.0.1:8040
```

---

## 9. Como o painel decide onde salvar

A mesma `fonte/painel.html` funciona em dois lugares, sem versões diferentes:

1. Se encontrar a API (`/api/estado`), salva no servidor — é o caso do
   contêiner. O rodapé mostra "Dados no servidor do Grupo DOP".
2. Se não encontrar, tenta o banco do artefato do Claude.
3. Se nenhum dos dois existir, salva no próprio navegador, só para não perder
   o que foi digitado.

Em qualquer um dos três, o que foi digitado também fica espelhado no
navegador, como rede de segurança.

---

Assessoria de Performance · Grupo DOP
