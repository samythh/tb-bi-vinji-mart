<#
Pengujian lapis dashboard: menjalankan query DAX ke model Power BI Desktop yang sedang terbuka
(VinjiMart_BI.pbip sesudah Refresh) dan membandingkannya dengan nilai sumber di docs/hasil_pengujian.csv.
Hasil ditulis ke docs/hasil_pengujian_dashboard.csv.

    powershell -ExecutionPolicy Bypass -File scripts/uji_dashboard.ps1

Power BI Desktop menjalankan Analysis Services lokal (msmdsrv.exe) pada port acak; skrip mencari
port tersebut dan memakai pustaka ADOMD.NET bawaan Power BI Desktop.
#>
param([int]$Port = 0)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot

$pbi = Get-Process PBIDesktop -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $pbi) { throw 'Power BI Desktop belum terbuka. Buka dashboard/VinjiMart_BI.pbip lalu Refresh.' }
$dll = Get-ChildItem (Split-Path $pbi.Path) -Filter 'Microsoft.PowerBI.AdomdClient.dll' -Recurse | Select-Object -First 1
try { Add-Type -Path $dll.FullName } catch [System.Reflection.ReflectionTypeLoadException] { }   # tipe ADOMD tetap termuat
if ($Port -eq 0) {
    $Port = Get-NetTCPConnection -State Listen -OwningProcess (Get-Process msmdsrv).Id |
        Select-Object -ExpandProperty LocalPort -First 1
}
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Port")
$conn.Open()

function Get-DaxValue([string]$expr) {
    $cmd = $conn.CreateCommand()
    $cmd.CommandText = "EVALUATE ROW(""v"", $expr)"
    $r = $cmd.ExecuteReader(); $null = $r.Read(); $v = $r.GetValue(0); $r.Close()
    return $v
}

$okt = 'dim_tanggal[tahun_bulan] = "2026-10"'
$dax = [ordered]@{
    T01 = 'CALCULATE([Jumlah Nota], fact_penjualan_nota[sumber_data] = "asli")'
    T02 = "CALCULATE([Total Omzet], $okt)"
    T03 = "CALCULATE([Total Modal], $okt)"
    T04 = "CALCULATE([Laba Kotor], $okt)"
    T05 = "ROUND(CALCULATE([Margin %], $okt) * 100, 2)"
    T06 = "ROUND(CALCULATE([AOV], $okt), 2)"
    T07 = "CALCULATE([Jumlah Nota Rugi], $okt)"
    T08 = "CALCULATE([Jumlah Nota], $okt, dim_kasir[peran] = ""Admin"")"
    T09 = "CALCULATE([Nota Tertinggi Harian], $okt)"
    T10 = 'CALCULATE([Jumlah Nota], fact_penjualan_nota[sumber_data] = "sintetis")'
    T11 = 'CALCULATE([Total Omzet], fact_penjualan_nota[sumber_data] = "sintetis")'
    T12 = 'CALCULATE([Total Omzet], dim_tanggal[tahun_bulan] = "2026-09")'
    T13 = 'ROUND([Growth MoM] * 100, 2)'
    T14 = '[Nilai Persediaan]'
    T15 = 'ROUND([Days of Inventory], 2)'
    T16 = '[Jumlah Dead Stock]'
    T17 = '[Modal Dead Stock]'
    T18 = '[Jumlah Stok Kritis]'
    T19 = '[Barang Margin <= 0]'
    T20 = '[Stok Gudang Negatif]'
    T21 = '[Jumlah Barang Pareto 80%]'
}

$sumber = Import-Csv (Join-Path $root 'docs\hasil_pengujian.csv') -Encoding UTF8
$inv = [Globalization.CultureInfo]::InvariantCulture
$hasil = foreach ($s in $sumber) {
    if ($dax.Contains($s.kode)) {
        $v = Get-DaxValue $dax[$s.kode]
        $e = [double]::Parse($s.nilai_sumber, $inv)
        $ok = ($null -ne $v) -and ([math]::Abs([double]$v - $e) -le 0.01)
        [pscustomobject]@{ kode = $s.kode; measure_dax = $dax[$s.kode]; nilai_dashboard = ([double]$v).ToString($inv)
                           nilai_sumber = $s.nilai_sumber; status = $(if ($ok) { 'Sesuai' } else { 'TIDAK SESUAI' }) }
    }
}

# pemeriksaan model: jumlah measure dan galat DAX
$cmd = $conn.CreateCommand()
$cmd.CommandText = 'EVALUATE SELECTCOLUMNS(INFO.MEASURES(), "n", [Name], "e", [ErrorMessage])'
$r = $cmd.ExecuteReader(); $nm = 0; $galat = @()
while ($r.Read()) { $nm++; if ($r.GetValue(1)) { $galat += $r.GetValue(0) } }
$r.Close(); $conn.Close()

$out = Join-Path $root 'docs\hasil_pengujian_dashboard.csv'
$hasil | Export-Csv $out -NoTypeInformation -Encoding UTF8
$hasil | Format-Table kode, nilai_dashboard, nilai_sumber, status -AutoSize | Out-String -Width 160
$n = @($hasil | Where-Object status -eq 'Sesuai').Count
"{0}/{1} measure dashboard sesuai; {2} measure di model, {3} bergalat; hasil disimpan di docs\hasil_pengujian_dashboard.csv" -f $n, @($hasil).Count, $nm, $galat.Count
if ($n -ne @($hasil).Count -or $galat.Count) { exit 1 }
