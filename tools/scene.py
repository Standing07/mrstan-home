"""產生首頁開場的版畫風景：電從哪裡來 → 電線 → 用到哪裡去，前景是一條行道樹的路，天上一個月亮、一顆星星。
用法：python3 tools/scene.py → 寫出 public/img/land.svg
"""
import math, os, random
from logos import P, blob, block, cut, smooth, INK, PAPER, MOSS, CLAY, OCHRE, BARK, RIVER

K = .72            # 整張圖的高度與每個圖案都縮成原稿的 72%；左右位置不變，畫面因此比較鬆
W, H = 1600, 460
HERE = os.path.dirname(os.path.abspath(__file__))
WHEAT = '#ecd6a4'
o = []


class small:
    """把這一段畫的東西以 (x, y) 為基準縮小；to_y 是縮小後基準點要落在的高度（預設原地）。"""
    def __init__(self, x, y, to_y=None):
        self.x, self.y, self.ty = x, y, y if to_y is None else to_y

    def __enter__(self):
        self.n = len(o)
        return self

    def __exit__(self, *_):
        body = ''.join(o[self.n:])
        del o[self.n:]
        o.append(f'<g transform="translate({self.x:.1f} {self.ty:.1f}) scale({K}) translate({-self.x:.1f} {-self.y:.1f})">{body}</g>')

    def pt(self, x, y):
        return self.x + (x - self.x) * K, self.ty + (y - self.y) * K



def ridge(ys, seed, wob, color):
    r = random.Random(seed)
    n = len(ys)
    pts = [(-40 + (W + 80) * i / (n - 1), y * K + r.uniform(-wob, wob)) for i, y in enumerate(ys)]
    o.append(P(smooth(pts, closed=False) + f'L{W+40} {H+20}L-40 {H+20}Z', color))
    return pts


