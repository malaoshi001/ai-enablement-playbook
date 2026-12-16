# -*- coding: utf-8 -*-
"""案例展示系列通用校验：页数 / 页码 / 越界 / 表格挤字 / 文本溢出 / 标题要素
用法：python3 check_case_ppt.py <pptx1> <pptx2> ...（可一次传多个）
生成前先做语法预检：用 `ast.parse(open(f, encoding='utf-8').read())` 纯内存检查，
或 `PYTHONDONTWRITEBYTECODE=1 python3 -m py_compile`；不要对 Desktop 下脚本裸跑 py_compile
（写 __pycache__ 会触发安全中心拦截）。批量 ≥3 个案例走 _shared/case_render.py 数据驱动渲染。
P9 假设行写作时直接控制在 60 字内，避免事后折行返工。
"""
import sys
import math
from pptx import Presentation

EMU = 914400


def cw(ch, sz):
    return sz if ord(ch) > 0x2e80 else sz * 0.56


def check(path):
    pr = Presentation(path)
    W, H = pr.slide_width, pr.slide_height
    bad, over, pgs, twarn, missing = [], 0, [], [], []
    for i, s in enumerate(pr.slides, 1):
        over += sum(1 for sh in s.shapes
                    if sh.left < 0 or sh.top < 0
                    or sh.left + sh.width > W + 1000 or sh.top + sh.height > H + 1000)
        pgs += [sh.text_frame.text for sh in s.shapes
                if sh.has_text_frame and '/ 13' in sh.text_frame.text]
        sizes = set()
        for sh in s.shapes:
            if sh.has_text_frame:
                tf = sh.text_frame
                for para in tf.paragraphs:
                    for r in para.runs:
                        if r.font.size:
                            sizes.add(round(r.font.size.pt, 1))
                if tf.text.strip():
                    avail = (sh.width - tf.margin_left - tf.margin_right) / EMU * 72
                    need = 0
                    for para in tf.paragraphs:
                        txt = ''.join(r.text for r in para.runs)
                        if not txt:
                            need += 1
                            continue
                        sz = max([(r.font.size.pt if r.font.size else 14)
                                  for r in para.runs] or [14])
                        need += max(1, math.ceil(sum(cw(c, sz) for c in txt) / max(avail, 1)))
                    est = need * 15 * 1.3 / 72
                    bh = sh.height / EMU
                    t = tf.text.strip()
                    if (est > bh * 1.15 and bh < 3.2 and not t.endswith('/ 13')
                            and '马康老师' not in t and 'V1.0' not in t and '2026' not in t):
                        twarn.append((i, t[:18].replace('\n', ' ')))
            if sh.has_table:
                for ci, col in enumerate(sh.table.columns):
                    colw = col.width / EMU * 72
                    for row in sh.table.rows:
                        for para in row.cells[ci].text_frame.paragraphs:
                            txt = ''.join(r.text for r in para.runs)
                            if not txt:
                                continue
                            sz = max([(r.font.size.pt if r.font.size else 14)
                                      for r in para.runs] or [14])
                            if sum(cw(c, sz) for c in txt) > colw - 12:
                                bad.append((i, txt))
        if i not in (1, 13) and (25.5 not in sizes or 16.0 not in sizes):
            missing.append((i, sorted(sizes)))
    print('=' * 74)
    print(path.split('/')[-1])
    print('slides', len(pr.slides), '| pagenums', len(pgs), pgs[0] if pgs else '-', pgs[-1] if pgs else '-',
          '| overflow shapes', over)
    print('table tight cells', len(bad), bad[:8])
    print('textbox warnings', len(twarn), twarn[:8])
    print('missing title/summary', missing)
    return len(pr.slides) == 13 and len(pgs) == 11 and over == 0 and not bad and not twarn and not missing


if __name__ == '__main__':
    ok = all(check(p) for p in sys.argv[1:])
    print('=' * 74)
    print('ALL PASS' if ok else 'NEEDS FIX')
