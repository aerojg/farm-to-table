# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
# 심기 그림을 같은 기준으로 그린다: ① 심는 모습 ② 골(두둑) 단면 ③ 밭 조감도 ④ 작물별 그림
# 실행: python tools/build_drawings.py   (assets/drawings/ 에 SVG를 만든다)
import io

SOIL, SOIL_D, SOIL_L, LEAF, LEAF_D, STEM, INK = "#A87547", "#6B4426", "#C09263", "#639922", "#3B6D11", "#EAF3D8", "#2C2C2C"

def text(x, y, s, cls="", fill=None, anchor=None):
    st = (["text-anchor:%s" % anchor] if anchor else []) + (["fill:%s" % fill] if fill else [])
    a = (' class="%s"' % cls if cls else "") + (' style="%s"' % ";".join(st) if st else "")
    return '<text x="%g" y="%g"%s>%s</text>' % (x, y, a, s)

def poly(pts, fill, stroke="none", sw=2):
    return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%g"/>' % (" ".join("%g,%g" % p for p in pts), fill, stroke, sw)

def line(x1, y1, x2, y2, color=INK, sw=2.5, dash=None):
    return '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="round"%s/>' % (
        x1, y1, x2, y2, color, sw, ' stroke-dasharray="%s"' % dash if dash else "")

def dim(x1, y1, x2, y2, color=INK):
    # 양끝에 짧은 막대가 있는 치수선
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    px, py = -dy / n * 7, dx / n * 7
    return line(x1, y1, x2, y2, color) + line(x1 - px, y1 - py, x1 + px, y1 + py, color) + line(x2 - px, y2 - py, x2 + px, y2 + py, color)

def scallion(x, y, h, lean=0, white=0.4):
    # 대파 한 포기: (x, y)는 뿌리 자리. 아래는 흰 대, 위는 잎
    mx, my = x + lean * white, y - h * white
    tx = x + lean
    out = "".join(line(x, y, x + d, y + 11, "#B89B6A", 1.6) for d in (-7, -2, 3, 8))
    out += line(x, y, mx, my, "#8A8F6A", 9) + line(x, y, mx, my, "#FBFBF2", 6.5)
    for d, k in ((-13, 0.86), (1, 1.0), (15, 0.8)):
        out += '<path d="M%g %g Q %g %g %g %g" fill="none" stroke="%s" stroke-width="5.5" stroke-linecap="round"/>' % (
            mx, my, mx + d * 0.25, my - h * (1 - white) * 0.6, tx + d, y - h * k, LEAF)
    return out

def save(name, h, title, desc, body):
    svg = ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Copyright (c) 2026 aerojg. All rights reserved. See LICENSE. -->\n'
           '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 %d" role="img">\n' % h +
           '<style>text{font-family:"Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;text-anchor:middle;font-size:17px;fill:#2C2C2C}'
           '.h{font-size:20px;font-weight:700;fill:#27500A}.n{font-size:19px;font-weight:700}.s{font-size:15px}</style>\n'
           '<title>%s</title><desc>%s</desc>\n<rect width="360" height="%d" rx="14" fill="#F4F9EC"/>\n' % (title, desc, h) +
           "\n".join(body) + "\n</svg>\n")
    io.open("assets/drawings/%s.svg" % name, "w", encoding="utf-8", newline="\n").write(svg)

def rule(y):
    return line(24, y, 336, y, "#C9DBAE", 2)

def green_onion():
    b = []
    # ① 심는 모습
    b += [text(180, 32, "① 모종 심는 모습 (옆에서 본 단면)", "h")]
    g = 196  # 땅 높이
    b += [poly([(24, g), (110, g), (160, 280), (222, 280), (264, g), (336, g), (336, 312), (24, 312)], SOIL, SOIL_D)]
    b += [scallion(154, 266, 172, -12)]
    b += [poly([(146, 257), (168, 262), (216, 266), (222, 280), (160, 280)], SOIL_L)]   # 뿌리를 덮은 흙
    b += [dim(196, 265, 196, 280, "#FFFFFF")]
    b += [text(75, 122, "골 한쪽 벽에"), text(75, 144, "똑바로 세웁니다"), line(92, 154, 140, 190, INK, 1.5)]
    b += [text(284, 150, "흙 덮기", "s"), text(284, 174, "1~3cm", "n"), line(262, 180, 214, 262, INK, 1.5)]
    b += [text(180, 302, "너무 깊게 묻지 않습니다", "s", "#FFFFFF")]
    b += [rule(330)]
    # ② 골과 이랑 단면
    b += [text(180, 362, "② 골과 이랑 (단면)", "h")]
    g = 410
    b += [poly([(24, g), (60, g), (90, 462), (112, 462), (142, g), (218, g), (248, 462), (270, 462), (300, g), (336, g), (336, 496), (24, 496)], SOIL, SOIL_D)]
    b += [scallion(94, 456, 72, -4), scallion(252, 456, 72, -4)]
    b += [line(142, g, 156, g, INK, 1.5, "4 4"), dim(147, g, 147, 462, "#FFFFFF")]
    b += [line(112, 462, 154, 462, "#FFFFFF", 1.5, "4 4")]
    b += [text(194, 440, "골 깊이", "s", "#FFFFFF", None), text(194, 464, "15cm쯤", "n", "#FFFFFF")]
    b += [dim(101, 512, 259, 512), line(101, 468, 101, 506, INK, 1, "3 4"), line(259, 468, 259, 506, INK, 1, "3 4")]
    b += [text(180, 540, "이랑 간격 75~85cm", "n"), text(180, 562, "(골 가운데에서 다음 골 가운데까지)", "s")]
    b += [text(180, 586, "골 깊이는 일반 정보 · 확인 필요", "s", "#8A3A12")]
    b += [rule(604)]
    # ③ 밭 조감도 (비스듬히 내려다봄)
    b += [text(180, 636, "③ 밭 전체 (비스듬히 본 모습)", "h")]
    top, bot = 668, 880
    b += [poly([(78, top), (282, top), (342, bot), (18, bot)], SOIL_L, SOIL_D)]
    def px(u, y):  # u: 0~1 가로, y: 화면 높이
        t = (y - top) / (bot - top)
        left = 78 + (18 - 78) * t
        right = 282 + (342 - 282) * t
        return left + (right - left) * u
    for u in (0.2, 0.5, 0.8):
        w = 0.055
        b += [poly([(px(u - w, top), top), (px(u + w, top), top), (px(u + w, bot), bot), (px(u - w, bot), bot)], SOIL_D)]
    for u in (0.2, 0.5, 0.8):
        for i, y in enumerate((716, 746, 780, 818, 860)):
            x, h = px(u, y), 30 + i * 5
            b += [scallion(x - 5, y, h, -5), scallion(x + 5, y, h * 0.92, 4)]
    y = 892
    b += [dim(px(0.2, bot), y, px(0.5, bot), y), text(120, 920, "이랑 75~85cm", "n")]
    b += [dim(px(0.8, 818) + 26, 818, px(0.8, 860) + 28, 860), text(266, 920, "포기 7~12cm", "n")]
    b += [text(180, 946, "한 곳에 2~3포기씩 (1포기씩이 가장 좋습니다)", "s")]
    b += [rule(964)]
    # ④ 북주기
    b += [text(180, 996, "④ 자라면 흙 북돋우기", "h")]
    g = 1100
    for i, (cx, label) in enumerate(((66, "심은 때"), (180, "30~40일 뒤"), (294, "더 자란 때"))):
        h = (68, 88, 108)[i]
        base = 1134
        b += [poly([(cx - 52, g), (cx - 30, g), (cx - 12, base + 6), (cx + 12, base + 6), (cx + 30, g), (cx + 52, g), (cx + 52, 1160), (cx - 52, 1160)], SOIL, SOIL_D)]
        b += [scallion(cx, base, h, 0, (0.3, 0.42, 0.55)[i])]
        if i == 0:
            b += [poly([(cx - 12, base - 4), (cx + 12, base - 4), (cx + 12, base + 6), (cx - 12, base + 6)], SOIL_L)]
        else:
            fill = g - (0, 2, 22)[i]
            b += [poly([(cx - 30, g), (cx - 10, fill), (cx + 10, fill), (cx + 30, g), (cx + 12, base + 6), (cx - 12, base + 6)], SOIL_L, SOIL_D, 1.5)]
        b += [text(cx, 1184, label, "s")]
    b += [text(180, 1210, "묻힌 만큼 흰 대가 길어집니다", "n")]
    b += [text(180, 1232, "마지막 북주기는 수확 30~40일 전까지", "s")]
    b += [text(180, 1262, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-green-onion", 1280, "대파 심기", "대파 모종 심는 단면, 골과 이랑 간격, 밭을 비스듬히 본 모습, 북주기.", b)

# ---------- 잎·뿌리·콩 작물 공통 틀 ----------
def plant(x, y, k, kind):
    # (x, y)는 땅 높이, k는 크기 배율
    if kind == "carrot":
        o = poly([(x - 6 * k, y), (x + 6 * k, y), (x, y + 24 * k)], "#E8791F")
        return o + "".join('<path d="M%g %g Q %g %g %g %g" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (
            x, y, x + d * .3 * k, y - 22 * k, x + d * k, y - 34 * k, LEAF, 3.5 * k) for d in (-16, -5, 6, 17))
    if kind == "chive":
        return "".join(line(x + i * 2 * k, y, x + i * 5 * k, y - (34 - abs(i) * 4) * k, LEAF, 3.2 * k) for i in (-3, -2, -1, 0, 1, 2, 3))
    if kind == "pea":
        o = line(x, y, x, y - 34 * k, LEAF_D, 3.5 * k)
        for d, h in ((-1, 12), (1, 18), (-1, 26), (1, 31)):
            o += '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s"/>' % (x + d * 9 * k, y - h * k, 9 * k, 5.5 * k, LEAF)
        return o
    base, top_only = kind.replace("-top", ""), kind.endswith("-top")
    if base in ("garlic", "onion", "scallion-set"):
        col, edge = {"garlic": ("#F3E3B5", "#8A6A3A"), "onion": ("#EFD9A0", "#9A6A24"), "scallion-set": ("#D9A88A", "#7A4326")}[base]
        o = "".join('<path d="M%g %g Q %g %g %g %g" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (
            x, y - 4 * k, x + d * .2 * k, y - 26 * k, x + d * k, y - (42 - abs(d) * .5) * k, LEAF, 3.2 * k) for d in (-13, -4, 5, 14))
        dy = 2 if base == "onion" else 8  # 마늘·쪽파는 흙 속에 있다
        return o if top_only else o + line(x, y, x, y + dy * k, LEAF, 3 * k) + '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="%s" stroke-width="1.2"/>' % (x, y + dy * k, 6.5 * k, 7 * k, col, edge)
    if kind == "potato":
        o = line(x, y, x, y - 30 * k, LEAF_D, 3 * k)
        for dx, h in ((-10, 14), (10, 18), (-9, 28), (9, 30), (0, 36)):
            o += '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="#27500A" stroke-width="0.8"/>' % (x + dx * k, y - h * k, 9 * k, 6.5 * k, LEAF)
        return o
    if kind.replace("-top", "") == "radish":
        o = "".join('<g transform="rotate(%g %g %g)"><ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="#27500A" stroke-width="0.8"/></g>' % (
            deg, x, y, x, y - 18 * k, 5.5 * k, 18 * k, LEAF) for deg in (-52, -22, 6, 34, 58))
        return o if kind.endswith("-top") else o + poly([(x - 7 * k, y - 3 * k), (x + 7 * k, y - 3 * k), (x + 3 * k, y + 22 * k), (x, y + 28 * k), (x - 3 * k, y + 22 * k)], "#F7F7EE", "#7C8C5A", 1)
    if kind.replace("-top", "") in FIELD:
        return field_crop(x, y, k, kind.replace("-top", ""))
    if kind.replace("-top", "") in FRUIT:
        st = line(x, y, x, y - 46 * k, "#8A6A3A", 2.5 * k) if kind.endswith("-top") else ""
        return st + veg(x, y, k * (.85 if kind.endswith("-top") else .62), kind.replace("-top", ""))
    leaves = {"kimchi-cabbage": (15, 32, "#8DBA45", "#F4F7E6"), "mustard": (10, 36, "#4F6B2A", "#8E3B5E"),
              "lettuce": (15, 28, "#8CC63F", "#DCEFC0"), "chard": (14, 34, "#3B6D11", "#C0392B"), "chicory": (9, 34, "#639922", "#EAF3D8"),
              "crown-daisy": (7, 32, "#4F8A1C", None), "kale": (13, 36, "#2F6B4A", "#CFE3C8")}
    w, h, fill, vein = leaves[kind]
    o = ""
    for deg in (-55, 55, -26, 26, 0):
        o += '<g transform="rotate(%g %g %g)"><ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="#27500A" stroke-width="0.8"/>%s</g>' % (
            deg, x, y, x, y - h * k / 2, w * k / 2, h * k / 2, fill,
            line(x, y, x, y - h * k * .8, vein, 1.6 * k) if vein else "")
    return o

