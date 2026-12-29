# Hitung ulang di Excel dan simpan nilainya
$ErrorActionPreference = 'Stop'; $f = Join-Path (Split-Path $PSScriptRoot) 'files\kendali-panen.xlsx'
$x = New-Object -ComObject Excel.Application; $x.Visible = $false; $x.DisplayAlerts = $false
try { $w = $x.Workbooks.Open($f); $x.CalculateFull(); $w.Sheets(1).Activate(); $w.Save(); $w.Close($false) } finally { $x.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($x) }
