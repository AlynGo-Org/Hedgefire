# Create (or refresh) the development desktop shortcut that launches Hedgefire on this PC.
#
# The shortcut runs Start-Mod.cmd, which rotates the artwork, deploys any staged
# update and starts RelicCOH.exe -mod Hedgefire -dev. The icon is the Hedgefire app icon
# (design/hedgefire/icon/hedgefire.ico, see scripts/export-app-icon.py) once it exists, and the
# game's own icon until then. Friends use the launcher's shortcut instead.
#
# Usage, from _Modding:  pwsh -File .\scripts\create-desktop-shortcut.ps1
[CmdletBinding()]
param(
    [string]$Name = 'Hedgefire (Dev)'
)
$ErrorActionPreference = 'Stop'

$kit = Split-Path -Parent $PSScriptRoot
$launcher = Join-Path $kit 'Start-Mod.cmd'
$icon = Join-Path $kit 'design\hedgefire\icon\hedgefire.ico'
if (-not (Test-Path -LiteralPath $icon)) { $icon = Join-Path (Split-Path -Parent $kit) 'RelicCOH.exe' }
foreach ($required in @($launcher, $icon)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Missing required file: $required" }
}

$desktop = [Environment]::GetFolderPath('Desktop')
$path = Join-Path $desktop "$Name.lnk"
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($path)
$shortcut.TargetPath = Join-Path $env:SystemRoot 'System32\cmd.exe'
$shortcut.Arguments = "/c `"$launcher`""
$shortcut.WorkingDirectory = $kit
$shortcut.IconLocation = "$icon,0"
# Normal window: it closes on success, and on failure Start-Mod.cmd pauses so the
# error stays readable (a minimised window would hide it).
$shortcut.WindowStyle = 1
$shortcut.Description = 'Hedgefire (development build), a Company of Heroes: Tales of Valor mod'
$shortcut.Save()

# Read back and verify.
$check = $shell.CreateShortcut($path)
if ($check.TargetPath -ne $shortcut.TargetPath -or $check.IconLocation -ne "$icon,0" -or $check.Arguments -ne "/c `"$launcher`"") {
    throw "Shortcut verification failed: $path"
}
[pscustomobject]@{ Shortcut = $path; Target = $check.TargetPath; Arguments = $check.Arguments; Icon = $check.IconLocation; WorkingDirectory = $check.WorkingDirectory }
