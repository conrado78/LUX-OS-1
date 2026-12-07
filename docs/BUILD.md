# Como construir
1. Host Debian/Ubuntu, root, internet, ~15 GB livres.
2. `sudo scripts/install-dependencies.sh` (pede confirmação; instala live-build, debootstrap, xorriso, qemu, ovmf...).
3. `sudo scripts/build-iso.sh` — roda os testes, monta a árvore, executa `lb config` + `lb build`, gera `iso/LUX-OS-Aurora-<versão>-amd64.iso` e `.sha256`. Log em `logs/`.
4. `scripts/test-iso.sh` — confere tamanho, checksum, entradas BIOS/UEFI e squashfs.
5. `scripts/test-vm.sh [--uefi] [--ram 1024]` — boot no QEMU (KVM se disponível).
6. `sudo scripts/clean-build.sh` — apaga só `iso/work` (pede confirmação).

## Solução de problemas
- *Pacote não encontrado no build:* confira a lista `live-build/config/package-lists/` (itens [VERIFICAR] em DEVLOG.md) e envie `iso/work/` log.
- *Opção desconhecida no `lb config`:* a versão do live-build difere; cheque `lb config --help`.
- *VM lenta:* sem KVM o QEMU é muito lento; use VirtualBox/VMware/KVM e o perfil PERFORMANCE.
- *Sem sensores de temperatura na VM:* normal; o Monitor mostra "indisponível".
