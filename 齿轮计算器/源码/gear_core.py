# -*- coding: utf-8 -*-
"""齿轮几何计算核心（纯函数，无界面依赖）。

四类：外齿轮 / 内齿圈 / 锥齿轮（背锥当量） / 齿条。
每个计算函数返回 dict，text_* 函数把 dict 渲染成给人看的文本。
"""

import math

DEFAULT_HA = 1.0
DEFAULT_CYL_C = 0.25
DEFAULT_BEVEL_C = 0.20
DEFAULT_RACK_C = 0.25
DEFAULT_RHO = 0.38


def parse_angle(t):
    """角度输入：
    71.56 / 71°56′ / 71 56 → 71°56′（71.9333°）
    20                    → 20°
    -0.35                 → 直接按数值（不按度分）
    小数部分按"分"处理：71.5 = 71°50′，71.56 = 71°56′
    """
    s = str(t).strip()
    for ch in ("°", "d", "''", "'", "′", "’", "分"):
        s = s.replace(ch, " ")
    s = s.replace(",", " ").replace("度", " ")
    parts = [p for p in s.split() if p]
    if not parts:
        return 0.0
    if len(parts) >= 2:                      # 71 56
        return float(parts[0]) + float(parts[1]) / 60.0
    s = parts[0]
    if "." in s:
        deg_s, frac = s.split(".", 1)
        try:
            deg = float(deg_s) if deg_s not in ("", "-") else 0.0
        except ValueError:
            return float(s)
        # 整数部分为 0 或负数：不当度分处理，直接返回原值
        if abs(deg) < 1:
            return float(s)
        if not frac.isdigit():
            return float(s)
        minutes = float(frac) * 10.0 if len(frac) == 1 else float(frac[:2])
        val = abs(deg) + minutes / 60.0
        return -val if deg < 0 else val
    return float(s)



def recommend_rho(m, hf, slot, kind="gear"):
    """按工程惯例推荐齿根圆角。

    规则：
      1) 基准取标准滚刀齿顶圆角 0.38m（m<=3）；
      2) m>3 取 0.35m（刀具圆角相对较小，取小更保险）；
      3) 齿条按槽宽反算，基准 0.30m；
      4) 受几何限制收敛：rho <= 0.45*齿根槽宽，且 rho <= 0.9*hf。
    返回 (rho, factor, 说明)
    """
    if kind == "rack":
        base, why = 0.30 * m, "齿条按槽宽常用 0.30m"
    elif m <= 3.0:
        base, why = 0.38 * m, "标准滚刀齿顶圆角 0.38m（GB/T 1356）"
    else:
        base, why = 0.35 * m, "大模数按 0.35m（刀具圆角相对较小）"
    limit = hf * 0.9
    limit_why = ""
    if slot and slot > 0:
        by_slot = 0.45 * slot
        if by_slot < limit:
            limit = by_slot
            limit_why = "受齿根槽宽限制（0.45×槽宽=%.3f）" % slot
    rho = min(base, limit)
    factor = max(0.02, min(0.45, rho / m))
    rho = factor * m
    if rho < base - 1e-9 and limit_why:
        note = why + "，" + limit_why
    else:
        note = why
    return rho, factor, note

def fillet_info(m, z, rf, theta_axis, rho_factor, hf, alpha_deg=20.0):
    """齿根圆角：基本齿廓 ρf = rho_factor·m（GB 默认 0.38m），并检查能否放进齿槽。"""
    rho = rho_factor * m
    slot_arc = 2 * math.pi * rf / z - 2 * abs(theta_axis) * rf   # 齿根圆处槽宽（弧长）
    limit = 0.45 * slot_arc                                       # 可用上限（留余量）
    ok_slot = rho <= limit
    ok_h = rho < hf
    ok_std = 0.2 * m <= rho <= 0.4 * m
    return dict(rho=rho, slot=slot_arc, limit=limit,
                ok=ok_slot and ok_h, ok_std=ok_std, hf=hf)


