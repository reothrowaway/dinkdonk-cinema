param([string]$Dir)
# Labeled side-by-side BEFORE (regular) / AFTER (3D world) images, JPG q90, into $Dir\pairs
Add-Type -AssemblyName System.Drawing
$out = Join-Path $Dir 'pairs'; New-Item -ItemType Directory -Force $out | Out-Null
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | ? MimeType -eq 'image/jpeg'
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 90L
function Pair($before, $after, $title, $name) {
  $a = [System.Drawing.Image]::FromFile($before); $b = [System.Drawing.Image]::FromFile($after)
  $w = $a.Width; $h = $a.Height; $gap = [int]($w / 160); $bar = [int]($h / 11)
  $bmp = New-Object System.Drawing.Bitmap ($w * 2 + $gap), ($h + $bar)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.TextRenderingHint = 'AntiAliasGridFit'; $g.Clear([System.Drawing.Color]::FromArgb(18, 18, 22))
  $g.DrawImage($a, 0, $bar, $w, $h); $g.DrawImage($b, $w + $gap, $bar, $w, $h)
  $f = New-Object System.Drawing.Font 'Segoe UI', ([float]($bar * 0.42)), ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
  $fs = New-Object System.Drawing.Font 'Segoe UI', ([float]($bar * 0.30)), ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
  $y = [int]($bar * 0.22)
  $g.DrawString('BEFORE  |  regular (live)', $f, (New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 200, 120))), [int]($bar * 0.3), $y)
  $g.DrawString('AFTER  |  3D world', $f, (New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(120, 220, 255))), ($w + $gap + [int]($bar * 0.3)), $y)
  $sz = $g.MeasureString($title, $fs)
  $g.DrawString($title, $fs, [System.Drawing.Brushes]::Gainsboro, ($w - $sz.Width - $bar * 0.3), ($y + $bar * 0.08))
  $sz2 = $g.MeasureString($title, $fs)
  $g.DrawString($title, $fs, [System.Drawing.Brushes]::Gainsboro, ($w * 2 + $gap - $sz2.Width - $bar * 0.3), ($y + $bar * 0.08))
  $bmp.Save((Join-Path $out "$name.jpg"), $enc, $ep)
  $g.Dispose(); $bmp.Dispose(); $a.Dispose(); $b.Dispose()
}
Pair "$Dir\lobby-regular-wide.png" "$Dir\lobby-3d-wide.png" 'Lobby | wide | 4K' 'lobby-00-wide'
Pair "$Dir\aud-regular-wide.png" "$Dir\aud-3d-wide.png" 'Auditorium | wide | 4K' 'aud-00-wide'
foreach ($room in 'lobby', 'aud') {
  Get-ChildItem "$Dir\$room-crop-*-regular.png" | % {
    $k = $_.Name -replace "^$room-crop-", '' -replace '-regular\.png$', ''
    $label = ($k -replace '^\d-', '' -replace '-', ' ')
    $rn = if ($room -eq 'aud') { 'Auditorium' } else { 'Lobby' }
    Pair $_.FullName "$Dir\$room-crop-$k-3d.png" "$rn | close-up | $label" "$room-crop-$k"
  }
}
Get-ChildItem "$Dir\lobby-regular-camzoom-*.jpg" | % {
  $k = $_.Name -replace '^lobby-regular-camzoom-', '' -replace '\.jpg$', ''
  Pair $_.FullName "$Dir\lobby-3d-camzoom-$k.jpg" "Lobby | camera zoom 2.5x | $($k -replace '^\d-','' -replace '-',' ') (framing differs a little)" "lobby-zoom-$k"
}
