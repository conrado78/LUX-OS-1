# DEVLOG — LUX OS Aurora

## 2026-12-07 — Aurora 0.1 "Foundation" (Fases 0 e 1 parcial)
**Ambiente:** Ubuntu 24.04, 1 CPU, 4 GB, sem rede, root. Sem debootstrap/live-build/xorriso/QEMU/GTK/xfconf.
**Backup:** `backups/lux-os-pre-aurora-*.tar.gz` (estado anterior à reorganização).

### Auditoria — problemas encontrados e corrigidos
1. `apps.launch()` deixava processos zumbis → thread recolhe o filho. Teste: `test_launch_real_process_is_reaped`.
2. `Exec` malformado quebrava a listagem → app é ignorado. Teste: `test_malformed_exec_is_skipped`.
3. Nomes não localizados → `Name[pt_BR]`/`Name[pt]`. Teste: `test_localized_name`.
4. Settings sem validação nem seções novas → `set_value`, `sanitize`, seções animations/energy/icons/startup. Testes de validação.
5. `policykit-1` na lista de pacotes → `pkexec` + `polkitd` **[VERIFICAR no primeiro build]**.
6. Estrutura antiga → migrada para o layout Aurora (`build/`→`live-build/`, testes em `tests/core`), nada removido além de diretórios vazios.

### Decisões de arquitetura
- **Dock e Topbar em GTK3**; Settings, Store, Monitor, Launchpad e Control Center em **GTK4**. Motivo: o GTK4 removeu a API de tipo de janela/hints no X11 necessária para dock e reserva de espaço. [Hipótese de projeto: confirmar na Fase 3.]
- Terminal: `xfce4-terminal` em vez de Kitty (Kitty exige GPU/OpenGL, ruim em VM).
- Calamares como instalador; fica numa lista de pacotes separada por ser pesado.

### Testes executados (reais)
- 23 testes unitários: **aprovados** (`tests/run_all.sh`).
- Scripts: sintaxe OK; recusa sem confirmação (install-dependencies, clean-build) OK; falha clara sem dependências (build-iso, test-iso, configure-glass) OK; configure-desktop gerou settings.json OK.

### NÃO executado / pendente
Build da ISO, boot BIOS/UEFI, GUI, instalador, APT/Flatpak reais, aplicação dos perfis no XFCE.
Itens marcados [VERIFICAR] em `live-build/config/package-lists/`: nomes `calamares*`, `pkexec`, `polkitd`, `atril`, `ristretto`, e a opção `--debian-installer none` do live-build.

### Metas (NÃO são resultados medidos)
Definir após o 1º boot em VM: RAM em repouso no perfil PERFORMANCE e tempo de boot. Hoje não há medição.

### Próximos passos
1. Rodar `build-iso.sh` em host com internet e corrigir erros (Aurora 0.1 fecha com ISO que boota).
2. Aurora 0.2: tema GTK + Dock/Topbar (GTK3) + Launchpad.
