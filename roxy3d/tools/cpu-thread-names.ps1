param([int]$ObsId)
$obsPath = (Get-Process -Id $ObsId).Path
if (-not $obsPath -or -not $obsPath.EndsWith('\obs-portable\bin\64bit\obs64.exe', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Cannot verify the portable OBS executable for this PID'
}
$portable = (Get-Item -LiteralPath $obsPath).Directory.Parent.Parent.FullName + '\'
# Read Windows' own thread names, including compositor threads that did not emit
# DevTools timeline events in the sampled window.
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class CinemaThreadName {
  [DllImport("kernel32")] static extern IntPtr OpenThread(uint rights, bool inherit, uint id);
  [DllImport("kernel32")] static extern int GetThreadDescription(IntPtr thread, out IntPtr name);
  [DllImport("kernel32")] static extern IntPtr LocalFree(IntPtr mem);
  [DllImport("kernel32")] static extern bool CloseHandle(IntPtr handle);
  public static string Read(uint id) {
    var thread = OpenThread(0x0800, false, id);
    if (thread == IntPtr.Zero) return "";
    try {
      IntPtr name;
      if (GetThreadDescription(thread, out name) < 0 || name == IntPtr.Zero) return "";
      try { return Marshal.PtrToStringUni(name); } finally { LocalFree(name); }
    } finally { CloseHandle(thread); }
  }
}
'@
$names = @{}
foreach ($p in Get-Process -Name obs64,obs-browser-page -ErrorAction SilentlyContinue) {
    if ($p.Id -ne $ObsId -and ($p.ProcessName -ne 'obs-browser-page' -or
        -not $p.Path -or -not $p.Path.StartsWith($portable, [StringComparison]::OrdinalIgnoreCase))) { continue }
    foreach ($t in $p.Threads) {
        $names["$($p.Id)/$($t.Id)"] = [CinemaThreadName]::Read($t.Id)
    }
}
ConvertTo-Json $names -Compress