# ---------- 열매채소 모양 ----------
FRUIT = {"pepper": ("#D5352B", 3.2, 11), "tomato": ("#E2462F", 7.5, 7.5), "eggplant": ("#6B3A86", 6, 13), "cucumber": ("#2F7D32", 4.5, 17)}

def leaf(x, y, rx, ry, deg):
    return '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="#27500A" stroke-width="0.8" transform="rotate(%g %g %g)"/>' % (x, y, rx, ry, LEAF, deg, x, y)

def fruit(x, y, k, kind):
    col, rx, ry = FRUIT[kind]
    return line(x, y - ry * k - 4 * k, x, y - ry * k, LEAF_D, 2 * k) + '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s"/>' % (x, y, rx * k, ry * k, col)

def veg(x, y, k, kind, pods=False):
    o = line(x, y, x, y - 56 * k, LEAF_D, 3.5 * k)
    for dx, h, deg in ((-13, 20, 25), (13, 28, -25), (-12, 40, 25), (12, 48, -25), (0, 60, 90)):
        o += leaf(x + dx * k, y - h * k, 13 * k, 7 * k, deg)
    if pods:
        o += fruit(x - 8 * k, y - 16 * k, k, kind) + fruit(x + 9 * k, y - 26 * k, k, kind)
    return o

def stake(x, g, h):
    return line(x, g + 8, x, g - h, "#8A6A3A", 4.5)

def tie(x, y):
    return line(x - 9, y, x + 9, y, "#C0392B", 3)

def cut_mark(x, y):
    return line(x - 9, y - 9, x + 9, y + 9, "#C0392B", 3) + line(x - 9, y + 9, x + 9, y - 9, "#C0392B", 3)

# ---------- 밭작물 모양 ----------
FIELD = ("corn", "ginger", "kidney-bean", "sweet-potato", "seoritae", "sesame", "perilla", "perilla-leaf", "pumpkin", "watermelon", "oriental-melon")

def heart(x, y, r, deg=0):
    return '<path d="M%g %g c %g %g %g %g 0 %g c %g %g %g %g 0 %g Z" fill="%s" stroke="#27500A" stroke-width="0.8" transform="rotate(%g %g %g)"/>' % (
        x, y - r * .4, -r * 1.2, -r, -r * 1.3, r * .5, r * 1.3, r * 1.3, -r * .8, r * 1.2, -r * 2.3, -r * 1.3, LEAF, deg, x, y)

def blade(x, y, dx, dy, w, k):
    return '<path d="M%g %g Q %g %g %g %g" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (
        x, y, x + dx * .5 * k, y + (dy - 12) * k, x + dx * k, y + dy * k, LEAF, w * k)

def field_crop(x, y, k, kind):
    if kind == "corn":
        k *= .78
        o = line(x, y, x, y - 46 * k, LEAF_D, 4 * k)
        for dx, h, dy in ((-20, 12, -4), (21, 22, -6), (-18, 30, -10), (17, 40, -10)):
            o += blade(x, y - h * k, dx, dy, 4.5, k)
        return o + blade(x, y - 46 * k, -3, -10, 3, k)
    if kind == "ginger":
        o = ""
        for d in (-9, 1, 10):
            top = y - (40 - abs(d)) * k
            o += line(x + d * .4 * k, y, x + d * k, top, LEAF_D, 2.5 * k)
            for h, side in ((.45, -1), (.7, 1), (.95, -1)):
                o += blade(x + d * (.4 + .6 * h) * k, y - (y - top) * h, side * 11, -4, 2.8, k)
        return o
    if kind == "kidney-bean":
        o = line(x, y, x, y - 32 * k, LEAF_D, 3 * k)
        for dx, h, r in ((-11, 14, 8), (11, 20, 8), (-9, 31, 8), (9, 36, 8)):
            o += heart(x + dx * k, y - h * k, r * k, dx * 2)
        return o
    if kind == "seoritae":
        o = line(x, y, x, y - 34 * k, LEAF_D, 3 * k)
        for dx, h in ((-11, 14), (11, 21), (-10, 30), (10, 35), (0, 42)):
            o += leaf(x + dx * k, y - h * k, 9 * k, 6 * k, dx * 2)
        return o
    if kind == "sesame":
        o = line(x, y, x, y - 46 * k, LEAF_D, 3 * k)
        for dx, h in ((-9, 10), (9, 16), (-9, 24), (9, 30)):
            o += leaf(x + dx * k, y - h * k, 10 * k, 3.5 * k, dx * 3)
        for dx, h in ((-4, 34), (4, 39), (0, 47)):
            o += '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="#FFFFFF" stroke="#8A5A6A" stroke-width="1"/>' % (x + dx * k, y - h * k, 3.2 * k, 4.5 * k)
        return o
    if kind.startswith("perilla"):
        o = line(x, y, x, y - 30 * k, LEAF_D, 3 * k)
        for dx, h, r in ((-12, 11, 9), (12, 17, 9), (-10, 28, 8), (10, 33, 8)):
            o += heart(x + dx * k, y - h * k, r * k, 180 + dx * 3)
        return o
    if kind in ("pumpkin", "watermelon", "oriental-melon"):
        o = line(x, y, x, y - 24 * k, LEAF_D, 3 * k)
        for dx, h, r in ((-12, 10, 9), (12, 14, 9), (-7, 25, 8), (8, 28, 8)):
            o += heart(x + dx * k, y - h * k, r * k, dx * 3)
        return o
    o = ""  # 고구마: 땅에 붙어 뻗는 덩굴
    for dx, h, r in ((-15, 6, 7.5), (15, 7, 7.5), (-6, 15, 8), (8, 18, 7.5), (0, 8, 7)):
        o += line(x, y, x + dx * k, y - h * k, "#8A5A6A", 1.6 * k) + heart(x + dx * k, y - h * k, r * k, dx * 2)
    return o

def rootball(x, g, k=1.0):
    # 모종 뿌리흙. 윗면이 땅 높이 g와 같다
    return poly([(x - 26 * k, g), (x + 26 * k, g), (x + 17 * k, g + 44 * k), (x - 17 * k, g + 44 * k)], SOIL_D, "#3E2614", 1.5)

