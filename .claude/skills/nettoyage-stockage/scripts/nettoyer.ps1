# Nettoyage sûr du stockage (Windows).
# Sans paramètre : simulation. Avec -Appliquer : suppression.
param([switch]$Appliquer)

$total = 0
function Vider($libelle, $dossier) {
  if (-not (Test-Path $dossier)) { return }
  $taille = (Get-ChildItem $dossier -Recurse -Force -ErrorAction SilentlyContinue |
             Measure-Object Length -Sum).Sum
  if (-not $taille) { return }
  $script:total += $taille
  "{0,-38} {1,10:N0} Mo" -f $libelle, ($taille / 1MB)
  if ($Appliquer) {
    Get-ChildItem $dossier -Force -ErrorAction SilentlyContinue |
      Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
  }
}

$mode = if ($Appliquer) { "SUPPRESSION" } else { "SIMULATION" }
"== Nettoyage du stockage (Windows) - mode: $mode =="
"Espace libre avant : {0:N1} Go" -f ((Get-PSDrive C).Free / 1GB)
""

$la = $env:LOCALAPPDATA; $ra = $env:APPDATA
Vider "Fichiers temporaires"          $env:TEMP
Vider "Cache Chrome"                  "$la\Google\Chrome\User Data\Default\Cache"
Vider "Cache Chrome (code)"           "$la\Google\Chrome\User Data\Default\Code Cache"
Vider "Cache Edge"                    "$la\Microsoft\Edge\User Data\Default\Cache"
Vider "Cache Edge (code)"             "$la\Microsoft\Edge\User Data\Default\Code Cache"
Get-ChildItem "$la\Mozilla\Firefox\Profiles" -Directory -ErrorAction SilentlyContinue |
  ForEach-Object { Vider "Cache Firefox ($($_.Name))" "$($_.FullName)\cache2" }
Vider "Adobe Media Cache Files"       "$ra\Adobe\Common\Media Cache Files"
Vider "Adobe Media Cache"             "$ra\Adobe\Common\Media Cache"
Vider "Adobe Peak Files"              "$ra\Adobe\Common\Peak Files"
Vider "Cache miniatures/rapports"     "$la\Microsoft\Windows\WER"
Vider "Cache npm"                     "$la\npm-cache\_cacache"
Vider "Cache pip"                     "$la\pip\Cache"

""
if ($Appliquer) {
  Clear-RecycleBin -Force -ErrorAction SilentlyContinue
  "Corbeille vidée."
} else { "Corbeille : sera vidée." }

""
"Total estimé récupérable : {0:N1} Go" -f ($total / 1GB)

$dl = "$env:USERPROFILE\Downloads"
if (Test-Path $dl) {
  ""; "Plus gros fichiers de Téléchargements (NON supprimés) :"
  Get-ChildItem $dl -File -Recurse -ErrorAction SilentlyContinue |
    Where-Object Length -gt 20MB | Sort-Object Length -Descending |
    Select-Object -First 15 @{n='Mo';e={[int]($_.Length/1MB)}}, FullName | Format-Table -AutoSize
}

""
"Options avancées (administrateur, à demander) :"
"  - C:\Windows\Temp"
"  - cleanmgr /sageset:1 puis cleanmgr /sagerun:1 (Nettoyage de disque, inclut Windows Update)"

if ($Appliquer) {
  ""; "Espace libre après : {0:N1} Go" -f ((Get-PSDrive C).Free / 1GB)
} else { ""; ">> Simulation terminée. Relancer avec -Appliquer pour supprimer." }