def at(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def furrows(pts, count, gap, color, seed, w=5):
    r = random.Random(seed)
    for k in range(count):
        x = r.uniform(-60, 40)
        while x < W:
            L = r.uniform(160, 360)
            o.append(P(cut([(x + L * t / 6, at(pts, min(max(x + L * t / 6, -39), W + 39)) + gap * (k + 1) + r.uniform(-1.2, 1.2)) for t in range(7)], .8, w, r.random()), color))
            x += L + r.uniform(40, 110)


def shape(pts, color, seed=0, wob=1.0):
    """直邊的手刻色塊：角點微微走位。"""
    r = random.Random(seed)
    o.append(P('M' + 'L'.join('%.1f %.1f' % (x + r.uniform(-wob, wob), y + r.uniform(-wob, wob)) for x, y in pts) + 'Z', color))


def box(x, y, w, h, color, seed=0, wob=1.0):
    shape([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color, seed, wob)


def line(a, b, w, color, seed=0):
    o.append(P(cut([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], w * .8, w, seed), color))


def pylon(x, y, h):
    s = h / 100
    L = lambda a, b, w=3.6: line((x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s), w * s, INK, a[0] + b[1])
    L((-17, 2), (-4, -100)); L((17, 2), (4, -100))
    for w0, yy in ((26, -84), (33, -64)):
        L((-w0, yy), (w0, yy), 3.4)
    for a, b in (((-15, -8), (10, -36)), ((15, -8), (-10, -36)), ((-11, -36), (7, -62)), ((11, -36), (-7, -62))):
        L(a, b, 2.4)


def tree(kind, x, y, h, seed):
    """八種台灣常見行道樹，各抓一個最好認的輪廓。"""
    B = lambda dx, dy, rx, ry, c, k=0: o.append(P(blob(x + dx * h, y - dy * h, rx * h, ry * h, seed + k, .06, 12), c))
    S = lambda pts, w0, w1, c, k=0: o.append(P(cut([(x + a * h, y - b * h) for a, b in pts], w0 * h, w1 * h, seed + k), c))
    if kind == '榕樹':          # 寬傘、氣根
        S([(0, -.03), (.01, .2), (0, .5)], .1, .13, BARK)
        B(0, .68, .47, .29, '#42592a')
        for k, a in enumerate((-.27, -.15, .17, .29)):
            S([(a, .5), (a + .01, .38), (a, .24 + k % 2 * .06)], .016, .024, BARK, k)
        S([(-.26, .78), (-.12, .85), (.04, .87)], .01, .032, '#8fa257', 5)
    elif kind == '樟樹':        # 三團濃綠
        S([(0, -.03), (.01, .25), (0, .5)], .07, .1, BARK)
        B(-.17, .58, .23, .21, '#76893c'); B(.18, .6, .23, .21, '#76893c', 1); B(0, .78, .27, .24, '#76893c', 2)
        S([(-.13, .86), (-.03, .91), (.07, .91)], .01, .03, '#c3cb80', 5)
    elif kind == '欒樹':        # 綠葉上頂著黃花與紅果
        S([(0, -.03), (.01, .25), (0, .5)], .07, .1, BARK)
        B(0, .65, .33, .32, '#5a7030')
        B(-.16, .84, .17, .075, '#e2b548', 1); B(.15, .86, .17, .075, '#e2b548', 3); B(0, .93, .19, .07, '#c4573a', 2); B(.14, .7, .1, .045, '#c4573a', 4)
    elif kind == '楓香':        # 尖塔、轉紅
        S([(0, -.03), (0, .2), (0, .45)], .06, .09, BARK)
        o.append(P(smooth([(x + a * h, y - b * h) for a, b in ((0, 1.1), (.13, .85), (.25, .55), (.27, .33), (.12, .24), (-.12, .24), (-.27, .33), (-.25, .55), (-.13, .85))]), '#c06a30'))
        for k in range(3):
            S([(-.13 + k * .02, .42 + k * .17), (-.03, .47 + k * .17), (.07, .48 + k * .17)], .01, .03, '#ecb27c', k)
    elif kind == '大王椰子':    # 灰白直幹、羽葉
        S([(0, -.03), (.012, .4), (0, .86)], .05, .085, '#d8c9a5')
        S([(0, .82), (0, .92), (0, 1.0)], .06, .06, '#76893c', 9)
        for k, (a, b) in enumerate(((-.36, .82), (-.33, 1.08), (-.13, 1.25), (.13, 1.25), (.33, 1.08), (.36, .82))):
            S([(0, .97), (a * .55, .97 + (b - .97) * .5 + .1), (a, b)], .015, .085, '#42592a', k)
    elif kind == '小葉欖仁':    # 一層一層的平枝
        S([(0, -.03), (0, .5), (0, 1.05)], .025, .05, BARK)
        for k, (b, w) in enumerate(((.42, .34), (.6, .29), (.77, .22), (.93, .14))):
            B(0, b, w, .062, '#93a24a', k)
    elif kind == '鳳凰木':      # 扁平的紅傘
        S([(0, -.03), (.01, .25), (-.2, .62)], .05, .08, BARK); S([(0, .1), (.05, .35), (.22, .62)], .04, .06, BARK, 1)
        B(0, .64, .46, .11, '#5a7030'); B(0, .74, .48, .14, '#b8402a', 1)
        S([(-.25, .78), (-.1, .83), (.05, .83)], .01, .028, '#eb9c78', 5)
    else:                       # 阿勃勒：垂下來的黃花串
        S([(0, -.03), (.01, .25), (0, .5)], .07, .1, BARK)
        B(0, .72, .34, .25, '#6d8236')
        for k, a in enumerate((-.24, -.12, 0, .12, .24)):
            S([(a, .74), (a + .01, .56), (a, .42 - k % 2 * .06)], .02, .085, '#ecc04a', k)


# ── 天空與山 ──
def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# 彎月：斜躺著，兩端收尖；星星在另一邊，隔一段距離
MX, MY, MR = 1322, 150, 72
ox, oy = MX + 33 * math.cos(math.radians(-32)), MY + 33 * math.sin(math.radians(-32))
with small(MX, MY, MY * K):
    outer, inner = arc(MX, MY, MR, 59.4 - 32, 300.6 - 32, 14), arc(ox, oy, 62, 270.4 - 32, 89.6 - 32, 10)
    o.append(P(smooth(outer, closed=False) + 'L' + smooth(inner, closed=False)[1:] + 'Z', '#dc9f35'))
    for i in range(3):
        o.append(P(cut(arc(MX, MY, MR - 10 - i * 8, 100 + i * 10, 196 - i * 10, 6), .8, 3.2, 8 + i), PAPER))
sx, sy = 1150, 116
with small(sx, sy, sy * K):
    star = []
    for i in range(10):
        a, r = math.radians(-80 + i * 36), (33 if i % 2 == 0 else 16)
        star.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    o.append(f'<path d="M{"L".join("%.1f %.1f" % q for q in star)}Z" fill="{CLAY}" stroke="{CLAY}" stroke-width="9" stroke-linejoin="round"/>')
    o.append(P(cut([(sx - 13, sy + 9), (sx - 4, sy + 1), (sx + 2, sy - 14)], .6, 3.4, 5), PAPER))
# 深色遠山：讓白色風機跳出來
ridge([252, 238, 206, 166, 130, 136, 188, 234, 262, 270, 262, 246, 238], 9, 4, '#86998a')
far = ridge([300, 282, 262, 268, 292, 300, 290, 284, 290, 300, 282, 268, 276], 10, 5, '#c2b57c')
mid = ridge([398, 392, 384, 368, 352, 344, 340, 344, 356, 374, 386, 392, 396], 20, 4, '#8d9350')

# ── 電從哪裡來 ──
TURB = '#fffefa'   # 風機永遠是白的；靠後面的深色遠山襯出來


def turbine(x, y, h, ang, r):
    line((x, y), (x, y - h), 7, TURB, x)
    for k in range(3):
        a = math.radians(ang + k * 120)
        dx, dy = math.cos(a), math.sin(a)
        cx, cy = x + dx * r * .38 - dy * 2.5, y - h + dy * r * .38 + dx * 2.5
        o.append(P(cut([(x, y - h), (cx, cy), (x + dx * r, y - h + dy * r)], 3, 9, k), TURB))
    o.append(P(blob(x, y - h, 5, 5, 2, .05, 8), INK))

def chub(x, y, w, h, color, seed, c=.16):
    """圓角胖方塊：Q 版建築的身體。"""
    r = random.Random(seed)
    k = min(w, h) * c
    j = lambda: r.uniform(-.9, .9)
    q = [(x + k, y), (x + w - k, y), (x + w, y + k), (x + w, y + h), (x, y + h), (x, y + k)]
    q = [(a + j(), b + j()) for a, b in q]
    o.append(P('M%.1f %.1fL%.1f %.1fQ%.1f %.1f %.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fQ%.1f %.1f %.1f %.1fZ' % (
        *q[0], *q[1], x + w, y, *q[2], *q[3], *q[4], *q[5], x, y, *q[0]), color))


def puff(x, y, s, color, seed):
    """一團胖胖的蒸氣。"""
    for i, (dx, dy, r) in enumerate(((0, 0, 17), (20, -13, 21), (46, -20, 17), (66, -31, 11))):
        o.append(P(blob(x + dx * s, y + dy * s, r * s, r * s * .86, seed + i, .04, 10), color))


for x, h, a, r in ((560, 172, 28, 66), (662, 142, 70, 55)):
    y = at(mid, x) + 6
    with small(x, y):
        turbine(x, y, h, a, r)

# 核電廠：胖冷卻塔＋圓頂反應爐，圓頂上一個原子
nx, ny = 262, at(mid, 330) + 13
with small(nx, ny) as nuke:
    puff(nx + 42, ny - 132, .92, PAPER, 90)
    o.append(P(smooth([(nx - 6, ny + 2), (nx + 6, ny - 44), (nx + 16, ny - 78), (nx + 8, ny - 114)], closed=False)
               + 'L' + smooth([(nx + 84, ny - 114), (nx + 76, ny - 78), (nx + 86, ny - 44), (nx + 98, ny + 2)], closed=False)[1:] + 'Z', '#e6d3ab'))
    o.append(P(blob(nx + 46, ny - 114, 38, 7, 95, .02, 12), '#b39a6d'))
    box(nx + 13, ny - 90, 66, 11, CLAY, 96, .8)
    o.append(P('M%.1f %.1fL%.1f %.1f' % (nx + 104, ny + 2, nx + 104, ny - 50) + 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (nx + 106, ny - 104, nx + 186, ny - 104, nx + 188, ny - 50) + 'L%.1f %.1fZ' % (nx + 188, ny + 2), PAPER))
    box(nx + 101, ny - 14, 90, 17, '#c5ab7a', 98, .8)
    for rot in (0, 60, 120):
        o.append(f'<ellipse cx="{nx+146}" cy="{ny-47:.1f}" rx="25" ry="9.5" transform="rotate({rot} {nx+146} {ny-47:.1f})" fill="none" stroke="{MOSS}" stroke-width="3.2"/>')
    o.append(P(blob(nx + 146, ny - 47, 5.5, 5.5, 99, .05, 8), CLAY))
# ── 電線 ──
towers = [(800, 118 * K), (928, 110 * K)]
tops = [(x, at(mid, x) + 6, h) for x, h in towers]
arms = [[nuke.pt(nx + 184, ny - 62)]] + [[(x, y - .84 * h)] for x, y, h in tops] + [[(1062, 446 * K - 66 * K)]]     # 一條線就夠
for p0, p1 in zip(arms, arms[1:]):
    for a, b in zip(p0, p1):
        o.append(P(cut([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 16 * math.sin(math.pi * t)) for t in (0, .2, .4, .6, .8, 1)], 1.8, 2, 5, 0), INK))
for t in tops:
    pylon(*t)

field = ridge([446, 440, 436, 430, 424, 420, 418, 420, 424, 428, 432, 436, 440], 30, 3, OCHRE)
furrows(field, 1, 33, '#d6a044', 31, w=4)

# 太陽能板：三片
with small(800, 478, 478 * K):
    for k in range(3):
        x, y = 800 + k * 82, 478
        shape([(x + 14, y), (x + 76, y), (x + 62, y + 34), (x, y + 34)], '#2f5560', k, .8)
        line((x + 8, y + 17), (x + 69, y + 17), 2, '#a9c0b4', k)
# ── 電用到哪裡去 ──
# 資料中心：一個白盒子、一排亮燈的機櫃、一行字
base = 446
LET = {'A': [[(0, 0), (.5, 1)], [(1, 0), (.5, 1)], [(.2, .34), (.8, .34)]],
       'D': [[(0, 0), (0, 1)], [(0, 1), (.6, .95), (1, .5), (.6, .05), (0, 0)]], 'T': [[(0, 1), (1, 1)], [(.5, 0), (.5, 1)]],
       'C': [[(1, .85), (.5, 1), (0, .5), (.5, 0), (1, .15)]], 'E': [[(0, 0), (0, 1)], [(0, 1), (.9, 1)], [(0, .52), (.75, .52)], [(0, 0), (.9, 0)]],
       'N': [[(0, 0), (0, 1)], [(0, 1), (1, 0)], [(1, 0), (1, 1)]], 'R': [[(0, 0), (0, 1)], [(0, 1), (.9, .95), (.9, .55), (0, .48)], [(.4, .48), (1, 0)]]}


def word(t, x, y, w, h, gap, sw, color):
    for i, ch in enumerate(t):
        if ch == ' ':
            x += w * .7
            continue
        for k, seg in enumerate(LET[ch]):
            q = [(x + a * w, y - b * h) for a, b in seg]
            if len(q) == 2:
                q.insert(1, ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2))
            o.append(P(cut(q, sw * .85, sw, i + k), color))
        x += w + gap