def seedling_panel(b, y, kind, leaf_note):
    b += [text(180, y + 30, "① 모종 심는 모습 (옆에서 본 단면)", "h")]
    g = y + 150
    b += [poly([(24, g), (336, g), (336, g + 80), (24, g + 80)], SOIL, SOIL_D), rootball(180, g, 1.2), plant(180, g, 2.1, kind)]
    b += [line(40, g, 320, g, "#C0392B", 2.5, "7 5")]
    b += [text(72, g - 58, leaf_note[0], "n"), text(72, g - 34, leaf_note[1], "s")]
    b += [text(288, g - 58, "뿌리흙 윗면", "s"), text(288, g - 36, "= 밭 흙 높이", "s"), line(262, g - 26, 214, g - 1, INK, 1.5)]
    b += [text(180, g + 72, "뿌리흙을 부수지 않고 심습니다", "s", "#FFFFFF")]
    return y + 246

def seed_panel(b, y, depth, count, last):
    b += [text(180, y + 30, "① 씨 뿌리는 모습 (옆에서 본 단면)", "h")]
    g = y + 92
    d = 30
    b += [poly([(24, g), (126, g), (150, g + d), (210, g + d), (234, g), (336, g), (336, g + 80), (24, g + 80)], SOIL, SOIL_D)]
    b += [poly([(126, g), (234, g), (210, g + d), (150, g + d)], SOIL_L)]
    for i in range(count[0]):
        x = 180 + (i - (count[0] - 1) / 2) * 17
        b += ['<ellipse cx="%g" cy="%g" rx="6" ry="5" fill="#F3E2B3" stroke="#6B4426" stroke-width="1.5"/>' % (x, g + d - 6)]
    b += [dim(254, g, 254, g + d, "#FFFFFF"), text(76, g - 14, count[1], "n"), line(108, g - 6, 164, g + 16, INK, 1.5)]
    b += [text(290, g - 34, "흙 덮기", "s"), text(290, g - 10, depth, "n")]
    b += [text(180, g + 64, last, "s", "#FFFFFF")]
    return y + 188

def bed_panel(b, y, kind, across, spacing_note, width_text, height_text, furrow_text, note, label_dy=26):
    b += [rule(y), text(180, y + 32, "② 두둑과 고랑 (단면)", "h")]
    g = y + 152
    low = g + 44
    b += [poly([(24, low), (44, low), (64, g), (296, g), (316, low), (336, low), (336, low + 36), (24, low + 36)], SOIL, SOIL_D)]
    for i in range(across):
        x = 64 + 232 * (i + .5) / across
        b += [plant(x, g, 1.25, kind)]
    b += [dim(64, y + 76, 296, y + 76), text(180, y + 64, width_text, "n")]
    b += [dim(46, g, 46, low), dim(316, low - 12, 336, low - 12)]
    b += [text(180, g + label_dy, spacing_note, "s", "#FFFFFF")]
    b += [text(24, low + 62, height_text, "s", None, "start"), text(336, low + 62, furrow_text, "s", None, "end")]
    if note:
        b += [text(180, low + 86, note, "s", "#8A3A12")]
    return low + 100

def field_panel(b, y, kind, rows, row_text, gap_text):
    b += [rule(y), text(180, y + 32, "③ 밭 전체 (비스듬히 본 모습)", "h")]
    top, bot = y + 62, y + 262
    b += [poly([(72, top), (288, top), (344, bot), (16, bot)], SOIL_L, SOIL_D)]
    def px(u, yy):
        t = (yy - top) / (bot - top)
        left, right = 72 - 56 * t, 288 + 56 * t
        return left + (right - left) * u
    us = [(i + .5) / rows for i in range(rows)]
    ys = [top + 36 + v for v in (0, 40, 86, 138)]
    for u in us:
        b += [poly([(px(u - .025, top), top), (px(u + .025, top), top), (px(u + .025, bot), bot), (px(u - .025, bot), bot)], SOIL)]
    for i, yy in enumerate(ys):
        for u in us:
            b += [plant(px(u, yy), yy, .78 + i * .12, kind)]
    if not row_text.startswith("한 "):
        b += [dim(px(us[0], bot), bot + 14, px(us[1], bot), bot + 14)]
    mx = (px(us[-1], ys[2]) + px(1, ys[2])) / 2 + 6
    b += [dim(mx - 4, ys[2], mx + 4, ys[3])]
    b += [text(100, bot + 44, row_text, "n"), text(266, bot + 44, gap_text, "n")]
    return bot + 60

def steps_panel(b, y, kind, title, steps, notes):
    # ④ 작물별 그림: 2~3칸
    b += [rule(y), text(180, y + 32, title, "h")]
    g = y + 130
    w = 312 / len(steps)
    for i, (label, draw) in enumerate(steps):
        cx = 24 + w * (i + .5)
        b += [poly([(cx - w / 2 + 4, g), (cx + w / 2 - 4, g), (cx + w / 2 - 4, g + 30), (cx - w / 2 + 4, g + 30)], SOIL, SOIL_D)]
        b += [draw(cx, g), text(cx, g + 54, label, "s")]
    yy = g + 80
    for n in notes:
        b += [text(180, yy, n, "s")]
        yy += 22
    return yy

def pick_leaf(kind):
    def f(cx, g):
        return (plant(cx, g, 1.7, kind) + '<path d="M%g %g q 26 -4 30 22" fill="none" stroke="#C0392B" stroke-width="3"/>' % (cx + 18, g - 40)
                + poly([(cx + 42, g - 22), (cx + 54, g - 22), (cx + 48, g - 10)], "#C0392B"))
    return f

def only(kind, k):
    return lambda cx, g: plant(cx, g, k, kind)

def several(kind, offsets, k):
    return lambda cx, g: "".join(plant(cx + d, g, k, kind) for d in offsets)

def cut_chive(cx, g):
    return plant(cx, g, 1.8, "chive") + line(cx - 36, g - 12, cx + 36, g - 12, "#C0392B", 3, "7 5")

def stubble(cx, g):
    return "".join(line(cx + i * 4, g, cx + i * 4.6, g - 11, LEAF, 4) for i in (-3, -2, -1, 0, 1, 2, 3))

def pea_stake(cx, g):
    o = "".join(line(cx + d, g, cx + d, g - 84, "#8A6A3A", 4) for d in (-40, 40))
    o += "".join(line(cx - 40, g - h, cx + 40, g - h, "#9AA5A0", 1.5) for h in (20, 40, 60, 80))
    return o + plant(cx - 14, g, 1.6, "pea") + plant(cx + 14, g, 1.9, "pea")

COMMON_BED = ("두둑 높이 20~30cm", "고랑 폭 30cm 안팎")
CROPS = {
    "chard": dict(name="근대", seed=None, leaf=("본잎", "3~4장"), across=3, width="두둑 폭 90~120cm", inbed="포기 30cm · 줄 30cm",
                  rows=3, row="줄 30cm", gap="포기 30cm",
                  extra=("④ 잎 따기", [("모종 심은 때", only("chard", .8)), ("25~30cm일 때", pick_leaf("chard"))], ["여름에는 5~7일마다 땁니다"])),
    "chicory": dict(name="치커리", seed=None, leaf=("본잎", "3~5장"), across=4, width="두둑 폭 90~120cm", inbed="포기 20cm · 줄 20cm",
                    rows=4, row="줄 20cm", gap="포기 20cm",
                    extra=("④ 잎 따기", [("심은 때", only("chicory", .8)), ("20~30일 뒤부터", pick_leaf("chicory"))], ["아래쪽 큰 잎부터 5~7일마다 땁니다"])),
    "kale": dict(name="케일", seed=None, leaf=("본잎", "4~5장"), across=2, width="두둑 폭 90~120cm", inbed="포기 40cm · 줄 40cm",
                 rows=2, row="줄 40cm", gap="포기 40cm",
                 extra=("④ 잎 따기", [("심은 때", only("kale", .8)), ("아래 잎부터", pick_leaf("kale"))], ["잎은 6~7장 이상 남깁니다"])),
    "crown-daisy": dict(name="쑥갓", seed=("살짝", (3, "골에 씨"), "3~5일이면 싹이 틉니다"), leaf=("모종", "심을 때"), across=4, width="두둑 폭 90~120cm", inbed="포기 20~25cm",
                        rows=4, row="여러 줄", gap="포기 20~25cm",
                        extra=("④ 솎기와 따기", [("솎기 전", several("crown-daisy", (-22, -8, 8, 22), .7)), ("2~3번 솎은 뒤", only("crown-daisy", 1.1)), ("따기", pick_leaf("crown-daisy"))],
                               ["본잎 5~10장, 키 10~15cm일 때 땁니다"])),
    "carrot": dict(name="당근", seed=("0.5~1cm", (4, "3~4알"), "흙을 덮고 물을 줍니다"), leaf=None, across=3, width="두둑 폭 60cm쯤 (고랑 포함 1m)", inbed="줄 20cm · 포기 8~10cm",
                   rows=3, row="줄 20cm", gap="포기 8~10cm",
                   extra=("④ 솎아서 1포기 남기기", [("솎기 전", several("carrot", (-14, 0, 14), 1.0)), ("30~40일 뒤", only("carrot", 1.4))], ["한 곳에 한 포기만 남깁니다"])),
    "chive": dict(name="부추", seed=None, leaf=("모종", "심을 때"), across=4, width="두둑 폭 90~120cm", inbed="줄 20cm · 포기 20cm",
                  rows=4, row="줄 20cm", gap="포기 20cm",
                  extra=("④ 베어 거두기", [("23~25cm일 때", only("chive", 1.8)), ("3~4cm 남기고", cut_chive), ("벤 뒤", stubble)],
                         ["다음부터는 벤 자리 1~1.5cm 위를 벱니다"])),
    "pea": dict(name="완두콩", seed=("3~4cm", (4, "2~4알"), "싹이 나면 2포기만 남깁니다"), leaf=None, across=2, width="이랑 80~90cm에 두 줄", inbed="포기 15~20cm",
                rows=2, row="두 줄", gap="포기 15~20cm",
                extra=("④ 지주와 그물망 세우기", [("2m 지주 + 그물망", pea_stake)], ["덩굴이 그물을 타고 올라갑니다"])),
}

