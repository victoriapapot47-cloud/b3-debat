---
name: nettoyage-stockage
description: Libère de l'espace disque sur l'ordinateur de l'utilisateur (macOS, Linux ou Windows) en supprimant uniquement ce qui se régénère tout seul ou ne sert plus — caches d'applications et de navigateurs, fichiers temporaires, logs, corbeille, caches de développement (npm, pip, Homebrew, Xcode…), caches média Adobe. Utiliser quand l'utilisateur demande de « vider le stockage », « nettoyer l'ordi », « libérer de la place », « vider les caches », « disque plein ».
---

# Nettoyage du stockage

Objectif : récupérer un maximum d'espace **sans jamais toucher aux données personnelles**.
Tout ce qui est supprimé ici est soit régénéré automatiquement par les applications, soit
déjà jeté (corbeille, fichiers temporaires).

## Règles absolues

1. **Jamais** supprimer : Documents, Bureau, Images, Vidéos, Musique, projets, fichiers
   de configuration (`~/.config`, `Application Support` hors caches listés), trousseaux,
   mots de passe, bases de données de messagerie, photothèque, sauvegardes.
2. Le dossier **Téléchargements** n'est jamais vidé automatiquement : on liste seulement
   les plus gros fichiers et on laisse l'utilisateur choisir.
3. Toujours faire une **analyse à blanc d'abord**, montrer le gain estimé, puis demander
   confirmation avant de supprimer.
4. Les actions qui demandent `sudo` / administrateur (caches système, `apt clean`,
   journaux système) sont proposées séparément et seulement avec accord explicite.
5. Docker (`docker system prune`) et les simulateurs iOS supprimés peuvent faire perdre
   des images ou des appareils : à proposer, jamais à lancer sans demander.
6. Conseiller de **fermer les applications** (navigateurs, Adobe, Slack, Spotify…) avant
   le nettoyage : un cache utilisé par une appli ouverte peut ne pas se vider.

## Déroulé

1. Détecter le système (`uname -s`, ou présence de PowerShell sous Windows).
2. Mesurer l'espace libre avant (`df -h ~` ou `Get-PSDrive C`).
3. Lancer l'analyse à blanc :
   - macOS / Linux : `bash scripts/nettoyer.sh` (sans argument = simulation)
   - Windows : `powershell -ExecutionPolicy Bypass -File scripts/nettoyer.ps1`
4. Présenter le tableau des catégories et des tailles, plus le top 15 des plus gros
   fichiers de Téléchargements (à titre informatif).
5. Après confirmation de l'utilisateur, relancer avec suppression :
   - macOS / Linux : `bash scripts/nettoyer.sh --appliquer`
   - Windows : `powershell -ExecutionPolicy Bypass -File scripts/nettoyer.ps1 -Appliquer`
6. Proposer ensuite, une par une, les options avancées (sudo, Docker, simulateurs,
   gros fichiers de Téléchargements choisis par l'utilisateur).
7. Mesurer l'espace libre après et annoncer le gain réel.

## Ce que les scripts nettoient

| Catégorie | macOS | Linux | Windows |
|---|---|---|---|
| Caches applis & navigateurs | `~/Library/Caches/*` | `~/.cache/*` | `%LOCALAPPDATA%\Temp`, caches Chrome/Edge/Firefox |
| Logs utilisateur | `~/Library/Logs/*` | — | — |
| Corbeille | `~/.Trash/*` | `~/.local/share/Trash/*` | Corbeille |
| Cache média Adobe | `Media Cache Files`, `Media Cache` | — | idem sous `%APPDATA%\Adobe\Common` |
| Xcode | `DerivedData`, `iOS DeviceSupport` (les Archives ne sont pas touchées) | — | — |
| Dév | npm, yarn, pnpm, pip, Homebrew, Gradle caches | npm, yarn, pnpm, pip | npm, pip |
| Système (sudo, optionnel) | — | `apt clean`, `journalctl --vacuum-time=7d` | `C:\Windows\Temp`, Nettoyage de disque |
