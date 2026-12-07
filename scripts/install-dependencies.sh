#!/usr/bin/env bash
# Instala as ferramentas necessárias para CONSTRUIR a ISO (host Debian/Ubuntu).
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log install-dependencies
parse_yes "$@"; need_root
command -v apt-get >/dev/null || die "este script requer apt (Debian/Ubuntu)"
PKGS="live-build debootstrap xorriso squashfs-tools grub-pc-bin grub-efi-amd64-bin mtools dosfstools qemu-system-x86 ovmf python3"
echo "Pacotes a instalar no sistema HOSPEDEIRO: $PKGS"
confirm "Instalar esses pacotes agora?"
apt-get update && apt-get install -y $PKGS
echo "OK. Versão do live-build: $(lb --version 2>/dev/null || echo desconhecida)"
