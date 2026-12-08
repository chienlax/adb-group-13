# Installs the three static Inter files of database/fonts for the current user
# (no admin rights needed) and loads them into the running session.
$src = Join-Path $PSScriptRoot '..\fonts'
$dst = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$key = 'HKCU:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts'
New-Item -ItemType Directory -Force $dst | Out-Null
if (-not (Test-Path $key)) { New-Item -Force $key | Out-Null }

Add-Type -Namespace Win32 -Name Font -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern int AddFontResourceW(string file);
[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr SendMessageTimeoutW(IntPtr hWnd, uint msg, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr result);
'@

$fonts = @{ 'Inter-Regular.ttf' = 'Inter Regular (TrueType)'; 'Inter-Bold.ttf' = 'Inter Bold (TrueType)'; 'Inter-SemiBold.ttf' = 'Inter SemiBold (TrueType)' }
foreach ($f in $fonts.Keys) {
    $target = Join-Path $dst $f
    Copy-Item (Join-Path $src $f) $target -Force
    Set-ItemProperty -Path $key -Name $fonts[$f] -Value $target
    "{0}: AddFontResource -> {1}" -f $f, [Win32.Font]::AddFontResourceW($target)
}
$r = [IntPtr]::Zero
[void][Win32.Font]::SendMessageTimeoutW([IntPtr]0xffff, 0x001D, [IntPtr]::Zero, [IntPtr]::Zero, 2, 2000, [ref]$r)
'WM_FONTCHANGE broadcast'