hx, hw = 1058, 148
with small(hx, base, base * K):
    chub(hx, base - 84, hw, 86, PAPER, 11, .08)
    word('DATA CENTER', hx + 9, base - 61, 9.2, 12.5, 3.4, 2.7, INK)
    for k in range(3):
        x = hx + 17 + k * 42
        box(x, base - 51, 30, 42, '#2f4a50', 130 + k, .5)
        for d in range(2):
            line((x + 7, base - 38 + d * 16), (x + 23, base - 38 + d * 16), 4, ['#f0b93f', '#9fd0c0'][d], k + d)
# 工廠：鋸齒屋頂
fx, fy = 1232, 432
with small(fx, fy, fy * K):
    box(fx + 66, fy - 106, 15, 50, BARK, 14)
    shape([(fx, fy), (fx, fy - 50), (fx + 42, fy - 76), (fx + 42, fy - 50), (fx + 84, fy - 76), (fx + 84, fy)], CLAY, 12)
    for k in range(2):
        box(fx + 11 + k * 40, fy - 34, 23, 17, WHEAT, 30 + k, .7)
# 人家，窗戶亮著
def house(x, y, w, h, wall, roof, seed):
    box(x, y - h, w, h, wall, seed)
    shape([(x - 12, y - h + 2), (x + w * .5, y - h - w * .46), (x + w + 12, y - h + 2)], roof, seed + 1)
    box(x + w * .14, y - h * .74, w * .26, h * .34, '#f0b93f', seed + 2, .6)
    box(x + w * .58, y - h * .66, w * .26, h * .66, BARK, seed + 3, .6)

