# Outils de la série Db2 : GnuCOBOL et Python. L'image de Db2 n'a ni l'un ni
# l'autre. tests/db2/lancer.sh dépose ce système dans le conteneur de Db2.
FROM python:3.13-slim-bookworm@sha256:e7eb637a371cde6969075753238611dfda78dc9eeea4b5790708ebf4f1addee7

RUN apt-get update \
 && apt-get install -y --no-install-recommends gnucobol3 make \
 && rm -rf /var/lib/apt/lists/*

COPY requirements-dev.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements-dev.txt
