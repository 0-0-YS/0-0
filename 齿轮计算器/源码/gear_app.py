# -*- coding: utf-8 -*-
"""齿轮计算器 v1.1 —— Qt (PySide6) 版

新增：深色主题、导出 PDF、打印、齿根圆角自动取最大、识图改用 Qt 原生剪贴板。
作者：TZY
"""

import logging
import math
import os
import re
import subprocess
import sys
import tempfile

from PySide6.QtCore import QRect, QRectF, QSettings, QSize, QSizeF, QThread, QTimer, Qt, Signal
from PySide6.QtGui import (QAction, QActionGroup, QColor, QFont, QGuiApplication, QIcon,
                           QImage, QPageSize, QPainter, QPdfWriter, QPen, QPixmap,
                           QTextDocument)
from PySide6.QtPrintSupport import QPrintDialog, QPrinter
from PySide6.QtWidgets import (QApplication, QButtonGroup, QCheckBox, QDialog, QFileDialog, QFormLayout, QGroupBox,
                               QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
                               QPlainTextEdit, QPushButton, QRadioButton, QSplitter,
                               QStatusBar, QVBoxLayout, QWidget)

import gear_core as core

LOG_DIR = os.path.join(os.environ.get("LOCALAPPDATA", tempfile.gettempdir()), "GearCalc")
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "app.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8")
log = logging.getLogger("gear")

APP_NAME = "齿轮计算器"
APP_VERSION = "1.5.0"
AUTHOR = "TZY"
ORG = "GearLab"

LIGHT_QSS = """
QWidget { font-family: "Microsoft YaHei UI"; font-size: 10.5pt; color:#1f2430; }
QMainWindow, QDialog { background:#f5f7fb; }
QMenuBar { background:#ffffff; border-bottom:1px solid #e3e8f0; }
QMenuBar::item { padding:6px 12px; background:transparent; }
QMenuBar::item:selected { background:#eef3ff; border-radius:4px; }
QMenu { background:#ffffff; border:1px solid #dde3ec; padding:4px; }
QMenu::item { padding:6px 22px; border-radius:4px; }
QMenu::item:selected { background:#eef3ff; }
QMenu::separator { height:1px; background:#e8edf5; margin:4px 8px; }

QGroupBox { font-weight:600; font-size:10.5pt; border:1px solid #e3e8f0; border-radius:10px;
            background:#ffffff; margin-top:12px; padding:14px 12px 10px 12px; }
QGroupBox::title { subcontrol-origin: margin; left:14px; padding:0 6px; color:#2f6fed; }

QLineEdit { padding:6px 10px; min-height:22px; border:1px solid #d9e0ea; border-radius:7px;
            background:#ffffff; selection-background-color:#2f6fed; selection-color:#ffffff; }
QLineEdit:hover { border-color:#b9c8e0; }
QLineEdit:focus { border:1px solid #2f6fed; background:#fbfdff; }

QPushButton { padding:7px 16px; border-radius:8px; border:1px solid #d9e0ea;
              background:#ffffff; color:#26303f; }
QPushButton:hover { background:#f2f6ff; border-color:#9fbcf5; }
QPushButton:pressed { background:#e6eeff; }
QPushButton:default { background:#2f6fed; color:#ffffff; border-color:#2f6fed; font-weight:600; }
QPushButton:default:hover { background:#2a63d6; }
QPushButton:disabled { color:#9aa4b5; background:#f2f4f8; }

QPushButton[kind="seg"] { border-radius:0; padding:7px 18px; border:1px solid #d9e0ea;
                          background:#ffffff; }
QPushButton[kind="seg"]:checked { background:#2f6fed; color:#ffffff; border-color:#2f6fed;
                                  font-weight:600; }
QPushButton[kind="seg"][first="true"] { border-top-left-radius:8px; border-bottom-left-radius:8px; }
QPushButton[kind="seg"][last="true"] { border-top-right-radius:8px; border-bottom-right-radius:8px; }

QCheckBox { spacing:6px; }
QPlainTextEdit { border:1px solid #e3e8f0; border-radius:10px; background:#fbfcfe;
                 padding:10px; selection-background-color:#2f6fed; selection-color:#ffffff; }
QStatusBar { color:#5c6779; background:#ffffff; border-top:1px solid #e3e8f0; }
QSplitter::handle { background:#e8edf5; width:6px; }
QSplitter::handle:hover { background:#c7d7f5; }
QLabel[hint="true"] { color:#8b96a8; font-size:9.5pt; }
"""

