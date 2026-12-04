; 齿轮计算器 安装包脚本（Inno Setup 6）
#define MyAppName "齿轮计算器"
#define MyAppVersion "1.5.0"
#define MyAppPublisher "TZY"
#define MyAppExeName "齿轮计算器.exe"

[Setup]
AppId={{8F3C1D62-5A7E-4B21-9C4D-6E2A1B0F7C33}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer_out
OutputBaseFilename=齿轮计算器_安装程序_v{#MyAppVersion}
SetupIconFile=assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加任务："; Flags: checkedonce

[Files]
Source: "齿轮计算器.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "使用说明.txt"; DestDir: "{app}"; Flags: ignoreversion isreadme
Source: "源码\*"; DestDir: "{app}\源码"; Flags: ignoreversion recursesubdirs createallsubdirs skipifsourcedoesntexist

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\使用说明"; Filename: "{app}\使用说明.txt"
Name: "{group}\卸载 {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "立即运行 {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Messages]
; 向导界面中文化（不依赖外部语言包）
WelcomeLabel1=欢迎安装 [name]
WelcomeLabel2=现在将安装 [name/ver] 到你的电脑。%n%n点击「下一步」继续。
WizardSelectDir=选择安装位置
SelectDirDesc=把 [name] 安装到哪里？
SelectDirLabel3=安装程序会把 [name] 安装到下面的文件夹。
SelectDirBrowseLabel=点「下一步」继续；想换位置就点「浏览」。
WizardSelectTasks=选择附加任务
SelectTasksDesc=还需要做哪些事？
SelectTasksLabel2=请选择安装 [name] 时要额外执行的任务，然后点「下一步」。
WizardReady=准备安装
ReadyLabel1=安装程序准备开始安装 [name]。
ReadyLabel2a=点击「安装」开始安装；想检查或更改设置就点「上一步」。
WizardInstalling=正在安装
InstallingLabel=正在安装 [name]，请稍候…
FinishedHeadingLabel=[name] 安装完成
FinishedLabelNoIcons=安装完成，可以从「开始」菜单启动 [name]。
FinishedLabel=安装完成，可以从桌面或「开始」菜单启动 [name]。
ButtonNext=下一步(&N) >
ButtonBack=< 上一步(&B)
ButtonInstall=安装(&I)
ButtonFinish=完成(&F)
ButtonCancel=取消(&C)
ButtonBrowse=浏览(&R)…
ButtonYes=是(&Y)
ButtonNo=否(&N)