#!/bin/bash
# Una tanda por variante y semilla. Se puede reanudar sin repetir las tandas completas.
set -euo pipefail
umask 077
dest=${1:?Directorio de resultados}
mkdir -p "$dest"
source_dir=${MATUYA_SNAPSHOT:-/var/backups/matuya/realismo}
image=$(docker image inspect "${MATUYA_IMAGE:-matuya-lab}" --format '{{.Id}}')
{
    echo "$image"
    sha256sum "$source_dir/world.json" ops/trials.py ops/report.py
} > "$dest/manifest.new"
if [[ -f "$dest/manifest" ]]; then
    cmp "$dest/manifest" "$dest/manifest.new"
fi
mv "$dest/manifest.new" "$dest/manifest"
for seed in 381 382 383; do
    for mode in A B C; do
        result="$dest/$seed-$mode.jsonl"
        if [[ ! -s "$result" ]]; then
            docker run --rm --name matuya-abc-final --network none --no-healthcheck --read-only --tmpfs /tmp -v "$source_dir:/snapshot:ro" -v "$PWD/ops:/ops:ro" -e PYTHONPATH=/app "$image" nice -n 10 python /ops/trials.py "$mode" 7 "$seed" > "$result.part"
            test "$(wc -l < "$result.part")" -eq 8
            mv "$result.part" "$result"
        fi
    done
    cat "$dest"/38?-?.jsonl | python3 ops/report.py > "$dest/informe.tmp"
    mv "$dest/informe.tmp" "$dest/informe.csv"
done
