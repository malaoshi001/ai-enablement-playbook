# -*- coding: utf-8 -*-
"""案例展示系列 13 页通用渲染器（与 case_ppt_kit.py 配套）。

内容脚本只需提供 cfg 字典（见 case_market_data_*.py），调用 render(cfg, out) 即可。
页面结构为系列标配：封面 → 痛点 → 五宗罪 → 价值等式 → 大公司做法 → 解法总览
→ 工作逻辑 → 三件套 → 成本账 → 前后对比 → 担忧与红线 → 不是替代 → 尾页（共 13 页）。
"""
import os
import sys
sys.path.insert(0, '/Users/makang/Desktop/ai案例库/_shared')
from case_ppt_kit import *  # noqa


def render(cfg, out):
    pr, blank = new_deck()
    cw, gap = Inches(3.63), Inches(0.3)

    # ---------- P1 封面 ----------
    s = blank()
    cover_bg(s)
    cover_text(s, cfg['cn'], cfg['en'], cfg['sub'], date=cfg.get('date', '2026.11.12'))

    # ---------- P2 痛点场景（三个时间点） ----------
    p = cfg['p2']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    for i, (hh, bb) in enumerate(p['cards']):
        card(s, L + i * (cw + gap), Inches(1.75), cw, Inches(2.5), hh, bb, tsize=15, bsize=13.5)
    put(s, L, Inches(4.55), CW, Inches(0.5), [p['ask']], size=15, bold=True, color=RED)
    put(s, L, Inches(5.35), CW, Inches(1.0), p['bullets'],
        size=14, color=DARK, spacing=1.4, space_after=8)
    quote(s, p['q']); pagenum(s, 2)

    # ---------- P3 五宗罪 ----------
    p = cfg['p3']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    y0, rowh = Inches(1.75), Inches(0.82)
    for i, (k, v) in enumerate(p['items']):
        y = y0 + i * (rowh + Inches(0.09))
        rect(s, L, y, CW, rowh, fill=LIGHT)
        kb = rect(s, L, y, Inches(1.0), rowh, fill=RED)
        tf = kb.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = tf.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        r = pp.add_run(); r.text = k
        set_font(r, 22, True, WHITE)
        put(s, L + Inches(1.3), y, CW - Inches(1.5), rowh, [v],
            size=15, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
    quote(s, p['q']); pagenum(s, 3)

    # ---------- P4 价值等式（三个 A≠B） ----------
    p = cfg['p4']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    for i, (hh, bb) in enumerate(p['cols']):
        card(s, L + i * (cw + gap), Inches(1.75), cw, Inches(3.5), hh, bb, tsize=16, bsize=13.5)
    put(s, L, Inches(5.55), CW, Inches(0.6), [p['test']], size=14.5, bold=True, color=RED)
    quote(s, p['q']); pagenum(s, 4)

    # ---------- P5 对标大公司做法 ----------
    p = cfg['p5']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    cw5, gap5 = Inches(2.09), Inches(0.14)
    y = Inches(1.85)
    for i, t in enumerate(p['steps']):
        x = L + i * (cw5 + gap5)
        b = rect(s, x, y, cw5, Inches(0.72), fill=RED)
        tf = b.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = tf.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        r = pp.add_run(); r.text = t
        set_font(r, 14, True, WHITE)
        if i < len(p['steps']) - 1:
            arrow(s, x + cw5 + Inches(0.005), y + Inches(0.235), Inches(0.13), Inches(0.25))
    put(s, L, Inches(2.95), CW, Inches(1.6), p['bullets'],
        size=15, color=DARK, spacing=1.45, space_after=10)
    put(s, L, Inches(4.75), CW, Inches(0.5), [p['ask']], size=15, bold=True, color=RED)
    quote(s, p['q']); pagenum(s, 5)

    # ---------- P6 解法总览（你要做 / AI 做 / 你拿到） ----------
    p = cfg['p6']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    for i, (hh, bb) in enumerate(p['cols']):
        card(s, L + i * (cw + gap), Inches(1.8), cw, Inches(3.6), hh, bb, tsize=16, bsize=13)
    quote(s, p['q']); pagenum(s, 6)

    # ---------- P7 AI 工作逻辑五步 + 追问循环 ----------
    p = cfg['p7']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    bw, bgap = Inches(2.11), Inches(0.23)
    y = Inches(1.62)
    for i, (head, sub, human) in enumerate(p['flows']):
        x = L + i * (bw + bgap)
        step_box(s, x, y, bw, Inches(1.15), head, sub, human=human)
        if i < len(p['flows']) - 1:
            arrow(s, x + bw + Inches(0.045), y + Inches(0.45), Inches(0.14), Inches(0.25))
    put(s, L, Inches(3.15), Inches(3.0), Inches(0.3),
        [[('追问循环', 16, True, RED)]], size=16)
    put(s, L + Inches(1.65), Inches(3.18), Inches(8.0), Inches(0.3),
        [p['loop']], size=13, color=GRAY)
    aw, agap = Inches(3.63), Inches(0.3)
    for i, (hh, sub) in enumerate(p['asks']):
        x = L + i * (aw + agap)
        b = rect(s, x, Inches(3.62), aw, Inches(1.0), fill=WHITE, line=RED)
        tf = b.text_frame
        tf.margin_left = Inches(0.15)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = tf.paragraphs[0]
        pp.line_spacing = 1.2
        r = pp.add_run(); r.text = hh
        set_font(r, 14.5, True, RED)
        pp2 = tf.add_paragraph()
        pp2.line_spacing = 1.2
        r2 = pp2.add_run(); r2.text = sub
        set_font(r2, 12, False, GRAY)
        if i < len(p['asks']) - 1:
            arrow(s, x + aw + Inches(0.08), Inches(4.0), Inches(0.14), Inches(0.25))
    put(s, L, Inches(4.82), CW, Inches(1.1), p['bullets'],
        size=13.5, color=DARK, spacing=1.3, space_after=4)
    put(s, L, Inches(5.95), CW, Inches(0.3),
        [p.get('legend', '红底 = AI 自动跑完；白底红框 = 你只需给素材和定红线')],
        size=12, color=GRAY)
    quote(s, p['q'], y=Inches(6.32), size=16); pagenum(s, 7)

    # ---------- P8 产出物三件套 ----------
    p = cfg['p8']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    for i, (hh, bb) in enumerate(p['cols']):
        card(s, L + i * (cw + gap), Inches(1.85), cw, Inches(3.6), hh, bb, tsize=16, bsize=13.5)
    put(s, L, Inches(5.75), CW, Inches(0.4), [p['note']], size=14, bold=True, color=RED)
    quote(s, p['q']); pagenum(s, 8)

    # ---------- P9 成本节约页（左对比表 + 右三张数字卡 + 假设行） ----------
    p = cfg['p9']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    grid_table(s, p['rows'], L, Inches(1.85), Inches(6.55), Inches(3.9),
               [Inches(2.05), Inches(1.55), Inches(1.5), Inches(1.45)], fsize=12.5)
    x = L + Inches(6.85)
    for i, (num, desc) in enumerate(p['figs']):
        yy = Inches(1.85) + i * Inches(1.32)
        rect(s, x, yy, Inches(4.64), Inches(1.15), fill=LIGHT)
        put(s, x + Inches(0.25), yy + Inches(0.12), Inches(4.2), Inches(0.55),
            [num], size=26, bold=True, color=RED)
        put(s, x + Inches(0.25), yy + Inches(0.72), Inches(4.2), Inches(0.35),
            [desc], size=12.5, color=DARK)
    put(s, L, Inches(5.95), CW, Inches(0.3), [p['assume']], size=11.5, color=GRAY)
    quote(s, p['q'], size=16); pagenum(s, 9)

    # ---------- P10 前后对比表 ----------
    p = cfg['p10']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    grid_table(s, p['rows'], L, Inches(1.85), CW, Inches(4.35),
               [Inches(1.9), Inches(4.8), Inches(4.79)], fsize=14)
    quote(s, p['q']); pagenum(s, 10)

    # ---------- P11 担忧与红线三栏 ----------
    p = cfg['p11']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    for i, (hh, bb) in enumerate(p['cols']):
        card(s, L + i * (cw + gap), Inches(1.8), cw, Inches(3.7), hh, bb, tsize=14.5, bsize=13)
    quote(s, p['q']); pagenum(s, 11)

    # ---------- P12 不是替代表 ----------
    p = cfg['p12']
    s = blank(); bg(s); accent(s)
    title(s, p['t']); summary(s, p['s'])
    grid_table(s, p['rows'], L, Inches(1.9), CW, Inches(3.9),
               [Inches(1.6), Inches(4.94), Inches(4.95)], fsize=14)
    quote(s, p['q']); pagenum(s, 12)

    # ---------- P13 尾页 ----------
    s = blank()
    cover_bg(s, dark=True)
    end_text(s, cfg['end_main'], cfg['end_sub'])

    os.makedirs(os.path.dirname(out), exist_ok=True)
    pr.save(out)
    print('saved', out, len(pr.slides._sldIdLst), 'pages')
    return out
