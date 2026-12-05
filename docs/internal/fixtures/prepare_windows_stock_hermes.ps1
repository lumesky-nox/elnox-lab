param([Parameter(Mandatory)][string]$Root)

$ErrorActionPreference = 'Stop'
$commit = 'a6d60eda2aa6d0bf59189a79647ca8e35600a141'
$tree = '2ff79868c0292a25e97655bb836fc5d36c1839a8'
$source = Join-Path $Root 'source'
New-Item -ItemType Directory -Path $source | Out-Null

function Invoke-Checked([string]$Command, [string[]]$Arguments) {
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Command failed with exit code $LASTEXITCODE." }
}

Invoke-Checked git @('-C', $source, 'init', '--quiet')
Invoke-Checked git @('-C', $source, 'fetch', '--quiet', '--depth=1', 'https://github.com/NousResearch/hermes-agent.git', 'refs/tags/v0.23.6')
if ((git -C $source rev-parse 'FETCH_HEAD^{commit}') -cne $commit -or
    (git -C $source rev-parse 'FETCH_HEAD^{tree}') -cne $tree) {
    throw 'Stock Hermes tag does not resolve to the reviewed commit and tree.'
}
Invoke-Checked git @('-C', $source, 'fsck', '--full', '--no-dangling')
Invoke-Checked git @('-C', $source, '-c', 'core.autocrlf=false', 'checkout', '--quiet', '--detach', $commit)
if (git -C $source status --porcelain) { throw 'Stock Hermes checkout is dirty.' }
Write-Output "Stock Hermes v0.23.6 source=$commit tree=$tree"

function Get-CheckedArchive([string]$Url, [string]$Digest, [string]$Name) {
    $archive = Join-Path $Root $Name
    Invoke-WebRequest $Url -OutFile $archive
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $archive).Hash -ine $Digest) {
        throw "$Name differs from the verified stock runtime pin."
    }
    return $archive
}

$pin = (Get-Content -Raw (Join-Path $source 'pm/lock.json') | ConvertFrom-Json).packages.python.artifacts.'win32-x64'
if (!$pin.url -or !$pin.sha256) { throw 'Missing Windows x64 Python pin in the stock source.' }
$pythonArchive = Get-CheckedArchive $pin.url $pin.sha256 'python.tar.gz'
Invoke-Checked tar.exe @('-xf', $pythonArchive, '-C', $Root)
$python = Join-Path $Root 'python/python.exe'
Invoke-Checked $python @('-I', '-B', '-c', 'import struct,sys; assert sys.version_info[:3] == (3,14,9) and struct.calcsize("P") == 8; print(sys.version)')
$uvArchive = Get-CheckedArchive 'https://github.com/astral-sh/uv/releases/download/0.13.5/uv-x86_64-pc-windows-msvc.zip' 'a38b8d1902b7cfbc76b423ba1bb456f623f42064cdc72628b6075b89afd1019a' 'uv.zip'
$uvDir = Join-Path $Root 'uv'
Expand-Archive -LiteralPath $uvArchive -DestinationPath $uvDir
$uv = (Get-ChildItem $uvDir -Recurse -Filter uv.exe -File | Select-Object -First 1).FullName
$env:UV_PROJECT_ENVIRONMENT = Join-Path $Root 'environment'
$env:UV_CACHE_DIR = Join-Path $Root 'cache'
try {
    Invoke-Checked $uv @('sync', '--project', $source, '--locked', '--no-dev', '--no-build', '--no-install-project', '--no-managed-python', '--link-mode', 'copy', '--python', $python)
    # The upstream lock deliberately overrides Pillow. Reuse the upstream
    # verifier so an unrelated incompatibility still fails this preparation.
    $check = @'
import pathlib
import runpy
import subprocess
import sys
source = pathlib.Path(sys.argv[1])
check = subprocess.run([sys.argv[2], '--color', 'never', 'pip', 'check', '--python', sys.argv[3]],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', check=False)
print(check.stdout, end='')
if check.returncode:
    verify = runpy.run_path(str(source / 'pm/pip_check.py'))['unexpected_incompatibilities']
    if check.returncode != 1 or verify(check.stdout, source / 'uv.lock') != []:
        raise SystemExit(check.returncode)
    print('Stock Hermes upstream lock accounts for the reported dependency override.')
'@
    Invoke-Checked $python @('-I', '-S', '-B', '-c', $check, $source, $uv, (Join-Path $env:UV_PROJECT_ENVIRONMENT 'Scripts/python.exe'))
} finally {
    Remove-Item Env:UV_PROJECT_ENVIRONMENT, Env:UV_CACHE_DIR
}
if (git -C $source status --porcelain) { throw 'Stock Hermes preparation changed its checkout.' }
