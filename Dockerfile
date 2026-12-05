# Padrão do Grupo DOP: python:3.11-slim, código em /code, gunicorn servindo run:app.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PAINEL_DADOS=/code/data

WORKDIR /code

COPY requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir -r /code/requirements.txt

COPY . /code

RUN mkdir -p /code/data

# A porta interna deste sistema é a 8040. Ela precisa ser a mesma do rótulo
# loadbalancer.server.port no docker-compose.yml, senão o Traefik não acha o serviço.
EXPOSE 8040

# Um único worker, com 4 threads. O painel guarda os dados em um arquivo JSON
# dentro do volume; com dois workers (dois processos) duas gravações
# simultâneas poderiam se sobrescrever. Com um worker e threads, a trava do
# código resolve isso. O volume de acesso deste painel é pequeno e um worker
# dá conta com sobra.
CMD ["gunicorn", "--bind", "0.0.0.0:8040", "--timeout", "600", \
     "--workers", "1", "--threads", "4", "run:app"]
