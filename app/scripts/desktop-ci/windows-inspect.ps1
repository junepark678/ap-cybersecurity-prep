param([int]$AppPid, [int]$Port, [switch]$Diagnostics)
$ErrorActionPreference = 'Stop'

# Keep command lines and unrelated processes, sockets and registry data out of
# stdout. An empty set of listeners is a useful result on a startup timeout.
$children = @(Get-CimInstance Win32_Process -Filter "Name = 'msedgewebview2.exe' AND ParentProcessId = $AppPid")
$browsers = @($children | ForEach-Object ProcessId)
$sockets = @(Get-NetTCPConnection -State Listen | Where-Object {
    $_.LocalPort -eq $Port -or $_.OwningProcess -in $browsers
})
$result = @{
    browsers = $browsers
    listeners = @($sockets | Where-Object LocalPort -eq $Port | ForEach-Object {
        @{
            LocalAddress = if ($_.LocalAddress -in '127.0.0.1', '::1') { $_.LocalAddress } else { 'non-loopback' }
            OwningProcess = $_.OwningProcess
        }
    })
}
if ($Diagnostics) {
    $result.browserListeningPorts = @($sockets | Where-Object OwningProcess -in $browsers | ForEach-Object LocalPort)
    $result.portFlagSeen = [bool]($children | Where-Object CommandLine -match '(?:^|[\s"])--remote-debugging-port=0(?:[\s"]|$)')
    $result.policies = foreach ($hive in 'HKLM', 'HKCU') {
        $edge = "${hive}:\Software\Policies\Microsoft\Edge"
        $key = Get-Item -LiteralPath $edge -ErrorAction SilentlyContinue
        $overrides = foreach ($name in 'AdditionalBrowserArguments', 'UserDataFolder', 'BrowserExecutableFolder') {
            $override = Get-Item -LiteralPath "$edge\WebView2\$name" -ErrorAction SilentlyContinue
            if ($override -and ($override.GetValueNames() | Where-Object { $_ -in '*', 'practice-exam.exe', 'dev.apcyprep.practice' })) {
                $name
            }
        }
        @{
            hive = $hive
            debugBlocked = $null -ne $key -and $key.GetValue('RemoteDebuggingAllowed') -eq 0
            devToolsBlocked = $null -ne $key -and $key.GetValue('DeveloperToolsAvailability') -eq 2
            webViewOverrides = @($overrides)
        }
    }
}
$result | ConvertTo-Json -Depth 4 -Compress
