#!/bin/bash
# Acceso privado al laboratorio social remoto de Matuya desde macOS.
set -eu
host=${MATUYA_HOST:-ubuntu@141.148.183.105}
port=${MATUYA_LOCAL_PORT:-18772}
dir=$(mktemp -d)
cleanup() {
    ssh -S "$dir/socket" -O exit "$host" >/dev/null 2>&1 || true
    rmdir "$dir" || true
}
trap cleanup EXIT
ssh -M -S "$dir/socket" -fNT -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L "127.0.0.1:$port:127.0.0.1:8772" "$host"
curl --max-time 20 --silent --fail "http://127.0.0.1:$port/healthz" >/dev/null
open "http://127.0.0.1:$port/analisis.html"
echo 'Túnel SSH activo. Pulsa Intro para cerrar el acceso al laboratorio.'
read -r _
