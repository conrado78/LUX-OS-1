#!/usr/bin/env bash
# Verifica a ISO: existência, checksum, nome, boot BIOS (El Torito) e UEFI (EFI). NÃO substitui teste em VM.
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log test-iso
ISO="${1:-$ROOT/iso/$ISO_NAME}"; fail=0
[ -f "$ISO" ] || die "ISO não encontrada: $ISO (rode scripts/build-iso.sh)"
need_cmd xorriso; need_cmd sha256sum
SIZE=$(stat -c %s "$ISO"); [ "$SIZE" -gt $((200*1024*1024)) ] && echo "OK  tamanho $((SIZE/1048576)) MiB" || { echo "FALHA tamanho suspeito ($SIZE bytes): ISO vazia/incompleta?"; fail=1; }
[ -f "$ISO.sha256" ] && (cd "$(dirname "$ISO")" && sha256sum -c "$(basename "$ISO").sha256") || { echo "FALHA checksum ausente/inválido"; fail=1; }
[ "$(basename "$ISO")" = "$ISO_NAME" ] && echo "OK  nome $ISO_NAME" || echo "AVISO nome difere de $ISO_NAME"
REPORT="$(xorriso -indev "$ISO" -report_el_torito plain 2>&1 || true)"
echo "$REPORT" | grep -qi "BIOS" && echo "OK  entrada de boot BIOS" || { echo "FALHA sem boot BIOS"; fail=1; }
echo "$REPORT" | grep -qi "UEFI" && echo "OK  entrada de boot UEFI" || { echo "FALHA sem boot UEFI"; fail=1; }
xorriso -indev "$ISO" -find /live -name 'filesystem.squashfs' 2>/dev/null | grep -q squashfs && echo "OK  /live/filesystem.squashfs" || { echo "FALHA squashfs ausente"; fail=1; }
exit $fail
