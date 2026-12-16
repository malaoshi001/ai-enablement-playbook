# -*- coding: utf-8 -*-
"""案例内容数据预检：语法 / 必填键 / 页内结构 / 文案长度
用法：python3 check_case_data.py <data1.py> <data2.py> ...
只传「内容数据文件」（顶层含 CASES）；驱动/批量脚本请单独用 ast.parse 做语法预检，
否则会被本脚本执行并产生副作用。配合 case_render.py 使用，写在渲染之前。

能提前抓到：把 `=` 写成 `:` 的键名笔误（ast 语法错）、cards/cols 四种括号闭合笔误、
缺页/缺字段、slug 含 `/`、尾页主句超 17 汉字、P9 假设行超 60 字、P9 总结条超 58 字、
表格行列数不对，以及跨文件防撞车（五宗罪 / 尾页主句 / 三件套名 / 红线标题 / 价值等式重复）。
"""
import sys
import ast
import importlib.util
import collections

CROSS = {
    '五宗罪组合': lambda c: ''.join(k for k, v in c['p3']['items']),
    '尾页主句': lambda c: c['end_main'],
    '三件套名称': lambda c: tuple(h for h, b in c['p8']['cols']),
    '红线标题': lambda c: tuple(h for h, b in c['p11']['cols']),
    '价值等式': lambda c: tuple(h for h, b in c['p4']['cols']),
}


def cross_check(cases):
    """跨文件防撞车：同一批案例的五宗罪/尾页/三件套/红线/等式不得重复。"""
    bad = []
    for label, fn in CROSS.items():
        for v, n in collections.Counter(fn(c) for c in cases).items():
            if n > 1:
                bad.append('%s 重复 %d 次：%s' % (label, n, v))
    return bad


REQUIRED = ['no', 'slug', 'folder', 'cn', 'en', 'sub', 'end_main', 'end_sub'] + \
           ['p%d' % i for i in range(2, 13)]


def load(path):
    name = 'case_data_' + str(abs(hash(path)))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CASES


def syntax_hints(src):
    """ast 只报括号不匹配，补人类可读的定位提示。
    手写 cfg 的括号笔误有四种高频形态，按行首结构区分：
      A tuple 行含 `,['` 却以 `')],` 结尾   → 内层列表漏 `]`（末元素应为 `'])],`）
      B 表格行以 `['` 开头、以 `')],` 结尾  → 末行括号错（应为 `']],`）
      C 表格行以 `['` 开头、以 `'])],` 结尾 → 末行多了一个 `)`（应为 `']],`）
      D tuple 行含 `,['` 但结尾既不是 `']),` 也不是 `'])],` → 末元素括号形态写错
        （中间元素用 字符串+`']),`，末元素用 字符串+`'])],`；
         常见错法：`'])),`、`'])]),`、`'])]],`）
    注意：正常的 cols/cards 中间元素与末元素不报警。
    """
    hints = []
    for i, line in enumerate(src.split('\n'), 1):
        r = line.rstrip()
        s = r.lstrip()
        if ",['" in r and r.endswith("')],"):
            hints.append('line %d A：tuple 内列表漏 ]（末元素行尾应为 字符串+])],）：%s'
                         % (i, r.strip()[:52]))
        elif s.startswith("['") and r.endswith("')],"):
            hints.append('line %d B：表格行末括号错（行尾应为 字符串+]],）：%s'
                         % (i, r.strip()[:52]))
        elif s.startswith("['") and r.endswith("'])],"):
            hints.append('line %d C：表格行末多了一个 )（行尾应为 字符串+]],）：%s'
                         % (i, r.strip()[:52]))
        elif ",['" in r and s.startswith('(') and not (
                r.endswith("']),") or r.endswith("'])],")):
            hints.append('line %d D：tuple 行结尾括号形态写错（中间元素 字符串+]),，末元素 字符串+])],）：%s'
                         % (i, r.strip()[:52]))
    return hints


