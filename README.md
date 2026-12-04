# 我的第一个仓库

这是我的 GitHub 入门仓库，用来练习版本管理。里面放了我的齿轮计算器源码和一份使用说明。

## 📥 下载

**网页直接下载（推荐，不用装任何东西）**

- 仓库主页：https://github.com/0-0-YS/0-0
- 一键下载 ZIP：https://github.com/0-0-YS/0-0/archive/refs/heads/main.zip
  （在仓库主页点绿色 **Code → Download ZIP** 也是同一个文件）

**用命令行克隆（需要装 Git）**

```bash
git clone https://github.com/0-0-YS/0-0.git
```

克隆下来是完整仓库，能看历史、能提交；ZIP 只是当前版本的快照，没有历史。

## 📦 仓库里有什么

| 路径 | 说明 |
|---|---|
| `齿轮计算器/` | 齿轮参数计算工具（PySide6），含源码、打包脚本、说明 |
| `GitHub使用说明.md` | 上传/更新仓库的完整流程速查 |
| `scripts/hello.py` | 一个示例脚本 |
| `notes.md` | 随手记 |
| `README.md` | 就是你现在看的这个 |

## 🔧 齿轮计算器怎么跑

```bash
pip install PySide6
python 齿轮计算器/源码/gear_app.py
```

打包成 exe：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon 齿轮计算器/源码/assets/app.ico --name 齿轮计算器 齿轮计算器/源码/gear_app.py
```

详细说明见 `齿轮计算器/README.md`。

## 怎么用这个仓库

1. 改一下 `notes.md` 里的一行字
2. 打开 GitHub Desktop，左边会看到这个改动
3. 写一句提交说明，点 Commit
4. 顶部点 Push，就同步到网上了

## 记住三件事

- **Commit（提交）**：把这次改动存成一个快照
- **Push（推送）**：把本地快照传到 GitHub
- **History（历史）**：能看到每次改了什么，随时能回退

## 身份

已经配置好的提交人：`0-0-YS <18030634642@163.com>`
