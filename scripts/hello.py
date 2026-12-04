"""示例脚本：改改看，改完在 GitHub Desktop 里就能看到差异。"""


def greet(name: str = "世界") -> str:
    return f"你好，{name}！"


if __name__ == "__main__":
    print(greet())
    print("这是一个放在 GitHub 仓库里的示例脚本。")
