#!/usr/bin/env bash
# Gera iso/LUX-OS-Aurora-<versão>-amd64.iso via live-build (Debian 13). Requer root e internet.
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log build-iso
need_root; for c in lb debootstrap xorriso mksquashfs; do need_cmd "$c"; done
WORK="$ROOT/iso/work"; mkdir -p "$WORK"
[ -z "$(ls -A "$WORK" 2>/dev/null)" ] || echo "Aviso: $WORK já tem conteúdo; use scripts/clean-build.sh para build limpo."

echo "[1/5] Testes unitários (não constrói se falharem)"
python3 -m unittest discover -s "$ROOT/tests/core" >/dev/null 2>&1 || die "testes unitários falharam"

echo "[2/5] Preparando árvore live-build"
rm -rf "$WORK/config" "$WORK/auto"; cp -r "$ROOT/live-build/config" "$ROOT/live-build/auto" "$WORK/"
DIST="$WORK/config/includes.chroot/usr/lib/python3/dist-packages"; mkdir -p "$DIST"
cp -r "$ROOT/applications/lux-core/lux_core" "$DIST/"
find "$DIST" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true

echo "[3/5] lb config"; cd "$WORK"; ./auto/config
echo "[4/5] lb build (demorado; baixa pacotes da internet)"; lb build
echo "[5/5] Finalizando"
SRC="$(ls "$WORK"/*.iso 2>/dev/null | head -1)"; [ -n "$SRC" ] || die "o live-build não produziu nenhuma ISO"
mv "$SRC" "$ROOT/iso/$ISO_NAME"; (cd "$ROOT/iso" && sha256sum "$ISO_NAME" > "$ISO_NAME.sha256")
ls -lh "$ROOT/iso/$ISO_NAME"; echo "Próximo: scripts/test-iso.sh && scripts/test-vm.sh"
