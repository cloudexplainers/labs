# Test C on Windows: memory in use = total minus available, disk used on C:, processes, version. Read-only.
$o = Get-CimInstance Win32_OperatingSystem
$avail = (Get-CimInstance Win32_PerfRawData_PerfOS_Memory).AvailableBytes
$total = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory
$c = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"
$v = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
$r = [ordered]@{ os = $o.Caption; version = $v.DisplayVersion; build = "$($v.CurrentBuild).$($v.UBR)"; uptime_s = [int]((Get-Date) - $o.LastBootUpTime).TotalSeconds
  ram_total_bytes = [long]$total; ram_available_bytes = [long]$avail; ram_used_bytes = [long]($total - $avail)
  disk_used_bytes = [long]($c.Size - $c.FreeSpace); processes = @(Get-Process | Where-Object Id -ne $PID).Count
  top = @(Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 15 | ForEach-Object { "$($_.Name) $([int]($_.WorkingSet64/1MB)) MB" }) }
$name = if ($args[0]) { $args[0] } elseif ($env:TAG) { $env:TAG } else { 'facts-win' }
Invoke-RestMethod -Method Post -Uri "http://10.77.0.1:8000/$name.json" -Body ($r | ConvertTo-Json)
