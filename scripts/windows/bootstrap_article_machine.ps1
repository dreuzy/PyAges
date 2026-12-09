# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

param(
    [Parameter(Mandatory = $true)]
    [string] $AssetsPath,
    [Parameter(Mandatory = $true)]
    [string] $CampaignDirectory,
    [string] $EnvironmentName = 'pyages-article-reproduction',
    [ValidateSet('pretag-candidate', 'release-candidate', 'final-release')]
    [string] $Identity = 'pretag-candidate',
    [ValidateRange(1, 64)]
    [int] $Workers = 6,
    [switch] $SkipEnvironmentCreate,
    [switch] $SkipExcelCheck,
    [switch] $SkipSmoke,
    [switch] $AllowDirty,
    [switch] $DryRun
)

$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$manifestName = 'ARTICLE_TRANSFER_MANIFEST.json'
$temporaryExtraction = $null
$previousNoUserSite = $env:PYTHONNOUSERSITE
$env:PYTHONNOUSERSITE = '1'

function Get-ContainedPath {
    param(
        [Parameter(Mandatory = $true)][string] $Base,
        [Parameter(Mandatory = $true)][string] $Relative
    )
    if ([System.IO.Path]::IsPathRooted($Relative)) {
        throw "Chemin absolu interdit dans le manifeste : $Relative"
    }
    $baseFull = [System.IO.Path]::GetFullPath($Base).TrimEnd('\', '/')
    $candidate = [System.IO.Path]::GetFullPath((Join-Path $baseFull $Relative))
    $prefix = $baseFull + [System.IO.Path]::DirectorySeparatorChar
    if (-not $candidate.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Chemin hors du répertoire autorisé : $Relative"
    }
    return $candidate
}

function Assert-Hash {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][string] $Expected
    )
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Fichier manquant : $Path"
    }
    $observed = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    if ($observed -ne $Expected.ToUpperInvariant()) {
        throw "SHA-256 incorrect pour $Path : $observed != $Expected"
    }
}

function Invoke-External {
    param(
        [Parameter(Mandatory = $true)][string] $Command,
        [Parameter(Mandatory = $true)][string[]] $Arguments
    )
    Write-Host ('> ' + $Command + ' ' + ($Arguments -join ' '))
    if ($DryRun) { return }
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Commande en échec ($LASTEXITCODE) : $Command"
    }
}

