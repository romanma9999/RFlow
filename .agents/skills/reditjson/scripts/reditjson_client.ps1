param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('preflight', 'start', 'request')]
    [string]$Action,
    [string]$RepoRoot = '.',
    [ValidateSet('direct', 'plan', 'child_plan', 'batch', 'rbench')]
    [string]$ExecutionKind,
    [string]$FullRunId,
    [string]$RunFolder,
    [string]$WorktreeNamespace,
    [string]$PythonExecutable,
    [string]$EndpointFile,
    [string]$OwnerToken,
    [string]$RequestFile
)

$ErrorActionPreference = 'Stop'

function Resolve-ConfiguredPython {
    param([string]$Root, [string]$Explicit)
    $candidate = $Explicit
    if (-not $candidate) {
        $candidate = $env:CODEX_WORKSPACE_PYTHON
    }
    if (-not $candidate) {
        $configPath = Join-Path $Root '.codex/python-runtime.json'
        if (Test-Path -LiteralPath $configPath) {
            $candidate = (Get-Content -Raw -LiteralPath $configPath | ConvertFrom-Json).python_executable
        }
    }
    if (-not $candidate) {
        throw 'No explicit compatible Python runtime is configured. Supply -PythonExecutable, CODEX_WORKSPACE_PYTHON, or .codex/python-runtime.json.'
    }
    $resolved = (Resolve-Path -LiteralPath $candidate).Path
    if (-not (Test-Path -LiteralPath $resolved -PathType Leaf)) {
        throw "Configured Python executable is not a file: $resolved"
    }
    return $resolved
}

function Send-WorkerRequest {
    param([object]$Endpoint, [hashtable]$Request)
    $client = [System.Net.Sockets.TcpClient]::new()
    try {
        $client.Connect([string]$Endpoint.host, [int]$Endpoint.port)
        $stream = $client.GetStream()
        $writer = [System.IO.StreamWriter]::new($stream, [System.Text.UTF8Encoding]::new($false), 4096, $true)
        $reader = [System.IO.StreamReader]::new($stream, [System.Text.UTF8Encoding]::new($false), $false, 4096, $true)
        try {
            $writer.WriteLine(($Request | ConvertTo-Json -Depth 100 -Compress))
            $writer.Flush()
            return ($reader.ReadLine() | ConvertFrom-Json)
        }
        finally {
            $reader.Dispose()
            $writer.Dispose()
        }
    }
    finally {
        $client.Dispose()
    }
}

$root = (Resolve-Path -LiteralPath $RepoRoot).Path

if ($Action -in @('preflight', 'start')) {
    foreach ($required in @('ExecutionKind', 'FullRunId', 'RunFolder', 'WorktreeNamespace')) {
        if (-not (Get-Variable -Name $required -ValueOnly)) {
            throw "-$required is required for $Action"
        }
    }
    $python = Resolve-ConfiguredPython -Root $root -Explicit $PythonExecutable
    # Use the same project settings, endpoint and owner checks as the Python client.
    $clientScript = Join-Path $PSScriptRoot 'reditjson_client.py'
    $arguments = @(
        $clientScript, $Action,
        '--repo-root', $root,
        '--execution-kind', $ExecutionKind,
        '--full-run-id', $FullRunId,
        '--run-folder', $RunFolder,
        '--worktree-namespace', $WorktreeNamespace,
        '--python-executable', $python
    )
    & $python @arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Reditjson $Action failed with code $LASTEXITCODE"
    }
    exit 0
}

foreach ($requiredValue in @($EndpointFile, $OwnerToken, $RequestFile)) {
    if (-not $requiredValue) {
        throw '-EndpointFile, -OwnerToken, and -RequestFile are required for request'
    }
}
$endpoint = Get-Content -Raw -LiteralPath $EndpointFile | ConvertFrom-Json
$request = Get-Content -Raw -LiteralPath $RequestFile | ConvertFrom-Json -AsHashtable
$request.version = 2
$request.owner_token = $OwnerToken
$response = Send-WorkerRequest -Endpoint $endpoint -Request $request
$response | ConvertTo-Json -Depth 100 -Compress
if (-not $response.ok) { exit 2 }
