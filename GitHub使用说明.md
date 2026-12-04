# GitHub 使用说明（本机版）

写给自己的速查卡。仓库：https://github.com/0-0-YS/0-0
本地路径：`C:\Users\18030\Documents\GitHub\hello-github`

---

## 一句话版

**文件放进文件夹 → Commit → Push。**

放进文件夹 ≠ 上传；Commit 了不 Push，网页上照样看不到。

---

## 日常上传新文件

1. 把文件复制进 `hello-github` 文件夹（可以建子文件夹）
2. 切到 GitHub Desktop，左侧 **Changes** 会显示出来（绿色 A = 新增）
3. 不该传的取消勾选（`.lnk` 快捷方式、超大文件、临时文件）
4. 左下 **Summary** 写一句说明（必填）
5. 点 **Commit to main**
6. 顶部点 **Push origin ↑N**

推送成功后顶部变回 **Fetch origin**，就同步完了。

---

## 更新已有文件

`Repository → Show in Explorer`（Ctrl+Shift+F）打开文件夹 → 改文件保存 → 回 Desktop，Changes 显示 M（修改）→ Summary → Commit → Push。

## 删除文件

在文件夹里删掉 → Desktop 显示红色 D → Commit → Push。

## 网页上改了东西，本地要同步

回 Desktop 点 **Fetch origin**（必要时 **Pull origin**），本地才会更新。

口诀：**先 Pull 再改，改完 Commit 再 Push。**

## 看历史 / 回退

- **History** 标签：每条提交改了什么，逐行可见
- 想撤销某次：History 里右键那条 → `Revert changes in commit`
- 想改但还没提交：Changes 里右键文件 → `Discard changes`

---

## 命令行版（备选）

```bash
cd C:\Users\18030\Documents\GitHub\hello-github
git status            # 看改动
git add .             # 全部加入暂存
git commit -m "说明"   # 提交
git push              # 推送
git pull              # 拉取
git log --oneline     # 看历史
```

命令行推送会要凭据；没配过就用 Desktop 点，客户端有登录态。

---

## 常见坑

| 现象 | 原因 | 解决 |
|---|---|---|
| 网页上看不到文件 | 只 Commit 没 Push | 点顶部 Push origin |
| `.lnk` 别人打不开 | 快捷方式是本机路径 | 传 `.exe` / 源码，别传 `.lnk` |
| `file is too large` | 单文件超 100 MB | 大文件放 Releases 或网盘 |
| `LF will be replaced by CRLF` | Windows 换行符差异 | 正常警告，忽略 |
| Push 要登录 | 凭据过期 | File → Options → Accounts 重新登录 |

---

## 首次建仓库（备用）

1. GitHub Desktop → `File → New Repository...`
2. Name 填名字，Local path 选位置，勾 `Initialize with README`
3. 右上 **Publish repository**，勾 private 就是私有

---

最后更新：2026-12-04
