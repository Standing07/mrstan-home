"""產生 Mr. Stan 的 logo 候選（手刻版畫感）。
每條線都用固定亂數種子做輕微抖動，所以輪廓不是完美幾何，但每次重跑結果一樣。
用法：python3 tools/logos.py → 寫出 tools/logos/{a..f}.svg
"""
import math, os, random

INK, PAPER = '#33271b', '#fbf3e0'
MOSS, CLAY, OCHRE, BARK, RIVER = '#4f6529', '#a8482a', '#c48a2a', '#6b4428', '#3f6f7a'
OUT = os.path.join(os.path.dirname(__file__), 'logos')


def smooth(pts, closed=True):
    """Catmull-Rom → Bezier，把抖動過的點接成順的手刻線。"""
    n = len(pts)
    seg = range(n if closed else n - 1)
    at = (lambda i: pts[i % n]) if closed else (lambda i: pts[min(max(i, 0), n - 1)])
    d = 'M%.1f %.1f' % pts[0]
    for i in seg:
        p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (
            p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
            p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    return d + ('Z' if closed else '')


def blob(cx, cy, rx, ry, seed, wob=.035, n=14):
    r = random.Random(seed)
    return smooth([(cx + rx * math.cos(a) * (1 + r.uniform(-wob, wob)),
                    cy + ry * math.sin(a) * (1 + r.uniform(-wob, wob)))
                   for a in (2 * math.pi * i / n for i in range(n))])


def block(seed, x=5, y=5, w=90, h=90, wob=1.3):
    """手刻方形印版：四邊微微不直、四角略圓。"""
    r = random.Random(seed)
    c = 9
    base = []
    for (x0, y0), (x1, y1) in [((x + c, y), (x + w - c, y)), ((x + w, y + c), (x + w, y + h - c)),
                               ((x + w - c, y + h), (x + c, y + h)), ((x, y + h - c), (x, y + c))]:
        for t in (0, .33, .66, 1):
            base.append((x0 + (x1 - x0) * t + r.uniform(-wob, wob), y0 + (y1 - y0) * t + r.uniform(-wob, wob)))
    return smooth(base)


def cut(points, w0, w1, seed, wob=.5):
    """一刀刻痕：中間粗、頭尾細的填色形狀，不是等寬線條。"""
    r = random.Random(seed)
    n = len(points)
    left, right = [], []
    for i, (px, py) in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dy) or 1
        t = i / (n - 1)
        w = (w0 + (w1 - w0) * math.sin(math.pi * t)) / 2 + r.uniform(-wob, wob) * .3
        left.append((px - dy / m * w, py + dx / m * w))
        right.append((px + dy / m * w, py - dx / m * w))
    return smooth(left + right[::-1])


def P(d, fill):
    return f'<path d="{d}" fill="{fill}"/>'


