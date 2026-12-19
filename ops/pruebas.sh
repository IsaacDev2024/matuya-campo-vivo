#!/usr/bin/env bash
# Ejecutar en un servidor de pruebas con Docker.
set -euo pipefail
cd "$(dirname "$0")/.."
image=${MATUYA_IMAGE:-matuya-pruebas}
docker build -t "$image" .
docker run --rm --network none --no-healthcheck --read-only --tmpfs /tmp \
  -v "$PWD":/tests:ro -e PYTHONPATH=/app:/tests "$image" python -m unittest -v \
  test_pasos test_bonds test_humans test_lifecourse test_audit test_dynamics test_realism \
  test_metrics test_live test_community test_estates test_trade test_population test_regions \
  test_society test_aprendizaje test_ebdi test_incertidumbre test_municipal test_estudio test_observa_metas test_obras test_agenda test_vivienda test_circuito test_memoria15 test_empresas test_rutas test_movilidad test_transito test_ritmos test_pueblo test_replay test_vecinos test_emergencia \
  test_auxilio test_gobierno test_red test_rescate test_visor