def cyl(mn, z, beta_deg, alpha_deg, ha, c, x, internal, rho_factor=0.38):
    beta = math.radians(beta_deg)
    an = math.radians(alpha_deg)
    mt = mn / math.cos(beta)
    at = math.atan(math.tan(an) / math.cos(beta))
    d = z * mt
    rb = d / 2 * math.cos(at)
    if internal:
        da = d - 2 * mn * (ha - x)
        df = d + 2 * mn * (ha + c - x)
    else:
        da = d + 2 * mn * (ha + x)
        df = d - 2 * mn * (ha + c - x)
    t_of = lambda r: 0.0 if r <= rb else math.sqrt((r / rb) ** 2 - 1)
    t_tip, t_root = t_of(da / 2), t_of(df / 2)
    t1, t2 = (t_tip, t_root) if internal else (t_root, t_tip)
    hf = (ha + c - x) * mn
    psi_p = math.pi / (2 * z) + 2 * x * math.tan(an) / z
    theta = psi_p if not internal else -psi_p
    fi = fillet_info(mn, z, df / 2, theta, rho_factor, hf, alpha_deg)
    # 齿顶厚 sa：分度圆半齿厚角 → 齿顶圆半齿厚角
    ra_a = da / 2
    if ra_a > rb:
        aa = math.acos(max(-1.0, min(1.0, rb / ra_a)))
        inv_a = math.tan(aa) - aa
        inv_p = math.tan(at) - at
        sa = 2 * ra_a * abs(psi_p - (inv_a - inv_p))
    else:
        sa = 0.0
    z_min = 2 * ha / (math.sin(an) ** 2)      # 不根切最小齿数
    undercut = (not internal) and z < z_min and x <= 0
    thin = sa < 0.25 * mn                     # 齿顶变尖判据
    return dict(rb=rb, d=d, da=da, df=df, t1=t1, t2=t2, off=90.0 / z, fillet=fi,
                sa=sa, z_min=z_min, undercut=undercut, thin=thin, z=z, mn=mn,
                kind="内齿圈" if internal else "外齿轮",
                formula=("分度 = mt·z",
                         "齿顶 = d %s 2mn(ha*%sx)" % ("-" if internal else "+", "-" if internal else "+"),
                         "齿根 = d %s 2mn(ha*+c*-x)" % ("+" if internal else "-"),
                         "基圆 = d·cosαt"))


def bevel_out(z, mt, delta_deg, ha_s=1.0, x=0.0, c_s=0.188, alpha_deg=20.0, rho_factor=0.38):
    zv = z / math.cos(math.radians(delta_deg))
    dv = mt * zv
    dbv = dv * math.cos(math.radians(alpha_deg))
    ha_b = (ha_s + x) * mt            # 大端齿顶高
    hf_b = (ha_s + c_s - x) * mt     # 大端齿根高
    da = dv + 2 * ha_b
    df = dv - 2 * hf_b
    psi = math.pi / (2 * zv) + 2 * x * math.tan(math.radians(alpha_deg)) / zv
    t2 = math.sqrt((da / dbv) ** 2 - 1) if da > dbv else 0.0
    fi = fillet_info(mt, zv, df / 2, psi, rho_factor, hf_b, alpha_deg)
    # 齿顶厚 sa（当量齿轮）
    ra_a = da / 2
    if ra_a > dbv / 2:
        aa = math.acos(max(-1.0, min(1.0, (dbv / 2) / ra_a)))
        inv_a = math.tan(aa) - aa
        inv_p = math.tan(math.radians(alpha_deg)) - math.radians(alpha_deg)
        sa = 2 * ra_a * abs(psi - (inv_a - inv_p))
    else:
        sa = 0.0
    return dict(rb=dbv / 2, d=dv, da=da, df=df, t1=0.0, t2=t2, off=math.degrees(psi), fillet=fi,
                sa=sa, thin=sa < 0.25 * mt, z=int(round(zv)), mn=mt, z_min=2 * ha_s / (math.sin(math.radians(alpha_deg)) ** 2),
                kind="锥齿轮（背锥当量齿轮 zv=%.2f，大端模数 %.4f，ha*=%.2f，x=%.2f）"
                     % (zv, mt, ha_s, x),
                formula=("当量分度 = mt·zv", "当量齿顶 = dv + 2(ha*+x)mt",
                         "当量齿根 = dv - 2(ha*+c*-x)mt", "当量基圆 = dv·cosαn",
                         "偏移角 = 180°/(2zv) + 2x·tanαn/zv"))


