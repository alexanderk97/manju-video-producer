# Installs the bundled Manju skill and its Windows dependencies for the current user.
[CmdletBinding()]
param(
    [switch] $SkillOnly,
    [switch] $InstallCapCut
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Update-ProcessPath {
    $env:Path = (@(
        [Environment]::GetEnvironmentVariable('Path', 'Machine')
        [Environment]::GetEnvironmentVariable('Path', 'User')
        $env:Path
    ) | Where-Object { $_ }) -join ';'
}

function Test-Python {
    $ErrorActionPreference = 'Continue'
    # Avoid launching the Store alias for python.exe on a fresh machine.
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        & $launcher.Source -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) { return $true }
    }
    $python = Get-Command python.exe -All -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\*' } |
        Select-Object -First 1
    if ($python) {
        & $python.Source -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>$null | Out-Null
        return $LASTEXITCODE -eq 0
    }
    return $false
}

function Test-FFmpeg {
    $ErrorActionPreference = 'Continue'
    $ffmpeg = Get-Command ffmpeg.exe -ErrorAction SilentlyContinue
    $ffprobe = Get-Command ffprobe.exe -ErrorAction SilentlyContinue
    if (-not ($ffmpeg -and $ffprobe)) { return $false }
    $encoders = & $ffmpeg.Source -hide_banner -encoders 2>$null | Out-String
    if ($LASTEXITCODE -ne 0 -or $encoders -notmatch '\blibx264\b' -or $encoders -notmatch '\baac\b') {
        return $false
    }
    & $ffprobe.Source -version 2>$null | Out-Null
    return $LASTEXITCODE -eq 0
}

function Install-Package([string] $Id, [string] $Source, [string] $Name) {
    Write-Host "Installing $Name ..."
    $options = @('install', '--exact', '--id', $Id, '--source', $Source, '--no-upgrade',
                 '--accept-package-agreements', '--accept-source-agreements')
    & winget.exe @options
    if ($LASTEXITCODE -ne 0) {
        throw "$Name installation failed (WinGet exit $LASTEXITCODE). See the message above and rerun this installer."
    }
    Update-ProcessPath
}

function Install-Skill {
    $skills = Join-Path $env:USERPROFILE '.agents\skills'
    $target = Join-Path $skills 'manju-video-producer'
    $suffix = [guid]::NewGuid().ToString('N')
    # Stage next to the destination so promotion stays on the same volume.
    $stage = Join-Path $skills ('.manju-stage-' + $suffix)
    $backup = Join-Path $env:USERPROFILE ('manju-video-producer-backup-' + $suffix)
    $archive = Join-Path ([IO.Path]::GetTempPath()) ('manju-' + $suffix + '.zip')
    New-Item -ItemType Directory -Path $skills -Force | Out-Null
    try {
        [IO.File]::WriteAllBytes($archive, [Convert]::FromBase64String($SkillArchive))
        Expand-Archive -LiteralPath $archive -DestinationPath $stage
        $candidate = Join-Path $stage 'manju-video-producer'
        if (-not (Test-Path -LiteralPath (Join-Path $candidate 'SKILL.md') -PathType Leaf)) {
            throw 'The installer did not contain the expected skill files.'
        }
        if (Test-Path -LiteralPath $target) {
            Move-Item -LiteralPath $target -Destination $backup
        }
        try {
            Move-Item -LiteralPath $candidate -Destination $target
        } catch {
            if (Test-Path -LiteralPath $backup) { Move-Item -LiteralPath $backup -Destination $target }
            throw
        }
        Write-Host "Skill installed: $target"
        if (Test-Path -LiteralPath $backup) { Write-Host "Previous version saved: $backup" }
    } finally {
        if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
        if (Test-Path -LiteralPath $archive) { Remove-Item -LiteralPath $archive -Force }
    }
}

