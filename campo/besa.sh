#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source jdk.sh
base=${BESA_HOME:-../.deps}
if [[ ! -f "$base/bin/besa.jar" ]]; then
    echo "Ejecuta bash campo/install.sh desde la raíz antes de iniciar BESA." >&2
    exit 1
fi
cp=".:$base/bin/besa.jar:$base/lib/*:build"
if [[ "${CAMPO_PRECOMPILED:-0}" != 1 ]]; then
    mkdir -p build
    javac -encoding UTF-8 -cp "$cp" -d build "${1:-Campo}.java"
fi
exec java -cp "$cp" "${1:-Campo}"
