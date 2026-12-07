#!/usr/bin/env bash
# Aplica o perfil LUX PERFORMANCE na sessão atual (requer xfconf-query/XFCE rodando) e salva a escolha.
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log configure-performance
need_cmd xfconf-query "Rode dentro de uma sessão XFCE."
PYTHONPATH="$ROOT/applications/lux-core" python3 -c "
from lux_core import profiles, settings
profiles.apply('performance'); s = settings.load(); settings.set_value(s,'profile','performance'); settings.save(s); print('perfil performance aplicado')"
