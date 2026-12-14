# Macht aus videos\<id>\story.json ein fertiges Video.
#   machen.ps1 <videoordner>            -> Stimmen, alle Szenen rendern, Schnitt, Kontrollbogen
#   machen.ps1 <videoordner> -Vorschau  -> nur Stimmen + Vorschaubilder (schnell)
param([Parameter(Mandatory)][string]$Video, [switch]$Vorschau, [switch]$OhneStimmen)
$ErrorActionPreference = 'Continue'
$T = Split-Path -Parent $MyInvocation.MyCommand.Path
$V = (Resolve-Path $Video).Path
$B = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$PY = 'C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe'
$LOG = Join-Path $V 'log.txt'
function Write-Log($m) { $l = "$(Get-Date -Format HH:mm:ss) $m"; $l; Add-Content $LOG $l -Encoding utf8 }
function Invoke-Blender($script, [string[]]$a) {
    $out = & $B -b --factory-startup -P $script -- @a 2>&1 | ForEach-Object { "$_" }
    $err = $out | Where-Object { $_ -match 'Traceback|Error:|Exception' }
    $out | Where-Object { $_ -match '^(SZENE|MUSIK|PEGEL|VIDEO|FERTIG)' } | ForEach-Object { Write-Log $_ }
    if ($err -or -not ($out -match '^FERTIG')) { $out | Select-Object -Last 25 | ForEach-Object { Write-Log "  $_" }; throw "Blender-Fehler in $script $a" }
}
Write-Log "START $V"
if (-not $OhneStimmen) {
    $s = & $PY -I "$T\stimmen.py" $V 2>&1 | ForEach-Object { "$_" }
    $s | Select-Object -Last 3 | ForEach-Object { Write-Log $_ }
    if (-not ($s -match '^STIMMEN')) { throw 'Stimmen fehlgeschlagen' }
}
$n = (Get-Content (Join-Path $V 'story.json') -Raw -Encoding utf8 | ConvertFrom-Json).scenes.Count
if ($Vorschau) {
    if (Test-Path "$V\stills") { Remove-Item "$V\stills" -Recurse -Force }
    foreach ($i in 0..($n - 1)) { Invoke-Blender "$T\engine\film.py" @($V, "$i", 'still') }
    $g = @(Get-ChildItem "$V\stills" -Filter *.png | Sort-Object Name | ForEach-Object FullName)
    & $B -b --factory-startup -P "$T\bogen.py" -- "$V\vorschau.png" 10 180 @g | Out-Null
    Write-Log "VORSCHAU $V\vorschau.png"; return
}
if (-not $OhneStimmen -and (Test-Path "$V\frames")) { Remove-Item "$V\frames" -Recurse -Force }
foreach ($i in 0..($n - 1)) { Invoke-Blender "$T\engine\film.py" @($V, "$i", 'anim') }
if (Test-Path "$V\check") { Remove-Item "$V\check" -Recurse -Force }
Invoke-Blender "$T\schnitt.py" @($V)
$g = @(Get-ChildItem "$V\check" -Filter *.png | Sort-Object Name | ForEach-Object FullName)
& $B -b --factory-startup -P "$T\bogen.py" -- "$V\kontrolle.png" 10 180 @g | Out-Null
Write-Log "ALLES FERTIG $V\video.mp4"

