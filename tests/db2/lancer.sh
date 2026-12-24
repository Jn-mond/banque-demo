#!/usr/bin/env bash
# Tests qui demandent Db2, avec GnuCOBOL, dans un conteneur jetable.
#
#   bash tests/db2/lancer.sh                       toutes les séries
#   bash tests/db2/lancer.sh test_base test_acces  celles-ci seulement
#
# Se lance depuis la racine du projet.
# Demande Docker et environ 10 Go. LICENSE=accept accepte la licence de Db2
# Community : lancer ce script, c'est l'accepter.
set -euo pipefail
[ -f tests/db2/series.sh ] || { echo "À lancer depuis la racine du projet"; exit 2; }

IMAGE=icr.io/db2_community/db2:12.1.4.0@sha256:19289ab623b452137de90506d5e91b77a393b442a0404b4d915b14d769c729f5
NOM=socle-db2-$$
TEMPORAIRE=$(mktemp -d)
nettoyer() {
  docker rm -fv "$NOM" "$NOM-outils" >/dev/null 2>&1 || true
  rm -rf "$TEMPORAIRE"
}
trap nettoyer EXIT

# Mots de passe tirés au sort, valables pour ce conteneur seulement.
hasard() { printf 'Aa1%s' "$(od -An -N12 -tx1 /dev/urandom | tr -d ' \n')"; }
(
  umask 077
  cat > "$TEMPORAIRE/env" <<FIN
LICENSE=accept
DB2INST1_PASSWORD=$(hasard)
SOC_MOT=$(hasard)
DBNAME=
ARCHIVE_LOGS=false
AUTOCONFIG=false
TO_CREATE_SAMPLEDB=false
FIN
)

docker run -d --name "$NOM" --privileged=true --env-file "$TEMPORAIRE/env" "$IMAGE" >/dev/null
rm "$TEMPORAIRE/env"
docker build -q -t socle-outils -f tests/db2/Dockerfile . >/dev/null
docker create --name "$NOM-outils" socle-outils true >/dev/null
docker exec "$NOM" mkdir -p /outils
docker export "$NOM-outils" | docker exec -i "$NOM" tar -xf - -C /outils
docker exec "$NOM" mkdir -p /outils/socle
tar --exclude=.git --exclude=build --exclude=__pycache__ -cf - . |
  docker exec -i "$NOM" tar -xf - --no-same-owner -C /outils/socle

echo "Attente de Db2"
pret=non
for _ in $(seq 100); do
  # Tout le journal est lu : avec grep -q, pipefail verrait un échec de docker logs.
  if docker logs "$NOM" 2>&1 | grep "Setup has completed" >/dev/null; then
    pret=oui
    break
  fi
  sleep 3
done
if [ "$pret" = non ]; then
  docker logs --tail 40 "$NOM"
  echo "Db2 n'a pas démarré en 5 minutes"
  exit 1
fi
docker exec "$NOM" bash /outils/socle/tests/db2/series.sh "$@"
