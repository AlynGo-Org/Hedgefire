# Build the Hedgefire launcher from this kit's source and point the development desktop shortcut at it.
#
# On this PC the game starts through the launcher, as it does for players (owner's decision,
# 2026-11-27). The launcher is published from launcher/ into a folder outside the game and the kit,
# %LocalAppData%\AlynGame\Hedgefire\dev-launcher, so it always shows the current source (artwork and
# all) without a release. The game folder holds _Modding\.git, so the launcher runs in developer
# mode: it never writes to the game folder, and Play has the kit prepare the mod without a window
# (scripts\launch-mod.py --prepare-only: a staged artwork update, the artwork rotation) and then
# starts RelicCOH.exe -mod Hedgefire -dev itself (docs/hedgefire-design.md, section 10.4).
# A build that Velopack did not install cannot update itself; run this script again after a launcher
# change. The launcher-config.json written beside it names the public feed, as a release's does.
#
# Usage, from _Modding:  pwsh -File .\scripts\create-desktop-shortcut.ps1 [-SkipBuild]
[CmdletBinding()]
param(
    [string]$Name = 'Company of Heroes - Hedgefire (Dev)',
    [string]$Target = (Join-Path $env:LOCALAPPDATA 'AlynGame\Hedgefire\dev-launcher'),
    [switch]$SkipBuild
)
$ErrorActionPreference = 'Stop'

$kit = Split-Path -Parent $PSScriptRoot
$project = Join-Path $kit 'launcher\src\Hedgefire.Launcher'
$release = Get-Content -Raw -LiteralPath (Join-Path $kit 'config\release.json') | ConvertFrom-Json
$exe = Join-Path $Target $release.main_exe
$config = Join-Path $Target 'launcher-config.json'

if (-not $SkipBuild) {
    # Only a folder this script made is replaced: it holds the launcher and its config and nothing else
    # of the player's (settings and logs live elsewhere).
    if (Test-Path -LiteralPath $Target) {
        if (-not ((Test-Path -LiteralPath $exe) -and (Test-Path -LiteralPath $config))) {
            throw "Refusing to replace $Target`: it is not a development launcher folder."
        }
        Remove-Item -LiteralPath $Target -Recurse -Force
    }
    dotnet publish $project -c Release -r win-x64 --self-contained -o $Target --nologo -v quiet
    if ($LASTEXITCODE -ne 0) { throw "dotnet publish failed with exit code $LASTEXITCODE" }
    $settings = [ordered]@{ feed = $release.feed; skip_movies = $false }
    $settings | ConvertTo-Json | Set-Content -LiteralPath $config -Encoding utf8NoBOM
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
