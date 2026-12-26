param([switch]$Fresh)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    py -3.12 -B verify-exact.py
    if($LASTEXITCODE){throw 'Exact certificate verification failed'}
    py -3.12 -B verify-norm-shell.py
    if($LASTEXITCODE){throw 'Norm-shell verification failed'}
    lean -o Arithmetic.olean Arithmetic.lean
    if($LASTEXITCODE){throw 'Lean compilation failed'}
    if($Fresh){
        $env:LEAN_PATH=$PSScriptRoot
        $checker=Join-Path (Split-Path (elan which lean)) 'leanchecker.exe'
        & $checker --fresh Arithmetic
        if($LASTEXITCODE){throw 'Fresh arithmetic replay failed'}
    }
} finally { Pop-Location }