# ── 前景：一條斜路，從畫面中間底部往左邊遠去，兩側種不同的行道樹 ──
ridge([460, 470, 487, 510, 534, 554, 560, 553, 546, 540, 535, 531, 528], 40, 1, '#5d6b34')
UP = [(-40, 474), (150, 491), (340, 520), (520, 560), (680, 608), (790, 662)]      # 路的遠側邊
LOW = [(-40, 499), (100, 522), (235, 557), (350, 601), (420, 634), (470, 662)]     # 路的近側邊
UP, LOW = [[(x, y * K) for x, y in q] for q in (UP, LOW)]


def tree_h(y):   # 越靠近畫面下方越近、越高
    return (60 + (y / K - 474) * .5) * K


# 兩側的樹左右錯開，樹冠不要疊在一起
for i, (kind, x) in enumerate((('樟樹', 60), ('欒樹', 226), ('小葉欖仁', 402), ('榕樹', 610))):
    y = at(UP, x)
    tree(kind, x, y - 5, tree_h(y), 400 + i * 10)
o.append(P(smooth(UP, closed=False) + 'L' + smooth(LOW[::-1], closed=False)[1:] + 'Z', '#6e6353'))
o.append(P(cut(UP, 2, 5, 1, .3), PAPER))
o.append(P(cut(LOW, 2, 5, 2, .3), PAPER))
MIDL = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(UP, LOW)]
x = -20
while x < 600:
    L_ = 26 + (x + 40) * .055
    line((x, at(MIDL, x)), (x + L_, at(MIDL, x + L_)), 2.6 + (x + 40) * .006, WHEAT, x)
    x += L_ * 1.9