def build(cid):
    c = CROPS[cid]
    b = []
    y = 0
    if c["seed"]:
        y = seed_panel(b, y, *c["seed"])
    if c["leaf"]:
        if y:
            b += [rule(y)]
            title_at = len(b)
        y2 = seedling_panel(b, y, cid, c["leaf"])
        if y:
            b[title_at] = b[title_at].replace("① 모종", "① 모종으로 시작할 때: 모종")
            b[title_at] = b[title_at].replace("① 모종으로 시작할 때: 모종 심는 모습 (옆에서 본 단면)", "① 모종으로 시작할 때 (단면)")
        y = y2
    height = COMMON_BED[0] if cid != "carrot" else "두둑은 높게 (20~30cm)"
    y = bed_panel(b, y, cid, c["across"], c["inbed"], c["width"], height, COMMON_BED[1], None)
    y = field_panel(b, y, cid, c["rows"], c["row"], c["gap"])
    y = steps_panel(b, y, cid, *c["extra"])
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-" + cid, int(y + 28), c["name"] + " 심기", c["name"] + " 심는 단면, 두둑과 고랑, 밭을 비스듬히 본 모습, " + c["extra"][0][2:] + ".", b)

# ---------- 비늘줄기 작물(마늘·양파·쪽파) ----------
def clove(x, y, k=1.0):
    # 뾰족한 쪽이 위. (x, y)는 마늘쪽 아래 끝
    return ('<path d="M%g %g C %g %g %g %g %g %g C %g %g %g %g %g %g Z" fill="#F3E3B5" stroke="#6B4426" stroke-width="2"/>' % (
        x, y - 46 * k, x + 22 * k, y - 26 * k, x + 19 * k, y, x, y, x - 19 * k, y, x - 22 * k, y - 26 * k, x, y - 46 * k))

def garlic_top(b):
    b += [text(180, 32, "① 씨마늘 심는 모습 (옆에서 본 단면)", "h")]
    g = 100
    b += [poly([(24, g), (130, g), (154, g + 78), (206, g + 78), (230, g), (336, g), (336, g + 120), (24, g + 120)], SOIL, SOIL_D),
          poly([(130, g), (230, g), (206, g + 78), (154, g + 78)], SOIL_L), clove(180, g + 76, 1.2)]
    b += [dim(252, g, 252, g + 78, "#FFFFFF"), line(214, g + 78, 260, g + 78, "#FFFFFF", 1.5, "4 4")]
    b += [text(296, g + 34, "골 깊이", "s", "#FFFFFF"), text(296, g + 60, "6~7cm", "n", "#FFFFFF")]
    b += [text(78, g - 34, "뾰족한 쪽이", "n"), text(78, g - 10, "위로", "n"), line(104, g - 6, 172, g + 26, INK, 1.5)]
    b += [text(180, g + 106, "병 없고 단단한 쪽을 씁니다", "s", "#FFFFFF")]
    return g + 136

def onion_top(b):
    b += [text(180, 32, "① 모종 심는 모습 (옆에서 본 단면)", "h")]
    g = 182
    b += [poly([(24, g), (336, g), (336, g + 90), (24, g + 90)], SOIL, SOIL_D)]
    b += ["".join('<path d="M%g %g Q %g %g %g %g" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"/>' % (
        180, g - 6, 180 + d * .2, g - 70, 180 + d, g - 118 + abs(d), LEAF) for d in (-34, -12, 14, 36))]
    b += [line(180, g + 40, 180, g - 8, "#6B4426", 16), line(180, g + 39, 180, g - 8, "#EAF3D8", 12)]
    b += ["".join(line(180, g + 40, 180 + d, g + 62, "#EFE3C0", 1.8) for d in (-14, -5, 5, 14))]
    b += [dim(214, g, 214, g + 40, "#FFFFFF"), text(266, g + 18, "심는 깊이", "s", "#FFFFFF"), text(266, g + 44, "3cm쯤", "n", "#FFFFFF")]
    b += [text(78, g - 104, "잎 4장쯤,", "n"), text(78, g - 80, "밑동 6~7.5mm", "s"), text(78, g - 30, "곧게 세워", "s")]
    b += [text(180, g + 80, "심은 뒤 물을 줍니다", "s", "#FFFFFF")]
    return g + 106

def scallion_top(b):
    b += [text(180, 32, "① 씨쪽파 심는 모습 (옆에서 본 단면)", "h")]
    g = 100
    b += [poly([(24, g), (120, g), (148, g + 80), (212, g + 80), (240, g), (336, g), (336, g + 122), (24, g + 122)], SOIL, SOIL_D),
          poly([(120, g), (240, g), (212, g + 80), (148, g + 80)], SOIL_L)]
    for dx in (-17, 17):
        x = 180 + dx
        b += ['<path d="M%g %g C %g %g %g %g %g %g C %g %g %g %g %g %g Z" fill="#D9A88A" stroke="#6B4426" stroke-width="2"/>' % (
            x, g + 24, x + 8, g + 40, x + 22, g + 74, x, g + 76, x - 22, g + 74, x - 8, g + 40, x, g + 24)]
    b += [dim(258, g, 258, g + 24, "#FFFFFF"), line(200, g + 24, 266, g + 24, "#FFFFFF", 1.5, "4 4")]
    b += [text(298, g - 34, "윗부분 흙", "s"), text(298, g - 10, "2.5cm쯤", "n")]
    b += [text(78, g - 34, "한 곳에", "n"), text(78, g - 10, "2~3개씩", "n"), line(104, g - 6, 162, g + 34, INK, 1.5)]
    b += [text(180, g + 108, "넘어지지 않게 심습니다", "s", "#FFFFFF")]
    return g + 138

def straw(kind):
    def f(cx, g):
        o = plant(cx, g, .9, kind)
        for i in range(-4, 5):
            o += line(cx + i * 9 - 8, g - 2 - (i % 2) * 5, cx + i * 9 + 10, g - 9 + (i % 3) * 3, "#E3C56B", 3.5)
        return o
    return f

def pull_scape(cx, g):
    return (plant(cx - 8, g, 1.6, "garlic") + '<path d="M%g %g Q %g %g %g %g" fill="none" stroke="#3B6D11" stroke-width="5" stroke-linecap="round"/>' % (cx - 8, g - 8, cx - 4, g - 70, cx + 26, g - 76)
            + line(cx + 36, g - 56, cx + 36, g - 90, "#C0392B", 3) + poly([(cx + 29, g - 86), (cx + 43, g - 86), (cx + 36, g - 100)], "#C0392B"))

def bulb_big(kind, k):
    def f(cx, g):
        return plant(cx, g, k, kind) + '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="%s" stroke="#7A5A22" stroke-width="1.5"/>' % (
            cx, g + 4, 16, 13, "#EFD9A0")
    return f

def hill(cx, g):
    return (plant(cx, g - 6, 1.6, "scallion-set") + poly([(cx - 30, g), (cx - 11, g - 20), (cx + 11, g - 20), (cx + 30, g)], SOIL_L, SOIL_D, 1.5))

BULBS = {
    "garlic": dict(name="마늘", top=garlic_top, kind="garlic", across=5, inbed="줄 15~20cm · 포기 10~12cm", rows=5, row="줄 15~20cm", gap="포기 10~12cm",
                   extra=("④ 겨울나기와 마늘종", [("11월 짚·비닐", straw("garlic")), ("봄에 자람", only("garlic", 1.5)), ("마늘종 뽑기", pull_scape)],
                          ["웃거름은 봄에 두 번 줍니다"])),
    "onion": dict(name="양파", top=onion_top, kind="onion", across=5, inbed="줄 15~20cm · 포기 10~15cm", rows=5, row="줄 15~20cm", gap="포기 10~15cm",
                  extra=("④ 겨울나기와 알 키우기", [("겨울 짚·비닐", straw("onion")), ("봄에 자람", only("onion", 1.5)), ("4~5월 알 굵기", bulb_big("onion", 1.6))],
                         ["알이 굵어질 때 7~10일마다 물을 줍니다"])),
    "scallion": dict(name="쪽파", top=scallion_top, kind="scallion-set", across=5, inbed="15×15cm ~ 20×10cm", rows=5, row="줄 15~20cm", gap="포기 10~15cm",
                     extra=("④ 자라면 흙 북돋우기", [("심은 때", only("scallion-set", .7)), ("자람", only("scallion-set", 1.4)), ("흙 덮어 주기", hill)],
                            ["흰 부분이 길어집니다"])),
}

def build_bulb(cid):
    c = BULBS[cid]
    b = []
    y = c["top"](b)
    y = bed_panel(b, y, c["kind"], c["across"], c["inbed"], "두둑 폭 90~120cm", COMMON_BED[0], COMMON_BED[1], "두둑 치수는 텃밭 공통 기준입니다", 39)
    y = field_panel(b, y, c["kind"] + "-top", c["rows"], c["row"], c["gap"])
    y = steps_panel(b, y, c["kind"], *c["extra"])
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-" + cid, int(y + 28), c["name"] + " 심기", c["name"] + " 심는 단면, 두둑과 고랑, 밭을 비스듬히 본 모습, " + c["extra"][0][2:] + ".", b)