DARK_QSS = """
QWidget { font-family: "Microsoft YaHei UI"; font-size:10.5pt; color:#e6ebf3;
          background:transparent; }
QMainWindow, QDialog { background:#171b22; }
QMenuBar { background:#1e232c; border-bottom:1px solid #2b323d; }
QMenuBar::item { padding:6px 12px; background:transparent; }
QMenuBar::item:selected { background:#26303f; border-radius:4px; }
QMenu { background:#1e232c; border:1px solid #333c49; padding:4px; }
QMenu::item { padding:6px 22px; border-radius:4px; }
QMenu::item:selected { background:#2f6fed; }
QMenu::separator { height:1px; background:#2b323d; margin:4px 8px; }

QGroupBox { font-weight:600; border:1px solid #2b323d; border-radius:10px;
            background:#1e232c; margin-top:12px; padding:14px 12px 10px 12px; }
QGroupBox::title { subcontrol-origin: margin; left:14px; padding:0 6px; color:#7fa6ff; }

QLineEdit { padding:6px 10px; min-height:22px; border:1px solid #333c49; border-radius:7px;
            background:#252b35; color:#e9eef7;
            selection-background-color:#2f6fed; selection-color:#ffffff; }
QLineEdit:hover { border-color:#42506a; }
QLineEdit:focus { border:1px solid #4b8cff; background:#2a313c; }

QPushButton { padding:7px 16px; border-radius:8px; border:1px solid #333c49;
              background:#252b35; color:#e6ebf3; }
QPushButton:hover { background:#2e3745; border-color:#4b6ea8; }
QPushButton:pressed { background:#38445a; }
QPushButton:default { background:#2f6fed; color:#ffffff; border-color:#2f6fed; font-weight:600; }
QPushButton:default:hover { background:#3b7bf5; }
QPushButton:disabled { color:#6b7484; background:#20252d; }

QPushButton[kind="seg"] { border-radius:0; padding:7px 18px; border:1px solid #333c49;
                          background:#252b35; }
QPushButton[kind="seg"]:checked { background:#2f6fed; color:#ffffff; border-color:#2f6fed;
                                  font-weight:600; }
QPushButton[kind="seg"][first="true"] { border-top-left-radius:8px; border-bottom-left-radius:8px; }
QPushButton[kind="seg"][last="true"] { border-top-right-radius:8px; border-bottom-right-radius:8px; }

QCheckBox { spacing:6px; }
QPlainTextEdit { border:1px solid #2b323d; border-radius:10px; background:#12161c;
                 color:#dfe6f3; padding:10px;
                 selection-background-color:#2f6fed; selection-color:#ffffff; }
QStatusBar { color:#9aa4b5; background:#1e232c; border-top:1px solid #2b323d; }
QSplitter::handle { background:#2b323d; width:6px; }
QSplitter::handle:hover { background:#3d5f9e; }
QLabel[hint="true"] { color:#7c8698; font-size:9.5pt; }
"""


def ensure_icon_file():
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    d = os.path.join(base, "assets")
    os.makedirs(d, exist_ok=True)
    for name in ("app.ico", "gear.ico"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return ""


OCR_PS1 = r'''param([string]$Path, [string]$Out = "")
Add-Type -AssemblyName System.Runtime.WindowsRuntime
Add-Type -AssemblyName System.Drawing
if (-not (Test-Path -LiteralPath $Path)) { Write-Output "__NO_IMAGE__"; exit 1 }
$tmp = Join-Path $env:TEMP "gear_ocr_input.png"
$src = [System.Drawing.Image]::FromFile((Resolve-Path -LiteralPath $Path).Path)
$src.Save($tmp, [System.Drawing.Imaging.ImageFormat]::Png)
$src.Dispose()
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.StorageFile, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
$gen = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($t, $rt) {
    $m = $gen.MakeGenericMethod($rt)
    $n = $m.Invoke($null, @($t))
    $n.Wait(-1) | Out-Null
    $n.Result
}
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($tmp)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) { Write-Output "__NO_ENGINE__"; exit 1 }
$res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
$texts = @()
foreach ($line in $res.Lines) { $texts += $line.Text }
if (-not $Out) { $Out = Join-Path $env:TEMP "gear_ocr_text.txt" }
$utf8 = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllLines($Out, $texts, $utf8)
Write-Output $Out
'''


def ocr_png(png_path):
    d = os.path.join(tempfile.gettempdir(), "gear_qt")
    os.makedirs(d, exist_ok=True)
    ps = os.path.join(d, "_ocr.ps1")
    with open(ps, "w", encoding="utf-8-sig") as fh:
        fh.write(OCR_PS1)
    out = os.path.join(d, "text.txt")
    try:
        subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass",
                        "-File", ps, "-Path", png_path, "-Out", out],
                       capture_output=True, timeout=180,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                       stdin=subprocess.DEVNULL)
    except Exception:
        return ""
    if os.path.exists(out):
        with open(out, encoding="utf-8-sig") as fh:
            return fh.read()
    return ""


KEY_RULES = [("模数", 0.5, 60.0), ("齿数", 4, 300), ("压力角", 14, 30),
             ("齿顶高系数", 0.5, 1.2), ("顶隙系数", 0.1, 0.5),
             ("变位系数", -1.5, 1.5), ("螺旋角", 0, 45)]


def parse_params(text):
    """按行解析：优先取关键字之后的数字，找不到再看下一行。"""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    found = {}
    for key, lo, hi in KEY_RULES:
        for i, line in enumerate(lines):
            pos = line.find(key)
            if pos < 0:
                continue
            # 1) 关键字后面的窗口
            seg = line[pos + len(key): pos + len(key) + 30]
            picked = _pick_number(seg, lo, hi)
            # 2) 本行没找到，试下一行
            if picked is None and i + 1 < len(lines):
                picked = _pick_number(lines[i + 1], lo, hi)
            if picked is None and i + 2 < len(lines):
                picked = _pick_number(lines[i + 2], lo, hi)
            if picked is not None:
                found[key] = picked
                break
    return found


def _pick_number(seg, lo, hi):
    seg = seg.replace(" ", "")
    for m in re.finditer(r"-?\d+(?:\.\d+)?", seg):
        try:
            v = float(m.group(0))
        except ValueError:
            continue
        if lo <= v <= hi:
            return m.group(0)
    return None