def svg(body, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img"><title>{title}</title>{body}</svg>\n'


def curve(f, n=16):
    return [f(i / (n - 1)) for i in range(n)]


L = {}

# A 年輪等高線：樹的年輪，也是地圖的等高線
b = ''
for i, (rad, col) in enumerate([(46, BARK), (38, PAPER), (34, BARK), (26.5, PAPER), (22.5, BARK), (15, PAPER), (10.5, CLAY)]):
    b += P(blob(50 - i * 1.1, 50 + i * .9, rad, rad * .97, 11 + i // 2, .04), col)
b += P(cut([(52, 52), (66, 42), (80, 34), (97, 27)], .8, 4.2, 3), PAPER)
L['a'] = svg(b, '年輪等高線')

# B 街道葉：葉脈就是街道圖
leaf = smooth([(50, 4), (66, 16), (79, 33), (83, 52), (76, 70), (62, 83), (50, 88), (37, 82), (23, 69), (17, 51), (22, 32), (35, 15)])
b = P(leaf, MOSS) + P(cut([(50, 80), (50.5, 88), (49, 98)], 5, 6, 5), MOSS)
b += P(cut([(50, 14), (49.4, 38), (50.4, 62), (50, 86)], 2, 5, 6), PAPER)
for s, (y0, x1, y1) in enumerate([(33, 71, 22), (49, 81, 38), (65, 79, 55), (33, 28, 24), (49, 19, 39), (65, 21, 56)]):
    b += P(cut([(50, y0), ((50 + x1) / 2, (y0 + y1) / 2 + 1), (x1, y1)], 1.4, 3.8, 20 + s), PAPER)
b += P(cut([(65, 24), (66, 42), (64, 62), (62, 76)], .8, 2.8, 31), PAPER) + P(cut([(35, 25), (34, 43), (36, 62), (38, 76)], .8, 2.8, 32), PAPER)
L['b'] = svg(b, '街道葉')

# C S 河：河道彎成 S，兩岸是田
def river_mark(field, bank, water, grain, cid='c'):
    """河流 logo：河岸線、河水、田、犁溝四個顏色可換。"""
    r = [(100 - x, y) for x, y in curve(lambda t: (50 + 25 * math.sin(math.pi * 2 * t), 5 + 90 * t))]
    b = P(block(41), field) + P(cut(r, 12, 21, 42), bank) + P(cut(r, 7, 14, 43), water)
    for i, (x0, y0, x1, y1) in enumerate([(58, 17, 88, 12), (57, 27, 89, 23), (55, 37, 89, 34), (68, 47, 90, 45), (12, 88, 42, 84), (11, 78, 43, 73), (11, 67, 44, 63), (10, 56, 32, 53)]):
        b += P(cut([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 1.5), (x1, y1)], .8, 3, 50 + i), grain)
    return svg(f'<clipPath id="{cid}"><path d="{block(41)}"/></clipPath><g clip-path="url(#{cid})">{b}</g>', 'S 河')


RIVERS = {  # 代號: (名稱, 田, 河岸, 河水, 犁溝)
    '1': ('秋收', OCHRE, PAPER, RIVER, BARK),
    '2': ('水稻田', MOSS, PAPER, '#7fa9a3', '#a9b76a'),
    '3': ('紅土與溪', CLAY, PAPER, RIVER, '#e3a467'),
    '4': ('夕照金河', '#3d4d22', '#f4ead6', '#e2a93b', '#8d9d55'),
    '5': ('墨與陶土', INK, PAPER, CLAY, '#a98d62'),
    '6': ('月夜', '#2f5560', PAPER, '#e9b44f', '#7fa3a0'),
}
L['c'] = river_mark(OCHRE, PAPER, RIVER, BARK)

# D 雙峰：延續原本的 M，改成手刻的兩座山和太陽
b = P(block(61), CLAY) + P(blob(50, 31, 13, 13, 62, .04), '#f0cf78')
m = smooth([(5, 74), (14, 58), (24, 40), (31, 33), (38, 42), (47, 57), (51, 61), (56, 54), (65, 41), (71, 36), (78, 45), (88, 62), (95, 73), (95, 88), (90, 95), (50, 96), (10, 95), (5, 88)])
b += P(m, INK)
for i, pts in enumerate([[(31, 41), (28, 54), (22, 68), (15, 82)], [(33, 47), (36, 60), (35, 74), (30, 90)], [(71, 44), (68, 57), (61, 70), (52, 84)], [(74, 50), (78, 64), (78, 78), (74, 91)], [(47, 66), (45, 75), (41, 84), (38, 90)], [(84, 64), (88, 74), (89, 82), (88, 90)]]):
    b += P(cut(pts, .8, 3.4, 70 + i), PAPER)
L['d'] = svg(b, '雙峰')

# E 種子圖釘：地圖圖釘，也是一顆發芽的橡實
pin = smooth([(50, 97), (40, 82), (26, 66), (19, 50), (22, 42), (50, 39), (78, 42), (81, 50), (74, 66), (60, 82)])
cap = smooth([(14, 41), (18, 29), (32, 21), (50, 19), (68, 21), (82, 29), (86, 41), (70, 46), (50, 47), (30, 46)])
b = P(pin, OCHRE) + P(cap, BARK)
for i, x in enumerate((28, 39, 50, 61, 72)):
    b += P(cut([(x - 3, 27 + abs(50 - x) * .12), (x, 34), (x - 1, 41)], .8, 2.8, 80 + i), PAPER)
b += P(cut([(50, 21), (49, 13), (52, 4)], 3.4, 4.4, 88), BARK)
b += P(smooth([(52, 9), (60, 2), (73, 3), (78, 8), (69, 14), (58, 14)]), MOSS)
b += P(cut([(35, 53), (38, 65), (46, 78)], .8, 3.6, 89), PAPER)
L['e'] = svg(b, '種子圖釘')

# F 印章：手刻的 S，像蓋在地圖角落的藏書章
b = P(block(91), CLAY)
s = [(70, 27), (62, 20), (50, 18), (37, 21), (30, 31), (33, 42), (45, 48), (58, 53), (69, 60), (71, 71), (62, 80), (49, 83), (36, 80), (28, 72)]
b += P(cut(s, 8, 14, 92, .8), PAPER)
for i, (x, y, dx) in enumerate([(12, 14, 7), (13, 20, 4), (80, 84, 8), (84, 78, 5), (81, 14, 6), (13, 86, 6)]):
    b += P(cut([(x, y), (x + dx / 2, y - .8), (x + dx, y - .4)], .5, 1.8, 100 + i), PAPER)
L['f'] = svg(b, '印章 S')

def main():
    os.makedirs(OUT, exist_ok=True)
    for k, v in L.items():
        open(os.path.join(OUT, k + '.svg'), 'w', encoding='utf8').write(v)
    for k, (_, *c) in RIVERS.items():
        open(os.path.join(OUT, f'c{k}.svg'), 'w', encoding='utf8').write(river_mark(*c, cid='c' + k))
    print('ok', {k: len(v) for k, v in L.items()})


if __name__ == '__main__':
    main()
