#!/usr/bin/env bash
# Aplica o perfil LUX GLASS na sessão atual (requer xfconf-query/XFCE rodando) e salva a escolha.
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log configure-glass
need_cmd xfconf-query "Rode dentro de uma sessão XFCE."
PYTHONPATH="$ROOT/applications/lux-core" python3 -c "
from lux_core import profiles, settings
profiles.apply('glass'); s = settings.load(); settings.set_value(s,'profile','glass'); settings.save(s); print('perfil glass aplicado')"