def rack_out(m, z, alpha_deg=20.0, ha_s=1.0, c_s=0.25, x=0.0, rho_factor=0.38, z_eq=1000, beta_deg=0.0):
    """齿条：直线齿廓，齿形角 α（全角 2α）。"""
    a = math.radians(alpha_deg)
    beta = math.radians(beta_deg)
    cb = math.cos(beta) or 1.0
    p_n = math.pi * m                     # 法向齿距
    p = p_n / cb                          # 端面齿距（斜齿条时 = p_n/cosβ）
    at = math.atan(math.tan(a) / cb)      # 端面齿形角
    s = p / 2 + 2 * x * m * math.tan(at)  # 分度线齿厚（端面量，含变位）
    e = p - s                             # 分度线齿槽宽
    ha = (ha_s + x) * m                   # 齿顶高（分度线到齿顶线）
    hf = (ha_s + c_s - x) * m             # 齿根高（分度线到齿根线）
    top_w = s - 2 * ha * math.tan(at)     # 齿顶宽（端面量）
    root_t = s + 2 * hf * math.tan(at)    # 齿根线处齿厚（端面量）
    root_e = e - 2 * hf * math.tan(at)    # 齿根线处槽宽（往下变窄）
    rho = rho_factor * m                  # 齿根圆角
    total = z * p if z > 0 else 0.0
    # 当量齿轮（齿条 = 直径无穷大的齿轮）：用大齿数近似，画渐开线用
    a_r = math.radians(alpha_deg)
    rp = m * z_eq / 2.0                 # 当量分度圆半径
    ra_q = rp + ha                      # 当量齿顶圆
    rf_q = rp - hf                      # 当量齿根圆
    rb_q = rp * math.cos(a_r)           # 当量基圆
    t_of = lambda rr: 0.0 if rr <= rb_q else math.sqrt((rr / rb_q) ** 2 - 1)
    t1_q, t2_q = t_of(rf_q), t_of(ra_q)
    off_q = math.degrees(math.pi / (2 * z_eq) + 2 * x * math.tan(a_r) / z_eq)
    ok = rho < hf and 2 * rho < root_e   # 两侧圆角都要放得进
    return dict(m=m, z=z, alpha=alpha_deg, p=p, s=s, e=e, ha=ha, hf=hf, h=ha + hf,
                beta=beta_deg, p_n=p_n, s_n=p_n / 2, s_t=p / 2,
                alpha_t=math.degrees(at),
                top_w=top_w, root_e=root_e, root_t=root_t, rho=rho, total=total, ok=ok,
                z_eq=z_eq, rp=rp, ra_q=ra_q, rf_q=rf_q, rb_q=rb_q,
                t1_q=t1_q, t2_q=t2_q, off_q=off_q,
                ha_s=ha_s, c_s=c_s, x=x)


