# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

param(
    [Parameter(Mandatory = $true)]
    [string] $Output,
    [int] $Workers = 6,
    [ValidateSet('preflight', 'run', 'resume', 'status', 'validate')]
    [string] $Action = 'resume',
    [ValidateSet('core-1.0.2', 'publication-1.1', 'postprocess-1.1')]
    [string] $Profile = 'publication-1.1',
    [ValidateSet('pretag-candidate', 'release-candidate', 'final-release')]
    [string] $Identity = 'pretag-candidate',
    [string] $ExpectedTag,
    [string] $TracerLpmConfig,
    [string] $DreamArchive,
    [string] $Stages,
    [switch] $AllowDirty,
    [switch] $AllowUntagged,
    [switch] $DryRun
)

$ErrorActionPreference = 'Stop'
$previousNoUserSite = $env:PYTHONNOUSERSITE
$env:PYTHONNOUSERSITE = '1'
$repository = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$arguments = @(
    '-u', '-m', 'scripts.article.reproduce_article', $Action,
    '--output', [System.IO.Path]::GetFullPath($Output),
    '--workers', $Workers,
    '--profile', $Profile,
    '--identity', $Identity
)
if ($ExpectedTag) { $arguments += @('--expected-tag', $ExpectedTag) }
if ($TracerLpmConfig) {
    $arguments += @('--tracerlpm-config', [System.IO.Path]::GetFullPath($TracerLpmConfig))
}
if ($DreamArchive) {
    $arguments += @('--dream-archive', [System.IO.Path]::GetFullPath($DreamArchive))
}
if ($Stages) { $arguments += @('--stages', $Stages) }
if ($AllowDirty) { $arguments += '--allow-dirty' }
if ($AllowUntagged) { $arguments += '--allow-untagged' }
if ($DryRun) { $arguments += '--dry-run' }
Push-Location $repository
try {
    & python @arguments
    exit $LASTEXITCODE
}
finally {
    Pop-Location
    if ($null -eq $previousNoUserSite) {
        Remove-Item Env:PYTHONNOUSERSITE -ErrorAction SilentlyContinue
    }
    else {
        $env:PYTHONNOUSERSITE = $previousNoUserSite
    }
}