class NumEdit(QLineEdit):
    """点进去自动全选，直接打字就覆盖（不用先删 0）。"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.selectAll()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if not self.hasSelectedText():
            self.selectAll()


class Field(QWidget):
    """标签 + 输入框，可标红。"""

    def __init__(self, label, placeholder="0"):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        self.label = QLabel(label)
        self.label.setMinimumWidth(168)
        self.edit = NumEdit()
        self.edit.setPlaceholderText(placeholder or "0")
        self.edit.setMinimumWidth(150)
        lay.addWidget(self.label)
        lay.addWidget(self.edit)
        lay.addStretch(1)

    def text(self):
        return self.edit.text().strip()

    def set(self, v):
        self.edit.setText(str(v))

    def mark(self, bad):
        self.edit.setStyleSheet(
            "QLineEdit{background:#ffe1e1;border:1px solid #d33;color:#7a0000;}" if bad else "")




class _OcrThread(QThread):
    done = Signal(str)

    def __init__(self, big_path, raw_path):
        super().__init__()
        self.big_path = big_path
        self.raw_path = raw_path

    def run(self):
        text = ocr_png(self.big_path)
        if not text.strip():
            text = ocr_png(self.raw_path)      # 放大版不行就用原图
        if parse_params(text or ""):
            self.done.emit(text or "")
            return
        # 整块识别不到参数：把图按行切成 6 条分别识别（每行更干净）
        try:
            img = QImage(self.raw_path)
            if not img.isNull():
                parts = []
                strips = 4
                band = max(1, img.height() // strips)
                for i in range(strips):
                    y = i * band
                    h = img.height() - y if i == strips - 1 else band
                    if h < 8:
                        continue
                    strip = img.copy(QRect(0, y, img.width(), h))
                    p = os.path.join(os.path.dirname(self.raw_path), "strip%d.png" % i)
                    strip.scaled(max(1, img.width() * 2), max(1, h * 2),
                                 Qt.KeepAspectRatio, Qt.SmoothTransformation).save(p, "PNG")
                    parts.append(ocr_png(p))
                joined = "\n".join(x.strip() for x in parts if x.strip())
                if joined.strip():
                    text = (text + "\n" + joined) if text.strip() else joined
        except Exception:
            pass
        self.done.emit(text or "")


def start_ocr(win, big_path, raw_path):
    th = _OcrThread(big_path, raw_path)
    th.done.connect(lambda t: finish_ocr(win, t))
    win._ocr_thread = th
    th.start()


def finish_ocr(win, text):
    win.btn_paste.setEnabled(True)
    win.statusBar().showMessage("识别完成", 3000)
    if not text.strip():
        win.out.setPlainText(
            "【识图未成功】没有识别出文字。\n\n"
            "建议：只框住参数表格本身，别带图线；或直接手动填（点输入框会自动全选）。")
        win.statusBar().showMessage("识图未成功，请手动填", 5000)
        return
    g = parse_params(text)
    applied = win._apply(g, text)
    buf = ["【识图结果】请核对后再计算", ""]
    if applied:
        buf.append("已填入左侧参数：")
        buf += ["  " + a for a in applied]
        buf.append("")
        buf.append("核对无误后点「计算」。")
    else:
        buf.append("没识别出可信参数，请手动填（原文在下面）。")
    buf += ["", "OCR 原文：", text.strip()[:1500]]
    win.out.setPlainText("\n".join(buf))


class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("%s  %s" % (APP_NAME, APP_VERSION))
        self.resize(1080, 780)
        self.cfg = QSettings(ORG, APP_NAME)
        ico = ensure_icon_file()
        if ico:
            self.setWindowIcon(QIcon(ico))

        self._build_actions()
        self._build_ui()
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage(
            "就绪 ｜ %s v%s ｜ 作者 %s ｜ 识图：Ctrl+V 粘贴后框选参数表"
            % (APP_NAME, APP_VERSION, AUTHOR))
        self._restore()
        self._apply_theme(self.cfg.value("theme", "light"))

    def _build_actions(self):
        mb = self.menuBar()

        m_file = mb.addMenu("文件(&F)")
        a_copy = QAction("复制结果(&C)", self, shortcut="Ctrl+Shift+C", triggered=self.copy_result)
        a_pdf = QAction("导出 PDF(&P)", self, triggered=self.export_pdf)
        a_print = QAction("打印(&R)", self, shortcut="Ctrl+P", triggered=self.print_result)
        a_ocr = QAction("识图：粘贴截图(&V)", self, shortcut="Ctrl+V", triggered=self.paste_image)
        a_quit = QAction("退出(&Q)", self, shortcut="Ctrl+Q", triggered=self.close)
        for a in (a_copy, a_pdf, a_print):
            m_file.addAction(a)
        m_file.addSeparator()
        m_file.addAction(a_ocr)
        m_file.addSeparator()
        m_file.addAction(a_quit)

        m_view = mb.addMenu("视图(&V)")
        self.ag_theme = QActionGroup(self)
        self.a_light = QAction("浅色主题", self, checkable=True)
        self.a_dark = QAction("深色主题", self, checkable=True)
        for a in (self.a_light, self.a_dark):
            self.ag_theme.addAction(a)
            m_view.addAction(a)
        self.a_light.triggered.connect(lambda: self._apply_theme("light"))
        self.a_dark.triggered.connect(lambda: self._apply_theme("dark"))

        self.m_history = mb.addMenu("历史(&R)")
        self._fill_history_menu()

        m_help = mb.addMenu("帮助(&H)")
        m_help.addAction(QAction("关于(&A)", self, triggered=self.show_about))

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(16, 12, 16, 10)
        outer.setSpacing(12)

        # ===== 顶部工具栏：分段式类型 + 操作按钮 =====
        bar = QHBoxLayout()
        bar.setSpacing(10)
        self.seg_group = QButtonGroup(self)
        self.seg_group.setExclusive(True)
        self.rb = {}
        keys = (("cyl", "外齿轮"), ("ring", "内齿圈"), ("bevel", "锥齿轮"), ("rack", "齿条"))
        for i, (key, txt) in enumerate(keys):
            btn = QPushButton(txt)
            btn.setCheckable(True)
            btn.setProperty("kind", "seg")
            if i == 0:
                btn.setProperty("first", "true")
            if i == len(keys) - 1:
                btn.setProperty("last", "true")
            btn.setMinimumHeight(34)
            self.seg_group.addButton(btn, i)
            self.rb[key] = btn
            bar.addWidget(btn)
        self.rb["cyl"].setChecked(True)
        self.seg_group.buttonClicked.connect(lambda _: self.on_type())

        bar.addSpacing(18)
        self.chk_fillet = QCheckBox("算齿根圆角")
        self.chk_fillet.setChecked(True)
        self.chk_auto_rho = QCheckBox("圆角按工程自动取")
        self.chk_auto_rho.setChecked(True)
        for c in (self.chk_fillet, self.chk_auto_rho):
            c.toggled.connect(lambda _: self.calc())
            bar.addWidget(c)
        bar.addStretch(1)

        self.btn_calc = QPushButton("计算")
        self.btn_calc.setDefault(True)
        self.btn_calc.setMinimumHeight(34)
        self.btn_calc.setMinimumWidth(96)
        self.btn_calc.setToolTip("计算（回车）")
        self.btn_calc.clicked.connect(self.calc)
        self.btn_paste = QPushButton("识图")
        self.btn_paste.setMinimumHeight(34)
        self.btn_paste.setToolTip("Ctrl+V 粘贴截图后框选参数表（辅助功能，需核对）")
        self.btn_paste.clicked.connect(self.paste_image)
        self.btn_copy = QPushButton("复制结果")
        self.btn_copy.setMinimumHeight(34)
        self.btn_copy.setToolTip("复制到剪贴板（Ctrl+Shift+C）")
        self.btn_copy.clicked.connect(self.copy_result)
        self.btn_clear = QPushButton("清空")
        self.btn_clear.setMinimumHeight(34)
        self.btn_clear.setToolTip("所有参数回到 0")
        self.btn_clear.clicked.connect(self.clear_all)
        self.btn_pdf = QPushButton("导出 PDF")
        self.btn_pdf.setMinimumHeight(34)
        self.btn_pdf.setToolTip("导出为 PDF")
        self.btn_pdf.clicked.connect(self.export_pdf)
        for b in (self.btn_calc, self.btn_paste, self.btn_copy, self.btn_clear, self.btn_pdf):
            bar.addWidget(b)
        outer.addLayout(bar)

        # ===== 主体：参数区 / 结果区 =====
        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)
        outer.addWidget(split, 1)

        # ---- 左：参数卡 ----
        left = QWidget()
        host = QVBoxLayout(left)
        host.setContentsMargins(0, 0, 0, 0)
        host.setSpacing(10)

        def make_field(label, placeholder="0"):
            return Field(label, placeholder)

        self.g_cyl = QGroupBox("圆柱齿轮参数")
        f = QFormLayout(self.g_cyl)
        f.setSpacing(9)
        f.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        f.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.f_mn = make_field("法向模数 mn")
        self.f_z = make_field("齿数 z")
        self.f_beta = make_field("螺旋角 β（直齿填 0）")
        self.f_x = make_field("变位系数 x（0=不变位）")
        self.f_ha = make_field("齿顶高系数 ha*（0=1）")
        self.f_c = make_field("顶隙系数 c*（0=0.25）")
        self.f_rho = make_field("齿根圆角系数 ρf/m（0=按工程取）")
        for w in (self.f_mn, self.f_z, self.f_beta, self.f_x,
                  self.f_ha, self.f_c, self.f_rho):
            f.addRow(w)
        host.addWidget(self.g_cyl)

        self.g_bevel = QGroupBox("锥齿轮参数（背锥当量齿轮）")
        f2 = QFormLayout(self.g_bevel)
        f2.setSpacing(9)
        f2.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.f_bz = make_field("齿数 z")
        self.f_bdelta = make_field("分度锥角 δ（如 71.56）")
        self.f_bm = make_field("模数数值")
        self.f_bb = make_field("齿宽 b（可留空）")
        self.f_bha = make_field("齿顶高系数 ha*（0=1）")
        self.f_bx = make_field("径向变位 x（0=不变位）")
        self.f_bc = make_field("顶隙系数 c*（0=0.2）")
        self.f_brho = make_field("齿根圆角系数 ρf/m（0=按工程取）")
        mt_row = QHBoxLayout()
        mt_row.setSpacing(8)
        lbl = QLabel("模数类型")
        lbl.setMinimumWidth(168)
        mt_row.addWidget(lbl)
        self.rb_mt = {}
        mt_grp = QButtonGroup(self)
        for k, t in (("big", "大端"), ("mid", "中点"), ("small", "小端")):
            b = QPushButton(t)
            b.setCheckable(True)
            b.setProperty("kind", "seg")
            b.setMinimumHeight(30)
            mt_grp.addButton(b)
            self.rb_mt[k] = b
            mt_row.addWidget(b)
        self.rb_mt["big"].setChecked(True)
        mt_row.addStretch(1)
        f2.addRow(mt_row)
        for w in (self.f_bz, self.f_bdelta, self.f_bm, self.f_bb,
                  self.f_bha, self.f_bx, self.f_bc, self.f_brho):
            f2.addRow(w)
        host.addWidget(self.g_bevel)

        self.g_rack = QGroupBox("齿条参数（直线齿廓；β≠0 为斜齿条）")
        f3 = QFormLayout(self.g_rack)
        f3.setSpacing(9)
        f3.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.f_rm = make_field("法向模数 mn")
        self.f_rz = make_field("齿数 z（0=只算齿形）")
        self.f_rbeta = make_field("螺旋角 β（直齿条填 0）")
        self.f_ralpha = make_field("法向齿形角 αn（度，0=20）")
        self.f_rha = make_field("齿顶高系数 ha*（0=1）")
        self.f_rc = make_field("顶隙系数 c*（0=0.25）")
        self.f_rx = make_field("变位系数 x（0=不变位）")
        self.f_rrho = make_field("齿根圆角系数 ρf/m（0=按工程取）")
        for w in (self.f_rm, self.f_rz, self.f_rbeta, self.f_ralpha,
                  self.f_rha, self.f_rc, self.f_rx, self.f_rrho):
            f3.addRow(w)
        host.addWidget(self.g_rack)
        host.addStretch(1)
        split.addWidget(left)

        # ---- 右：结果卡 ----
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(8)
        head = QHBoxLayout()
        self.lbl_result = QLabel("计算结果")
        self.lbl_result.setStyleSheet("font-weight:600;")
        head.addWidget(self.lbl_result)
        head.addStretch(1)
        self.lbl_tip = QLabel("0 = 使用国标默认值")
        self.lbl_tip.setProperty("hint", "true")
        head.addWidget(self.lbl_tip)
        rl.addLayout(head)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.out.setFont(QFont("Consolas", 10.5))
        self.out.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.out.setPlaceholderText(
            "填好参数后会自动计算，也可以按回车或点「计算」。\n\n"
            "最少只需要填「模数」和「齿数」，其余填 0 即为国标值。")
        rl.addWidget(self.out, 1)
        split.addWidget(right)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([520, 560])

        self.setMinimumSize(980, 640)
        self.on_type(initial=True)

    def _apply_theme(self, name):
        self.dark = (name == "dark")
        QApplication.instance().setStyleSheet(DARK_QSS if self.dark else LIGHT_QSS)
        self.a_dark.setChecked(self.dark)
        self.a_light.setChecked(not self.dark)
        self.cfg.setValue("theme", "dark" if self.dark else "light")
        # 结果区样式统一由 QSS 控制


    def _set_all_zero(self):
        """所有输入框默认显示 0。"""
        for f in self._all_fields().values():
            f.set("0")

    def current_type(self):
        for k, b in self.rb.items():
            if b.isChecked():
                return k
        return "cyl"

    def on_type(self, initial=False):
        if not hasattr(self, "g_cyl"):
            return
        t = self.current_type()
        names = {"cyl": "外齿轮参数", "ring": "内齿圈参数",
                 "bevel": "锥齿轮参数（背锥当量齿轮）", "rack": "齿条参数（直线齿廓）"}
        self.g_cyl.setVisible(t in ("cyl", "ring"))
        self.g_bevel.setVisible(t == "bevel")
        self.g_rack.setVisible(t == "rack")
        if t in ("cyl", "ring"):
            self.g_cyl.setTitle(names[t])
        self.clear_marks()
        if initial:
            self.out.setPlainText(
                "填好参数后按「计算」。\n识图：Ctrl+V 粘贴图纸截图 → 框选参数表 → 自动填。")

    def clear_marks(self):
        for f in self._all_fields().values():
            f.mark(False)

    @staticmethod
    def num(text):
        text = (text or "").strip()
        return None if text == "" else float(text)

    @staticmethod
    def angle(text):
        text = (text or "").strip()
        return None if text == "" else core.parse_angle(text)

    def _val(self, field, default):
        """留空或填 0 都按工程默认值处理。"""
        v = self.num(field.text())
        if v is None or abs(v) < 1e-12:
            return default
        return v


    def _connect_auto_calc(self):
        """输入停止 400ms 自动计算。"""
        self._calc_timer = QTimer(self)
        self._calc_timer.setSingleShot(True)
        self._calc_timer.setInterval(400)
        self._calc_timer.timeout.connect(self._auto_calc)
        for f in self._all_fields().values():
            f.edit.textChanged.connect(lambda *_: self._calc_timer.start())

    def _auto_calc(self):
        t = self.current_type()
        if t in ("cyl", "ring"):
            if not (self.num(self.f_mn.text()) and self.num(self.f_z.text())):
                return
        elif t == "bevel":
            if not (self.num(self.f_bz.text()) and self.num(self.f_bdelta.text())
                    and self.num(self.f_bm.text())):
                return
        else:
            if not self.num(self.f_rm.text()):
                return
        self.calc()

    def calc(self):
        self.clear_marks()
        t = self.current_type()
        try:
            if t == "rack":
                text = self._calc_rack()
            elif t == "bevel":
                text = self._calc_bevel()
            else:
                text = self._calc_cyl(t == "ring")
        except ValueError as exc:
            QMessageBox.warning(self, "输入有误", "数字格式不对：%s" % exc)
            return
        if text:
            self.out.setPlainText(text)
            self.push_history(text)
            log.info("计算 %s -> %s", t, text.splitlines()[0] if text else "")
            self._save()

    def _calc_cyl(self, internal):
        missing = []
        mn = self.num(self.f_mn.text())
        if mn is None or mn <= 0:
            self.f_mn.mark(True)
            missing.append("法向模数 mn")
        z = self.num(self.f_z.text())
        if z is None or z <= 0:
            self.f_z.mark(True)
            missing.append("齿数 z")
        if missing:
            self.out.setPlainText("还有必填项没填：\n  " + "\n  ".join(missing))
            return None

        ha = self._val(self.f_ha, core.DEFAULT_HA)
        c = self._val(self.f_c, core.DEFAULT_CYL_C)
        x = self._val(self.f_x, 0.0)
        hf = (ha + c - x) * mn

        def run(rho):
            return core.cyl(mn, int(z), self._val(self.f_beta, 0.0), 20.0,
                            ha, c, x, internal, rho)

        note = ""
        if not self.chk_fillet.isChecked():
            d = run(self._val(self.f_rho, core.DEFAULT_RHO))
            d["fillet"] = None
        elif self.chk_auto_rho.isChecked() or not (self._val(self.f_rho, 0.0)):
            probe = run(core.DEFAULT_RHO)
            slot = (probe.get("fillet") or {}).get("slot", 0.0)
            rho, factor, why = core.recommend_rho(mn, hf, slot, "gear")
            self.f_rho.set("%.4f" % factor)
            d = run(factor)
            note = "\n【工程取值】齿根圆角 ρf = %.3f（%.4fm）—— %s" % (rho, factor, why)
        else:
            d = run(self._val(self.f_rho, core.DEFAULT_RHO))
        if not self._sane(d):
            return None
        return "类型：%s\n\n%s%s" % (d["kind"], core.text_of(d), note)

    def _calc_bevel(self):
        missing = []
        z = self.num(self.f_bz.text())
        if z is None or z <= 0:
            self.f_bz.mark(True)
            missing.append("齿数 z")
        delta = self.angle(self.f_bdelta.text())
        if delta is None or delta <= 0:
            self.f_bdelta.mark(True)
            missing.append("分度锥角 δ")
        mval = self.num(self.f_bm.text())
        if mval is None or mval <= 0:
            self.f_bm.mark(True)
            missing.append("模数数值")
        if missing:
            self.out.setPlainText("还有必填项没填：\n  " + "\n  ".join(missing))
            return None
        if not (0 < delta < 89.9):
            QMessageBox.warning(self, "输入有误", "分度锥角应在 0~90° 之间（如 71.56 = 71°56′）")
            return None
        kind = "big"
        for k, r in self.rb_mt.items():
            if r.isChecked():
                kind = k
        mt = mval
        lab = {"mid": "中点", "small": "小端"}.get(kind, "大端")
        if kind in ("mid", "small"):
            bw = self._val(self.f_bb, 0.0)
            if bw > 0:
                kz = z / (2.0 * math.sin(math.radians(delta)))
                mt = mval + (bw / (2.0 * kz) if kind == "mid" else bw / kz)
            else:
                mt = mval / (0.86 if kind == "mid" else 0.72)
        d = core.bevel_out(z, mt, delta,
                           self._val(self.f_bha, core.DEFAULT_HA),
                           self._val(self.f_bx, 0.0),
                           self._val(self.f_bc, core.DEFAULT_BEVEL_C),
                           20.0,
                           self._val(self.f_brho, core.DEFAULT_RHO))
        if not self.chk_fillet.isChecked():
            d["fillet"] = None
        if not self._sane(d):
            return None
        return "类型：%s\n%s模数 %.4f → 大端模数 %.4f\n\n%s" % (
            d["kind"], lab, mval, mt, core.text_of(d))

    def _calc_rack(self):
        missing = []
        rm = self.num(self.f_rm.text())
        if rm is None or rm <= 0:
            self.f_rm.mark(True)
            missing.append("法向模数 mn")
        ra = self.angle(self.f_ralpha.text()) or 20.0
        if not (0 < ra < 45):
            QMessageBox.warning(self, "输入有误", "齿形角应在 0~45° 之间")
            return None
        if missing:
            self.out.setPlainText("还有必填项没填：\n  " + "\n  ".join(missing))
            return None
        rz = int(self._val(self.f_rz, 0))
        rha = self._val(self.f_rha, core.DEFAULT_HA)
        rc = self._val(self.f_rc, core.DEFAULT_RACK_C)
        rx = self._val(self.f_rx, 0.0)
        rbeta = self._val(self.f_rbeta, 0.0)
        note = ""
        if self.chk_auto_rho.isChecked() or not (self._val(self.f_rrho, 0.0)):
            probe = core.rack_out(rm, rz, ra, rha, rc, rx, core.DEFAULT_RHO, 1000, rbeta)
            rho, factor, why = core.recommend_rho(rm, probe["hf"], probe["root_e"], "rack")
            self.f_rrho.set("%.4f" % factor)
            note = "\n【工程取值】齿根圆角 ρf = %.3f（%.4fm）—— %s" % (rho, factor, why)
        else:
            factor = self._val(self.f_rrho, core.DEFAULT_RHO)
        r = core.rack_out(rm, rz, ra, rha, rc, rx, factor, 1000, rbeta)
        return "类型：齿条\n\n" + core.text_rack(r) + note

    def _sane(self, d):
        vals = [abs(d["d"]), abs(d["da"]), abs(d["df"]), abs(d["rb"])]
        if (not all(math.isfinite(v) for v in vals)) or max(vals) > 1e6 or min(vals) <= 0:
            QMessageBox.warning(self, "数值异常", "算出来的直径不合理，请检查齿数/锥角/模数。")
            return False
        return True

    # ---------- 识图 ----------
    def paste_image(self):
        img = QApplication.clipboard().image()
        if img.isNull():
            QMessageBox.information(
                self, "没拿到图片",
                "剪贴板里没有图片。\n\n先 Win+Shift+S 截图（或复制图片文件），再点「识图」。")
            return
        work = os.path.join(tempfile.gettempdir(), "gear_qt")
        os.makedirs(work, exist_ok=True)
        self._work_dir = work

        dlg = CropDialog(img, self)
        if dlg.exec() != QDialog.Accepted:
            return
        crop = os.path.join(work, "crop.png")
        dlg.save_crop(crop)

        # 放大 2 倍预处理，提升小字识别率
        big = os.path.join(work, "crop_big.png")
        img.copy(dlg.sel if not dlg.sel.isNull() else QRect(0, 0, img.width(), img.height())) \
            .scaled(max(1, dlg.sel.width() if not dlg.sel.isNull() else img.width()) * 2,
                    max(1, dlg.sel.height() if not dlg.sel.isNull() else img.height()) * 2,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation).save(big, "PNG")

        th = getattr(self, "_ocr_thread", None)
        if th is not None and th.isRunning():
            self.statusBar().showMessage("上一次识别还没结束，请稍候", 3000)
            return
        self.statusBar().showMessage("正在识别…（请稍候）")
        self.btn_paste.setEnabled(False)
        start_ocr(self, big, crop)

    def _guess_kind(self, text):
        """从原文猜是哪一类零件。"""
        if "齿条" in text:
            return "rack"
        if "内齿" in text or "齿圈" in text:
            return "ring"
        if "锥齿" in text or "伞齿" in text:
            return "bevel"
        return None

    def _apply(self, g, raw=""):
        """把识别结果写进当前类型，必要时先切类型。"""
        kind = self._guess_kind(raw)
        if kind and not self.rb[kind].isChecked():
            self.rb[kind].setChecked(True)
            self.on_type()

        t = self.current_type()
        if t in ("cyl", "ring"):
            mapping = {"模数": self.f_mn, "齿数": self.f_z, "螺旋角": self.f_beta,
                       "变位系数": self.f_x, "齿顶高系数": self.f_ha, "顶隙系数": self.f_c}
        elif t == "bevel":
            mapping = {"模数": self.f_bm, "齿数": self.f_bz, "变位系数": self.f_bx,
                       "齿顶高系数": self.f_bha, "顶隙系数": self.f_bc}
        else:
            mapping = {"模数": self.f_rm, "齿数": self.f_rz, "螺旋角": self.f_rbeta,
                       "变位系数": self.f_rx, "齿顶高系数": self.f_rha,
                       "顶隙系数": self.f_rc, "压力角": self.f_ralpha}
        out = []
        first = None
        for k, v in (g or {}).items():
            f = mapping.get(k)
            if f is None:
                continue
            f.set(v)
            out.append("%s = %s" % (k, v))
            if first is None:
                first = f
        if first is not None:
            first.edit.setFocus()
            first.edit.selectAll()
        self.on_type()          # 刷新显示的参数组
        return out

    # ---------- 输出 ----------

    def push_history(self, text):
        """最近 10 次计算存进设置。"""
        import json
        try:
            raw = self.cfg.value("history", "[]") or "[]"
            items = json.loads(raw)
        except Exception:
            items = []
        head = "\n".join(text.splitlines()[:3])
        items.insert(0, head)
        self.cfg.setValue("history", json.dumps(items[:10], ensure_ascii=False))
        self._fill_history_menu()

    def _fill_history_menu(self):
        import json
        self.m_history.clear()
        try:
            items = json.loads(self.cfg.value("history", "[]") or "[]")
        except Exception:
            items = []
        if not items:
            a = QAction("（还没有记录）", self)
            a.setEnabled(False)
            self.m_history.addAction(a)
            return
        for i, head in enumerate(items):
            act = QAction(head.replace("\n", " / "), self)
            act.triggered.connect(lambda _=False, h=head: self.show_history(h))
            self.m_history.addAction(act)

    def show_history(self, head):
        self.out.setPlainText("【历史记录】\n" + head
                              + "\n\n（历史只存摘要，参数请重新填或对照结果）")
        self.statusBar().showMessage("已载入历史摘要", 3000)

    def clear_all(self):
        """全部清成 0。"""
        self._set_all_zero()
        self.clear_marks()
        self.out.setPlainText("")
        self.statusBar().showMessage("已清空，所有参数回到 0", 3000)

    def copy_result(self):
        QApplication.clipboard().setText(self.out.toPlainText())
        self.statusBar().showMessage("结果已复制到剪贴板", 3000)

    def _document(self):
        import datetime
        doc = QTextDocument()
        doc.setDefaultFont(QFont("Microsoft YaHei UI", 9))
        head = "%s v%s\t作者 %s\t%s" % (
            APP_NAME, APP_VERSION, AUTHOR,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
        doc.setPlainText(head + "\n" + "—" * 46 + "\n" + self.out.toPlainText())
        return doc

    def export_pdf(self):
        if not self.out.toPlainText().strip():
            QMessageBox.information(self, "没有内容", "先算一次再导出。")
            return
        path, _ = QFileDialog.getSaveFileName(self, "导出 PDF", "齿轮参数.pdf", "PDF 文件 (*.pdf)")
        if not path:
            return
        try:
            writer = QPdfWriter(path)
            writer.setPageSize(QPageSize(QPageSize.A4))
            writer.setResolution(300)
            doc = self._document()
            rect = writer.pageLayout().paintRectPixels(writer.resolution())
            doc.setPageSize(QSizeF(rect.width(), rect.height()))
            doc.setDocumentMargin(36)
            doc.print_(writer)
            self.statusBar().showMessage("已导出：%s" % path, 5000)
        except Exception as exc:
            QMessageBox.warning(self, "导出失败", str(exc))

    def print_result(self):
        if not self.out.toPlainText().strip():
            QMessageBox.information(self, "没有内容", "先算一次再打印。")
            return
        printer = QPrinter(QPrinter.HighResolution)
        dlg = QPrintDialog(printer, self)
        if dlg.exec() != QDialog.Accepted:
            return
        self._document().print_(printer)

    def show_about(self):
        QMessageBox.about(
            self, "关于 %s" % APP_NAME,
            "<h3>%s v%s</h3>"
            "<p>作者：<b>%s</b></p>"
            "<p>支持：外齿轮 / 内齿圈 / 锥齿轮 / 齿条（表内 β≠0 即斜齿条，人字齿按两条斜齿条拼）</p>"
            "<p>输出：四圆、渐开线方程、偏移角、齿根圆角、齿顶厚、根切校验</p>"
            "<p>圆角：勾选“按工程自动取”时按 GB/T 1356 滚刀 0.38m，"
            "再受齿根槽宽与齿根高约束收敛</p>"
            "<p>识图（辅助）：Ctrl+V 粘贴截图 → 框选参数表 → 自动填；"
            "Windows 自带 OCR 对工程图识别有限，务必核对</p>"
            "<p>快捷键：Ctrl+V 识图 ｜ Ctrl+Shift+C 复制 ｜ Ctrl+P 打印 ｜ Ctrl+Q 退出</p>"
            "<p style='color:#888'>Python + PySide6</p>" % (APP_NAME, APP_VERSION, AUTHOR))

    def _all_fields(self):
        return {
            "mn": self.f_mn, "z": self.f_z, "beta": self.f_beta, "x": self.f_x,
            "ha": self.f_ha, "c": self.f_c, "rho": self.f_rho,
            "bz": self.f_bz, "bdelta": self.f_bdelta, "bm": self.f_bm, "bb": self.f_bb,
            "bha": self.f_bha, "bx": self.f_bx, "bc": self.f_bc, "brho": self.f_brho,
            "rm": self.f_rm, "rz": self.f_rz, "rbeta": self.f_rbeta,
            "ralpha": self.f_ralpha, "rha": self.f_rha, "rc": self.f_rc,
            "rx": self.f_rx, "rrho": self.f_rrho,
        }

    def _save(self):
        c = self.cfg
        c.setValue("win/size", self.size())
        c.setValue("type", self.current_type())
        # 不保存输入值：下次启动保持全 0

    def _restore(self):
        """只恢复窗口大小和主题；参数每次启动都是 0。"""
        size = self.cfg.value("win/size")
        if size and isinstance(size, QSize):
            self.resize(size)
        self._set_all_zero()
        self.rb["cyl"].setChecked(True)
        self.on_type()

    def closeEvent(self, event):
        th = getattr(self, "_ocr_thread", None)
        if th is not None and th.isRunning():
            th.quit()
            th.wait(5000)
        self._save()
        super().closeEvent(event)


class CropDialog(QDialog):
    """显示截图，拖框选择参数表区域（原图坐标换算）。"""

    def __init__(self, image: QImage, parent=None):
        super().__init__(parent)
        self.setWindowTitle("框选参数表区域（拖拽画框，双击或点确定）")
        self.img = image
        self.sel = QRect()
        self._origin = None
        self._scale = 1.0
        self._offset = (0, 0)

        self.view = QLabel()
        self.view.setAlignment(Qt.AlignCenter)
        self.view.setMinimumSize(880, 600)
        self.view.setMouseTracking(True)
        self.view.mousePressEvent = self._press
        self.view.mouseMoveEvent = self._move
        self.view.mouseReleaseEvent = self._release
        self.view.mouseDoubleClickEvent = lambda e: self.accept()

        lay = QVBoxLayout(self)
        lay.addWidget(self.view, 1)
        row = QHBoxLayout()
        row.addWidget(QLabel("拖拽框住图纸右上角的参数表；不框则识别整张"), 1)
        ok = QPushButton("确定")
        ok.clicked.connect(self.accept)
        no = QPushButton("取消")
        no.clicked.connect(self.reject)
        row.addWidget(ok)
        row.addWidget(no)
        lay.addLayout(row)
        self.resize(940, 720)
        self._render()

    def _render(self):
        area = self.view.size()
        w, h = self.img.width(), self.img.height()
        if w <= 0 or h <= 0:
            return
        self._scale = min(area.width() / w, area.height() / h, 1.0)
        shown = self.img.scaled(int(w * self._scale), int(h * self._scale),
                                Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self._offset = ((area.width() - shown.width()) // 2,
                        (area.height() - shown.height()) // 2)
        pm = QPixmap.fromImage(shown)
        if not self.sel.isNull():
            p = QPainter(pm)
            p.setPen(QPen(QColor("#e33"), 2, Qt.DashLine))
            r = self._to_widget(self.sel)
            p.drawRect(r)
            p.fillRect(r, QColor(255, 0, 0, 30))
            p.end()
        self.view.setPixmap(pm)

    def _to_widget(self, r: QRect):
        ox, oy = self._offset
        s = self._scale
        return QRect(int(ox + r.x() * s), int(oy + r.y() * s),
                     max(1, int(r.width() * s)), max(1, int(r.height() * s)))

    def _to_image(self, pt):
        ox, oy = self._offset
        s = self._scale or 1.0
        x = (pt.x() - ox) / s
        y = (pt.y() - oy) / s
        return (int(max(0, min(self.img.width() - 1, x))),
                int(max(0, min(self.img.height() - 1, y))))

    def _press(self, ev):
        self._origin = self._to_image(ev.position().toPoint())
        self.sel = QRect(self._origin[0], self._origin[1], 0, 0)
        self._render()

    def _move(self, ev):
        if self._origin is None:
            return
        cur = self._to_image(ev.position().toPoint())
        self.sel = QRect(self._origin[0], self._origin[1],
                         cur[0] - self._origin[0], cur[1] - self._origin[1]).normalized()
        self._render()

    def _release(self, ev):
        if self._origin is None:
            return
        cur = self._to_image(ev.position().toPoint())
        self.sel = QRect(self._origin[0], self._origin[1],
                         cur[0] - self._origin[0], cur[1] - self._origin[1]).normalized()
        self._origin = None
        self._render()

    def save_crop(self, path):
        if self.sel.isNull() or self.sel.width() < 8 or self.sel.height() < 8:
            self.img.save(path, "PNG")
            return
        r = self.sel.intersected(QRect(0, 0, self.img.width(), self.img.height()))
        self.img.copy(r).save(path, "PNG")


def main():
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORG)
    app.setStyle("Fusion")
    w = Main()
    w.show()
    sys.exit(app.exec())


def _log_crash(text):
    d = os.path.join(os.environ.get("LOCALAPPDATA", tempfile.gettempdir()), "GearCalc")
    try:
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "error.log"), "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        _log_crash(traceback.format_exc())
        raise