# ---------- 감자 ----------
def build_potato():
    b = [text(180, 32, "① 씨감자 자르기와 심기", "h")]
    b += ['<ellipse cx="88" cy="98" rx="54" ry="42" fill="#D9B77E" stroke="#8A6A3A" stroke-width="2"/>', line(88, 46, 88, 150, INK, 3, "7 5")]
    b += ['<circle cx="%g" cy="%g" r="4" fill="#6B4426"/>' % p for p in ((60, 86), (68, 116), (110, 80), (118, 110))]
    b += [text(250, 82, "30~50g", "n"), text(250, 110, "눈 2개 이상"), text(250, 136, "칼은 끓는 물 소독", "s")]
    g = 184
    b += [poly([(24, g), (336, g), (336, g + 140), (24, g + 140)], SOIL, SOIL_D)]
    b += ['<path d="M%g %g h 64 a 32 26 0 0 0 -64 0 Z" fill="#E9CE97" stroke="#5A3D1C" stroke-width="2"/>' % (86, g + 104)]
    b += ['<circle cx="%g" cy="%g" r="4" fill="#639922"/>' % p for p in ((106, g + 84), (132, g + 82))]
    b += [dim(178, g, 178, g + 79, "#FFFFFF"), line(126, g + 78, 186, g + 78, "#FFFFFF", 1.5, "4 4")]
    b += [text(250, g + 34, "흙 덮기", "s", "#FFFFFF"), text(250, g + 62, "8~12cm", "n", "#FFFFFF"), text(118, g + 128, "자른 면은 아래로", "s", "#FFFFFF")]
    y = g + 156
    # ② 두둑
    b += [rule(y), text(180, y + 32, "② 두둑과 고랑 (단면)", "h")]
    g = y + 108
    low = g + 56
    b += [poly([(14, low), (38, g), (150, g), (174, low), (186, low), (210, g), (322, g), (346, low), (346, low + 30), (14, low + 30)], SOIL, SOIL_D)]
    for cx in (94, 266):
        b += ['<ellipse cx="%g" cy="%g" rx="15" ry="11" fill="#D9B77E" stroke="#5A3D1C" stroke-width="2"/>' % (cx, g + 36), plant(cx, g, 1.0, "potato")]
    b += [text(180, g - 16, "고랑"), line(180, g - 8, 180, low - 6, INK, 1.5)]
    b += [dim(94, low + 46, 266, low + 46), line(94, g + 50, 94, low + 40, INK, 1, "3 4"), line(266, g + 50, 266, low + 40, INK, 1, "3 4")]
    b += [text(180, low + 74, "이랑 간격 70~80cm (한 줄 심기)", "n"), text(180, low + 96, "(두둑 가운데에서 다음 두둑 가운데까지)", "s")]
    y = low + 112
    y = field_panel(b, y, "potato", 3, "이랑 70~80cm", "감자 20~25cm")
    y = steps_panel(b, y, "potato", "④ 흙 북돋우기", [("심은 때", lambda cx, g: '<ellipse cx="%g" cy="%g" rx="13" ry="10" fill="#E9CE97" stroke="#5A3D1C" stroke-width="1.5"/>' % (cx, g + 17)),
                    ("싹 10cm", lambda cx, g: hill_potato(cx, g, 1.0, 12)), ("10~15일 뒤", lambda cx, g: hill_potato(cx, g, 1.5, 24))],
                    ["비닐을 덮지 않았을 때 합니다"])
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-potato", int(y + 28), "감자 심기", "씨감자 자르기와 심는 단면, 두둑과 고랑, 밭을 비스듬히 본 모습, 흙 북돋우기.", b)

def hill_potato(cx, g, k, h):
    return plant(cx, g - h * .5, k, "potato") + poly([(cx - 34, g), (cx - 12, g - h), (cx + 12, g - h), (cx + 34, g)], SOIL_L, SOIL_D, 1.5)

# ---------- 배추과·상추 ----------
def two_ridges(b, y, kind, pitch_text, inbed, note):
    # 한 줄 심기 두둑 두 개: 두둑 가운데에서 다음 두둑 가운데까지가 이랑
    b += [rule(y), text(180, y + 32, "② 두둑과 고랑 (단면)", "h")]
    g = y + 122
    low = g + 50
    b += [poly([(14, low), (36, g), (150, g), (172, low), (188, low), (210, g), (324, g), (346, low), (346, low + 30), (14, low + 30)], SOIL, SOIL_D)]
    for cx in (93, 267):
        b += [plant(cx, g, 1.6, kind)]
    b += [text(180, g - 30, "고랑"), line(180, g - 22, 180, low - 6, INK, 1.5)]
    deep = kind == "radish"  # 무는 뿌리가 깊어 글자를 아래에 둔다
    ty, ly = (low + 22, low + 28) if deep else (g + 40, g + 50)
    b += [text(93, ty, inbed, "s", "#FFFFFF"), text(267, ty, inbed, "s", "#FFFFFF")]
    b += [dim(93, low + 46, 267, low + 46), line(93, ly, 93, low + 40, INK, 1, "3 4"), line(267, ly, 267, low + 40, INK, 1, "3 4")]
    b += [text(180, low + 74, pitch_text, "n"), text(180, low + 96, "(두둑 가운데에서 다음 두둑 가운데까지)", "s")]
    b += [text(180, low + 120, note, "s", "#8A3A12")]
    return low + 136

def head_cabbage(cx, g):
    return (plant(cx, g, 1.8, "kimchi-cabbage") + '<ellipse cx="%g" cy="%g" rx="17" ry="27" fill="#E9F2C9" stroke="#6E8F2F" stroke-width="1.5"/>' % (cx, g - 27)
            + line(cx, g - 6, cx, g - 46, "#FFFFFF", 2))

def feed_cabbage(cx, g):
    return plant(cx, g, 1.4, "kimchi-cabbage") + "".join('<circle cx="%g" cy="%g" r="3" fill="#F4F4F4" stroke="#555555"/>' % (cx + d, g + 8) for d in (-38, -30, 30, 38))

def radish_big(cx, g):
    return (plant(cx, g - 8, 1.3, "radish-top") + '<path d="M%g %g h 26 q 0 26 -13 34 q -13 -8 -13 -34 Z" fill="#F7F7EE" stroke="#7C8C5A" stroke-width="1.5"/>' % (cx - 13, g - 8))

LEAFY = {
    "kimchi-cabbage": dict(name="김장배추", first=lambda b: seedling_panel(b, 0, "kimchi-cabbage", ("본잎 3~5장", "흐린 날 오후")),
                           ridge=("이랑 너비 75cm (한 줄 심기)", "포기 45cm", "두둑 높이 20~30cm는 텃밭 공통 기준"),
                           rows=3, row="이랑 75cm", gap="포기 45cm",
                           extra=("④ 웃거름 주고 속 채우기", [("심은 때", only("kimchi-cabbage", .9)), ("15·30·45일 웃거름", feed_cabbage), ("속이 참", head_cabbage)],
                                  ["웃거름은 잎에 닿지 않게 줍니다"])),
    "radish": dict(name="무", first=lambda b: seed_panel(b, 0, "2cm쯤", (4, "3~4알"), "씨 뿌린 직후 물을 줍니다"),
                   ridge=("이랑 사이 60~70cm (한 줄 심기)", "포기 25~30cm", "두둑 높이 20~30cm는 텃밭 공통 기준"),
                   rows=3, row="이랑 60~70cm", gap="포기 25~30cm",
                   extra=("④ 두 번 솎아 1포기 남기기", [("본잎 3~4장", several("radish", (-18, 0, 18), 1.0)), ("본잎 6~7장", only("radish", 1.3)), ("뿌리 굵기", radish_big)],
                          ["가장 튼튼한 1포기를 남깁니다"])),
    "mustard": dict(name="갓", first=lambda b: seed_panel(b, 0, "얇게", (5, "줄뿌림"), "씨 뿌린 직후 물을 줍니다"),
                    bed=(4, "줄 사이 30cm", "이랑 너비 120cm · 4줄"), rows=4, row="줄 30cm", gap="솎아서 10cm",
                    extra=("④ 솎기", [("솎기 전", several("mustard", (-24, -12, 0, 12, 24), .6)), ("2~3번 솎기", several("mustard", (-20, 0, 20), .9)), ("포기 10cm쯤", several("mustard", (-22, 22), 1.3))],
                           ["본잎 1~2장부터 6~7장까지 솎습니다"])),
    "lettuce": dict(name="상추", first=lambda b: seedling_panel(b, 0, "lettuce", ("본잎 5~6장", "되도록 얕게")),
                    bed=(5, "15×15cm 또는 15×20cm", "두둑 폭 90~120cm"), rows=5, row="줄 15~20cm", gap="포기 15cm",
                    extra=("④ 겉잎부터 따기", [("심은 때", only("lettuce", .9)), ("25~30일쯤부터", pick_leaf("lettuce"))], ["속잎은 남겨 둡니다"])),
}

