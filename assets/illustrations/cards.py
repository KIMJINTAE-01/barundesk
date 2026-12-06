import sys, math
sys.path.insert(0, ".")
from iso import *

def c_monitor():
    sc = Scene(scale=2.4)
    sc.box(0, 0, 0, 60, 40, 3)               # desk piece
    sc.box(24, 0, 3, 12, 8, 2.5)             # clamp at back edge
    sc.bar([(30, 4, 5.5), (30, 4, 54)], w=6)
    sc.bar([(30, 4, 46), (28, 13, 48), (33, 20, 52)], w=5)
    monitor_front(sc, 6, 20, 36, 54, 32)
    return sc

def c_input():
    sc = Scene(scale=2.6)
    sc.box(0, 0, 0, 84, 40, 2, fill="#F6F6F4")   # desk mat
    keyboard(sc, 6, 10, 2, w=56, d=18, rows=5, cols=14)
    mouse(sc, 68, 14, 2)
    return sc

def c_chair():
    sc = Scene(scale=2.3)
    chair(sc, 0, 0)
    return sc

def c_desk():
    sc = Scene(scale=2.0)
    for (x, y) in ((4, 8), (76, 8)):
        sc.box(x - 10, y - 2, 0, 20, 4, 2.5)          # feet
        sc.box(x - 3, y - 3, 2.5, 6, 6, 30)           # lower column
        sc.box(x - 2.2, y - 2.2, 32.5, 4.4, 4.4, 26)  # upper column
    sc.box(-12, -6, 58.5, 104, 30, 3)                 # top
    sc.box(70, 22, 56, 10, 3, 3)                      # control
    sc.line((-24, 12, 58.5), (-24, 12, 0), dash="3 3", stroke="#2F6B4F")
    sc.line((-27, 12, 58.5), (-21, 12, 58.5), stroke="#2F6B4F")
    sc.line((-27, 12, 0), (-21, 12, 0), stroke="#2F6B4F")
    return sc

def c_stand():
    sc = Scene(scale=2.5)
    sc.box(0, 0, 0, 70, 44, 2, fill="#F6F6F4")
    # stand legs (two triangles)
    for x in (12, 50):
        sc.poly([(x, 6, 2), (x, 38, 2), (x, 8, 26)])
        sc.poly([(x + 3, 6, 2), (x + 3, 38, 2), (x + 3, 8, 26)])
    # laptop base slanted: from (y=38,z=4) to (y=8,z=26)
    def P(x, t):  # t 0..1 along slope
        return (x, 38 - 30 * t, 4 + 22 * t)
    xs, xe = 8, 62
    sc.poly([P(xs, 0), P(xe, 0), P(xe, 1), P(xs, 1)])
    # keys hint
    for i in range(1, 5):
        t = i / 6
        sc.line(P(xs + 5, t + .05), P(xe - 5, t + .05), sw=.6)
    # screen vertical-ish from top edge
    top = P(0, 1)
    sc.poly([(xs, top[1], top[2]), (xe, top[1], top[2]), (xe, top[1] - 6, top[2] + 34), (xs, top[1] - 6, top[2] + 34)])
    sc.poly([(xs + 3, top[1] - .2, top[2] + 3), (xe - 3, top[1] - .2, top[2] + 3), (xe - 3, top[1] - 5.6, top[2] + 31), (xs + 3, top[1] - 5.6, top[2] + 31)], fill="#F4F5F3", sw=.6)
    return sc

def c_setup():
    sc = Scene(scale=1.25)
    chair(sc, 128, -40)
    sc.box(0, 0, 0, 5, 5, 72); sc.box(165, 0, 0, 5, 5, 72)
    sc.box(0, 0, 72, 170, 80, 4)
    lv = monitor_back(sc, 20, 50, 98, 62, 36)
    rv = monitor_back(sc, 88, 50, 98, 62, 36)
    sc.box(79, 66, 76, 12, 12, 3)
    sc.bar([(85, 72, 79), (85, 72, 140)], w=5)
    sc.bar([(85, 72, 122), (64, 66, 119), lv], w=4)
    sc.bar([(85, 72, 122), (106, 66, 119), rv], w=4)
    sc.box(0, 75, 0, 5, 5, 72); sc.box(165, 75, 0, 5, 5, 72)
    return sc

CARDS = [
    ("monitor", "모니터·화면", "모니터암, 모니터, 받침대", c_monitor),
    ("input", "키보드·마우스", "손목 부담을 줄이는 입력장치", c_input),
    ("chair", "의자·쿠션", "요추 받침, 방석, 발받침", c_chair),
    ("desk", "책상·스탠딩 데스크", "높이를 맞추는 책상", c_desk),
    ("accessory", "거치대·소품", "노트북·태블릿 거치대", c_stand),
    ("setup-guide", "셋업 가이드", "내 몸에 맞춘 책상 세팅", c_setup),
]

if __name__ == "__main__":
    out = {}
    for slug, name, sub, fn in CARDS:
        sc = fn()
        svg = sc.svg(extra=f'aria-hidden="true"', pad=10)
        out[slug] = svg
        open(f"card-{slug}.svg", "w", encoding="utf-8").write(svg)
    import json
    json.dump(out, open("cards.json", "w", encoding="utf-8"), ensure_ascii=False)
