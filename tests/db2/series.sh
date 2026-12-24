#!/usr/bin/env bash
# Lancé par lancer.sh, dans le conteneur de Db2. Les tests tournent dans
# /outils (GnuCOBOL, Python), avec l'instance et les dossiers de Db2.
set -euo pipefail
O=/outils
INSTANCE=$(getent passwd db2inst1 | cut -d: -f6)

for d in /opt/ibm /database /proc /dev /sys /run /var/db2 /home; do
  mkdir -p "$O$d"
  mount --rbind "$d" "$O$d"
done
useradd -M socexe
echo "socexe:$SOC_MOT" | chpasswd
cp /etc/passwd /etc/group /etc/shadow /etc/services /etc/hosts /etc/hostname "$O/etc/"
chmod 1777 "$O/tmp"
# Bibliothèques du système de Db2 qui manquent dans celui des outils.
mkdir -p "$O/bibliotheques"
for b in libaio.so.1 libnuma.so.1 libcrypt.so.1 libpam.so.0 libaudit.so.1 libcap-ng.so.0 libeconf.so.0; do
  cp -L "/lib64/$b" "$O/bibliotheques/"
done
cat > "$O/tmp/serie.sh" <<FIN
export HOME=$INSTANCE
. $INSTANCE/sqllib/db2profile
export LD_LIBRARY_PATH=\$LD_LIBRARY_PATH:/bibliotheques PATH=/usr/local/bin:\$PATH
export SOC_DB2=1 SOC_COMPTE=socexe PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
cd "\$1"
shift
exec "\$@"
FIN
dans() { chroot --userspec=db2inst1:db2iadm1 "$O" /bin/bash /tmp/serie.sh "$@"; }

chown -R db2inst1 "$O/socle"
dans /socle make -s all

# L'une après l'autre : plusieurs tests mesurent une durée ou l'attente d'un
# verrou, et des séries simultanées les fausseraient.
if [ $# -eq 0 ]; then
  set -- test_base test_acces test_pgsocact test_pgsocfer test_simultaneite test_soixante_journees
fi
echec=0
for serie in "$@"; do
  etat=REUSSI
  dans /socle python3 -m pytest -v -ra -p no:cacheprovider --durations=3 "tests/python/$serie.py" \
    > /tmp/serie.txt 2>&1 || etat=ECHEC
  # Un test sauté n'est pas un test réussi.
  bilan=$(tail -n 1 /tmp/serie.txt)
  if ! grep -q " passed" <<< "$bilan" || grep -q "skipped" <<< "$bilan"; then etat=ECHEC; fi
  echo "$etat : $serie : $bilan"
  if [ "$etat" = ECHEC ]; then
    echec=1
    cat /tmp/serie.txt
  fi
done
exit "$echec"
