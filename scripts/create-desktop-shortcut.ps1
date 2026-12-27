# Build the Hedgefire launcher from this kit's source and point the development desktop shortcut at it.
#
# On this PC the game starts through the launcher, as it does for players (owner's decision,
# 2026-11-27). The launcher is published from launcher/ into a folder outside the game and the kit,
# %LocalAppData%\AlynGame\Hedgefire\dev-launcher, so it always shows the current source (artwork and
# all) without a release. The game folder holds Hedgefire\Source\.git, so the launcher runs in developer
# mode: it never writes to the game folder, and Play has the kit prepare the mod without a window
# (scripts\launch-mod.py --prepare-only: a staged artwork update, the artwork rotation) and then
# starts RelicCOH.exe -mod Hedgefire -dev itself (docs/hedgefire-design.md, section 10.4).
# A build that Velopack did not install cannot update itself; run this script again after a launcher
# change. The launcher-config.json written beside it names the public feed, as a release's does.
#
# The new launcher is built beside the old one and put in its place when it is whole, so that there is one to
# open at any time. While the old one is open the script stops, or with -Wait waits until it is closed.
#
# Usage, from Hedgefire\Source:  pwsh -File .\scripts\create-desktop-shortcut.ps1 [-Wait] [-SkipBuild]
[CmdletBinding()]
param(
    [string]$Name = 'Company of Heroes - Hedgefire (Dev)',
    [string]$Target = (Join-Path $env:LOCALAPPDATA 'AlynGame\Hedgefire\dev-launcher'),
    [switch]$Wait,
    [switch]$SkipBuild
)
$ErrorActionPreference = 'Stop'

function Move-Content([string]$From, [string]$To) {
    if (-not (Test-Path -LiteralPath $To)) { New-Item -ItemType Directory -Path $To | Out-Null }
    foreach ($entry in Get-ChildItem -LiteralPath $From -Force) { Move-Item -LiteralPath $entry.FullName -Destination $To }
}

$kit = Split-Path -Parent $PSScriptRoot
$project = Join-Path $kit 'launcher\src\Hedgefire.Launcher'
$release = Get-Content -Raw -LiteralPath (Join-Path $kit 'config\release.json') | ConvertFrom-Json
$exe = Join-Path $Target $release.main_exe
$config = Join-Path $Target 'launcher-config.json'

if (-not $SkipBuild) {
    # Only a folder this script made is replaced: it holds the launcher and its config and nothing else
    # of the player's (settings and logs live elsewhere).
    if ((Test-Path -LiteralPath $Target) -and -not ((Test-Path -LiteralPath $exe) -and (Test-Path -LiteralPath $config))) {
        throw "Refusing to replace $Target`: it is not a development launcher folder."
    }
    $next = "$Target.next"
    if (Test-Path -LiteralPath $next) { Remove-Item -LiteralPath $next -Recurse -Force }  # left by a run that was stopped
    dotnet publish $project -c Release -r win-x64 --self-contained -o $next --nologo -v quiet
    if ($LASTEXITCODE -ne 0) { throw "dotnet publish failed with exit code $LASTEXITCODE" }
    $settings = [ordered]@{ feed = $release.feed; skip_movies = $false }
    $settings | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $next (Split-Path $config -Leaf)) -Encoding utf8NoBOM

    while (Get-Process | Where-Object Path -EQ $exe) {
        if (-not $Wait) { throw "The launcher in $Target is open. Close it and run this again, or run it with -Wait." }
        Start-Sleep -Seconds 1
    }

    # Renamed first and deleted last. Windows may hold the folder for a moment after the launcher was closed: then a
    # rename does nothing, and the old launcher stays whole, where a deletion would leave half of it.
    $old = "$Target.old"
    if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Recurse -Force }
    $deadline = (Get-Date).AddSeconds(8)
    $held = $false
    while ((Test-Path -LiteralPath $Target) -and -not $held) {
        try { Rename-Item -LiteralPath $Target -NewName (Split-Path $old -Leaf) }
        catch [System.IO.IOException] {
            $held = (Get-Date) -gt $deadline
            Start-Sleep -Milliseconds 500
        }
    }
    if ($held) {
        # A program that a launcher of before 2026-12-26 opened stands in the folder (RustDesk): the folder stays, what it holds is exchanged.
        try { Move-Content -From $Target -To $old }
        catch {
            Move-Content -From $old -To $Target
            throw "Something holds a file of $Target open; the launcher there is as it was. $($_.Exception.Message)"
        }
        Move-Content -From $next -To $Target
        Remove-Item -LiteralPath $next -Recurse -Force
    }
    else { Rename-Item -LiteralPath $next -NewName (Split-Path $Target -Leaf) }
    if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Recurse -Force }
}
foreach ($required in @($exe, $config)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Missing required file: $required" }
}

$desktop = [Environment]::GetFolderPath('Desktop')
$path = Join-Path $desktop "$Name.lnk"
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($path)
$shortcut.TargetPath = $exe
$shortcut.Arguments = ''
$shortcut.WorkingDirectory = $Target
$shortcut.IconLocation = "$exe,0"
$shortcut.WindowStyle = 1
$shortcut.Description = 'Company of Heroes: Hedgefire launcher (development build)'
$shortcut.Save()

# Read back and verify.
$check = $shell.CreateShortcut($path)
if ($check.TargetPath -ne $exe -or $check.IconLocation -ne "$exe,0" -or $check.Arguments -ne '' -or $check.WorkingDirectory -ne $Target) {
    throw "Shortcut verification failed: $path"
}
[pscustomobject]@{ Shortcut = $path; Target = $check.TargetPath; Icon = $check.IconLocation; WorkingDirectory = $check.WorkingDirectory }
