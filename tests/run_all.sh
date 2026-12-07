#!/usr/bin/env bash
# Executa TODOS os testes que podem rodar sem internet/QEMU e informa o que foi pulado.
cd "$(dirname "$0")/.."; fail=0
echo "== Unitários"; python3 -m unittest discover -s tests/core 2>&1 | tail -3 | grep -q "^OK" && echo "OK" || { echo "FALHA"; fail=1; }
echo "== Sintaxe dos scripts"; for f in scripts/*.sh tests/run_all.sh live-build/auto/config; do bash -n "$f" || { echo "FALHA $f"; fail=1; }; done; echo "verificado"
echo "== Listas de pacotes: nomes sabidamente problemáticos"
grep -nE '^(policykit-1)$' live-build/config/package-lists/*.chroot && { echo "FALHA"; fail=1; } || echo "OK"
echo "== Identidade da ISO"; grep -q 'LUX-OS-Aurora-' scripts/lib.sh && echo "OK nome da ISO definido em lib.sh"
echo; echo "PULADOS (exigem ambiente com internet/QEMU/GTK): build da ISO, boot UEFI/BIOS, GUI, instalador, Store com APT/Flatpak reais."
exit $fail
