# Funções comuns. Uso: source "$(dirname "$0")/lib.sh"; init_log nome-do-script
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(cat "$ROOT/VERSION")"
ISO_NAME="LUX-OS-Aurora-${VERSION}-amd64.iso"
ASSUME_YES=0

init_log() {
  mkdir -p "$ROOT/logs"
  LOG="$ROOT/logs/$1-$(date +%Y%m%d-%H%M%S).log"
  exec > >(tee -a "$LOG") 2>&1
  echo "== $1 | LUX OS $VERSION | $(date -Is) | log: $LOG"
}
die()      { echo "ERRO: $*" >&2; exit 1; }
need_cmd() { command -v "$1" >/dev/null 2>&1 || die "comando '$1' não encontrado. ${2:-Rode scripts/install-dependencies.sh}"; }
need_root(){ [ "$(id -u)" -eq 0 ] || die "execute como root: sudo $0 $*"; }
parse_yes(){ for a in "$@"; do [ "$a" = "--yes" ] && ASSUME_YES=1; done; }
confirm() {  # confirm "mensagem" -> só continua com 's' digitado ou --yes
  [ "$ASSUME_YES" -eq 1 ] && return 0
  [ -t 0 ] || die "ação destrutiva requer confirmação interativa (ou --yes): $1"
  read -r -p "$1 [s/N] " r; [ "$r" = "s" ] || [ "$r" = "S" ] || die "cancelado pelo usuário"
}
trap 'echo "ERRO na linha $LINENO (código $?). Veja o log: ${LOG:-<sem log>}" >&2' ERR
