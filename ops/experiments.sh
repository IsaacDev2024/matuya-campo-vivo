#!/bin/bash
# Usar en el servidor desde el directorio del proyecto.
set -euo pipefail
umask 077
root=${MATUYA_SNAPSHOT:-/var/backups/matuya/realismo}
image=${MATUYA_IMAGE:-matuya-lab}
script=${1:?baseline, trials o scenarios}
case "$script" in
    baseline|trials|scenarios) ;;
    *) exit 2 ;;
esac
shift
target=$(mktemp "./${script}.XXXXXXXX")
echo "Resultados en $target.jsonl" >&2
mv "$target" "$target.jsonl"
sudo docker image inspect "$image" --format '{{.Id}}' > "$target.image"
sudo docker run --rm --network none --no-healthcheck --read-only --tmpfs /tmp -v "$root:/snapshot:ro" -v "$PWD/ops:/ops:ro" -e PYTHONPATH=/app "$image" nice -n 10 python "/ops/$script.py" "$@" > "$target.jsonl"
