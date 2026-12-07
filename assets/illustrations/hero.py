import sys
sys.path.insert(0, ".")
from iso import *

G = "#2F6B4F"

def hero():
    sc = Scene(scale=2.0)
    chair(sc, 128, -40)
    sc.box(0, 0, 0, 5, 5, 72)
    sc.box(165, 0, 0, 5, 5, 72)
    # 앞다리는 상판보다 먼저 그려야 다리 윗면이 상판 모서리를 덮지 않는다
    sc.box(0, 75, 0, 5, 5, 72)
    sc.box(165, 75, 0, 5, 5, 72)
    sc.box(0, 0, 72, 170, 80, 4)
    lv = monitor_back(sc, 20, 50, 98, 62, 36)
    rv = monitor_back(sc, 88, 50, 98, 62, 36)
    sc.box(79, 66, 76, 12, 12, 3)
    sc.bar([(85, 72, 79), (85, 72, 140)], w=7)
    sc.bar([(85, 72, 122), (64, 66, 119), lv], w=5.5)
    sc.bar([(85, 72, 122), (106, 66, 119), rv], w=5.5)
    sc.circle_flat(85, 72, 140, 2.4)
    notes = []
    def note(anchor3, dx, dy, label, align="start"):
        ax, ay = sc.p(*anchor3)
        tx, ty = ax + dx, ay + dy
        L = 112
        ex = tx + (L if align == "start" else -L)
        notes.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="2.6" fill="{G}" stroke="none"/>')
        notes.append(f'<polyline points="{ax:.1f},{ay:.1f} {tx:.1f},{ty:.1f} {ex:.1f},{ty:.1f}" fill="none" stroke="{G}" stroke-width="1"/>')
        sc.p(ex, 0, 0) if False else None
        notes.append((tx if align=="start" else tx, ty - 7, label, align))
        sc.minX, sc.maxX = min(sc.minX, ex), max(sc.maxX, ex)
        sc.minY = min(sc.minY, ty - 22)
    note((150, 50, 134), 30, -128, "화면 윗부분은 눈높이에")
    note((64, 66, 119), -60, -58, "가스 스프링 암", align="end")
    note((140, -61, 62), 70, -30, "요추 받침")
    for n in notes:
        if isinstance(n, tuple):
            sc.text(n[0], n[1], n[2], size=15, anchor=n[3], weight=600, fill=G)
        else:
            sc.raw(n)
    return sc.svg(extra='aria-label="책상 위 듀얼 모니터암과 의자를 가는 선으로 그린 그림"')

if __name__ == "__main__":
    open("./hero.svg", "w", encoding="utf-8").write(hero())
