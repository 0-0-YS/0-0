# -*- coding: utf-8 -*-
"""生成软件图标：圆角渐变底 + 白色齿轮，输出多尺寸 ICO。"""
import math
import os
import struct
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainter, QPainterPath,
                           QPen, QPixmap, QPolygonF, QRadialGradient)
from PySide6.QtWidgets import QApplication

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "assets")
os.makedirs(OUT, exist_ok=True)

SIZES = [16, 24, 32, 48, 64, 128, 256]


def draw(size, teeth=9, style="blue"):
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    s = float(size)

    # 底板：圆角方 + 渐变
    r = s * 0.22
    path = QPainterPath()
    path.addRoundedRect(QRectF(s * 0.03, s * 0.03, s * 0.94, s * 0.94), r, r)
    if style == "blue":
        g = QLinearGradient(0, 0, 0, s)
        g.setColorAt(0.0, QColor("#4b8cff"))
        g.setColorAt(1.0, QColor("#1b3fa8"))
    elif style == "teal":
        g = QLinearGradient(0, 0, s, s)
        g.setColorAt(0.0, QColor("#27c2a8"))
        g.setColorAt(1.0, QColor("#0b6b73"))
    else:
        g = QLinearGradient(0, 0, s, s)
        g.setColorAt(0.0, QColor("#8a94a6"))
        g.setColorAt(1.0, QColor("#2b3445"))
    p.fillPath(path, QBrush(g))

    # 顶部高光
    hl = QLinearGradient(0, 0, 0, s * 0.5)
    hl.setColorAt(0.0, QColor(255, 255, 255, 60))
    hl.setColorAt(1.0, QColor(255, 255, 255, 0))
    p.fillPath(path, QBrush(hl))

    # 齿轮
    cx = cy = s / 2.0
    r_out = s * 0.36
    r_in = s * 0.275
    r_hole = s * 0.115
    step = math.pi * 2 / teeth
    pts = []
    for i in range(teeth):
        a0 = i * step - math.pi / 2
        for frac, rad in ((0.00, r_in), (0.14, r_out), (0.40, r_out), (0.54, r_in)):
            a = a0 + frac * step
            pts.append(QPointF(cx + rad * math.cos(a), cy + rad * math.sin(a)))
    gear = QPolygonF(pts)
    # 阴影
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(0, 0, 0, 60))
    p.translate(s * 0.012, s * 0.015)
    p.drawPolygon(gear)
    p.translate(-s * 0.012, -s * 0.015)
    # 齿轮本体
    gg = QLinearGradient(0, cy - r_out, 0, cy + r_out)
    gg.setColorAt(0.0, QColor("#ffffff"))
    gg.setColorAt(1.0, QColor("#dbe6ff"))
    p.setBrush(QBrush(gg))
    p.setPen(QPen(QColor(26, 60, 140, 90), max(1.0, s * 0.006)))
    p.drawPolygon(gear)

    # 中心孔
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#22315c"))
    p.drawEllipse(QPointF(cx, cy), r_hole, r_hole)
    p.setBrush(QColor(255, 255, 255, 200))
    p.drawEllipse(QPointF(cx, cy), r_hole * 0.45, r_hole * 0.45)
    p.end()
    return pm


def write_ico(path, pms):
    frames = []
    for pm in pms:
        b = pm.toImage()
        tmp = path + ".%d.png" % b.width()
        b.save(tmp, "PNG")
        with open(tmp, "rb") as fh:
            frames.append((b.width(), fh.read()))
        os.remove(tmp)
    head = struct.pack("<HHH", 0, 1, len(frames))
    offset = 6 + 16 * len(frames)
    entries = b""
    data = b""
    for size, blob in frames:
        w = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", w, w, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
        data += blob
    with open(path, "wb") as fh:
        fh.write(head + entries + data)


def main():
    QApplication(sys.argv)
    variants = {"blue": "蓝色", "teal": "青绿", "gray": "石墨"}
    for key in variants:
        pms = [draw(sz, style=key) for sz in SIZES]
        ico = os.path.join(OUT, "app_%s.ico" % key)
        write_ico(ico, pms)
        pms[-1].save(os.path.join(OUT, "app_%s_256.png" % key), "PNG")
        print("wrote", ico, os.path.getsize(ico), "bytes")
    # 默认：蓝色
    pms = [draw(sz, style="blue") for sz in SIZES]
    write_ico(os.path.join(OUT, "app.ico"), pms)
    pms[-1].save(os.path.join(OUT, "app_256.png"), "PNG")
    print("default app.ico ready")
    # 预览图：三种风格并排
    prev = QPixmap(256 * 3 + 40, 256)
    prev.fill(QColor("#f4f6fa"))
    pp = QPainter(prev)
    for i, key in enumerate(("blue", "teal", "gray")):
        pm = draw(256, style=key)
        pp.drawPixmap(10 + i * 256 + i * 10, 0, pm)
    pp.end()
    prev.save(os.path.join(OUT, "icon_preview.png"), "PNG")
    print("preview:", os.path.join(OUT, "icon_preview.png"))


if __name__ == "__main__":
    main()