def text_of(d):
    L = []
    A = L.append
    A("【一、四个圆】")
    A("  %-8s %12s %12s" % ("", "半径 R", "直径 D"))
    A("  %-8s %12.4f %12.4f" % ("分度圆", d["d"] / 2, d["d"]))
    A("  %-8s %12.4f %12.4f" % ("齿顶圆", d["da"] / 2, d["da"]))
    A("  %-8s %12.4f %12.4f" % ("齿根圆", d["df"] / 2, d["df"]))
    A("  %-8s %12.4f %12.4f" % ("基圆", d["rb"], d["rb"] * 2))
    A("")
    A("【二、渐开线方程】")
    A("  Xt = %.4f*(cos(t)+t*sin(t))" % d["rb"])
    A("  Yt = %.4f*(sin(t)-t*cos(t))" % d["rb"])
    A("  t1 = %.5f" % d["t1"])
    A("  t2 = %.5f" % d["t2"])
    A("")
    A("【三、四个圆的确定】")
    for f in d["formula"]:
        A("  %s" % f)
    A("")
    A("【四、偏移角度（渐开线与分度圆交点引线量角）】")
    A("  偏移角 = %.4f°（= 齿距角/4）" % d["off"])
    A("")
    A("【五、校验】")
    A("  齿顶厚 sa = %.4f mm   %s（< 0.25m 就太尖）"
      % (d.get("sa", 0.0), "正常" if not d.get("thin") else "偏薄!"))
    if d.get("z_min"):
        A("  根切：z=%d，不根切最少 z=%.1f → %s"
          % (d["z"], d["z_min"], "正常" if not d.get("undercut") else "会根切，建议正变位"))
    _tip_ok = d["da"] / 2 > d["rb"]
    _root_in = d["df"] / 2 < d["rb"]
    A("  渐开线范围：基圆 R%.3f，齿顶 R%.3f %s"
      % (d["rb"], d["da"] / 2, "正常" if _tip_ok else "齿顶圆在基圆内，算不出渐开线"))
    if _root_in:
        A("  齿根 R%.3f 在基圆内（正常，齿根用过渡曲线/圆角过渡）" % (d["df"] / 2))
    A("")
    fi = d.get("fillet")
    if not fi:
        A("【六、齿根圆角】未启用（界面上取消勾选即可关闭）")
        return "\n".join(L)
    A("【六、齿根圆角】")
    A("  圆角半径 ρf = %.4f mm   （直径 %.4f）" % (fi["rho"], fi["rho"] * 2))
    A("  齿根高 hf    = %.4f mm" % fi["hf"])
    A("  齿根处槽宽   = %.4f mm（圆角上限 0.45×槽宽 = %.4f）" % (fi["slot"], fi["limit"]))
    A("  判定：%s（圆角%s齿槽，%s齿根高，%sGB 0.2m~0.4m 区间）"
      % ("通过" if fi["ok"] else "不合格",
         "放得进" if fi["rho"] <= fi["limit"] else "超出",
         "<" if fi["rho"] < fi["hf"] else "≥",
         "在" if fi["ok_std"] else "不在"))
    return "\n".join(L)


