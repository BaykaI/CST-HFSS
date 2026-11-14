# Логгер отвалов сети. Каждые 5 с проверяет связь; при смене состояния пишет подробный снимок.
# Лог: C:\WORK\netlog\netwatch-YYYY-MM-DD.log
$ErrorActionPreference = 'SilentlyContinue'
$dir = 'C:\WORK\netlog'
$gwMain = '172.16.40.1'      # основная сеть (Ethernet 3)
$gwClus = '192.168.0.1'      # сеть кластера (Ethernet)
$dnsSrv = @('195.19.33.202', '192.168.0.1', '8.8.8.8')
$interval = 5

function Log($t) {
    $f = Join-Path $dir ("netwatch-{0:yyyy-MM-dd}.log" -f (Get-Date))
    Add-Content -Path $f -Value ("{0:HH:mm:ss} {1}" -f (Get-Date), $t) -Encoding UTF8
}

function PingOk($ip, $ms = 1500) {
    try { $p = New-Object System.Net.NetworkInformation.Ping; return ($p.Send($ip, $ms).Status -eq 'Success') } catch { return $false }
}

function TcpOk($ip, $port, $ms = 2000) {
    try {
        $c = New-Object System.Net.Sockets.TcpClient
        $a = $c.BeginConnect($ip, $port, $null, $null)
        $ok = $a.AsyncWaitHandle.WaitOne($ms) -and $c.Connected
        $c.Close(); return $ok
    } catch { return $false }
}

function DnsOk($srv) {
    try { $x = Resolve-DnsName ya.ru -Server $srv -DnsOnly -QuickTimeout -ErrorAction Stop; return [bool]$x } catch { return $false }
}

function Probe {
    $r = [ordered]@{}
    $r.gwMain  = PingOk $gwMain
    $r.gwClus  = PingOk $gwClus
    $r.ip8888  = PingOk '8.8.8.8'
    $r.tcp1111 = TcpOk '1.1.1.1' 443
    foreach ($s in $dnsSrv) { $r["dns_$s"] = DnsOk $s }
    try { $null = [System.Net.Dns]::GetHostAddresses('ya.ru'); $r.dnsSys = $true } catch { $r.dnsSys = $false }
    $r.route = (Get-NetRoute -DestinationPrefix 0.0.0.0/0 | Sort-Object { $_.RouteMetric + $_.InterfaceMetric } | Select-Object -First 1).InterfaceAlias
    $r.link  = (Get-NetAdapter | Where-Object { $_.Name -in 'Ethernet','Ethernet 3','AmneziaVPN' } | ForEach-Object { "$($_.Name)=$($_.Status)" }) -join ';'
    return $r
}

function Key($r) { ($r.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join ' ' }

function Snapshot($why) {
    Log "=== SNAPSHOT: $why ==="
    Log ("Adapters: " + ((Get-NetAdapter | ForEach-Object { "$($_.Name)[$($_.Status),$($_.LinkSpeed)]" }) -join ' | '))
    Get-NetIPConfiguration | ForEach-Object {
        Log ("IPCfg $($_.InterfaceAlias): IP=$($_.IPv4Address.IPAddress) GW=$($_.IPv4DefaultGateway.NextHop) DNS=$($_.DNSServer.ServerAddresses -join ',')")
    }
    Get-NetRoute -DestinationPrefix 0.0.0.0/0 | ForEach-Object { Log ("DefRoute: $($_.InterfaceAlias) via $($_.NextHop) rm=$($_.RouteMetric) im=$($_.InterfaceMetric)") }
    $fr = Find-NetRoute -RemoteIPAddress 8.8.8.8 | Select-Object -First 1
    Log ("Route to 8.8.8.8 -> if=$($fr.InterfaceAlias) nexthop=$($fr.NextHop)")
    Log ("VPN routes count: " + (Get-NetRoute -InterfaceAlias AmneziaVPN -AddressFamily IPv4 | Measure-Object).Count)
    Log ("VPN svc/procs: " + ((Get-Process | Where-Object { $_.ProcessName -match 'amnezia|wireguard|awg|openvpn' } | ForEach-Object { $_.ProcessName }) -join ',') + ' | ' + ((Get-Service | Where-Object { $_.Name -match 'amnezia|wireguard' } | ForEach-Object { "$($_.Name)=$($_.Status)" }) -join ','))
    Log ("ARP gw: " + ((Get-NetNeighbor -IPAddress $gwMain,$gwClus | ForEach-Object { "$($_.IPAddress)=$($_.State)" }) -join ' '))
    $tr = & tracert -d -h 5 -w 800 8.8.8.8 2>&1 | Out-String
    Log ("tracert 8.8.8.8:`n" + $tr.Trim())
    $ev = Get-WinEvent -FilterHashtable @{LogName='System';StartTime=(Get-Date).AddMinutes(-3)} | Where-Object { $_.ProviderName -match 'Tcpip|Dhcp|NetworkProfile|Rtk|rt640|e1|NDIS|usb|Kernel-PnP|WLAN|Wireguard|Tunnel' } | Select-Object -First 15
    foreach ($e in $ev) { Log ("EVT $($e.TimeCreated.ToString('HH:mm:ss')) $($e.ProviderName) id=$($e.Id): " + (($e.Message -split "`n")[0])) }
    Log "=== END SNAPSHOT ==="
}

Log "netwatch started (pid $PID)"
$prevKey = $null; $prevOk = $null; $lastBeat = Get-Date
while ($true) {
    $r = Probe
    $key = Key $r
    $ok = $r.ip8888 -and $r.dnsSys -and $r.tcp1111
    if ($key -ne $prevKey) {
        Log ("STATE " + $(if ($ok) { 'OK ' } else { 'BAD' }) + " " + $key)
        if (-not $ok -and ($prevOk -ne $false)) { Snapshot 'связь пропала' }
        elseif ($ok -and ($prevOk -eq $false)) { Snapshot 'связь восстановилась' }
        elseif (-not $ok) { Snapshot 'состояние изменилось во время отвала' }
        $prevKey = $key; $prevOk = $ok; $lastBeat = Get-Date
    }
    elseif (((Get-Date) - $lastBeat).TotalMinutes -ge 10) { Log "heartbeat $(if ($ok) {'OK'} else {'BAD'})"; $lastBeat = Get-Date }
    Start-Sleep -Seconds $interval
}
