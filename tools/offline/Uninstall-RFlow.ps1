[CmdletBinding()]
param([switch]$Preview)
$ErrorActionPreference = 'Stop'
$arguments = @('-I', '-B', (Join-Path $PSScriptRoot 'Manage-RFlow.py'), 'uninstall')
if ($Preview) { $arguments += '--preview' }
if (Get-Command py -CommandType Application -ErrorAction SilentlyContinue) {
    & py -3 @arguments
} else {
    & python @arguments
}
exit $LASTEXITCODE