def text_rack(r):
    L = []
    A = L.append
    A("  提示：齿条的齿是【直线齿廓】，画图只需本节数据；")
    A("        「当量齿轮四圆/渐开线方程」是齿轮才用的，齿条可忽略（放在最后）。")
    A("")
    A("【一、齿条齿形（直线齿廓，画图用这个）】")
    A("  模数 m      = %.4f" % r["m"])
    A("  齿形角 α    = %.4f°（全角 %.4f°）" % (r["alpha"], 2 * r["alpha"]))
    if abs(r.get("beta", 0.0)) > 1e-9:
        A("  螺旋角 β    = %.4f°（斜齿条；人字齿 = 两条反向斜齿条）" % r["beta"])
        A("  法向齿距 pn = πmn     = %.4f" % r["p_n"])
        A("  端面齿距 pt = pn/cosβ = %.4f     ← 平面内阵列间距" % r["p"])
        A("  法向齿厚 sn = %.4f   端面齿厚 st = %.4f" % (r["s_n"], r["s_t"]))
        A("  法向齿形角 αn = %.3f°   端面齿形角 αt = %.4f°" % (r["alpha"], r["alpha_t"]))
    else:
        A("  齿距 p      = πm      = %.4f     ← 阵列间距" % r["p"])
    A("  分度线齿厚 s = p/2    = %.4f" % r["s"])
    A("  分度线齿槽 e = p/2    = %.4f" % r["e"])
    A("")
    A("【二、齿高】")
    A("  齿顶高 ha = (ha*+x)m        = %.4f   （分度线往上）" % r["ha"])
    A("  齿根高 hf = (ha*+c*-x)m     = %.4f   （分度线往下）" % r["hf"])
    A("  全齿高 h  = ha+hf           = %.4f" % r["h"])
    A("")
    A("【三、宽度（画齿槽轮廓用）】")
    A("  齿顶宽   = s - 2·ha·tanα    = %.4f" % r["top_w"])
    A("  齿根处齿厚 = s + 2·hf·tanα  = %.4f" % r["root_t"])
    A("  齿根处槽宽 = e - 2·hf·tanα  = %.4f   ← 圆角就放在这里" % r["root_e"])
    A("  齿根圆角 ρf = %.3f·m        = %.4f" % (r["rho"] / r["m"] if r["m"] else 0, r["rho"]))
    A("")
    A("【四、长度】")
    A("  齿数 z   = %d" % r["z"])
    A("  总长 z·p = %.4f" % r["total"])
    A("")
    A("【五、校验】")
    A("  公法线长度（齿条即齿厚）W = %.4f" % r["s"])
    A("  齿顶宽 %.3f > 0 ？%s" % (r["top_w"], "正常" if r["top_w"] > 0 else "过小(齿顶变尖)"))
    A("  齿根圆角放得进？%s（ρf=%.3f, hf=%.3f, 齿根槽宽=%.3f, 上限=%.3f）"
      % ("是" if r["ok"] else "否", r["rho"], r["hf"], r["root_e"], r["root_e"] / 2))
    A("")
    A("【六、建模要点】")
    A("  · 齿顶线 → 分度线 = %.3f，分度线 → 齿根线 = %.3f" % (r["ha"], r["hf"]))
    A("  · 齿侧面与垂直线夹 %.2f°（两侧共 %.2f°）" % (r["alpha"], 2 * r["alpha"]))
    A("  · 草图画一个齿槽，拉伸后线性阵列，间距 = 齿距 %.3f" % r["p"])
    A("")
    A("【七、当量齿轮四圆（齿条不需要，仅供理解；z当量=%d）】" % r["z_eq"])
    A("  %-10s %14s %16s" % ("", "半径 R", "直径 D"))
    A("  %-10s %14.4f %16.4f" % ("当量分度圆", r["rp"], r["rp"] * 2))
    A("  %-10s %14.4f %16.4f" % ("当量齿顶圆", r["ra_q"], r["ra_q"] * 2))
    A("  %-10s %14.4f %16.4f" % ("当量齿根圆", r["rf_q"], r["rf_q"] * 2))
    A("  %-10s %14.4f %16.4f" % ("当量基圆", r["rb_q"], r["rb_q"] * 2))
    A("")
    A("【八、渐开线方程（齿条不需要，齿轮才用）】")
    A("  Xt = %.4f*(cos(t)+t*sin(t))" % r["rb_q"])
    A("  Yt = %.4f*(sin(t)-t*cos(t))" % r["rb_q"])
    A("  t1 = %.6f      （齿根侧）" % r["t1_q"])
    A("  t2 = %.6f      （齿顶侧）" % r["t2_q"])
    A("  偏移角 = %.6f°" % r["off_q"])
    sag = 120.0 ** 2 / (8.0 * r["rp"])
    z_need = 2 * (120.0 ** 2 / (8.0 * 0.01)) / r["m"]
    A("  直线化偏差：弧矢 = b²/(8R)，本 z当量下 b=120 时 ≈ %.3f mm" % sag)
    A("  若要 b=120 内偏差 < 0.01 mm，则 z当量 ≥ %.0f" % z_need)
    A("")
    return "\n".join(L)
