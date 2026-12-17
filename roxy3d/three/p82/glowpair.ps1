param([string]$Dir, [string]$Crops = '')  # Crops: "name:room:shot:cx:cy;..." 1:1 crops of 1280x720 around cx,cy
# Labeled side-by-side BEFORE (full-res glow) / AFTER (half-res glow) images, JPG q92, into $Dir\glow
Add-Type -AssemblyName System.Drawing
$out = Join-Path $Dir 'glow'; New-Item -ItemType Directory -Force $out | Out-Null
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | ? MimeType -eq 'image/jpeg'
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 92L
function Pair($a, $b, $title, $name) {
  $w = $a.Width; $h = $a.Height; $gap = 12; $bar = 64
  $bmp = New-Object System.Drawing.Bitmap ($w * 2 + $gap), ($h + $bar)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.TextRenderingHint = 'AntiAliasGridFit'; $g.Clear([System.Drawing.Color]::FromArgb(18, 18, 22))
  $g.DrawImage($a, 0, $bar, $w, $h); $g.DrawImage($b, $w + $gap, $bar, $w, $h)
  $f = New-Object System.Drawing.Font 'Segoe UI', 26, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
  $g.DrawString("BEFORE  |  full-res glow  |  $title", $f, (New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 200, 120))), 16, 16)
  $g.DrawString("AFTER  |  half-res glow, no lobby mips  |  $title", $f, (New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(120, 220, 255))), ($w + $gap + 16), 16)
  $bmp.Save((Join-Path $out "$name.jpg"), $enc, $ep); $g.Dispose(); $bmp.Dispose()
}
function Load($p) { [System.Drawing.Image]::FromFile($p) }
function Half($img) { $b = New-Object System.Drawing.Bitmap ([int]($img.Width / 2)), ([int]($img.Height / 2)); $g = [System.Drawing.Graphics]::FromImage($b); $g.InterpolationMode = 'HighQualityBicubic'; $g.DrawImage($img, 0, 0, $b.Width, $b.Height); $g.Dispose(); $b }
function Crop($img, $cx, $cy) { $w = 1280; $h = 720; $x = [Math]::Max(0, [Math]::Min($img.Width - $w, $cx - $w / 2)); $y = [Math]::Max(0, [Math]::Min($img.Height - $h, $cy - $h / 2)); $b = New-Object System.Drawing.Bitmap $w, $h; $g = [System.Drawing.Graphics]::FromImage($b); $g.DrawImage($img, (New-Object System.Drawing.Rectangle 0, 0, $w, $h), (New-Object System.Drawing.Rectangle $x, $y, $w, $h), [System.Drawing.GraphicsUnit]::Pixel); $g.Dispose(); $b }
foreach ($room in 'lobby', 'aud') { foreach ($shot in 'still', 'close1') {
  $a = Load "$Dir\g-$room-old-$shot.png"; $b = Load "$Dir\g-$room-new-$shot.png"
  Pair (Half $a) (Half $b) "$room $shot (whole frame, half size)" "$room-$shot"; $a.Dispose(); $b.Dispose() } }
if ($Crops) { foreach ($c in $Crops.Split(';')) { $n, $room, $shot, $cx, $cy = $c.Split(':')
  $a = Load "$Dir\g-$room-old-$shot.png"; $b = Load "$Dir\g-$room-new-$shot.png"
  Pair (Crop $a ([int]$cx) ([int]$cy)) (Crop $b ([int]$cx) ([int]$cy)) "$room $n (1:1 crop)" "crop-$room-$n"; $a.Dispose(); $b.Dispose() } }