try {
    if (-not [Environment]::Is64BitOperatingSystem) {
        throw 'La reproduction de l’article exige Windows 64 bits.'
    }
    if (-not (Get-Command conda -ErrorAction SilentlyContinue)) {
        throw 'Conda/Miniforge est introuvable dans PATH.'
    }
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        throw 'Git est introuvable dans PATH.'
    }
    if (-not (Get-Command dotnet -ErrorAction SilentlyContinue)) {
        throw 'Le SDK .NET 8 est introuvable dans PATH.'
    }
    if (-not $DryRun) {
        $dotnetSdks = & dotnet --list-sdks
        if (-not ($dotnetSdks | Where-Object { $_ -match '^8\.' })) {
            throw 'Le SDK .NET 8 est requis pour construire le runner TracerLPM.'
        }
    }

    $assetsResolved = [System.IO.Path]::GetFullPath($AssetsPath)
    if (Test-Path -LiteralPath $assetsResolved -PathType Leaf) {
        if ([System.IO.Path]::GetExtension($assetsResolved) -ne '.zip') {
            throw 'AssetsPath doit être un dossier ou un ZIP.'
        }
        $temporaryExtraction = Join-Path (
            [System.IO.Path]::GetTempPath()
        ) ("pyages-article-assets-" + [guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $temporaryExtraction | Out-Null
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [System.IO.Compression.ZipFile]::OpenRead($assetsResolved)
        try {
            foreach ($entry in $zip.Entries) {
                [void](Get-ContainedPath -Base $temporaryExtraction -Relative $entry.FullName)
            }
        }
        finally {
            $zip.Dispose()
        }
        Expand-Archive -LiteralPath $assetsResolved -DestinationPath $temporaryExtraction
        $assetRoot = $temporaryExtraction
    }
    elseif (Test-Path -LiteralPath $assetsResolved -PathType Container) {
        $assetRoot = $assetsResolved
    }
    else {
        throw "Kit d’actifs introuvable : $assetsResolved"
    }

    $manifestPath = Join-Path $assetRoot $manifestName
    if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
        throw "Manifeste de transfert manquant : $manifestPath"
    }
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    if ($manifest.schema_version -ne 1 -or $manifest.kit_kind -ne 'pyages-article-external-dependencies') {
        throw 'Format de kit de transfert non pris en charge.'
    }
    if ($manifest.source_dirty -and -not $AllowDirty) {
        throw 'Le kit provient d’un arbre Git modifié ; utilisez un kit construit après commit.'
    }
    $observedCommit = (& git -C $repository rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Impossible de lire le commit Git courant.' }
    if ($manifest.source_commit -ne 'unavailable' -and $manifest.source_commit -ne $observedCommit) {
        throw "Mauvais checkout Git : $observedCommit != $($manifest.source_commit)"
    }

    foreach ($requirement in $manifest.repository_requirements) {
        $target = Get-ContainedPath -Base $repository -Relative $requirement.path
        Assert-Hash -Path $target -Expected $requirement.sha256
    }
    foreach ($entry in $manifest.files) {
        $source = Get-ContainedPath -Base $assetRoot -Relative $entry.path
        Assert-Hash -Path $source -Expected $entry.sha256
        $destination = Get-ContainedPath -Base $repository -Relative $entry.path
        if (Test-Path -LiteralPath $destination -PathType Leaf) {
            Assert-Hash -Path $destination -Expected $entry.sha256
            Write-Host "Déjà conforme : $($entry.path)"
            continue
        }
        if ($DryRun) {
            Write-Host "Copierait : $($entry.path)"
            continue
        }
        New-Item -ItemType Directory -Path (Split-Path $destination -Parent) -Force | Out-Null
        Copy-Item -LiteralPath $source -Destination $destination
        Assert-Hash -Path $destination -Expected $entry.sha256
    }
    if (-not $DryRun) {
        $installedManifest = Join-Path $repository 'external\article-transfer-manifest.json'
        New-Item -ItemType Directory -Path (Split-Path $installedManifest -Parent) -Force | Out-Null
        Copy-Item -LiteralPath $manifestPath -Destination $installedManifest -Force
    }

    if (-not $SkipExcelCheck -and -not $DryRun) {
        $excel = $null
        try {
            $excel = New-Object -ComObject Excel.Application
            if (-not [Environment]::Is64BitProcess) {
                throw 'PowerShell doit être exécuté en 64 bits pour Excel/TracerLPM.'
            }
            $excel.Visible = $false
            $excel.DisplayAlerts = $false
        }
        finally {
            if ($null -ne $excel) {
                $excel.Quit()
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
            }
        }
    }

    Push-Location $repository
    try {
        if (-not $SkipEnvironmentCreate) {
            if ($DryRun) {
                Invoke-External -Command 'conda' -Arguments @(
                    'env', 'create', '-f', 'install/environment.yml'
                )
            }
            else {
                & conda run -n $EnvironmentName python --version *> $null
                if ($LASTEXITCODE -ne 0) {
                    Invoke-External -Command 'conda' -Arguments @(
                        'env', 'create', '-f', 'install/environment.yml'
                    )
                }
                else {
                    Write-Host "Environnement Conda existant : $EnvironmentName"
                }
            }
        }
        Invoke-External -Command 'conda' -Arguments @(
            'run', '-n', $EnvironmentName, 'python', '-m', 'pip',
            'install', '--no-deps', '-e', '.'
        )
        Invoke-External -Command 'conda' -Arguments @(
            'run', '-n', $EnvironmentName, 'python', '-m',
            'scripts.maintenance.check_project_metadata', '--check-installed',
            '--require-qualified-versions'
        )

        $localConfig = Join-Path $repository (
            'validation\tracerlpm\config\runner-config.article.local.yaml'
        )
        $dreamEntry = $manifest.files | Where-Object { $_.role -eq 'dream-archive' }
        if ($null -eq $dreamEntry) { throw 'Archive DREAM absente du manifeste.' }
        $dreamArchive = Get-ContainedPath -Base $repository -Relative $dreamEntry.path
        $campaign = [System.IO.Path]::GetFullPath($CampaignDirectory)
        $smokeOutput = $campaign + '-bootstrap-smoke'
        if (-not $SkipSmoke) {
            if (Test-Path -LiteralPath $smokeOutput) {
                throw "Le dossier du smoke existe déjà : $smokeOutput"
            }
            Invoke-External -Command 'conda' -Arguments @(
                'run', '-n', $EnvironmentName, 'python', '-m',
                'scripts.article.smoke_tracerlpm_runtime',
                '--output', $smokeOutput, '--config', $localConfig
            )
        }

        $preflight = @(
            'run', '-n', $EnvironmentName, 'python', '-m',
            'scripts.article.reproduce_article', 'preflight',
            '--output', $campaign, '--profile', 'publication-1.1',
            '--identity', $Identity, '--workers', $Workers,
            '--tracerlpm-config', $localConfig,
            '--dream-archive', $dreamArchive
        )
        if ($AllowDirty) { $preflight += '--allow-dirty' }
        Invoke-External -Command 'conda' -Arguments $preflight
    }
    finally {
        Pop-Location
    }

    if ($DryRun) {
        Write-Host 'Plan d’amorçage validé ; aucune installation ni copie effectuée.'
    }
    else {
        Write-Host 'Machine prête : environnement, actifs, smoke et préflight validés.'
    }
}
finally {
    if ($null -ne $temporaryExtraction -and (Test-Path -LiteralPath $temporaryExtraction)) {
        $temporaryFull = [System.IO.Path]::GetFullPath($temporaryExtraction)
        $systemTemp = [System.IO.Path]::GetFullPath(
            [System.IO.Path]::GetTempPath()
        ).TrimEnd('\', '/') + [System.IO.Path]::DirectorySeparatorChar
        if (-not $temporaryFull.StartsWith($systemTemp, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "Refus de supprimer un dossier temporaire inattendu : $temporaryFull"
        }
        Remove-Item -LiteralPath $temporaryFull -Recurse -Force
    }
    if ($null -eq $previousNoUserSite) {
        Remove-Item Env:PYTHONNOUSERSITE -ErrorAction SilentlyContinue
    }
    else {
        $env:PYTHONNOUSERSITE = $previousNoUserSite
    }
}
