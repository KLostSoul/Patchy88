param([Parameter(Mandatory)][string]$Mt)

$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $env:CGO_ENABLED = '0'
    $env:GOOS = 'windows'
    foreach ($entry in @(@('386', 'patchyPCE-x86.exe'), @('amd64', 'patchyPCE-x64.exe'))) {
        $env:GOARCH = $entry[0]
        $binary = Join-Path (Split-Path -Parent $PSScriptRoot) $entry[1]
        go build -buildvcs=false -trimpath -ldflags '-H windowsgui' -o $binary .
        if ($LASTEXITCODE -ne 0) { throw "Go build failed: $($entry[0])" }
        & $Mt -nologo -manifest patchypce.manifest "-outputresource:$binary;#1"
        if ($LASTEXITCODE -ne 0) { throw "Manifest embedding failed: $($entry[0])" }
    }
}
finally {
    Pop-Location
}
