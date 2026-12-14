#!/bin/bash
# Force brute SSH depuis un AUTRE conteneur (adresse source differente de 127.0.0.1),
# pour que Wazuh puisse correler les echecs et declencher la regle 5763.
# A lancer depuis la racine du depot, stack Wazuh demarree :  bash scripts/simulate_bruteforce.sh
set -u

NET=$(docker inspect ubuntu-agent -f '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}' | awk '{print $1}')
if [ -z "$NET" ]; then echo "Conteneur ubuntu-agent introuvable : lance d'abord docker compose up -d"; exit 1; fi

echo "[1] Force brute SSH depuis un conteneur attaquant (reseau $NET)..."
docker run --rm --network "$NET" alpine sh -c '
  apk add -q --no-cache openssh-client sshpass >/dev/null 2>&1
  for i in $(seq 1 15); do
    sshpass -p "Wrong$i" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=3 \
      -o PreferredAuthentications=password -o PubkeyAuthentication=no \
      root@ubuntu-agent true 2>/dev/null || true
    sleep 1
  done
  echo "15 tentatives envoyees depuis $(hostname -i)"
'

echo "[2] Attente de l'analyse par le manager (20 s)..."
sleep 20

echo "[3] Alertes trouvees dans le manager :"
N5763=0
for id in 5760 5503 5763; do
  n=$(docker compose exec -T wazuh.manager grep -c "\"id\":\"$id\"" /var/ossec/logs/alerts/alerts.json 2>/dev/null | tail -n 1)
  n=${n:-0}
  echo "  regle $id : $n alerte(s)"
  [ "$id" = "5763" ] && N5763=$n
done
if [ "$N5763" -gt 0 ] 2>/dev/null; then
  echo "OK : la regle 5763 (force brute, niveau 10) s'est declenchee."
else
  echo "ECHEC : aucune alerte 5763. Regarde /var/log/auth.log dans ubuntu-agent et le dashboard (Threat Hunting)."
  exit 1
fi