def build_leafy(cid):
    c = LEAFY[cid]
    b = []
    y = c["first"](b)
    if "ridge" in c:
        y = two_ridges(b, y, cid, *c["ridge"])
    else:
        across, inbed, width = c["bed"]
        y = bed_panel(b, y, cid, across, inbed, width, COMMON_BED[0], COMMON_BED[1], "두둑 높이·고랑 폭은 텃밭 공통 기준" if cid == "mustard" else None, 39)
    y = field_panel(b, y, cid + "-top" if cid == "radish" else cid, c["rows"], c["row"], c["gap"])
    y = steps_panel(b, y, cid, *c["extra"])
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-" + cid, int(y + 28), c["name"] + " 심기", c["name"] + " 심는 단면, 두둑과 고랑, 밭을 비스듬히 본 모습, " + c["extra"][0][2:] + ".", b)

# ---------- 열매채소 ----------
def one_ridge(b, y, kind, xs, width_text, height_text, note, wide=False):
    b += [rule(y), text(180, y + 32, "② 두둑과 고랑 (단면)", "h")]
    g = y + 160
    low = g + 46
    b += [poly([(24, low), (62, low), (88, g), (272, g), (298, low), (336, low), (336, low + 34), (24, low + 34)], SOIL, SOIL_D)]
    for x in xs:
        b += [stake(x + 10, g, 78), veg(x, g, 1.15, kind)]
    x1, x2 = (24, 336) if wide else (88, 272)
    b += [dim(x1, low + 50, x2, low + 50), text(180, low + 78, width_text, "n")]
    b += [dim(56, g, 56, low), line(56, g, 84, g, INK, 1, "3 4"), text(180, g + 30, height_text, "s", "#FFFFFF")]
    b += [text(316, low - 10, "고랑", "s")]
    if note:
        b += [text(180, low + 102, note, "s", "#8A3A12")]
    return low + 118

def stake_tie(kind):
    def f(cx, g):
        return stake(cx + 14, g, 86) + veg(cx, g, 1.2, kind) + tie(cx + 8, g - 30) + tie(cx + 8, g - 58)
    return f

def with_fruit(kind):
    return lambda cx, g: stake(cx + 14, g, 86) + veg(cx, g, 1.3, kind, True) + tie(cx + 8, g - 58)

def seedling(kind):
    return lambda cx, g: veg(cx, g, .7, kind)

def side_shoot(cx, g):
    return (stake(cx + 14, g, 86) + veg(cx, g, 1.2, "tomato") + '<path d="M%g %g q -18 -6 -26 -24" fill="none" stroke="#3B6D11" stroke-width="4"/>' % (cx, g - 34)
            + cut_mark(cx - 28, g - 62))

def topping(cx, g):
    return stake(cx + 14, g, 80) + veg(cx, g, 1.2, "tomato", True) + line(cx - 30, g - 76, cx + 30, g - 76, "#C0392B", 3, "7 5")

def y_stem(cx, g):
    o = stake(cx, g, 86) + line(cx, g, cx, g - 24, LEAF_D, 5)
    for d in (-1, 1):
        o += line(cx, g - 24, cx + d * 26, g - 70, LEAF_D, 4) + leaf(cx + d * 24, g - 48, 12, 7, d * 30) + leaf(cx + d * 30, g - 76, 12, 7, -d * 30)
    return o + tie(cx, g - 22) + fruit(cx - 12, g - 30, 1, "eggplant")

def low_leaf(kind):
    def f(cx, g):
        return (veg(cx, g, 1.2, kind) + leaf(cx - 30, g - 8, 13, 6, 10).replace(LEAF, "#D9C24A") + cut_mark(cx - 30, g - 10))
    return f

def a_frame(cx, g):
    top = g - 72
    o = line(cx - 96, g + 6, cx - 34, top, "#8A6A3A", 5) + line(cx + 96, g + 6, cx + 34, top, "#8A6A3A", 5) + line(cx - 34, top, cx + 34, top, "#8A6A3A", 4)
    for i in range(1, 4):
        y = g - i * 17
        dx = 96 - 62 * (g + 6 - y) / 78
        o += line(cx - dx, y, cx + dx, y, "#9AA5A0", 1.5)
    for d in (-1, 1):
        o += veg(cx + d * 70, g, .9, "cucumber", True)
    return o

VINE = {
    "pepper": dict(name="고추", leaf=("모종", "흙 높이만큼"),
                   ridge=lambda b, y: two_ridges(b, y, "pepper", "줄 사이 100~120cm (한 줄 심기)", "포기 30cm", "두둑 높이는 20cm쯤"),
                   rows=3, row="줄 100~120cm", gap="포기 30cm",
                   extra=("④ 지주 세우고 묶기", [("심은 때", seedling("pepper")), ("지주 120~150cm", stake_tie("pepper")), ("열매 달림", with_fruit("pepper"))],
                          ["가지가 두세 번 갈라진 높이에서 묶습니다"])),
    "tomato": dict(name="토마토", leaf=("첫 꽃송이", "통로 쪽으로"),
                   ridge=lambda b, y: one_ridge(b, y, "tomato", (180,), "두둑 너비 40~50cm", "높이 25~30cm", None),
                   rows=2, row="한 두둑에 한 줄", gap="포기 40~50cm",
                   extra=("④ 지주·곁순·순지르기", [("지주 150cm", stake_tie("tomato")), ("곁순 따기", side_shoot), ("끝 자르기", topping)],
                          ["곁순은 7일에 한 번 살핍니다", "끝 자르기는 수확 끝 50일쯤 전에"])),
    "eggplant": dict(name="가지", leaf=("흙 윗면이", "살짝 보이게"),
                     ridge=lambda b, y: one_ridge(b, y, "eggplant", (180,), "두둑 폭 80~90cm (한 줄)", "높이 20~30cm", "두둑 높이는 텃밭 공통 기준"),
                     rows=2, row="한 두둑에 한 줄", gap="포기 40cm 이상",
                     extra=("④ 두 줄기로 키우기", [("심은 때", seedling("eggplant")), ("Y자 두 줄기", y_stem), ("아랫잎 따기", low_leaf("eggplant"))],
                            ["첫 꽃 바로 아래 곁가지 하나를 키웁니다"])),
    "cucumber": dict(name="오이", leaf=("흙 높이와", "같거나 높게"),
                     ridge=lambda b, y: one_ridge(b, y, "cucumber", (130, 230), "이랑 간격 160~200cm (두 줄)", "두둑은 높게", None, True),
                     rows=2, row="두 줄", gap="포기 35cm",
                     extra=("④ A자 지주와 오이망", [("잎 5~6장 넘으면 세웁니다", a_frame)], ["누런 아랫잎과 덩굴손은 잘라 줍니다"])),
}

def build_vine(cid):
    c = VINE[cid]
    b = []
    y = seedling_panel(b, 0, cid, c["leaf"])
    y = c["ridge"](b, y)
    y = field_panel(b, y, cid + "-top", c["rows"], c["row"], c["gap"])
    y = steps_panel(b, y, cid, *c["extra"])
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-" + cid, int(y + 28), c["name"] + " 심기", c["name"] + " 심는 단면, 두둑과 고랑, 밭을 비스듬히 본 모습, " + c["extra"][0][2:] + ".", b)

# ---------- 옥수수·생강·강낭콩·고구마 ----------
def sow(last, depth, count, label):
    return lambda b: seed_panel(b, 0, depth, (count, label), last)

def ginger_plant_panel(b):
    b += [text(180, 30, "① 씨생강 심는 모습 (옆에서 본 단면)", "h")]
    g = 96
    b += [poly([(24, g), (126, g), (148, g + 44), (212, g + 44), (234, g), (336, g), (336, g + 80), (24, g + 80)], SOIL, SOIL_D)]
    b += [poly([(126, g), (234, g), (222, g + 24), (138, g + 24)], SOIL_L)]
    b += ['<path d="M152 %g q 8 -16 24 -8 q 10 -12 24 0 q 14 6 2 16 q -26 10 -50 -8 Z" fill="#E6C27A" stroke="#7A5524" stroke-width="2"/>' % (g + 34)]
    b += [line(172, g + 26, 170, g + 14, "#F6EFC9", 5), line(196, g + 23, 198, g + 12, "#F6EFC9", 5)]
    b += [dim(254, g, 254, g + 24, "#FFFFFF"), text(290, g - 34, "흙 덮기", "s"), text(290, g - 10, "3~4cm", "n")]
    b += [text(76, g - 30, "싹이 위로", "n"), text(76, g - 8, "싹 2~3mm", "s"), line(108, g - 14, 170, g + 14, INK, 1.5)]
    b += [text(180, g + 68, "20~35g 조각, 눈 2~3개", "s", "#FFFFFF")]
    return 192

def slip_panel(b):
    b += [text(180, 30, "① 순 심는 모습 (옆에서 본 단면)", "h")]
    g = 128
    b += [poly([(24, g), (336, g), (336, g + 86), (24, g + 86)], SOIL, SOIL_D)]
    b += ['<path d="M70 %g Q 86 %g 130 %g L 232 %g Q 260 %g 266 %g" fill="none" stroke="#8A5A6A" stroke-width="6" stroke-linecap="round"/>' % (g - 34, g + 4, g + 22, g + 22, g + 14, g - 26)]
    for x in (130, 160, 190, 220):
        b += [line(x, g + 22, x - 8, g + 40, "#E9D9B0", 2), line(x, g + 22, x + 6, g + 42, "#E9D9B0", 2)]
    b += [heart(62, g - 40, 12, -30), heart(96, g - 18, 10, 20), heart(266, g - 32, 9, 0), heart(282, g - 16, 8, 40)]
    b += [dim(306, g, 306, g + 22, "#FFFFFF"), line(232, g + 22, 298, g + 22, "#FFFFFF", 1.5, "4 4")]
    b += [text(290, g - 60, "맨 끝 새순은", "s"), text(290, g - 40, "흙 밖으로", "s")]
    b += [text(120, g - 60, "마디 6~8개, 25~30cm", "s"), text(180, g + 70, "깊이 2~3cm로 눕혀 심기", "n", "#FFFFFF")]
    return 230

