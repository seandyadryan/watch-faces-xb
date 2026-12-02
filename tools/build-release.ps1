param(
    [string]$Keystore = 'D:\KEYSTORE\xbwatchfaces.jks'
)

$ErrorActionPreference = 'Stop'
$xbRoot = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path -LiteralPath $Keystore -PathType Leaf)) {
    throw "Upload keystore was not found at $Keystore."
}
if (-not $env:XB_RELEASE_STORE_PASSWORD) {
    $xbPassword = Read-Host 'Upload keystore password' -AsSecureString
    $env:XB_RELEASE_STORE_PASSWORD = [System.Net.NetworkCredential]::new('', $xbPassword).Password
    $xbClearPassword = $true
}
$xbPreviousStore = $env:XB_RELEASE_STORE_FILE
$env:XB_RELEASE_STORE_FILE = (Resolve-Path -LiteralPath $Keystore).Path
Push-Location $xbRoot
try {
    & .\gradlew.bat :wear:bundleRelease :companion:bundleRelease
    if ($LASTEXITCODE -ne 0) { throw "Gradle failed with exit code $LASTEXITCODE." }
    New-Item -ItemType Directory -Force 'artifacts' | Out-Null
    Copy-Item -LiteralPath 'wear/build/outputs/bundle/release/wear-release.aab' -Destination 'artifacts/xb-watch-faces-wear-1.0.0.aab'
    Copy-Item -LiteralPath 'companion/build/outputs/bundle/release/companion-release.aab' -Destination 'artifacts/xb-watch-faces-companion-1.0.0.aab'
} finally {
    Pop-Location
    $env:XB_RELEASE_STORE_FILE = $xbPreviousStore
    if ($xbClearPassword) { Remove-Item Env:XB_RELEASE_STORE_PASSWORD }
}
