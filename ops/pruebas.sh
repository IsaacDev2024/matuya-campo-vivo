#!/usr/bin/env bash
# Ejecutar en un servidor de pruebas con Docker.
set -euo pipefail
cd "$(dirname "$0")/.."
image=${MATUYA_IMAGE:-matuya-pruebas}
# Todas las pruebas de la raíz, sin lista fija que se desactualice.
tests=$(ls test_*.py | sed 's/\.py$//')
docker build -t "$image" .
docker run --rm --network none --no-healthcheck --read-only --tmpfs /tmp \
  -v "$PWD":/tests:ro -e PYTHONPATH=/app:/tests "$image" python -m unittest -v $tests
