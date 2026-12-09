"""자세 기준 그림 (평면 도식). 아이소메트릭보다 각도·거리 숫자가 정확히 읽혀야 하는 그림에 쓴다.

    python guide.py   → guide-eye-level.svg, guide-dual-layout.svg

스타일은 다른 그림과 같다: 흰 면, 먹색 1.1px 선, 설명선·라벨은 green.
"""
import math

INK = "#26272A"
GREEN = "#2F6B4F"
TINT = "#E3EDE7"  # green을 옅게 깐 면 (각도 범위)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def line(self, a, b, stroke=INK, sw=1.1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, fill="#fff", stroke=INK, sw=1.1, close=True):
        tag = "polygon" if close else "polyline"
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<{tag} points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def rect(self, x, y, w, h, rx=0, fill="#fff"):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"/>')

    def circle(self, c, r, fill="#fff", stroke=INK):
        self.add(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="{fill}" stroke="{stroke}"/>')

    def limb(self, pts, w=13):
        """윤곽선만 있는 굵은 팔다리: 먹색 굵은 선 위에 흰 선."""
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w}"/>')
        self.add(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w - 2.2:.1f}"/>')

    def text(self, x, y, t, size=15, anchor="start", weight=600, fill=GREEN):
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" stroke="none" text-anchor="{anchor}">{t}</text>')

    def dim(self, a, b, tick=6):
        """치수선: 양 끝에 짧은 세로 눈금."""
        self.line(a, b, GREEN, 1.2)
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L * tick, dx / L * tick
        for p in (a, b):
            self.line((p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny), GREEN, 1.2)

    def svg(self, label):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}">'
            f'<g fill="#fff" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round">'
            + "".join(self.parts) + "</g></svg>"
        )


def smooth(pts, closed=True, t=0.5):
    """Catmull-Rom 점들을 이어 부드러운 곡선 path d로."""
    n = len(pts)
    def g(i):
        return pts[i % n] if closed else pts[max(0, min(n - 1, i))]
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 3, p1[1] + (p2[1] - p0[1]) * t / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 3, p2[1] - (p3[1] - p1[1]) * t / 3)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + (" Z" if closed else "")


def ray(o, deg_below, length):
    """o에서 수평 오른쪽 기준 deg_below도 아래로 length만큼."""
    r = math.radians(deg_below)
    return (o[0] + math.cos(r) * length, o[1] + math.sin(r) * length)


# ---------------------------------------------------------------- 옆에서 본 자세

