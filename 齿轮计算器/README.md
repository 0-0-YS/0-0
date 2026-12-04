# 齿轮计算器

一个用 PySide6 写的齿轮参数计算小工具，支持圆柱齿轮、内齿圈、锥齿轮、齿条和齿根圆角计算。

## 目录结构

```
齿轮计算器/
├── 源码/
│   ├── gear_app.py       # 界面（PySide6）
│   ├── gear_core.py      # 计算核心，纯函数，可单独 import
│   ├── make_icon.py      # 生成图标
│   ├── assets/           # 图标资源
│   └── tests/test_core.py# 计算单元的测试
├── installer.iss         # Inno Setup 打包脚本
├── install.ps1           # 一键安装脚本
├── 安装.bat              # 双击安装
└── 使用说明.txt          # 给使用者的说明
```

## 直接运行（需要 Python）

```bash
pip install PySide6
python 源码/gear_app.py
```

## 打包成 exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon 源码/assets/app.ico --name 齿轮计算器 源码/gear_app.py
```

或者用 `installer.iss` 配合 Inno Setup 打安装包。

## 说明

- 打包产物（`_internal/`、`.exe`、安装程序）体积约 100 MB，不放进仓库，需要的人自己构建
- 计算逻辑都在 `gear_core.py` 里，和界面解耦，方便测试
