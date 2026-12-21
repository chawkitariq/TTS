# Lance la dictee Gemma au demarrage de Windows, depuis ce dossier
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

# Arreter une instance deja lancee, puis demarrer
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
  Where-Object { $_.CommandLine -like "*gemma_dictee.py*" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Process $pyw -ArgumentList "`"$script`"" -WorkingDirectory $dest

Write-Host "Demarrage automatique : $lnk"
Write-Host "Journal : $dest\gemma_dictee.log"