$SkillArchive = @'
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
WmBtnHfBrMxbbioLWtkCbG7zcvfgX9RQ1ygNWaRSOx6LpII53KrpCjtcnutfswHNeTTHA0gPL0Yr
bUnuqfWaxOaxzqpNNYrqsOjMrodu0qxEbFrQuQxU05ZcFVpvivcVEmq59qFMqTZWRtcjSqk02t0A
aTy7BCn7fktK8yYc0UB4XpfHSUiuTU8bVIu7pXU8nalZzsXbXMBvd4Y548FTzXI7Xm+4Kvq7C+x8
N5dGtl78+QQfZpdgbqGlu95xf/+pXMtkcse809+UpSVrrxm5dOvldCzJtco8GWMTDzKbxitKv/mW
IcCwwDNKrRQoxhdTbj4H87O3Ey7Wd39t+OzlR43Yo0dXSLmq8dUXX9ZxhO9+WCNqGIpOFJyPcAsV
fMMzCitfc6zutzrm0sIhCG4fPLSxucMMeGxrNLRmE3gVBpZsu5wEfmUDviJ1HqYGmiFm9ognqkPD
23ERqfNZmstR5y6A65YqSvf6L1BLAQIeAwoAAAAAANxde10AAAAAAAAAAAAAAAAVAAAAAAAAAAAA
EADtQQAAAABtYW5qdS12aWRlby1wcm9kdWNlci9QSwECHgMKAAAAAADdXXtdAAAAAAAAAAAAAAAA
IAAAAAAAAAAAABAA7UEzAAAAbWFuanUtdmlkZW8tcHJvZHVjZXIvcmVmZXJlbmNlcy9QSwECHgMU
AAAACAAYYHtdn57twAwJAAB6DwAAKwAAAAAAAAABAAAApIFxAAAAbWFuanUtdmlkZW8tcHJvZHVj
ZXIvcmVmZXJlbmNlcy9jcmVhdGl2ZS5tZFBLAQIeAxQAAAAIAMNee11n3NzI3AgAAFsTAAAqAAAA
AAAAAAEAAACkgcYJAABtYW5qdS12aWRlby1wcm9kdWNlci9yZWZlcmVuY2VzL2VkaXRpbmcubWRQ
SwECHgMUAAAACADdXXtdnkeAs/IGAABbDQAALQAAAAAAAAABAAAApIHqEgAAbWFuanUtdmlkZW8t
cHJvZHVjZXIvcmVmZXJlbmNlcy9nZW5lcmF0aW9uLm1kUEsBAh4DCgAAAAAAZF57XQAAAAAAAAAA
AAAAAB0AAAAAAAAAAAAQAO1BJxoAAG1hbmp1LXZpZGVvLXByb2R1Y2VyL3NjcmlwdHMvUEsBAh4D
FAAAAAgAZF57XTSffpr2BAAAkg0AACwAAAAAAAAAAQAAAKSBYhoAAG1hbmp1LXZpZGVvLXByb2R1
Y2VyL3NjcmlwdHMvcmVzb2x2ZV9lZGl0LnB5UEsBAh4DFAAAAAgAw157XQ95pOYzCQAABxgAACgA
AAAAAAAAAQAAAKSBoh8AAG1hbmp1LXZpZGVvLXByb2R1Y2VyL3NjcmlwdHMvYXNzZW1ibGUucHlQ
SwECHgMUAAAACABkXntdmdR1SIEPAAAbKwAAKAAAAAAAAAABAAAApIEbKQAAbWFuanUtdmlkZW8t
cHJvZHVjZXIvc2NyaXB0cy9zZWVkYW5jZS5weVBLAQIeAxQAAAAIABhge13+owUFbAgAAMcSAAAd
AAAAAAAAAAEAAACkgeI4AABtYW5qdS12aWRlby1wcm9kdWNlci9TS0lMTC5tZFBLBQYAAAAACgAK
ADkDAACJQQAAAAA=
'@

if ($env:OS -ne 'Windows_NT') { throw 'Run this installer on the Windows computer that will use Codex.' }
if ($SkillOnly -and $InstallCapCut) { throw 'Choose either -SkillOnly or -InstallCapCut.' }

if (-not $SkillOnly) {
    $needsChatGPT = -not (Get-AppxPackage -Name 'OpenAI.Codex') -and
                    -not (Get-AppxPackage -Name 'OpenAI.ChatGPT-Desktop')
    $needsPython = -not (Test-Python)
    $needsFFmpeg = -not (Test-FFmpeg)
    if ($needsChatGPT -or $needsPython -or $needsFFmpeg -or $InstallCapCut) {
        if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
            throw 'WinGet is required. Install or update Microsoft App Installer from the Microsoft Store and retry.'
        }
        if ($needsChatGPT) { Install-Package '9PLM9XGG6VKS' 'msstore' 'ChatGPT desktop' }
        if ($needsPython) { Install-Package 'Python.Python.3.13' 'winget' 'Python 3.13' }
        if ($needsFFmpeg) { Install-Package 'Gyan.FFmpeg.Essentials' 'winget' 'FFmpeg and FFprobe' }
        if ($InstallCapCut) {
            & winget.exe list --exact --id 'ByteDance.CapCut' --source winget --accept-source-agreements | Out-Null
            if ($LASTEXITCODE -ne 0) { Install-Package 'ByteDance.CapCut' 'winget' 'CapCut Desktop' }
        }
    }
    if (-not (Test-Python) -or -not (Test-FFmpeg)) {
        Write-Warning 'A dependency is not visible yet. Close ChatGPT and PowerShell, open a new PowerShell window, and rerun if needed.'
    }
}

Install-Skill
Write-Host 'Open or restart ChatGPT, switch to local Codex, and type $manju-video-producer.'
Write-Host 'For paid generation, set ARK_API_KEY locally and approve the shot batch in Codex first.'