def check(path):
    src = open(path, encoding='utf-8').read()
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return ['SyntaxError line %s: %s' % (e.lineno, e.msg)] + syntax_hints(src)
    # 只接受纯数据文件：顶层必须定义 CASES。
    # 否则 exec_module 会把驱动脚本也执行一遍（副作用：提前生成 PPT），
    # 并抛出难懂的 AttributeError。驱动脚本请用 ast.parse 单独做语法预检。
    has_cases = any(
        isinstance(n, ast.Assign) and
        any(isinstance(t, ast.Name) and t.id == 'CASES' for t in n.targets)
        for n in tree.body)
    if not has_cases:
        return ['not a data file (no top-level CASES); pass data files only']
    bad = []
    cases = load(path)
    for c in cases:
        tag = 'case %s' % c.get('no', '?')
        for k in REQUIRED:
            if k not in c:
                bad.append(tag + ' missing ' + k)
        if '/' in str(c.get('slug', '')):
            bad.append(tag + ' slug contains /')
        main = str(c.get('end_main', ''))
        han = sum(1 for ch in main if '\u4e00' <= ch <= '\u9fff')
        if han > 17:
            bad.append(tag + ' end_main %d hanzi > 17' % han)
        for k in ['p%d' % i for i in range(2, 13)]:
            p = c.get(k, {})
            for kk in ('t', 's', 'q'):
                if not p.get(kk):
                    bad.append(tag + ' ' + k + ' missing ' + kk)
        p9 = c.get('p9', {})
        if len(str(p9.get('assume', ''))) > 60:
            bad.append(tag + ' p9 assume > 60 chars')
        if len(str(p9.get('s', ''))) > 58:
            bad.append(tag + ' p9 summary > 58 chars (渲染会折行，先压短)')
        rows = p9.get('rows', [])
        if len(rows) != 7 or any(len(r) != 4 for r in rows):
            bad.append(tag + ' p9 rows != 7x4')
        if len(p9.get('figs', [])) != 3:
            bad.append(tag + ' p9 figs != 3')
        if len(c.get('p2', {}).get('cards', [])) != 3:
            bad.append(tag + ' p2 cards != 3')
        if len(c.get('p3', {}).get('items', [])) != 5:
            bad.append(tag + ' p3 items != 5')
        if len(c.get('p5', {}).get('steps', [])) != 5:
            bad.append(tag + ' p5 steps != 5')
        if len(c.get('p7', {}).get('flows', [])) != 5:
            bad.append(tag + ' p7 flows != 5')
        if len(c.get('p7', {}).get('asks', [])) != 3:
            bad.append(tag + ' p7 asks != 3')
        for k in ('p4', 'p6', 'p8', 'p11'):
            if len(c.get(k, {}).get('cols', [])) != 3:
                bad.append(tag + ' ' + k + ' cols != 3')
        for k, n in (('p10', 8), ('p12', 9)):
            rr = c.get(k, {}).get('rows', [])
            if len(rr) != n or any(len(r) != 3 for r in rr):
                bad.append(tag + ' ' + k + ' rows != %dx3' % n)
    return bad


def main():
    if len(sys.argv) < 2:
        print('usage: python3 check_case_data.py <data1.py> <data2.py> ...')
        return 1
    total = 0
    ok = True
    all_cases = []
    for path in sys.argv[1:]:
        bad = check(path)
        total += 1
        print('=' * 60)
        print(path.split('/')[-1], '|', len(bad), 'problems')
        for b in bad:
            print('  -', b)
        ok = ok and not bad
        if not bad:
            all_cases += load(path)
    xbad = cross_check(all_cases) if all_cases else []
    if xbad:
        print('--- 跨文件防撞车 ---')
        for b in xbad:
            print('  -', b)
        ok = False
    print('=' * 60)
    print('DATA ALL PASS (%d files, %d cases)' % (total, len(all_cases))
          if ok else 'DATA CHECK FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
