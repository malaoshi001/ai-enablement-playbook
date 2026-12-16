# -*- coding: utf-8 -*-
"""案例展示系列 PPT 通用底板（工具函数，无页面内容）
用法：案例脚本 sys.path.insert(0, 本目录) 后 from case_ppt_kit import *
封面/尾页共用 ~/Desktop/ai案例库/_shared/cover-case1.jpeg
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

RED = RGBColor(0xC0, 0x00, 0x00)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x6B, 0x6B, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF7, 0xF7, 0xF7)

W = Inches(13.333)
H = Inches(7.5)
L = Inches(0.92)
CW = Inches(11.49)
FONT = '楷体'
IMG_COVER = '/Users/makang/Desktop/ai案例库/_shared/cover-case1.jpeg'

SPPR_COVER_MASK = (
    '<p:spPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<a:xfrm><a:off x="0" y="0"/><a:ext cx="12192000" cy="6858000"/></a:xfrm>'
    '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:gradFill><a:gsLst>'
    '<a:gs pos="0"><a:srgbClr val="B42814"><a:alpha val="42000"/></a:srgbClr></a:gs>'
    '<a:gs pos="45000"><a:srgbClr val="E65A28"><a:alpha val="28000"/></a:srgbClr></a:gs>'
    '<a:gs pos="100000"><a:srgbClr val="FFA050"><a:alpha val="12000"/></a:srgbClr></a:gs>'
    '</a:gsLst><a:lin ang="1800000" scaled="1"/></a:gradFill></p:spPr>')

SPPR_END_VIGNETTE = (
    '<p:spPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<a:xfrm><a:off x="0" y="0"/><a:ext cx="12192000" cy="6858000"/></a:xfrm>'
    '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:gradFill><a:gsLst>'
    '<a:gs pos="0"><a:srgbClr val="96190F"><a:alpha val="42000"/></a:srgbClr></a:gs>'
    '<a:gs pos="46000"><a:srgbClr val="AA2314"><a:alpha val="56000"/></a:srgbClr></a:gs>'
    '<a:gs pos="100000"><a:srgbClr val="7A0F0F"><a:alpha val="70000"/></a:srgbClr></a:gs>'
    '</a:gsLst><a:path path="rect"><a:fillToRect l="50000" t="52000" r="50000" b="48000"/></a:path>'
    '</a:gradFill></p:spPr>')

SPPR_END_MASK = (
    '<p:spPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<a:xfrm><a:off x="0" y="0"/><a:ext cx="12192000" cy="6858000"/></a:xfrm>'
    '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:gradFill><a:gsLst>'
    '<a:gs pos="0"><a:srgbClr val="B42814"><a:alpha val="34000"/></a:srgbClr></a:gs>'
    '<a:gs pos="45000"><a:srgbClr val="E65A28"><a:alpha val="26000"/></a:srgbClr></a:gs>'
    '<a:gs pos="100000"><a:srgbClr val="FFA050"><a:alpha val="16000"/></a:srgbClr></a:gs>'
    '</a:gsLst><a:lin ang="1800000" scaled="1"/></a:gradFill></p:spPr>')


def set_font(run, size=14, bold=False, color=DARK, name=FONT):
    f = run.font
    f.name = name
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set('typeface', name)


def set_sppr_xml(shape, xml):
    tag = '{http://schemas.openxmlformats.org/presentationml/2006/main}spPr'
    spPr = shape._element.find(tag)
    shape._element.remove(spPr)
    shape._element.insert(1, parse_xml(xml))


def rect(slide, l, t, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, l, t, w, h)
    s.shadow.inherit = False
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    s.text_frame.word_wrap = True
    return s


def put(slide, l, t, w, h, lines, size=14, bold=False, color=DARK,
        align=PP_ALIGN.LEFT, spacing=1.25, space_after=6, anchor=MSO_ANCHOR.TOP, name=FONT):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for att in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'):
        setattr(tf, att, 0)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        if isinstance(ln, str):
            ln = [(ln, size, bold, color)]
        for seg in ln:
            txt, s2, b2, c2 = seg
            r = p.add_run()
            r.text = txt
            set_font(r, s2, b2, c2, name)
    return box


def card(slide, l, t, w, h, title, body, title_h=Inches(0.55), tsize=15, bsize=13):
    rect(slide, l, t, w, h, fill=LIGHT)
    hd = rect(slide, l, t, w, title_h, fill=RED)
    tf = hd.text_frame
    tf.margin_left = Inches(0.18)
    tf.margin_top = Inches(0.05)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    set_font(r, tsize, True, WHITE)
    put(slide, l + Inches(0.18), t + title_h + Inches(0.16), w - Inches(0.34), h - title_h - Inches(0.2),
        body, size=bsize, color=DARK, spacing=1.3, space_after=5)


def accent(slide):
    rect(slide, Inches(0.667), Inches(0.49), Inches(0.0625), Inches(0.354), fill=RED)


def title(slide, text, w=Inches(11.0)):
    put(slide, L, Inches(0.41), w, Inches(0.55), [text], size=25.5, bold=True, color=DARK)


def summary(slide, text):
    put(slide, L, Inches(1.19), CW, Inches(0.35), [text], size=16, bold=True, color=RED)


def pagenum(slide, num, total=13):
    put(slide, Inches(12.24), Inches(6.98), Inches(0.5), Inches(0.2),
        ['%02d / %02d' % (num, total)], size=10.5, color=GRAY, align=PP_ALIGN.RIGHT)


def quote(slide, text, w=Inches(8.0), y=Inches(6.35), size=17, bold=False):
    put(slide, L + (CW - w) / 2, y, w, Inches(0.5), [text], size=size, bold=bold,
        color=RED, align=PP_ALIGN.CENTER)


def bg(slide, color=WHITE):
    rect(slide, 0, 0, W, H, fill=color)


def cover_bg(slide, dark=False):
    rect(slide, 0, 0, W, H, fill=RGBColor(0x7A, 0x0F, 0x0F))
    slide.shapes.add_picture(IMG_COVER, 0, 0, W, H)
    set_sppr_xml(rect(slide, 0, 0, W, H), SPPR_COVER_MASK)
    if dark:
        set_sppr_xml(rect(slide, 0, 0, W, H), SPPR_END_VIGNETTE)
        set_sppr_xml(rect(slide, 0, 0, W, H), SPPR_END_MASK)


def chrome(slide, label='科技提效'):
    rect(slide, Inches(9.13), Inches(6.87), Inches(0.458), Inches(0.021), fill=WHITE)
    put(slide, Inches(9.73), Inches(6.77), Inches(2.62), Inches(0.22),
        [[('马康老师系列课程', 12.75, True, WHITE), (' · ', 12.75, True, WHITE),
          (label, 12.75, True, WHITE)]])
    put(slide, Inches(12.49), Inches(6.77), Inches(0.5), Inches(0.22),
        ['V1.0'], size=15, bold=True, color=WHITE)


def cover_text(slide, cn, en, sub, date='2026.10.30', place='中国 北京'):
    put(slide, 800100, 1689100, 10591800, 1514475, [cn], size=42, bold=True, color=WHITE)
    put(slide, 800100, 2505075, 10591800, 352425, [en], size=16.5, color=WHITE, name='Arial')
    rect(slide, 800100, 3248025, 1143000, 28575, fill=WHITE)
    put(slide, 800100, 3645000, 10591800, 352425, [sub], size=17, color=WHITE)
    put(slide, 1023620, 5962650, 1971675, 228600,
        [[(place[:2], 15, False, WHITE), ('  ', 15, False, WHITE), (place[-2:], 15, False, WHITE),
          ('  ', 15, False, WHITE), ('｜', 15, False, WHITE), (' ' + date, 15, False, WHITE)]])
    chrome(slide)


def end_text(slide, main, sub):
    put(slide, 2962275, 2606675, 6267450, 657225, [main],
        size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    put(slide, 2962275, 3260000, 6267450, 352425, [sub],
        size=16, color=WHITE, align=PP_ALIGN.CENTER)
    rect(slide, 5524500, 3933825, 1143000, 28575, fill=WHITE)
    chrome(slide)


def grid_table(slide, rows, l, t, w, h, col_w, fsize=14, row_h=None):
    gt = slide.shapes.add_table(len(rows), len(rows[0]), l, t, w, h)
    tb = gt.table
    for i, cwv in enumerate(col_w):
        tb.columns[i].width = cwv
    for ri, row in enumerate(rows):
        if row_h:
            tb.rows[ri].height = row_h
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.margin_left = Inches(0.14)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = RED if ri == 0 else (WHITE if ri % 2 else LIGHT)
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            set_font(r, fsize if ri else fsize + 0.5, ri == 0 or ci == 0,
                     WHITE if ri == 0 else DARK)
    return gt


def step_box(slide, x, y, w, h, head, sub, human=False):
    """AI 步骤=红底白字；需要人出面的步骤=白底红框红字"""
    if human:
        b = rect(slide, x, y, w, h, fill=WHITE, line=RED)
        c1, c2 = RED, RED
    else:
        b = rect(slide, x, y, w, h, fill=RED)
        c1, c2 = WHITE, WHITE
    tf = b.text_frame
    tf.margin_left = Inches(0.1)
    tf.margin_top = Inches(0.1)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.2
    r = p.add_run()
    r.text = head
    set_font(r, 13.5, True, c1)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.line_spacing = 1.2
    r2 = p2.add_run()
    r2.text = sub
    set_font(r2, 11.5, False, c2)
    return b


def arrow(slide, x, y, w=Inches(0.14), h=Inches(0.25), color=RED, shape=MSO_SHAPE.RIGHT_ARROW):
    a = rect(slide, x, y, w, h, fill=color, shape=shape)
    return a


def new_deck():
    pr = Presentation()
    pr.slide_width = W
    pr.slide_height = H
    return pr, (lambda: pr.slides.add_slide(pr.slide_layouts[6]))
