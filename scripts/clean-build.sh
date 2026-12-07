#!/usr/bin/env bash
# Remove SOMENTE iso/work (artefatos de build). Nunca toca em código-fonte. Pede confirmação.
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log clean-build; parse_yes "$@"
WORK="$ROOT/iso/work"; [ -d "$WORK" ] || { echo "Nada a limpar."; exit 0; }
case "$WORK" in "$ROOT"/iso/work) ;; *) die "caminho inesperado: $WORK";; esac
du -sh "$WORK"; confirm "Apagar $WORK ?"
if command -v lb >/dev/null && [ "$(id -u)" -eq 0 ]; then (cd "$WORK" && lb clean --purge) || true; fi
rm -rf --one-file-system "$WORK"; echo "Removido."
