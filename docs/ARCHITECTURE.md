# Arquitetura (alvo, com o estado atual marcado)
```
 LUX Dock/Topbar (GTK3)  LUX Launchpad / Control Center / Settings / Store / Monitor (GTK4)   [UI: pendente]
            \                         |                         /
             +------------------ lux_core (Python, sem GTK) ---+                              [implementado]
                 settings · apps · profiles · packages · monitor
                          |            |             |
                   JSON em ~/.config  xfconf     apt-get / flatpak (via pkexec)
                   /lux/settings.json (xfwm4)    NetworkManager, BlueZ, PipeWire (a integrar, Fase 5)
```
- **Comunicação:** os apps compartilham estado pelo `settings.json` (escrita atômica). Sinalização em tempo real (ex.: Settings→Dock) será por D-Bus ou inotify — **decisão pendente (Fase 3)**.
- **Privilégios:** nada roda como root; ações administrativas passam por `pkexec` com argv em lista (sem shell).
- **Lógica separada da UI:** tudo testável sem GTK fica em `lux_core`.
- **Dependências de runtime:** python3, python3-gi, gir1.2-gtk-3.0, gir1.2-gtk-4.0, xfconf, pkexec/polkitd, flatpak, picom.
- **Sem blur obrigatório:** o perfil PERFORMANCE desliga compositing (`xfwm4 /general/use_compositing=false`).