def eye_level():
    """실제 치수(cm)로 잡은 옆모습. 의자 45, 책상 = 팔꿈치 높이(64), 앉은 눈높이 123, 눈-화면 65cm, 24인치 화면 34cm.
    책상이 팔꿈치 높이면 받침대 모니터는 너무 낮아서 모니터암으로 올린 모습으로 그린다."""
    K, X0, FLOOR = 3.0, 70, 440
    c = Canvas(640, 470)

    def P(x, y):  # cm → px (x: 등받이 앞에서 오른쪽, y: 바닥에서 위)
        return (X0 + x * K, FLOOR - y * K)

    def tube(pts_cm, w_cm):
        c.limb([P(*q) for q in pts_cm], w=w_cm * K)

    def box(x, y, w, h, rx=2):  # 왼쪽 아래 (x, y) 기준
        X, Y = P(x, y + h)
        c.rect(X, Y, w * K, h * K, rx=rx)

    c.line(P(-20, 0), P(170, 0))

    # 책상 (사람 뒤에 그린다)
    DESK = 64                                        # 상판 윗면 = 팔꿈치 아래쪽 높이
    box(40, DESK - 3, 82, 3)
    box(42, 0, 3, DESK - 3, rx=0)
    box(117, 0, 3, DESK - 3, rx=0)
    box(43, DESK, 26, 1.6, rx=1)                     # 키보드

    # 의자
    box(1.5, 54, 4, 44, rx=4)                        # 등받이 (허리에 닿게)
    box(-1, 46, 3.5, 14, rx=1)                       # 등받이 지지대
    box(-4, 43, 46, 4, rx=3)                         # 좌판
    box(16, 12, 3, 31, rx=0)                         # 가스 실린더
    c.line(P(-2, 8), P(37, 8)); c.line(P(17.5, 12), P(-2, 8)); c.line(P(17.5, 12), P(37, 8))
    for x in (-2, 37):
        c.circle(P(x, 4), 2.6 * K)

    # 사람 (오른쪽을 보고 바르게 앉음): 몸통·다리를 한 붓 윤곽선으로
    body = [
        (12, 112), (9, 104), (7.2, 95), (6.6, 84), (7.2, 72), (6.4, 64), (5.3, 57), (5.6, 52),
        (7.4, 48.6), (11, 47), (18, 46.7), (30, 46.8), (42, 46.6), (47.5, 46),             # 엉덩이 → 허벅지 아래
        (50.6, 43.8), (51.3, 40), (50.6, 33), (50.4, 22), (50.8, 12), (51.2, 6),           # 오금 → 종아리
        (51.8, 2.6), (54, 1.1), (60, 1), (66, 1.1), (68.3, 2.4), (67.4, 4.4), (63.5, 6.4), (60.6, 9.5),  # 발
        (59.6, 14), (59.6, 26), (60.2, 38), (60.6, 45), (59.8, 51), (57.4, 55.4), (53, 57.8),  # 정강이 앞 → 무릎
        (46, 58.8), (36, 59.3), (29, 59.8), (25.8, 62), (24.8, 67), (25.3, 78), (25.6, 88),    # 허벅지 위 → 배
        (24.6, 95.5), (22.3, 101.5), (20, 107.5), (19, 113),
    ]
    c.add(f'<path d="{smooth([P(*q) for q in body])}" fill="#fff"/>')
    head = (16, 124)
    hx, hy = P(*head)
    c.add(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{9 * K:.1f}" ry="{10.5 * K:.1f}" fill="#fff"/>')
    eye_cm = (22, 123.5)
    eye = P(*eye_cm)
    c.circle(eye, 2.2, fill=INK, stroke="none")
    # 팔: 위팔은 몸통 옆으로 내리고, 아래팔은 키보드로
    arm = [
        (10.6, 101), (9.6, 92), (9.4, 82), (9.8, 74), (10.8, 68.6), (12.8, 65.3), (15.8, 63.7),  # 위팔 뒤 → 팔꿈치
        (19.5, 63.6), (26, 64), (34, 64.5), (42, 65), (47.5, 65.4), (50.6, 66),             # 아래팔 아래 (수평)
        (52, 68), (50.6, 70.2), (47, 70.6), (40, 70.6), (32, 70.4), (25.5, 70.4), (21.5, 70.8),  # 손 → 아래팔 위
        (19, 72.4), (17.9, 76.5), (17.6, 85), (17.4, 94), (16.6, 101), (14, 104),
    ]
    c.add(f'<path d="{smooth([P(*q) for q in arm])}" fill="#fff"/>')

    # 모니터: 화면 앞면 x = 눈 + 65cm, 윗부분 = 눈높이
    sx = eye_cm[0] + 65
    box(sx, eye_cm[1] - 34, 2.4, 34, rx=2)           # 화면 (옆면)
    box(sx + 2.4, eye_cm[1] - 22, 3.6, 12, rx=2)     # 뒷면 연결부
    # 모니터암: 책상 뒤 끝 클램프 → 기둥 → 관절 팔 → 모니터 뒷면
    box(110, DESK - 8, 9, 5, rx=1)                   # 클램프 (상판 아래)
    box(110, DESK, 9, 2.4, rx=1)                     # 클램프 받침
    tube([(114.5, DESK + 2), (114.5, 104)], 3.2)     # 기둥
    tube([(114.5, 102), (102, 108)], 3)              # 팔 1
    tube([(102, 108), (sx + 7, eye_cm[1] - 16)], 3)  # 팔 2
    c.circle(P(102, 108), 2.2 * K)                   # 관절
    c.circle(P(114.5, 102), 2.2 * K)

    # 시선 범위 10~15도
    reach = P(sx, 0)[0] - eye[0]
    p10 = ray(eye, 10, reach / math.cos(math.radians(10)))
    p15 = ray(eye, 15, reach / math.cos(math.radians(15)))
    c.poly([eye, p10, p15], fill=TINT, stroke="none")
    c.line(eye, p10, GREEN, 1.1)
    c.line(eye, p15, GREEN, 1.1)

    # 눈높이 수평선과 라벨
    top = P(sx, eye_cm[1])
    c.line(eye, (top[0] + 140, eye[1]), GREEN, 1.1, dash="5 4")
    c.text(top[0] + 22, eye[1] - 10, "화면 윗부분 = 눈높이")
    c.text(top[0] + 22, eye[1] + 18, "(같거나 살짝 아래)", size=13, weight=500)

    # 각도 라벨: 부채꼴 가운데에서 아래 빈 곳으로
    mid = ray(eye, 12.5, reach * 0.45)
    c.circle(mid, 2.6, fill=GREEN, stroke="none")
    ly = P(0, 101)[1]
    c.line(mid, (mid[0], ly), GREEN, 1)
    c.line((mid[0], ly), (mid[0] + 92, ly), GREEN, 1)
    c.text(mid[0] + 6, ly + 20, "시선은 아래로")
    c.text(mid[0] + 6, ly + 40, "10~15°")

    # 팔꿈치 = 책상 높이
    c.line(P(9, DESK), P(40, DESK), GREEN, 1.1, dash="4 3")
    c.circle(P(40, DESK), 2.6, fill=GREEN, stroke="none")
    c.line(P(40, DESK), P(68, DESK - 12), GREEN, 1)
    c.line(P(68, DESK - 12), P(108, DESK - 12), GREEN, 1)
    lx, ly = P(69, DESK - 12)
    c.text(lx, ly - 6, "팔꿈치 = 책상 높이", size=14)
    c.text(lx, ly + 16, "화면은 모니터암으로 올림", size=13, weight=500)

    # 거리 치수선 (머리 위)
    dim_y = P(0, 140)[1]
    c.dim((eye[0], dim_y), (top[0], dim_y))
    c.line((eye[0], dim_y + 4), (eye[0], P(0, 134)[1]), GREEN, 1, dash="3 3")
    c.line((top[0], dim_y + 4), (top[0], top[1] - 4), GREEN, 1, dash="3 3")
    c.text((eye[0] + top[0]) / 2, dim_y - 10, "눈과 화면 사이 40cm 이상 · 팔 길이 정도", anchor="middle")

    return c.svg("옆에서 본 바른 모니터 위치: 화면 윗부분은 눈높이, 시선은 아래로 10~15도, 눈과 화면 사이는 40cm 이상. 책상은 팔꿈치 높이이고 화면은 모니터암으로 올렸다")


# ---------------------------------------------------------------- 위에서 본 듀얼 배치

def monitor_top(c, inner, deg, side, w=150):
    """위에서 본 모니터 한 대. inner: 안쪽 끝, side: +1이면 오른쪽으로 뻗음, deg: 사용자 쪽으로 돌린 각도."""
    r = math.radians(deg)
    outer = (inner[0] + side * w * math.cos(r), inner[1] + w * math.sin(r))
    nx, ny = side * math.sin(r), -math.cos(r)  # 화면 뒤쪽(사용자 반대) 방향
    back = [(outer[0] + nx * 8, outer[1] + ny * 8), (inner[0] + nx * 8, inner[1] + ny * 8)]
    c.poly([inner, outer, back[0], back[1]])
    # 받침 (뒤쪽 가운데)
    mx, my = (inner[0] + outer[0]) / 2 + nx * 8, (inner[1] + outer[1]) / 2 + ny * 8
    c.poly([(mx - 14 * math.cos(r) * side, my - 14 * math.sin(r)),
            (mx + 14 * math.cos(r) * side, my + 14 * math.sin(r)),
            (mx + 14 * math.cos(r) * side + nx * 16, my + 14 * math.sin(r) + ny * 16),
            (mx - 14 * math.cos(r) * side + nx * 16, my - 14 * math.sin(r) + ny * 16)])


def person_top(c, cx, cy):
    c.add(f'<ellipse cx="{cx}" cy="{cy + 22}" rx="46" ry="15" fill="#fff"/>')  # 어깨
    c.circle((cx, cy), 17)                                                     # 머리


def fan(c, o, half_deg, length):
    a = math.radians(half_deg)
    left = (o[0] - math.sin(a) * length, o[1] - math.cos(a) * length)
    right = (o[0] + math.sin(a) * length, o[1] - math.cos(a) * length)
    c.add(
        f'<path d="M{o[0]:.1f},{o[1]:.1f} L{left[0]:.1f},{left[1]:.1f} '
        f'A{length},{length} 0 0 1 {right[0]:.1f},{right[1]:.1f} Z" fill="{TINT}" stroke="none"/>'
    )
    c.line(o, left, GREEN, 1.1, dash="5 4")
    c.line(o, right, GREEN, 1.1, dash="5 4")
    return left, right


def dual_layout():
    c = Canvas(760, 380)
    panels = [(190, "주로 한 화면을 쓸 때", "주 화면은 정면, 보조 화면은 옆"),
              (570, "두 화면을 비슷하게 쓸 때", "이음매를 정면, 양쪽을 안쪽으로")]
    head_y, mon_y = 292, 100
    for i, (cx, title, sub) in enumerate(panels):
        c.rect(cx - 178, 46, 356, 214, rx=10, fill="#fff")  # 책상 상판
        left, right = fan(c, (cx, head_y), 35, 232)
        if i == 0:
            c.line((cx, head_y - 20), (cx, mon_y + 12), GREEN, 1, dash="2 4")
            monitor_top(c, (cx - 65, mon_y), 0, +1, w=130)     # 주 화면 (정면)
            monitor_top(c, (cx + 69, mon_y), 32, +1, w=88)    # 보조 화면
        else:
            monitor_top(c, (cx + 2, mon_y), 18, +1, w=135)
            monitor_top(c, (cx - 2, mon_y), 18, -1, w=135)
            c.line((cx, head_y - 20), (cx, mon_y + 12), GREEN, 1, dash="2 4")
        person_top(c, cx, head_y)
        a = math.radians(35)
        c.text(cx + math.sin(a) * 120 + 10, head_y - math.cos(a) * 120, "35°", size=14, anchor="start")
        c.text(cx - math.sin(a) * 120 - 10, head_y - math.cos(a) * 120, "35°", size=14, anchor="end")
        c.text(cx, 362, title, size=16, anchor="middle", fill=INK, weight=700)
        c.text(cx, 30, sub, size=14, anchor="middle")
    return c.svg("위에서 본 듀얼 모니터 배치: 한 화면을 주로 쓰면 그 화면을 정면에, 두 화면을 비슷하게 쓰면 이음매를 정면에 두고 좌우 35도 안쪽에 둔다")


if __name__ == "__main__":
    open("guide-eye-level.svg", "w", encoding="utf-8").write(eye_level())
    open("guide-dual-layout.svg", "w", encoding="utf-8").write(dual_layout())