tree('鳳凰木', 84, 600 * K, 92 * K, 600)
tree('楓香', 236, 628 * K, 100 * K, 610)

# 路邊的人家（近景），窗戶亮著
with small(1366, 608, 608 * K):
    house(1366, 608, 104, 74, PAPER, '#7d3a22', 40)
# 聖誕樹：三層、一串燈、頂上一顆星
tx, ty = 1304, 612
with small(tx, ty, ty * K):
    box(tx - 7, ty - 18, 14, 20, BARK, 60)
    for k, (b, w, t) in enumerate(((14, 48, 66), (48, 38, 98), (80, 27, 128))):
        shape([(tx - w, ty - b), (tx, ty - t), (tx + w, ty - b), (tx, ty - b + 7)], ['#274a33', '#2f573c', '#274a33'][k], 61 + k)
    for k, (b, w) in enumerate(((27, 34), (60, 25))):
        q = [(tx - w + 2 * w * t / 4, ty - b - 7 * (t / 4) + 7 * math.sin(math.pi * t / 4)) for t in range(5)]
        o.append(P(cut(q, 1.6, 2, 64 + k, 0), '#e9d9ae'))
        for t, (a, b_) in enumerate(q):
            o.append(P(blob(a, b_ + 2, 4.6, 4.6, t, .04, 8), ['#f0b93f', '#d8482f', '#fbf3e0', '#7fb8c4'][(t + k) % 4]))
    q = [(tx + (13 if i % 2 == 0 else 5.5) * math.cos(math.radians(-90 + i * 36)), ty - 134 + (13 if i % 2 == 0 else 5.5) * math.sin(math.radians(-90 + i * 36))) for i in range(10)]
    o.append(f'<path d="M{"L".join("%.1f %.1f" % c for c in q)}Z" fill="#f0b93f" stroke="#f0b93f" stroke-width="3" stroke-linejoin="round"/>')
out = os.path.join(HERE, '..', 'public', 'img', 'land.svg')
open(out, 'w', encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">{"".join(o)}</svg>\n')
print(os.path.getsize(out), 'bytes')
