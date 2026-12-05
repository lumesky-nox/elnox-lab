[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$Package,
    [Parameter(Mandatory)][string]$ManifestSha256,
    [Parameter(Mandatory)][string]$Prefix,
    [string[]]$ForeignRoot = @()
)

if (-not [IO.Path]::IsPathRooted($Python) -or -not (Test-Path -LiteralPath $Python -PathType Leaf)) {
    [Console]::Error.WriteLine('elnox installer requires an absolute, trusted Python executable.')
    exit 2
}
$arguments = @('--package', $Package, '--manifest-sha256', $ManifestSha256, '--prefix', $Prefix)
foreach ($root in $ForeignRoot) {
    $arguments += @('--foreign-root', $root)
}
& $Python -I -S -B (Join-Path $PSScriptRoot 'elnox_distribution.py') install @arguments
exit $LASTEXITCODE