def water_can(cx, g):
    o = field_crop(cx + 16, g, 1.3, "ginger")
    o += poly([(cx - 40, g - 66), (cx - 16, g - 66), (cx - 16, g - 44), (cx - 40, g - 44)], "#8FA9B5", "#4F6A78", 1.5)
    o += line(cx - 16, g - 58, cx - 2, g - 66, "#4F6A78", 4)
    return o + "".join(line(cx + d, g - 58 + d * .4, cx + d - 2, g - 48 + d * .4, "#4A90C2", 2.5) for d in (2, 9, 16))

def straw(cx, g):
    o = field_crop(cx, g, 1.3, "ginger")
    for d in range(-36, 30, 9):
        o += line(cx + d, g - 2, cx + d + 16, g - 7, "#D8B44A", 3.5)
    return o

def fertilize(crop):
    def f(cx, g):
        o = field_crop(cx, g, 1.3, crop)
        return o + "".join('<circle cx="%g" cy="%g" r="3" fill="#FFFFFF" stroke="#5A5A5A" stroke-width="0.8"/>' % (cx + d, g + 8 + (d % 7)) for d in (-34, -27, -20, 22, 29, 36))
    return f

def thin(crop):
    return lambda cx, g: field_crop(cx - 10, g, 1.1, crop) + field_crop(cx + 22, g, .6, crop) + cut_mark(cx + 22, g - 14)

def grown(crop, k):
    return lambda cx, g: field_crop(cx, g, k, crop)

def bean_hill(cx, g):
    return field_crop(cx, g - 8, 1.3, "kidney-bean") + poly([(cx - 34, g), (cx - 12, g - 14), (cx + 12, g - 14), (cx + 34, g)], SOIL_L, SOIL_D, 1.5)

def bean_pole(cx, g):
    o = stake(cx, g, 84)
    for i, h in enumerate((14, 32, 50, 66)):
        d = -1 if i % 2 else 1
        o += line(cx - 7 * d, g - h + 12, cx + 7 * d, g - h, LEAF_D, 2.5) + heart(cx + 14 * d, g - h, 8, 20 * d)
    return o

def weed(cx, g):
    o = field_crop(cx - 10, g, 1.2, "sweet-potato")
    o += "".join(line(cx + 28, g, cx + 28 + d, g - 20, "#9BAF3A", 2) for d in (-8, 0, 8))
    return o + cut_mark(cx + 28, g - 12)

def no_flip(cx, g):
    o = field_crop(cx - 30, g, 1.3, "sweet-potato") + field_crop(cx + 22, g, 1.3, "sweet-potato")
    return o + '<path d="M%g %g q 20 -28 42 -4" fill="none" stroke="#C0392B" stroke-width="3"/>' % (cx - 24, g - 40) + cut_mark(cx - 3, g - 56)

ROW = {
    "corn": dict(name="옥수수", top=sow("한 곳에 1~2알", "얇게", 2, "씨 1~2알"),
                 ridge=lambda b, y: two_ridges(b, y, "corn", "줄 사이 60cm", "포기 25cm", "두둑 높이 20~30cm는 텃밭 공통 기준"),
                 rows=3, row="줄 60cm", gap="포기 25cm",
                 extra=("④ 솎기와 웃거름", [("1포기만 남김", thin("corn")), ("웃거름", fertilize("corn")), ("자란 모습", grown("corn", 1.6))],
                        ["웃거름은 포기 사이 흙을 파고 줍니다", "여러 줄로 심어야 알이 잘 찹니다"])),
    "ginger": dict(name="생강", top=ginger_plant_panel,
                   ridge=lambda b, y: bed_panel(b, y, "ginger", 3, "줄 30cm", "두둑 너비 90~120cm", "두둑 높이 20~30cm", "고랑 30cm", "너비·높이는 텃밭 공통 기준"),
                   rows=3, row="줄 30cm", gap="포기 30cm",
                   extra=("④ 물·덮기·웃거름", [("저녁에 물", water_can), ("7~8월 덮기", straw), ("웃거름", fertilize("ginger"))],
                          ["웃거름은 6월 하순~7월 상순과 9월 상순"])),
    "kidney-bean": dict(name="강낭콩", top=sow("한 곳에 2~3알, 흙 3cm", "3cm", 3, "씨 2~3알"),
                        ridge=lambda b, y: two_ridges(b, y, "kidney-bean", "줄 사이 40~60cm (직립형)", "포기 15~30", "두둑은 약간 세웁니다"),
                        rows=3, row="줄 40~60cm", gap="포기 15~30cm",
                        extra=("④ 솎기·북주기·지주", [("1~2포기 남김", thin("kidney-bean")), ("잎 4장 북주기", bean_hill), ("덩굴성 지주", bean_pole)],
                               ["덩굴성은 줄 75cm, 포기 30~40cm", "지주는 씨 뿌리기 전에 세웁니다"])),
    "sweet-potato": dict(name="고구마", top=slip_panel,
                         ridge=lambda b, y: two_ridges(b, y, "sweet-potato", "줄 사이 70~75cm", "포기 20~25", "두둑 높이 30cm쯤 (모래밭은 조금 낮게)"),
                         rows=3, row="줄 70~75cm", gap="포기 20~25cm",
                         extra=("④ 물·김매기·덩굴", [("심은 뒤 물", lambda cx, g: field_crop(cx, g, 1.2, "sweet-potato") + "".join(line(cx + d, g - 44, cx + d - 3, g - 32, "#4A90C2", 2.5) for d in (-12, 0, 12))),
                                                  ("김매기", weed), ("안 뒤집기", no_flip)], ["김매기는 덩굴이 우거지기 전에 합니다", "비가 많을 때는 물길을 냅니다"])),
}

def build_row(cid):
    c = ROW[cid]
    b = []
    y = c["top"](b)
    y = c["ridge"](b, y)
    y = field_panel(b, y, cid + "-top", c["rows"], c["row"], c["gap"])
    y = steps_panel(b, y, cid, *c["extra"])
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-" + cid, int(y + 28), c["name"] + " 심기", c["name"] + " 심는 단면, 두둑과 고랑, 밭을 비스듬히 본 모습, " + c["extra"][0][2:] + ".", b)

# ---------- 서리태·참깨·들깨·들깻잎 ----------
def thin_two(crop):
    return lambda cx, g: field_crop(cx - 22, g, 1.0, crop) + field_crop(cx + 4, g, 1.0, crop) + field_crop(cx + 30, g, .55, crop) + cut_mark(cx + 30, g - 12)

def pinch(crop, h):
    return lambda cx, g: field_crop(cx, g, 1.4, crop) + line(cx - 24, g - h, cx + 24, g - h, "#C0392B", 3, "7 5")

def hill(crop):
    return lambda cx, g: field_crop(cx, g - 8, 1.2, crop) + poly([(cx - 34, g), (cx - 12, g - 16), (cx + 12, g - 16), (cx + 34, g)], SOIL_L, SOIL_D, 1.5)

def string_up(cx, g):
    o = stake(cx - 36, g, 64) + stake(cx + 36, g, 64)
    o += "".join(field_crop(cx + d, g, 1.1, "sesame") for d in (-16, 14))
    return o + line(cx - 36, g - 38, cx + 36, g - 38, "#C0392B", 2.5)

def drain(cx, g):
    o = field_crop(cx - 14, g, 1.2, "perilla")
    o += poly([(cx + 10, g), (cx + 18, g + 16), (cx + 30, g + 16), (cx + 38, g)], "#8FC1DE", "#4A90C2", 1.5)
    return o + "".join(line(cx + d, g - 40, cx + d - 3, g - 28, "#4A90C2", 2.5) for d in (14, 26, 38))

ROW.update({
    "seoritae": dict(name="서리태", top=sow("한 곳에 씨 2~3알", "알맞게", 3, "씨 2~3알"),
                     ridge=lambda b, y: two_ridges(b, y, "seoritae", "줄 사이 70~80cm", "포기 15~20", "두둑 높이 20~30cm는 텃밭 공통 기준"),
                     rows=3, row="줄 70~80cm", gap="포기 15~20cm",
                     extra=("④ 북주기·순지르기·웃거름", [("북주기", hill("seoritae")), ("순지르기", pinch("seoritae", 52)), ("웃거름", fertilize("seoritae"))],
                            ["북주기는 씨 뿌리고 30~40일 뒤", "순지르기는 본잎 5~7장, 꽃 피기 전", "웃거름은 꽃이 피고 10일 뒤"])),
    "sesame": dict(name="참깨", top=sow("흙을 2~3cm 덮습니다", "2~3cm", 3, "씨"),
                   ridge=lambda b, y: two_ridges(b, y, "sesame", "줄 사이 55cm", "포기 15~20", "물이 잘 빠지게 두둑을 높입니다"),
                   rows=3, row="줄 55cm", gap="포기 15~20cm",
                   extra=("④ 솎기·순지르기·줄 치기", [("1포기 남김", thin("sesame")), ("순지르기", pinch("sesame", 56)), ("장마 줄 치기", string_up)],
                          ["솎기는 싹 튼 뒤 2주쯤(본잎 2~4장)", "순지르기는 첫 꽃 핀 뒤 35~40일"])),
    "perilla": dict(name="들깨", top=sow("씨를 얇게 덮습니다", "얇게", 3, "씨"),
                    ridge=lambda b, y: two_ridges(b, y, "perilla", "줄 사이 60cm", "포기 25cm", "두둑 높이 20~30cm는 텃밭 공통 기준"),
                    rows=3, row="줄 60cm", gap="포기 25cm",
                    extra=("④ 솎기·북주기·물길", [("2포기→1포기", thin("perilla")), ("드러난 뿌리 덮기", hill("perilla")), ("비 올 때 물길", drain)],
                           ["본잎이 펴질 때 2포기,", "10일쯤 뒤 1포기만 남깁니다"])),
    "perilla-leaf": dict(name="들깻잎", top=sow("씨는 얕게 뿌립니다", "얇게", 3, "씨"),
                         ridge=lambda b, y: bed_panel(b, y, "perilla-leaf", 4, "줄 20~30cm", "두둑 너비 90~120cm", "두둑 높이 20~30cm", "고랑 30cm", "너비·높이는 텃밭 공통 기준"),
                         rows=4, row="줄 20~30cm", gap="포기 10~15cm",
                         extra=("④ 솎기와 웃거름", [("솎기", thin("perilla-leaf")), ("웃거름", fertilize("perilla-leaf")), ("자란 모습", grown("perilla-leaf", 1.6))],
                                ["키 5cm쯤에 한 곳에 1포기만 남깁니다", "웃거름은 자라는 모습을 보며 나누어 줍니다"])),
})

