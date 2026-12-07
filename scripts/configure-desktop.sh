#!/usr/bin/env bash
# Gera o settings.json padrão em um diretório-alvo (ex.: skel da imagem). Não toca em ~ do usuário.
# Uso: configure-desktop.sh [DIR_DESTINO]  (padrão: live-build/config/includes.chroot/etc/skel/.config/lux)
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log configure-desktop
DEST="${1:-$ROOT/live-build/config/includes.chroot/etc/skel/.config/lux}"; mkdir -p "$DEST"
PYTHONPATH="$ROOT/applications/lux-core" python3 -c "
import sys; from lux_core import settings
settings.save(settings.load('/nonexistent'), sys.argv[1]); print('gravado', sys.argv[1])" "$DEST/settings.json"
