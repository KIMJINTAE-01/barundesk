"""모니터암 설치 방식 그림: 클램프(책상 끝 60mm, 파티션 틈 30mm) / 그로밋(상판 구멍).

    python install.py   → install-clamp.svg, install-grommet.svg
"""
from iso import Scene

GREEN = "#2F6B4F"


def note(sc, anchor3, dx, dy, label, align="start", run=96):
    X, Y = sc.p(*anchor3)
    ex, ey = X + dx, Y + dy
    tx = ex + (run if align == "start" else -run)
    sc.raw(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="2.6" fill="{GREEN}" stroke="none"/>')
    sc.raw(f'<polyline points="{X:.1f},{Y:.1f} {ex:.1f},{ey:.1f} {tx:.1f},{ey:.1f}" fill="none" stroke="{GREEN}" stroke-width="1"/>')
    sc.text(ex, ey - 6, label, size=17, anchor=align, weight=600, fill=GREEN)


def desk(sc, w=40, d=30):
    sc.box(0, 0, 70, w, d, 3)  # 책상 뒤쪽 모서리 부분만


def pole_and_arm(sc, x, y, z0):
    sc.bar([(x, y, z0), (x, y, 118)], w=6)
    sc.bar([(x, y, 108), (x + 12, y + 5, 110), (x + 20, y + 4, 111)], w=4.6)
    sc.box(x + 19, y + 2, 107, 2, 6, 8, sw=.9)  # VESA 플레이트


def clamp():
    sc = Scene(scale=3.0)
    sc.box(-4, -5, 56, 48, 2, 40)        # 파티션 (책상 뒤)
    sc.box(16, -3, 62, 6, 3, 14)          # 클램프 기둥: 책상 끝 뒤로 나옴 → 파티션 틈
    desk(sc)
    sc.box(16, -3, 73, 6, 9, 3)           # 클램프 윗판: 책상 끝에서 60mm 안쪽까지
    pole_and_arm(sc, 19, 1.5, 76)
    # 60mm 치수선 (상판 위, 클램프 옆)
    for a, b in (((12, 0, 73), (12, 6, 73)), ((11, 0, 73), (13, 0, 73)), ((11, 6, 73), (13, 6, 73))):
        sc.line(a, b, sw=1.2, stroke=GREEN)
    note(sc, (12, 3, 73), -45, -60, "책상 끝에서 60mm 필요", align="end", run=10)
    note(sc, (36, -1.5, 68), 45, -25, "파티션과 약 30mm 틈", run=10)
    return sc.svg(extra='aria-label="클램프 방식: 책상 끝에서 60mm가 필요하고 파티션과 약 30mm 틈이 생기는 모습"', pad_extra=(175, 10, 175, 0))


def grommet():
    sc = Scene(scale=3.0)
    sc.box(-4, -2, 56, 48, 2, 40)        # 파티션: 책상에 붙여 둘 수 있음
    desk(sc)
    sc.circle_flat(19, 10, 73, 5)         # 받침판 (상판 구멍 위)
    pole_and_arm(sc, 19, 10, 73)
    note(sc, (15, 10, 73), -45, -60, "상판 구멍으로 고정", align="end", run=10)
    note(sc, (36, 0, 70), 45, -25, "뒤쪽 여유·틈 걱정 없음", run=10)
    return sc.svg(extra='aria-label="그로밋 방식: 책상 상판의 구멍으로 고정해 뒤쪽 공간이 필요 없는 모습"', pad_extra=(175, 10, 195, 0))


if __name__ == "__main__":
    open("install-clamp.svg", "w", encoding="utf-8").write(clamp())
    open("install-grommet.svg", "w", encoding="utf-8").write(grommet())
