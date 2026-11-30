param([int]$Port = 9090, [switch]$Build)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Push-Location $RepoRoot
try {
    if ($Build) {
        $PythonCommand = Get-Command py -ErrorAction SilentlyContinue
        if ($PythonCommand) {
            $PythonArgs = @("-3")
            $PythonExe = $PythonCommand.Source
        } else {
            $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
            if ($PythonCommand) {
                $PythonArgs = @()
                $PythonExe = $PythonCommand.Source
            } else {
                throw "Python 3 was not found. Install Python or run without -Build to serve the included dist copy."
            }
        }
        & $PythonExe @PythonArgs "build/build.py"
        if ($LASTEXITCODE -ne 0) { throw "The website build failed with exit code $LASTEXITCODE." }
    }

    if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot "dist\index.html"))) {
        throw "The built site was not found at dist\index.html. Build it first with Python 3."
    }
    $NodeCommand = Get-Command node -ErrorAction SilentlyContinue
    if (-not $NodeCommand) { throw "Node.js was not found. Install Node.js or serve dist with another local static web server." }

    Write-Host "Serving the local website at http://localhost:$Port/ (press Ctrl+C to stop)."
    $NodeServer = "process.argv[2]=process.argv[1]; eval(require('node:fs').readFileSync('build/serve-local.js', 'utf8'))"
    & $NodeCommand.Source -e $NodeServer $Port
    if ($LASTEXITCODE -ne 0) { throw "The local web server exited with code $LASTEXITCODE." }
} finally {
    Pop-Location
}
