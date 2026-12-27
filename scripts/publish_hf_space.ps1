param(
    [Parameter(Mandatory=$true)]
    [string]$RepoId
)

$ErrorActionPreference = 'Stop'
$space = (Resolve-Path (Join-Path $PSScriptRoot '..\huggingface-space')).Path
& hf auth whoami *> $null
if ($LASTEXITCODE -ne 0) {
    throw 'Hugging Face CLI is not authenticated. Run `hf auth login` first, then rerun this script.'
}
& hf upload $RepoId $space . --repo-type space --no-private --commit-message 'Publish ProxFill interactive teaching demo' --commit-description 'Static interactive donor-decision lesson and concrete OSD case video for Invalid Depth Is Not Missing Depth.'
if ($LASTEXITCODE -ne 0) { throw 'Hugging Face upload failed.' }
