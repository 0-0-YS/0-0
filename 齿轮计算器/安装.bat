@echo off
chcp 65001 >nul
title 齿轮计算器 安装程序
echo ========================================
echo   齿轮计算器 v1.1  安装程序
echo   作者 TZY
echo ========================================
echo.
echo 将安装到： %%LOCALAPPDATA%%\GearCalc
echo 并创建桌面和开始菜单快捷方式。
echo.
set /p OK=按回车开始安装，输入 n 取消：
if /i "%OK%"=="n" exit /b

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if errorlevel 1 (
  echo.
  echo 安装失败，请把上面的错误信息发给作者。
) else (
  echo.
  echo 安装完成！桌面已生成“齿轮计算器”图标。
  echo 想卸载：开始菜单 -> 齿轮计算器 -> 卸载。
)
echo.
pause
