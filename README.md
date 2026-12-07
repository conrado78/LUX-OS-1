# LUX OS Aurora — FAST. LIGHT. BEAUTIFUL.
Distribuição baseada em Debian 13 (amd64) com XFCE, focada em baixo consumo de RAM e em rodar bem em máquina virtual.

**Versão atual: 0.1.0 "Foundation" (pré-alfa). Ainda não existe ISO nem interface gráfica própria.**

## Roteiro de versões
| Versão | Nome | Conteúdo | Estado |
|---|---|---|---|
| 0.1 | Foundation | estrutura, núcleo, scripts, config live-build | **em andamento** (código testado; build da ISO pendente) |
| 0.2 | Desktop | Dock, Topbar, Launchpad, Liquid Glass | não iniciado |
| 0.3 | Applications | Store, Settings, Monitor (UI), Control Center | não iniciado |
| 0.5 | Alpha | primeira ISO funcional para testes | não iniciado |
| 0.9 | Beta | instalador, compatibilidade, otimizações | não iniciado |
| 1.0 | Stable | versão estável e documentada | não iniciado |

## O que existe hoje (0.1)
| Módulo | Estado |
|---|---|
| `lux_core.settings` — persistência atômica, validação, sanitização | testado |
| `lux_core.apps` — descoberta .desktop, busca, categorias, nomes localizados, execução sem zumbis | testado |
| `lux_core.profiles` — comandos xfconf PERFORMANCE/GLASS | comandos testados; aplicação real requer XFCE (não testada) |
| `lux_core.packages` — backends APT/Flatpak | parsers testados; instalação real não testada |
| `lux_core.monitor` — RAM, CPU, disco, temperatura, processos | testado (fake /proc + sistema real) |
| `scripts/` (8 scripts, logs, confirmações) | sintaxe e caminhos de erro testados; build real não |
| `live-build/` (config Debian 13) | escrito, **nunca executado** |
Interfaces GTK (Dock, Launchpad, Control Center, Settings, Store, Monitor), temas, instalador e branding visual: **não implementados** (pastas `PENDING.md`).

## Requisitos
- Para construir: Debian/Ubuntu com root, internet e ~15 GB livres.
- Para executar a ISO: VM com 1 GB de RAM (mínimo provisório, ainda não medido), 2 vCPU, UEFI ou BIOS.

## Comandos
    sudo scripts/install-dependencies.sh
    sudo scripts/build-iso.sh
    scripts/test-iso.sh && scripts/test-vm.sh [--uefi] [--ram 1024]
    tests/run_all.sh          # testes que rodam offline

## Limitações conhecidas
- Wine roda muitos programas Windows, não todos. Proton depende de Vulkan; em VM sem GPU costuma ser inviável.
- Waydroid exige kernel com binder e normalmente não funciona em VM; só como instalação opcional.
- Blur exige compositor e aceleração; o sistema deve funcionar sem ele (perfil PERFORMANCE).
