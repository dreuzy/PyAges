# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

param(
    [Parameter(Mandatory = $true)]
    [string] $DreamArchive,
    [Parameter(Mandatory = $true)]
    [string] $OutputDirectory,
    [string] $ZipOutput,
    [string] $Workbook = 'external\tracerlpm\TracerLPM_V_1_0_FourTracers_v17.xlsm',
    [string] $Xll = 'external\tracerlpm\TracerLPMfunctions_64_v_1.xll',
    [switch] $AllowDirty
)

$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$previousNoUserSite = $env:PYTHONNOUSERSITE
$env:PYTHONNOUSERSITE = '1'

function Get-InputPath {
    param([Parameter(Mandatory = $true)][string] $Value)
    if ([System.IO.Path]::IsPathRooted($Value)) {
        return [System.IO.Path]::GetFullPath($Value)
    }
    return [System.IO.Path]::GetFullPath((Join-Path $repository $Value))
}

$arguments = @(
    '-u', '-m', 'scripts.release.build_article_transfer_kit',
    '--workbook', (Get-InputPath $Workbook),
    '--xll', (Get-InputPath $Xll),
    '--dream-archive', [System.IO.Path]::GetFullPath($DreamArchive),
    '--output', [System.IO.Path]::GetFullPath($OutputDirectory)
)
if ($ZipOutput) {
    $arguments += @('--zip-output', [System.IO.Path]::GetFullPath($ZipOutput))
}
if ($AllowDirty) { $arguments += '--allow-dirty' }

Push-Location $repository
try {
    & python @arguments
    if ($LASTEXITCODE -ne 0) {
        throw "La construction du kit de transfert a échoué ($LASTEXITCODE)."
    }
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