# ---------- 덩굴 작물: 호박·수박·참외 ----------
def vine_bed(b, y, kind, width_text, pitch_text, note):
    b += [rule(y), text(180, y + 32, "② 두둑과 고랑 (단면)", "h")]
    g = y + 122
    low = g + 44
    b += [poly([(14, low), (36, g), (324, g), (346, low), (346, low + 30), (14, low + 30)], SOIL, SOIL_D)]
    b += ['<path d="M80 %g q 40 -22 80 -4 t 80 0 t 70 -2" fill="none" stroke="%s" stroke-width="3.5"/>' % (g - 8, LEAF_D)]
    b += [heart(x, g - 14 - (i % 2) * 8, 10, i * 25 - 40) for i, x in enumerate((130, 175, 220, 265, 300))]
    b += [field_crop(74, g, 1.4, kind), text(74, g + 24, "심는 곳", "s", "#FFFFFF"), text(226, g + 24, "덩굴이 뻗는 자리", "s", "#FFFFFF")]
    b += [dim(14, low + 46, 346, low + 46), text(180, low + 74, width_text, "n"), text(180, low + 98, pitch_text, "s")]
    b += [text(180, low + 122, note, "s", "#8A3A12")]
    return low + 138

def vine_field(b, y, kind, width_text, gap_text):
    b += [rule(y), text(180, y + 32, "③ 밭 전체 (비스듬히 본 모습)", "h")]
    top, bot = y + 62, y + 262
    b += [poly([(72, top), (288, top), (344, bot), (16, bot)], SOIL_L, SOIL_D)]
    def px(u, yy):
        t = (yy - top) / (bot - top)
        return 72 - 56 * t + (216 + 112 * t) * u
    ys = [top + v for v in (30, 70, 118, 174)]
    for i, yy in enumerate(ys):
        k = .7 + i * .12
        x0, x1 = px(.14, yy), px(.9, yy)
        b += [line(x0, yy, x1, yy, LEAF_D, 2.5 * k)]
        for j in range(1, 6):
            xx = x0 + (x1 - x0) * j / 5.4
            b += [heart(xx, yy - 6 * k - (j % 2) * 7 * k, 8 * k, j * 30 - 80)]
        b += [field_crop(x0, yy, k, kind)]
    b += [dim(px(.04, ys[2]), ys[2], px(.04, ys[3]), ys[3])]
    b += [dim(px(.14, bot), bot + 14, px(.95, bot), bot + 14)]
    b += [text(105, bot + 44, gap_text, "n"), text(256, bot + 44, width_text, "n")]
    return bot + 60

def vine_map(b, y, kind, title, sons, main_note, notes):
    # ④ 위에서 본 덩굴 정리: 원줄기(세로)를 자르고 아들덩굴을 가로로 키운다
    col = FRUIT_COL[kind]
    b += [rule(y), text(180, y + 32, title, "h")]
    top = y + 66
    b += [line(52, top + 110, 52, top + 16, LEAF_D, 7), cut_mark(52, top + 8), field_crop(52, top + 136, .9, kind)]
    b += [text(190, top + 2, main_note, "s")]
    for i in range(sons):
        yy = top + 36 + i * (68 / max(sons - 1, 1))
        b += [line(52, yy, 320, yy, LEAF_D, 4)]
        b += [heart(x, yy - 9, 8, 0) for x in (110, 160, 210, 260, 315)]
    fx = 222
    if kind == "watermelon":
        b += ['<circle cx="%g" cy="%g" r="17" fill="%s" stroke="#1F5A24" stroke-width="2"/>' % (fx, top + 46, col)]
    else:
        for fy in (top + 45, top + 113):
            for x in (184, 240):
                b += [line(x - 16, fy - 9, x, fy + 5, LEAF_D, 2.5), '<ellipse cx="%g" cy="%g" rx="13" ry="9" fill="%s" stroke="#9A6A24" stroke-width="1.5"/>' % (x + 4, fy + 8, col)]
    yy = top + 168
    for n in notes:
        b += [text(180, yy, n, "s")]
        yy += 22
    return yy

FRUIT_COL = {"watermelon": "#2F7D32", "oriental-melon": "#F2C230"}

def squash(cx, g, k=1.0):
    return '<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="#7CB342" stroke="#33691E" stroke-width="1.5"/>' % (cx, g, 7 * k, 15 * k)

def climb(cx, g):
    o = stake(cx, g, 88) + line(cx, g, cx + 5, g - 76, LEAF_D, 3)
    o += "".join(heart(cx + (14 if i % 2 else -14), g - 20 - i * 17, 9, 0) for i in range(4))
    return o + squash(cx + 20, g - 30)

def crawl(cx, g):
    o = line(cx - 40, g - 4, cx + 40, g - 8, LEAF_D, 3) + "".join(heart(cx + d, g - 14, 9, d) for d in (-28, -6, 18, 38))
    return o + field_crop(cx - 40, g, .8, "pumpkin")

def three_vines(cx, g):
    o = field_crop(cx, g, .8, "pumpkin")
    for dx, dy in ((-38, -34), (0, -66), (38, -34)):
        o += line(cx, g - 12, cx + dx, g + dy, LEAF_D, 3) + heart(cx + dx, g + dy, 10, dx)
    return o

VINE_FLAT = {
    "pumpkin": dict(name="호박", leaf=("심을 때", "물 충분히"),
                    width="이랑 폭 180~210cm (덩굴 뻗게)", pitch="포기: 뻗기 150cm · 촘촘히 40~50 · 단호박 50~90", note="두둑 높이 20~30cm는 텃밭 공통 기준",
                    fwidth="이랑 180~210cm", gap="포기 40~150cm",
                    last=lambda b, y: steps_panel(b, y, "pumpkin", "④ 덩굴 키우기", [("지주·그물 (애호박)", climb), ("바닥에 뻗기", crawl), ("단호박 3줄기", three_vines)],
                                                  ["애호박은 어미덩굴 한 줄기를 올립니다", "단호박은 아들덩굴 3줄기를 키웁니다"])),
    "watermelon": dict(name="수박", leaf=("모종은", "얕게"),
                       width="덩굴 뻗을 폭 2.2m 이상", pitch="포기 사이 40~45cm (덩굴 3개)", note="두둑 높이 20~30cm는 텃밭 공통 기준",
                       fwidth="폭 2.2m 이상", gap="포기 40~45cm",
                       last=lambda b, y: vine_map(b, y, "watermelon", "④ 덩굴 3개, 열매 1개", 3, "원줄기는 4~6마디에서 자름",
                                                  ["아들덩굴 3개만 키웁니다", "열매는 11~20마디쯤에 1개만 남깁니다", "꽃이 핀 날 오전에 꽃가루를 묻힙니다"])),
    "oriental-melon": dict(name="참외", leaf=("얕게", "심습니다"),
                           width="덩굴 뻗을 폭 2m쯤", pitch="포기 사이 40cm 이상", note="두둑은 높게 (수치 없어 20~30cm는 공통 기준)",
                           fwidth="폭 2m쯤", gap="포기 40cm 이상",
                           last=lambda b, y: vine_map(b, y, "oriental-melon", "④ 순지르기와 열매 자리", 2, "원줄기는 본잎 4~6장에서 자름",
                                                      ["아들덩굴 2개, 15~20마디에서 끝 자름", "열매는 6~10마디의 손자덩굴에 답니다"])),
}

def build_flat(cid):
    c = VINE_FLAT[cid]
    b = []
    y = seedling_panel(b, 0, cid, c["leaf"])
    y = vine_bed(b, y, cid, c["width"], c["pitch"], c["note"])
    y = vine_field(b, y, cid, c["fwidth"], c["gap"])
    y = c["last"](b, y)
    b += [text(180, y + 8, "그림의 크기 비율은 실제와 다릅니다", "s", "#5A5A5A")]
    save("planting-" + cid, int(y + 28), c["name"] + " 심기", c["name"] + " 심는 단면, 두둑, 밭을 비스듬히 본 모습, 덩굴 키우기.", b)

if __name__ == "__main__":
    green_onion()
    for cid in CROPS:
        build(cid)
    for cid in BULBS:
        build_bulb(cid)
    build_potato()
    for cid in LEAFY:
        build_leafy(cid)
    for cid in VINE:
        build_vine(cid)
    for cid in ROW:
        build_row(cid)
    for cid in VINE_FLAT:
        build_flat(cid)
