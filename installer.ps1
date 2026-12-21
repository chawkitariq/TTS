# Run the Gemma dictation at Windows sign-in, from this folder, and start it now
$dest = $PSScriptRoot
$pyw = Join-Path (Split-Path (Get-Command python).Source) "pythonw.exe"
$script = Join-Path $dest "gemma_dictee.py"

$lnk = Join-Path ([Environment]::GetFolderPath("Startup")) "Gemma Dictee.lnk"
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut($lnk)
$s.TargetPath = $pyw
$s.Arguments = "`"$script`""
$s.WorkingDirectory = $dest
$s.Save()

# Stop any running instance, then start
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
  Where-Object { $_.CommandLine -like "*gemma_dictee.py*" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Process $pyw -ArgumentList "`"$script`"" -WorkingDirectory $dest

Write-Host "Autostart shortcut: $lnk"
Write-Host "Log: $dest\gemma_dictee.log"
