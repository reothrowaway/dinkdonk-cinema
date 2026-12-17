param([string]$Dir, [string]$Room, [string]$Spots)  # Spots: "label:cx:cy;..." in 4K px
Add-Type -AssemblyName System.Drawing
$w = 1280; $h = 720
foreach ($ver in 'regular', '3d') {
  $src = [System.Drawing.Image]::FromFile((Join-Path $Dir "$Room-$ver-wide.png"))
  foreach ($s in $Spots.Split(';')) {
    $l, $cx, $cy = $s.Split(':')
    $x = [Math]::Max(0, [Math]::Min($src.Width - $w, [int]$cx - $w / 2))
    $y = [Math]::Max(0, [Math]::Min($src.Height - $h, [int]$cy - $h / 2))
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.DrawImage($src, (New-Object System.Drawing.Rectangle 0, 0, $w, $h), (New-Object System.Drawing.Rectangle $x, $y, $w, $h), [System.Drawing.GraphicsUnit]::Pixel)
    $bmp.Save((Join-Path $Dir "$Room-crop-$l-$ver.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
  }
  $src.Dispose()
}
