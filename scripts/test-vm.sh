#!/usr/bin/env bash
# Inicia a ISO no QEMU. Opções: --uefi  --ram MB (padrão 1024)  [caminho.iso]
set -Eeuo pipefail; source "$(dirname "$0")/lib.sh"; init_log test-vm
UEFI=0; RAM=1024; ISO="$ROOT/iso/$ISO_NAME"
while [ $# -gt 0 ]; do case "$1" in --uefi) UEFI=1;; --ram) RAM="$2"; shift;; *) ISO="$1";; esac; shift; done
[ -f "$ISO" ] || die "ISO não encontrada: $ISO"; need_cmd qemu-system-x86_64
ARGS=(-m "$RAM" -smp 2 -cdrom "$ISO" -boot d -vga virtio -display gtk)
[ -w /dev/kvm ] && ARGS+=(-enable-kvm -cpu host) || echo "Aviso: sem KVM; a VM ficará lenta."
if [ "$UEFI" -eq 1 ]; then
  FW=""; for f in /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd /usr/share/ovmf/OVMF.fd; do [ -f "$f" ] && FW="$f" && break; done
  [ -n "$FW" ] || die "firmware OVMF não encontrado (pacote ovmf)"; ARGS+=(-bios "$FW")
fi
echo "Executando: qemu-system-x86_64 ${ARGS[*]}"; exec qemu-system-x86_64 "${ARGS[@]}"
