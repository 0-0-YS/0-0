# 齿轮计算器 安装脚本（无需管理员权限）
# 安装到 %LOCALAPPDATA%\GearCalc，建桌面/开始菜单快捷方式，注册到"应用"列表

$ErrorActionPreference = "Stop"

$src = $PSScriptRoot
$ver = "1.1.0"
$name = "齿轮计算器"
$dest = Join-Path $env:LOCALAPPDATA "GearCalc"
$exe  = Join-Path $dest "$name.exe"

Write-Host "源目录: $src"
Write-Host "目标目录: $dest"

if (-not (Test-Path (Join-Path $src "$name.exe"))) {
    Write-Host "找不到 $name.exe，请确认安装包解压完整。" -ForegroundColor Red
    exit 1
}

# 1) 复制文件
if (Test-Path $dest) {
    Write-Host "检测到旧版本，正在覆盖…"
    Get-ChildItem $dest -Force | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
} else {
    New-Item -ItemType Directory -Path $dest -Force | Out-Null
}
Copy-Item (Join-Path $src "*") $dest -Recurse -Force

# 2) 快捷方式
$ws = New-Object -ComObject WScript.Shell
$desk = [Environment]::GetFolderPath("Desktop")
$lnk = $ws.CreateShortcut((Join-Path $desk "$name.lnk"))
$lnk.TargetPath = $exe
$lnk.WorkingDirectory = $dest
$lnk.IconLocation = "$exe,0"
$lnk.Description = "齿轮参数计算器"
$lnk.Save()
Write-Host "已创建桌面快捷方式"

$startDir = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\齿轮计算器"
New-Item -ItemType Directory -Path $startDir -Force | Out-Null
$sl = $ws.CreateShortcut((Join-Path $startDir "$name.lnk"))
$sl.TargetPath = $exe
$sl.WorkingDirectory = $dest
$sl.IconLocation = "$exe,0"
$sl.Save()

# 3) 卸载快捷方式 + 卸载脚本
$uninst = Join-Path $dest "卸载.ps1"
@'
$ErrorActionPreference = "SilentlyContinue"
$dest = Join-Path $env:LOCALAPPDATA "GearCalc"
$desk = [Environment]::GetFolderPath("Desktop")
Remove-Item (Join-Path $desk "齿轮计算器.lnk") -Force
Remove-Item (Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\齿轮计算器") -Recurse -Force
Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\GearCalc" -Recurse -Force
Remove-Item (Join-Path $env:LOCALAPPDATA "GearCalc") -Recurse -Force
Write-Host "已卸载 齿轮计算器"
Read-Host "按回车关闭"
'@ | Out-File -FilePath $uninst -Encoding utf8

$ul = $ws.CreateShortcut((Join-Path $startDir "卸载.lnk"))
$ul.TargetPath = "powershell.exe"
$ul.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$uninst`""
$ul.IconLocation = "$env:SystemRoot\System32\shell32.dll,131"
$ul.Save()

# 4) 注册到"应用和功能"
$reg = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\GearCalc"
New-Item -Path $reg -Force | Out-Null
Set-ItemProperty $reg DisplayName $name
Set-ItemProperty $reg DisplayVersion $ver
Set-ItemProperty $reg Publisher "TZY"
Set-ItemProperty $reg InstallLocation $dest
Set-ItemProperty $reg DisplayIcon $exe
Set-ItemProperty $reg UninstallString "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$uninst`""
Set-ItemProperty $reg NoModify 1 -Type DWord
Set-ItemProperty $reg NoRepair 1 -Type DWord

Write-Host "已注册到 设置-应用 列表" -ForegroundColor Green
exit 0
