#!/usr/bin/env bash
# Nettoyage sûr du stockage (macOS / Linux).
# Sans argument : simulation (rien n'est supprimé). Avec --appliquer : suppression.
set -u

APPLIQUER=0
[ "${1:-}" = "--appliquer" ] && APPLIQUER=1

OS="$(uname -s)"
TOTAL_KO=0

taille_ko() { du -sk "$1" 2>/dev/null | awk '{print $1}'; }
humain() { awk -v k="$1" 'BEGIN{ if(k>1048576) printf "%.1f Go",k/1048576; else if(k>1024) printf "%.0f Mo",k/1024; else printf "%d Ko",k }'; }

# Vide le CONTENU d'un dossier (le dossier lui-même est conservé).
vider() {
  local libelle="$1" dossier="$2"
  [ -d "$dossier" ] || return 0
  local ko; ko="$(taille_ko "$dossier")"; ko="${ko:-0}"
  [ "$ko" -gt 0 ] || return 0
  TOTAL_KO=$((TOTAL_KO + ko))
  printf "  %-38s %10s\n" "$libelle" "$(humain "$ko")"
  if [ "$APPLIQUER" -eq 1 ]; then
    find "$dossier" -mindepth 1 -maxdepth 1 -exec rm -rf {} + 2>/dev/null
  fi
}

# Lance une commande de nettoyage d'outil si l'outil existe.
outil() {
  local libelle="$1" cmd="$2"; shift 2
  command -v "$cmd" >/dev/null 2>&1 || return 0
  if [ "$APPLIQUER" -eq 1 ]; then
    echo "  $libelle..."; "$@" >/dev/null 2>&1
  else
    echo "  $libelle (sera exécuté)"
  fi
}

echo "== Nettoyage du stockage ($OS) — mode: $([ $APPLIQUER -eq 1 ] && echo SUPPRESSION || echo SIMULATION) =="
echo "Espace libre avant :"; df -h "$HOME" | tail -1
echo

if [ "$OS" = "Darwin" ]; then
  L="$HOME/Library"
  echo "Caches & fichiers jetables :"
  vider "Caches des applications"       "$L/Caches"
  vider "Logs utilisateur"              "$L/Logs"
  vider "Corbeille"                     "$HOME/.Trash"
  vider "Adobe Media Cache Files"       "$L/Application Support/Adobe/Common/Media Cache Files"
  vider "Adobe Media Cache"             "$L/Application Support/Adobe/Common/Media Cache"
  vider "Adobe Peak Files"              "$L/Application Support/Adobe/Common/Peak Files"
  vider "Xcode DerivedData"             "$L/Developer/Xcode/DerivedData"
  vider "Xcode iOS DeviceSupport"       "$L/Developer/Xcode/iOS DeviceSupport"
  vider "CoreSimulator Caches"          "$L/Developer/CoreSimulator/Caches"
  vider "Cache Gradle"                  "$HOME/.gradle/caches"
  vider "Cache npm"                     "$HOME/.npm/_cacache"
  vider "Cache pnpm"                    "$L/pnpm/store"
else
  echo "Caches & fichiers jetables :"
  vider "Caches utilisateur (~/.cache)" "$HOME/.cache"
  vider "Corbeille"                     "$HOME/.local/share/Trash"
  vider "Miniatures"                    "$HOME/.thumbnails"
  vider "Cache Gradle"                  "$HOME/.gradle/caches"
  vider "Cache npm"                     "$HOME/.npm/_cacache"
fi

echo
echo "Outils de développement :"
outil "brew cleanup"          brew  brew cleanup -s --prune=all
outil "pip cache purge"       pip3  pip3 cache purge
outil "yarn cache clean"      yarn  yarn cache clean
outil "pnpm store prune"      pnpm  pnpm store prune
[ "$OS" = "Darwin" ] && outil "Simulateurs iOS indisponibles" xcrun xcrun simctl delete unavailable

echo
echo "Total estimé récupérable (hors outils) : $(humain "$TOTAL_KO")"

DL="$HOME/Downloads"; [ -d "$HOME/Téléchargements" ] && DL="$HOME/Téléchargements"
if [ -d "$DL" ]; then
  echo
  echo "Plus gros fichiers de $DL (NON supprimés, à trier à la main) :"
  find "$DL" -type f -size +20M -exec du -h {} + 2>/dev/null | sort -rh | head -15
fi

echo
echo "Options avancées (à demander à l'utilisateur, non exécutées) :"
if [ "$OS" = "Darwin" ]; then
  echo "  - docker system prune -a      (supprime images/conteneurs inutilisés)"
  echo "  - Snapshots Time Machine locaux : tmutil listlocalsnapshots /"
else
  echo "  - sudo apt clean / sudo dnf clean all"
  echo "  - sudo journalctl --vacuum-time=7d"
  echo "  - docker system prune -a"
fi

if [ "$APPLIQUER" -eq 1 ]; then
  echo; echo "Espace libre après :"; df -h "$HOME" | tail -1
else
  echo; echo ">> Simulation terminée. Relancer avec --appliquer pour supprimer."
fi
