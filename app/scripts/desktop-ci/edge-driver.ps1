$ErrorActionPreference = 'Stop'
# The browser and the embedded WebView2 runtime can be on different builds.
$roots = @(${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA)
$runtime = $roots | ForEach-Object {
    Get-ChildItem "$_\Microsoft\EdgeWebView\Application\*\msedgewebview2.exe" -ErrorAction SilentlyContinue
} | Sort-Object { [version]$_.VersionInfo.ProductVersion } -Descending | Select-Object -First 1
if (!$runtime) { throw 'The Evergreen WebView2 runtime is missing' }
$version = [version]$runtime.VersionInfo.ProductVersion
$folder = Join-Path $env:RUNNER_TEMP 'edge-driver'
$archive = "$folder.zip"
Invoke-WebRequest "https://msedgedriver.microsoft.com/$version/edgedriver_win64.zip" -OutFile $archive
Expand-Archive -LiteralPath $archive -DestinationPath $folder
$driver = Join-Path $folder 'msedgedriver.exe'
$signature = Get-AuthenticodeSignature -FilePath $driver
if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation,') {
    throw 'Invalid Microsoft driver signature'
}
$reported = & $driver --version
Write-Host "WebView2 $version, $reported"
if ($LASTEXITCODE -ne 0 -or $reported -notmatch '\b(\d+\.\d+\.\d+\.\d+)\b' -or
    ([version]$Matches[1]).ToString(3) -ne $version.ToString(3)) {
    throw 'msedgedriver must match the first three parts of the WebView2 version'
}
$folder | Out-File -FilePath $env:GITHUB_PATH -Append -Encoding utf8
# Give the installed-app probe the exact binary checked above, independent of PATH order.
"APCY_EDGE_DRIVER=$driver" | Out-File -FilePath $env:GITHUB_ENV -Append -Encoding utf8
