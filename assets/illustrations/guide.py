"""자세 기준 그림 (평면 도식). 아이소메트릭보다 각도·거리 숫자가 정확히 읽혀야 하는 그림에 쓴다.

    python guide.py   → guide-eye-level.svg, guide-dual-layout.svg

스타일은 다른 그림과 같다: 흰 면, 먹색 1.1px 선, 설명선·라벨은 green.
사람은 픽토그램 방식(2026-12-11): 몸통에 이어 붙인 원 머리, 끝이 둥근 막대 몸통·팔다리, 실제 cm 비율.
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

    # 사람 (오른쪽을 보고 바르게 앉음): 픽토그램 방식. 원 머리, 끝이 둥근 막대 몸통·팔·다리 (발은 따로 없이 둥근 끝).
    # 머리·몸통·다리는 하나의 실루엣: 먹색 굵은 선을 먼저 모두 깔고 그 위에 흰 면을 모두 깔아 윤곽을 합친다.
    head = (16, 124)
    HEAD_R = 13   # 픽토그램답게 실제(약 11.5)보다 조금 크게. 눈높이 123.5는 그대로
    hx, hy = P(*head)
    sil = [([(16, 54), (51, 54), (54.5, 7.1)], 13),           # 허벅지 → 무릎 → 정강이. 발 없이 둥근 끝이 바닥에 닿는다
           ([(14, 56), (15, 100)], 18)]                       # 몸통 (등은 등받이에 붙임)
    for white in (False, True):
        for pts, w in sil:
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in (P(*q) for q in pts))
            sw = w * K - 2.2 if white else w * K
            c.add(f'<path d="{d}" fill="none" stroke="{"#fff" if white else INK}" stroke-width="{sw:.1f}"/>')
        r = HEAD_R * K + (-0.55 if white else 0.55)
        c.add(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r:.1f}" fill="#fff" stroke="none"/>' if white
              else f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r:.1f}" fill="{INK}" stroke="none"/>')
    eye_cm = (22, 123.5)
    eye = P(*eye_cm)
    c.circle(eye, 2.2, fill=INK, stroke="none")
    tube([(18, 97), (24.5, 71), (49, 69.5)], 10)                   # 위팔 → 팔꿈치 → 아래팔 (키보드 위)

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
    c.line((eye[0], dim_y + 4), (eye[0], P(0, 138)[1]), GREEN, 1, dash="3 3")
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
    """위에서 본 픽토그램: 끝이 둥근 어깨 막대 + 머리 원."""
    c.limb([(cx - 34, cy + 24), (cx + 34, cy + 24)], w=28)  # 어깨
    c.circle((cx, cy), 17)                                  # 머리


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


# ---------------------------------------------------------------- 키보드: 위에서 본 손목 (일자 vs 분리형)

def _rot(p, deg, o=(0, 0)):
    r = math.radians(deg)
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * math.cos(r) - y * math.sin(r), o[1] + x * math.sin(r) + y * math.cos(r))


HAND_SHAPES = [
    '<rect x="-32" y="-30" width="64" height="38" rx="6"/>',                          # 손목
    '<rect x="-42" y="-88" width="84" height="80" rx="20"/>',                         # 손바닥
    '<rect x="21.8" y="-150" width="19.4" height="84" rx="9.7"/>',                    # 검지
    '<rect x="0.6" y="-164" width="19.6" height="98" rx="9.8"/>',                     # 중지 (가장 김)
    '<rect x="-19.6" y="-156" width="18.6" height="90" rx="9.3"/>',                   # 약지
    '<rect x="-39.4" y="-130" width="18.2" height="64" rx="9.1"/>',                   # 새끼 (가장 짧음)
    '<rect x="-11" y="-68" width="22" height="70" rx="11" transform="translate(28,-26) rotate(38)"/>',  # 엄지: 손바닥 옆에 붙어 안쪽(스페이스바)으로
]


def kbd_top():
    """위에서 내려다본 키보드와 두 손 (선 그림, 손을 크게). 단위 cm, y는 앞쪽(화면 위).
    손은 단순 실루엣 왼손 하나를 <symbol>로 두고 오른손은 반전해 <use>로 쓴다 (네 손 모양이 같다).
    왼쪽: 일자 키보드 — 팔은 안쪽으로 비스듬히, 손은 바깥으로 꺾임.
    오른쪽: 분리형 — 키보드 반쪽이 팔 방향으로 기울어 팔과 손이 일직선."""
    K = 11.0
    c = Canvas(760, 440)
    base = 418
    T = 1.2 / K                                   # 윤곽선 두께 (cm)
    NS = 'vector-effect="non-scaling-stroke"'

    def gopen(cx, at, rot, mirror=False):
        x, y = cx + at[0] * K, base - at[1] * K
        m = " scale(-1,1)" if mirror else ""
        return f'<g transform="translate({x:.1f},{y:.1f}) scale({K},{-K}) rotate({rot:.2f}){m}">'

    def keys(x0, x1, y0, rows=5, pitch=1.95, space=None):
        out = [f'<rect x="{x0 - 0.8:.2f}" y="{y0 - 0.8:.2f}" width="{x1 - x0 + 1.6 - 0.35:.2f}" height="{rows * pitch + 1.2:.2f}" rx="0.9" fill="#fff" {NS}/>']
        for r in range(rows):
            y = y0 + r * pitch
            x = x0 + (0.5 * pitch if r in (1, 3) else 0)
            while x + 1.6 <= x1 + 1e-6:
                if r == 0 and space and space[0] - 1.6 < x < space[1]:
                    x += pitch
                    continue
                out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="1.6" height="1.55" rx="0.3" fill="#fff" {NS}/>')
                x += pitch
            if r == 0 and space:
                out.append(f'<rect x="{space[0]:.2f}" y="{y:.2f}" width="{space[1] - space[0]:.2f}" height="1.55" rx="0.3" fill="#fff" {NS}/>')
        return "".join(out)

    # 손: 왼손 하나를 <symbol>로 정의하고(손등이 보임, 손목 원점, 손가락은 화면 위쪽 -y, 엄지는 +x = 안쪽),
    # 오른손은 scale(-1,1)로 반전해 <use>로 재사용한다. 단위는 화면 px.
    # 실루엣: 같은 도형을 먹색 테두리(2.4px)로 먼저 깔고 흰 면을 덮어 바깥 윤곽만 남긴다.
    shapes = "".join(HAND_SHAPES)
    c.add('<defs><symbol id="bd-kbd-hand" overflow="visible">'
          f'<g fill="{INK}" stroke="{INK}" stroke-width="2.4">{shapes}</g>'
          f'<g fill="#fff" stroke="none">{shapes}</g>'
          '</symbol></defs>')

    def arm(at, rot):
        body = '<rect x="-30" y="0" width="60" height="360"/>'
        return (f'<g transform="translate({at[0]:.1f},{at[1]:.1f}) rotate({rot:.1f})">'
                f'<g fill="{INK}" stroke="{INK}" stroke-width="2.4">{body}</g><g fill="#fff" stroke="none">{body}</g></g>')

    def hand(at, rot, side):
        m = " scale(-1,1)" if side > 0 else ""          # 오른손 = 왼손 반전
        return f'<use href="#bd-kbd-hand" transform="translate({at[0]:.1f},{at[1]:.1f}) rotate({rot:.1f}){m}"/>'

    def hands(cx, split, tilt=13):
        """화면 각도(+ = 시계 방향). 왼손(side -1) 기준 값에 -side를 곱해 오른손에 쓴다."""
        items = []
        for side in (-1, 1):
            wx = side * 6.8
            at = (cx + wx * K, base - 12.5 * K)
            if split:
                rot_arm = rot_hand = -side * tilt                      # 팔·손 모두 키보드 기울기와 같은 각
                # 중지 끝이 키보드 반쪽 가운데에 오도록 손목 위치를 거꾸로 계산
                kc = (cx + side * 9.4 * K, base - 25.5 * K)
                r = math.radians(rot_hand)
                at = (kc[0] - math.sin(r) * 14.5 * K, kc[1] + math.cos(r) * 14.5 * K)
            else:
                ex = side * 15.5                                        # 팔꿈치는 바깥 아래
                rot_arm = math.degrees(math.atan2(wx - ex, 24.5))       # 팔은 안쪽으로 비스듬히
                rot_hand = side * 9                                     # 손은 바깥으로 꺾임
            items.append((at, rot_arm, rot_hand, side))
        for at, rot_arm, _, _ in items:
            c.add(arm(at, rot_arm))
        for at, _, rot_hand, side in items:
            c.add(hand(at, rot_hand, side))
        for at, rot_arm, _, _ in items:                                  # 초록 점선 = 팔이 향하는 방향
            r = math.radians(rot_arm)
            b = (at[0] + math.sin(r) * 13 * K, at[1] - math.cos(r) * 13 * K)
            c.line(at, b, GREEN, 1.3, dash="5 4")
            c.circle(at, 3.2, fill=GREEN, stroke="none")


    L, R = 195, 560
    c.add(gopen(L, (0, 0), 0) + keys(-15.5, 15.5, 19.5, space=(-6, 6)) + "</g>")
    hands(L, False)
    for side in (-1, 1):
        sp = (-5.6, 1.5) if side < 0 else (-1.5, 5.6)
        c.add(gopen(R, (side * 9.4, 25.5), side * 13) + keys(-6.6, 6.6, -5.5, space=sp) + "</g>")
    hands(R, True)

    c.text(L, 26, "일자 키보드", size=16, anchor="middle", fill=INK, weight=700)
    c.text(L, 48, "팔은 안쪽으로, 손은 바깥으로 → 손목이 꺾임", size=13.5, anchor="middle")
    c.text(R, 26, "분리형 키보드", size=16, anchor="middle", fill=INK, weight=700)
    c.text(R, 48, "키보드가 팔 방향으로 기울어 팔과 손이 일직선", size=13.5, anchor="middle")
    return c.svg("위에서 내려다본 키보드와 두 손: 일자 키보드는 팔과 손 방향이 어긋나 손목이 바깥으로 꺾이고, 분리형 키보드는 팔과 손이 일직선이 된다")


# ---------------------------------------------------------------- 키보드: 옆에서 본 손목 (받침다리 vs 손목 받침)

def kbd_side():
    K = 9
    c = Canvas(760, 250)
    base = 215

    def panel(x0, palm):
        def P(x, y):
            return (x0 + x * K, base - y * K)

        def tube(pts, w):
            c.limb([P(*q) for q in pts], w=w * K)

        c.line(P(-18, 0), P(21, 0))                    # 책상
        if palm:
            # 손목 받침 + 낮은 키보드 (기본 0°)
            c.add(f'<rect x="{P(-2, 2.6)[0]:.1f}" y="{P(-2, 2.6)[1]:.1f}" width="{9 * K:.1f}" height="{2.6 * K:.1f}" rx="{1.3 * K:.1f}" fill="#fff"/>')
            c.poly([P(7, 0), P(20, 0), P(20, 2.6), P(7, 2.4)])
            for x in range(8, 20, 2):
                c.poly([P(x, 2.45), P(x + 1.6, 2.5), P(x + 1.6, 3.2), P(x, 3.15)])
            wrist, hand = (1.5, 5.1), (13, 5.6)
            tube([(-17, 6.2), wrist], 5)
            tube([wrist, hand], 4)
        else:
            # 뒤쪽 다리를 세운 일자 키보드 (+ 기울기)
            c.poly([P(4, 0), P(19.5, 0), P(19.5, 4.2), P(4, 1.8)])
            c.line(P(18.5, 0), P(18.5, 1.6))           # 다리
            for i, x in enumerate(range(5, 19, 2)):
                y = 1.8 + (x - 4) * (2.4 / 15.5)
                c.poly([P(x, y), P(x + 1.6, y + 0.25), P(x + 1.6, y + 0.95), P(x, y + 0.7)])
            wrist, hand = (2.5, 4.4), (12, 7.4)
            tube([(-17, 5.4), wrist], 5)
            tube([wrist, hand], 4)
        c.circle(P(*wrist), 3, fill=GREEN, stroke="none")
        return P

    P1 = panel(182, False)
    P2 = panel(562, True)
    c.text(205, 34, "뒤쪽 다리를 세운 일자 키보드", size=15, anchor="middle", fill=INK, weight=700)
    c.text(205, 56, "손끝이 올라가며 손목이 위로 꺾이기 쉬움", size=13.5, anchor="middle")
    c.text(585, 34, "손목 받침이 붙은 키보드 (K860 기본 0°)", size=15, anchor="middle", fill=INK, weight=700)
    c.text(585, 56, "손목을 받침에 얹어 팔과 손이 곧게", size=13.5, anchor="middle")
    w = P1(2.5, 4.4)
    c.line(w, (w[0] - 30, w[1] + 38), GREEN, 1)
    c.line((w[0] - 30, w[1] + 38), (w[0] - 130, w[1] + 38), GREEN, 1)
    c.text(w[0] - 128, w[1] + 32, "위로 꺾인 손목", size=13)
    return c.svg("옆에서 본 키보드와 손목: 뒤쪽 다리를 세운 일자 키보드는 손목이 위로 꺾이기 쉽고, 손목 받침이 붙은 키보드는 팔과 손이 곧게 이어진다")


# ---------------------------------------------------------------- 마우스: 잡는 모양 (뒤에서 본 단면)
def mouse_grip():
    """사용자 뒤에서 오른손을 내려다본 단면. 손(손바닥·손가락)은 두꺼운 막대, 엄지는 작은 원.
    왼쪽: 일반 마우스 — 손바닥이 바닥을 향함. 오른쪽: 버티컬 마우스 — 손을 옆으로 세워 악수하듯."""
    c = Canvas(760, 330)
    desk = 270

    def bar(center, length, thick, deg):
        x, y = center
        return (f'<rect x="{-length / 2:.1f}" y="{-thick / 2:.1f}" width="{length:.1f}" height="{thick:.1f}" rx="{thick / 2:.1f}" '
                f'transform="translate({x:.1f},{y:.1f}) rotate({deg:.1f})"/>')

    # 왼쪽: 일반 마우스
    L = 190
    c.line((L - 150, desk), (L + 150, desk))
    c.add(f'<path d="M{L - 58},{desk} C{L - 58},{desk - 60} {L + 58},{desk - 60} {L + 58},{desk} Z"/>')
    c.add(bar((L + 4, desk - 60), 150, 30, -4))                         # 손바닥이 아래로, 거의 수평
    c.circle((L - 70, desk - 30), 15)                                    # 엄지: 마우스 왼쪽 옆
    c.line((L - 100, desk - 60 + 7), (L + 110, desk - 60 - 7.7), GREEN, 1.3, dash="5 4")
    # 오른쪽: 버티컬 마우스 (단추 면이 오른쪽 위로 기운 높은 몸체)
    R = 570
    c.line((R - 150, desk), (R + 150, desk))
    c.add(f'<path d="M{R - 40},{desk} L{R + 52},{desk} L{R + 52},{desk - 18} L{R - 2},{desk - 112} '
          f'C{R - 22},{desk - 112} {R - 40},{desk - 60} {R - 40},{desk} Z"/>')
    ang = math.degrees(math.atan2(94, 54))                               # 단추 면 기울기 (수평 기준)
    mx, my = R + 25, desk - 65                                           # 단추 면 가운데
    L2 = math.hypot(94, 54)
    nx, ny = 94 / L2, -54 / L2                                           # 바깥쪽(오른쪽 위) 법선
    cx, cy = mx + nx * 17, my + ny * 17
    c.add(bar((cx, cy), 150, 30, ang))                                   # 손바닥·손가락이 단추 면을 따라 섬
    c.circle((R - 52, desk - 52), 15)                                    # 엄지: 마우스 왼쪽 옆
    ux, uy = -54 / L2, -94 / L2                                          # 단추 면 방향 (왼쪽 위)
    d = 105
    c.line((cx - ux * d, cy - uy * d), (cx + ux * d, cy + uy * d), GREEN, 1.3, dash="5 4")

    c.text(L, 30, "일반 마우스", size=16, anchor="middle", fill=INK, weight=700)
    c.text(L, 52, "손바닥이 바닥을 향하게 아래팔을 비틀어 잡음", size=13.5, anchor="middle")
    c.text(R, 30, "버티컬 마우스", size=16, anchor="middle", fill=INK, weight=700)
    c.text(R, 52, "손을 옆으로 세워 악수하듯 잡음", size=13.5, anchor="middle")
    c.text(380, 318, "뒤에서 내려다본 오른손 단면 · 초록 점선 = 손바닥 면", size=12.5, anchor="middle", weight=500)
    return c.svg("일반 마우스는 손바닥이 바닥을 향하고, 버티컬 마우스는 손을 옆으로 세워 악수하듯 잡는 모습을 뒤에서 본 그림")


# ---------------------------------------------------------------- 마우스: 손 길이 재는 법
def hand_size():
    """손등 실루엣(kbd_top과 같은 손 모양) + 손목 주름~가운뎃손가락 끝 치수선, 오른쪽에 고르는 순서."""
    c = Canvas(760, 330)
    S = 1.6
    shapes = "".join(HAND_SHAPES)
    hx, hy = 290, 300                                   # 손목 원점
    c.add(f'<g transform="translate({hx},{hy}) scale({S})"><g fill="{INK}" stroke="{INK}" stroke-width="{2.4 / S:.2f}">{shapes}</g>'
          f'<g fill="#fff" stroke="none">{shapes}</g></g>')
    crease = hy - 8 * S                                 # 손목 주름 (손바닥 아래 끝)
    tip = hy - 164 * S                                  # 가운뎃손가락 끝
    mid_x = hx + 10.4 * S
    c.line((hx - 106, crease), (hx + 80, crease), GREEN, 1.3, dash="5 4")
    x = hx - 100
    c.line((mid_x, tip), (x - 6, tip), GREEN, 1)
    c.line((x, tip), (x, crease), GREEN, 1.4)
    for yy, dy in ((tip, 1), (crease, -1)):
        c.poly([(x, yy), (x - 4, yy + 8 * dy), (x + 4, yy + 8 * dy)], fill=GREEN, stroke="none")
    c.text(x - 12, (tip + crease) / 2 - 14, "손 길이", size=15, anchor="end", weight=700)
    c.text(x - 12, (tip + crease) / 2 + 6, "손목 주름부터", size=12.5, anchor="end", weight=500)
    c.text(x - 12, (tip + crease) / 2 + 24, "가운뎃손가락 끝까지", size=12.5, anchor="end", weight=500)

    tx = 480
    c.text(tx, 70, "마우스 고르는 순서", size=16, fill=INK, weight=700)
    steps = ["손을 펴고 손 길이를 잰다", "상세페이지의 마우스 길이·높이를 본다", "손바닥 전체가 얹히는지 떠올려 본다", "가능하면 매장에서 직접 쥐어 본다"]
    for i, t in enumerate(steps):
        y = 110 + i * 42
        c.circle((tx + 11, y - 5), 11, fill=GREEN, stroke="none")
        c.add(f'<text x="{tx + 11}" y="{y}" font-size="13" font-weight="700" fill="#fff" stroke="none" text-anchor="middle">{i + 1}</text>')
        c.text(tx + 30, y, t, size=14, fill=INK, weight=500)
    return c.svg("손 길이는 손목 주름에서 가운뎃손가락 끝까지 재고, 마우스 길이·높이와 비교해 고른다는 그림")


# ---------------------------------------------------------------- 독서대: 읽으면서 필기할 때 (옆모습)
def _sit(c, P, K, hand):
    """앉은 사람 픽토그램 (eye_level과 같은 cm 비율). hand = 손이 놓이는 곳. 눈 위치를 돌려준다."""
    sil = [([(16, 54), (51, 54), (54.5, 7.1)], 13), ([(14, 56), (15, 100)], 18)]
    hx, hy = P(16, 124)
    for white in (False, True):
        for pts, w in sil:
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in (P(*q) for q in pts))
            c.add(f'<path d="{d}" fill="none" stroke="{"#fff" if white else INK}" stroke-width="{w * K - (2.2 if white else 0):.1f}"/>')
        r = 13 * K + (-0.55 if white else 0.55)
        c.add(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r:.1f}" fill="{"#fff" if white else INK}" stroke="none"/>')
    eye = P(22, 123.5)
    c.circle(eye, 2.2, fill=INK, stroke="none")
    c.limb([P(18, 97), P(26, 73), P(*hand)], w=10 * K)
    return eye


def stand_write():
    K = 2.7
    c = Canvas(760, 452)
    floor, D = 432, 64

    def slab(P, a, deg, length, th):
        """a(아래 앞 모서리)에서 deg도로 세운 판. 윗면 위의 점을 돌려주는 함수를 돌려준다."""
        r = math.radians(deg)
        u, n = (math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r))
        at = lambda s, h=0: (a[0] + u[0] * s + n[0] * h, a[1] + u[1] * s + n[1] * h)
        c.poly([P(*at(0)), P(*at(length)), P(*at(length, th)), P(*at(0, th))])
        return at

    def panel(x0, two):
        P = lambda x, y: (x0 + x * K, floor - y * K)
        c.line(P(-10, 0), P(116, 0))
        X, Y = P(38, D); c.rect(X, Y, 76 * K, 3 * K, rx=2)
        for x in (40, 109):
            X, Y = P(x, D - 3); c.rect(X, Y, 3 * K, (D - 3) * K)
        X, Y = P(-4, 47); c.rect(X, Y, 44 * K, 4 * K, rx=3)          # 좌판
        X, Y = P(1.5, 98); c.rect(X, Y, 4 * K, 44 * K, rx=4)         # 등받이
        X, Y = P(16, 43); c.rect(X, Y, 3 * K, 43 * K)
        c.line(P(2, 0.4), P(33, 0.4))
        if two:
            at = slab(P, (44, D + 1), 14, 34.5, 1.5)                  # 필기대
            c.line(P(*at(33)), P(at(33)[0], D))
            note = [at(5, 1.5), at(26, 1.5), at(26, 2.5), at(5, 2.5)]
            c.line(P(88, D), P(84, D + 32)); c.line(P(91, D), P(87, D + 32))
            up = slab(P, (80, D + 20), 66, 29.5, 1.5)
        else:
            note = [(44, D), (65, D), (65, D + 1), (44, D + 1)]
            X, Y = P(76, D + 1.4); c.rect(X, Y, 23.3 * K, 1.4 * K, rx=1)
            c.line(P(80, D + 1.4), P(83, D + 22)); c.line(P(97, D + 1.4), P(86, D + 27))
            up = slab(P, (79, D + 19.5), 66, 23.3, 1.5)
        c.poly([P(*q) for q in note])
        c.poly([P(*up(1, 1.5)), P(*up(22, 1.5)), P(*up(22, 4)), P(*up(1, 4))])   # 책
        c.line(P(*up(0, 0)), P(*up(0, 5.5)))                          # 책 받침턱
        n = ((note[2][0] + note[3][0]) / 2, (note[2][1] + note[3][1]) / 2)
        eye = _sit(c, P, K, (n[0] - 3, n[1] + 5))
        b = P(*up(12, 4))
        c.line(eye, b, GREEN, 1.2, dash="5 4")
        m = P(n[0] + 6, n[1])
        c.line(eye, m, GREEN, 1.2, dash="5 4")
        for q in (b, m):
            c.circle(q, 2.8, fill=GREEN, stroke="none")
        return P

    P1, P2 = panel(40, False), panel(424, True)
    for P, t, s in ((P1, "독서대 + 책상에서 필기", "책은 세웠지만 필기는 책상 바닥"),
                    (P2, "2단 독서대의 필기대에서 필기", "필기하는 면도 함께 올라오고 기울어짐")):
        x = P(53, 0)[0]
        c.text(x, 26, t, size=16, anchor="middle", fill=INK, weight=700)
        c.text(x, 48, s, size=13.5, anchor="middle")
    return c.svg("옆에서 본 필기 자세: 휴대용 독서대는 책만 세워지고 필기는 책상 바닥에서 하지만, 2단 독서대는 필기하는 면도 함께 올라오고 기울어진다")


# ---------------------------------------------------------------- 독서대: 책상에서 차지하는 자리 (위에서, 실제 비율)
def stand_space():
    K = 2.75
    c = Canvas(760, 262)

    def panel(x0, name, w, d, note):
        R = lambda x, y, ww, dd, rx=2, fill="#fff": c.rect(x0 + x * K, 62 + y * K, ww * K, dd * K, rx=rx, fill=fill)
        c.text(x0 + 60 * K, 24, name, size=16, anchor="middle", fill=INK, weight=700)
        c.text(x0 + 60 * K, 46, note, size=13.5, anchor="middle")
        R(0, 0, 120, 60, rx=4)
        R(3, 8, 54, 4); R(21, 12, 18, 9)                 # 24인치 모니터(가로 54cm)와 받침
        R(8, 38, 44, 13, rx=3)                           # 키보드
        x, y = 59 + (60 - w) / 2, 10
        R(x, y, w, d, rx=3, fill=TINT)
        yy = 62 + (y + d) * K + 16
        c.dim((x0 + x * K, yy), (x0 + (x + w) * K, yy))
        c.text(x0 + (x + w / 2) * K, yy + 23, f"가로 {'약 30' if w < 40 else '60'}cm", size=14, anchor="middle")
        c.text(x0 + (x + w / 2) * K, 62 + (y + d / 2) * K + 5, "독서대", size=14, anchor="middle", fill=INK)
        c.text(x0 + 30 * K, 62 + 32 * K, "모니터", size=12.5, anchor="middle", fill=INK, weight=500)
        c.text(x0 + 30 * K, 62 + 46 * K, "키보드", size=12.5, anchor="middle", fill=INK, weight=500)

    panel(30, "루시아 높이조절 독서대", 29.7, 23.3, "모니터 옆 A4 한 장 자리")
    panel(400, "이룸 PL260", 60, 34.5, "가로 120cm 책상의 절반")
    return c.svg("위에서 본 가로 120cm 책상: 루시아 독서대는 모니터 옆에 약 30cm, 이룸 PL260은 책상 절반인 60cm를 차지한다")


# ---------------------------------------------------------------- 의자 vs 스탠딩 데스크: 바꾸는 순서 (계단)
def priority_steps():
    c = Canvas(760, 300)
    floor = 272
    steps = [("의자 조절", "돈 안 듦"), ("화면 높이", "받침대·모니터암"), ("키보드·마우스", "몸 가까이"),
             ("의자 교체", "조절이 안 될 때"), ("스탠딩 데스크", "서서 일할 수 있을 때")]
    w, gap = 136, 8
    for i, (name, note) in enumerate(steps):
        x = 26 + i * (w + gap)
        h = 46 + i * 38
        c.rect(x, floor - h, w, h, rx=6, fill=TINT if i == 0 else "#fff")
        c.text(x + w / 2, floor - h + 28, name, size=15.5, anchor="middle", fill=INK, weight=700)
        c.text(x + w / 2, floor - h - 12, note, size=13, anchor="middle")
    c.line((14, floor), (746, floor))
    c.line((40, 34), (300, 34), GREEN, 1.2)
    c.poly([(300, 29), (310, 34), (300, 39)], fill=GREEN, stroke=GREEN)
    c.text(40, 22, "먼저 할 것", size=13, fill=GREEN)
    c.text(722, 22, "비용과 조건이 커짐", size=13, anchor="end")
    return c.svg("허리가 불편할 때 바꾸는 순서: 의자 조절, 화면 높이, 키보드와 마우스, 의자 교체, 스탠딩 데스크. 뒤로 갈수록 비용과 조건이 커진다")


# ---------------------------------------------------------------- 의자 점검 기준 (옆에서, 실제 cm 비율)
def chair_check():
    K = 2.75
    c = Canvas(760, 452)
    floor, D, x0 = 424, 65, 250
    P = lambda x, y: (x0 + x * K, floor - y * K)
    c.line(P(-30, 0), P(120, 0))
    X, Y = P(40, D); c.rect(X, Y, 76 * K, 3 * K, rx=2)                  # 책상
    X, Y = P(110, D - 3); c.rect(X, Y, 3 * K, (D - 3) * K)
    X, Y = P(-4, 47); c.rect(X, Y, 44 * K, 4 * K, rx=3)                 # 좌판
    X, Y = P(1.5, 98); c.rect(X, Y, 4 * K, 44 * K, rx=4)                # 등받이
    X, Y = P(16, 43); c.rect(X, Y, 3 * K, 43 * K)
    c.line(P(2, 0.4), P(33, 0.4))
    _sit(c, P, K, (60, 67))
    X, Y = P(1.5, 76); c.rect(X, Y, 3.5 * K, 16 * K, rx=2, fill=TINT)   # 요추 받침 (등받이 허리 부분)
    # 좌판 높이
    c.dim(P(-30, 0), P(-30, 47))
    c.text(P(-34, 0)[0], P(0, 20)[1], "좌판 높이", size=14, anchor="end")
    c.text(P(-34, 0)[0], P(0, 20)[1] + 20, "35~45cm 조절", size=14, anchor="end")
    # 좌판 깊이
    c.dim(P(5.5, 38), P(40, 38))
    c.text(P(15, 0)[0] - 4, P(0, 38)[1] + 22, "깊이 38~42cm", size=13.5, anchor="end")
    # 요추 받침
    a = P(6, 68)
    c.line(a, (a[0] - 70, a[1]), GREEN, 1.2)
    c.circle(a, 2.8, fill=GREEN, stroke="none")
    c.text(a[0] - 76, a[1] - 4, "등받이가 허리를", size=14, anchor="end")
    c.text(a[0] - 76, a[1] + 16, "받치게 (높이·각도 조절)", size=14, anchor="end")
    # 책상 높이
    b = P(116, D + 1.5)
    c.line(b, (b[0] + 30, b[1]), GREEN, 1.2)
    c.text(b[0] + 36, b[1] - 4, "책상 60~70cm", size=14)
    c.text(b[0] + 36, b[1] + 16, "팔꿈치 높이 근처", size=14)
    # 발
    f = P(56, 3)
    c.line(f, (P(116, 0)[0] + 8, f[1] - 26), GREEN, 1.2)
    c.circle(f, 2.8, fill=GREEN, stroke="none")
    c.text(P(116, 0)[0] + 14, f[1] - 30, "발바닥 전체가 바닥에", size=14)
    c.text(P(116, 0)[0] + 14, f[1] - 10, "(안 닿으면 발 받침대)", size=14)
    c.text(380, 30, "깊숙이 앉아 등을 등받이에 붙여요", size=16, anchor="middle", fill=INK, weight=700)
    return c.svg("옆에서 본 의자 점검 기준: 좌판 높이 35~45cm 조절, 좌판 깊이 38~42cm, 등받이가 허리를 받치고, 발바닥 전체가 바닥에, 책상은 팔꿈치 높이 근처")


# ---------------------------------------------------------------- 책상·의자 높이 계산 (옆에서, 실제 cm 비율)
def _height_panel(c, x0, floor, K, seat, desk, foot):
    """seat: 좌판 높이, desk: 책상 높이, foot: 발받침 높이(cm). 사람 치수는 _sit 기준(오금 47, 팔꿈치 좌판+21)."""
    lift = seat - 47
    P0 = lambda x, y: (x0 + x * K, floor - y * K)
    P = lambda x, y: (x0 + x * K, floor - (y + lift) * K)
    c.line(P0(-8, 0), P0(112, 0))
    if foot:
        X, Y = P0(38, foot); c.rect(X, Y, 26 * K, foot * K, rx=3, fill=TINT)
    X, Y = P0(40, desk); c.rect(X, Y, 70 * K, 3 * K, rx=2)
    X, Y = P0(104, desk - 3); c.rect(X, Y, 3 * K, (desk - 3) * K)
    X, Y = P(-4, 47); c.rect(X, Y, 44 * K, 4 * K, rx=3)
    X, Y = P(1.5, 98); c.rect(X, Y, 4 * K, 44 * K, rx=4)
    X, Y = P0(16, seat - 4); c.rect(X, Y, 3 * K, (seat - 4) * K)
    c.line(P0(2, 0.4), P0(33, 0.4))
    _sit(c, P, K, (58, desk - lift + 2))
    return P0, P


def height_calc():
    K = 2.6
    c = Canvas(760, 420)
    floor, x0 = 392, 250
    P0, P = _height_panel(c, x0, floor, K, 47, 68, 0)
    c.dim(P0(-22, 0), P0(-22, 47))
    c.text(P0(-26, 0)[0], P0(0, 27)[1], "A 오금 높이", size=14, anchor="end")
    c.text(P0(-26, 0)[0], P0(0, 27)[1] + 20, "= 의자 높이", size=14, anchor="end")
    c.dim(P0(-22, 47), P0(-22, 68))
    c.text(P0(-26, 0)[0], P0(0, 60)[1], "B 좌판에서", size=14, anchor="end")
    c.text(P0(-26, 0)[0], P0(0, 60)[1] + 20, "팔꿈치까지", size=14, anchor="end")
    c.dim(P0(118, 0), P0(118, 68))
    c.text(P0(122, 0)[0], P0(0, 36)[1], "A + B", size=14)
    c.text(P0(122, 0)[0], P0(0, 36)[1] + 20, "= 책상 높이", size=14)
    c.text(380, 30, "줄자로 두 군데만 재면 돼요", size=16, anchor="middle", fill=INK, weight=700)
    return c.svg("옆에서 본 높이 계산: 바닥에서 무릎 뒤(오금)까지 높이가 의자 높이, 여기에 좌판에서 팔꿈치까지 높이를 더하면 책상 높이")


def height_fixed_desk():
    K = 2.2
    c = Canvas(760, 440)
    floor = 412
    for x0, seat, foot, t, sub in ((70, 47, 0, "책상이 높은데 의자를 그대로 두면", "팔꿈치보다 책상이 높아 어깨가 들려요"),
                                   (430, 52, 5, "의자를 올리고 발받침으로 채우면", "팔꿈치 = 책상, 발은 받침 위에")):
        desk = 73
        P0, P = _height_panel(c, x0, floor, K, seat, desk, foot)
        mx = x0 + 52 * K
        c.text(mx, 26, t, size=15, anchor="middle", fill=INK, weight=700)
        c.text(mx, 48, sub, size=13, anchor="middle")
        if foot:
            c.dim(P0(67, 0), P0(67, foot))
            c.text(P0(70.5, 0)[0], P0(0, 1)[1], f"발받침 {foot}cm", size=12.5)
    return c.svg("높이가 고정된 책상: 의자를 그대로 두면 책상이 팔꿈치보다 높아 어깨가 들리고, 의자를 올린 뒤 발받침으로 바닥을 채우면 팔꿈치와 책상 높이가 맞는다")


def cushion_depth():
    """허리쿠션 두께만큼 몸이 앞으로 나와 좌판에 남는 깊이가 줄어드는 모습 (옆모습, cm 비율)."""
    K = 2.4
    c = Canvas(760, 430)
    floor, S = 394, 47
    for x0, d, t, sub in ((110, 0, "쿠션이 없을 때", "좌판 깊이를 그대로 써요"),
                          (480, 8, "허리쿠션을 달면", "두꺼울수록 몸이 앞으로 나와요")):
        P0 = lambda x, y, x0=x0: (x0 + x * K, floor - y * K)
        P = lambda x, y, x0=x0, d=d: (x0 + (x + d) * K, floor - y * K)
        c.line(P0(-14, 0), P0(82, 0))
        X, Y = P0(1.5, 100); c.rect(X, Y, 4 * K, 50 * K, rx=4)          # 등받이
        X, Y = P0(3, S); c.rect(X, Y, 44 * K, 4 * K, rx=3)              # 좌판
        X, Y = P0(22, 43); c.rect(X, Y, 3 * K, 43 * K)
        c.line(P0(8, 0.4), P0(39, 0.4))
        _sit(c, P, K, (44, 66))
        if d:
            X, Y = P0(5.5, 81); c.rect(X, Y, d * K, 24 * K, rx=8, fill=TINT)
        mx = x0 + 32 * K
        c.text(mx, 24, t, size=15, anchor="middle", fill=INK, weight=700)
        c.text(mx, 45, sub, size=13, anchor="middle")
    # 라벨은 오른쪽 그림에만
    Q = lambda x, y: (480 + x * K, floor - y * K)
    c.line(Q(5.5, 72), Q(-9, 72), stroke=GREEN)
    c.text(Q(-10.5, 0)[0], Q(0, 72)[1] + 5, "허리쿠션", size=13, anchor="end")
    return c.svg("의자를 옆에서 본 그림. 허리쿠션을 달면 쿠션 두께만큼 몸이 앞으로 나와 좌판에서 쓸 수 있는 깊이가 줄어든다")


def cushion_size():
    """두 쿠션을 같은 비율로 겹치지 않게 놓은 앞모습과 두께. 모양은 단순하게 그린다."""
    K = 4.0
    c = Canvas(760, 420)
    base = 300
    # A: 37 x 39 x 8.5
    ax = 110
    c.text(ax + 18.5 * K, 30, "아라홈 코어백", size=15, anchor="middle", fill=INK, weight=700)
    c.rect(ax, base - 39 * K, 37 * K, 39 * K, rx=16)
    c.dim((ax - 16, base - 39 * K), (ax - 16, base))
    c.text(ax - 24, base - 19 * K, "39cm", size=13, anchor="end")
    c.dim((ax, base + 18), (ax + 37 * K, base + 18))
    c.text(ax + 18.5 * K, base + 40, "37cm", size=13, anchor="middle")
    c.text(ax + 18.5 * K, base + 82, "두께 8.5cm", size=14, anchor="middle")
    # B: 35 x 49.5, 등 부분 폭 15, 날개 높이 13.5
    bx = 470
    B = lambda x, y: (bx + x * K, base - y * K)
    c.text(bx + 17.5 * K, 30, "발란스코드 카이로프랙틱", size=15, anchor="middle", fill=INK, weight=700)
    c.poly([B(10, 49.5), B(25, 49.5), B(25, 21), B(29, 17.5), B(35, 17.5), B(35, 4), B(23, 4), B(19, 0), B(16, 0), B(12, 4), B(0, 4), B(0, 17.5), B(6, 17.5), B(10, 21)])
    c.dim((bx - 16, base - 49.5 * K), (bx - 16, base))
    c.text(bx - 24, base - 25 * K, "49.5cm", size=13, anchor="end")
    c.dim((bx, base + 18), (bx + 35 * K, base + 18))
    c.text(bx + 17.5 * K, base + 40, "35cm", size=13, anchor="middle")
    c.text(B(28, 0)[0], B(0, 38)[1], "등 부분 폭 15cm", size=13)
    c.text(bx + 17.5 * K, base + 82, "두께 등 5cm · 허리 10cm", size=14, anchor="middle")
    return c.svg("두 허리쿠션의 앞모습 크기 비교. 아라홈 코어백은 37 x 39cm에 두께 8.5cm, 발란스코드는 35 x 49.5cm의 T자 모양에 두께는 등 5cm, 허리 10cm")


def footrest_decide():
    """발받침대가 필요한지 가리는 질문 세 개. 휴대폰에서도 읽히게 글자를 크게."""
    c = Canvas(760, 470)
    rows = [("팔꿈치를 책상에 맞췄을 때", "발바닥이 다 닿나요?", "발받침대 없이", "그대로 써요"),
            ("의자를 더 내려도", "팔꿈치 높이가 맞나요?", "의자를", "내려요"),
            ("책상 높이를", "낮출 수 있나요?", "책상을", "내려요")]
    for i, (a, b, r1, r2) in enumerate(rows):
        y = 16 + i * 122
        c.rect(30, y, 330, 78, rx=10)
        c.text(195, y + 33, a, size=18, anchor="middle", fill=INK)
        c.text(195, y + 59, b, size=18, anchor="middle", fill=INK, weight=700)
        c.line((360, y + 39), (508, y + 39), GREEN, 1.4)
        c.poly([(508, y + 33), (518, y + 39), (508, y + 45)], fill=GREEN, stroke=GREEN)
        c.text(434, y + 29, "예", size=17, anchor="middle")
        c.rect(522, y, 208, 78, rx=10)
        c.text(626, y + 33, r1, size=18, anchor="middle", fill=INK)
        c.text(626, y + 59, r2, size=18, anchor="middle", fill=INK)
        c.line((195, y + 78), (195, y + 110), GREEN, 1.4)
        c.poly([(189, y + 110), (195, y + 120), (201, y + 110)], fill=GREEN, stroke=GREEN)
        c.text(209, y + 105, "아니요", size=17)
    c.rect(30, 382, 330, 70, rx=10, fill=TINT)
    c.text(195, 424, "발받침대가 필요해요", size=20, anchor="middle", weight=700)
    return c.svg("발받침대가 필요한지 가리는 질문 세 가지. 팔꿈치를 책상에 맞췄을 때 발이 닿지 않고, 의자를 내려도 팔꿈치 높이가 맞지 않고, 책상도 낮출 수 없다면 발받침대가 필요하다")


def footrest_height():
    K = 2.9
    c = Canvas(760, 470)
    P0, P = _height_panel(c, 185, 442, K, 56, 77, 9)
    c.dim(P0(-18, 0), P0(-18, 56))
    c.text(P0(-22, 0)[0], P0(0, 26)[1], "의자 높이", size=18, anchor="end")
    for y, x in ((56, 60), (9, 65)):
        c.line(P0(x, y), P0(120, y), GREEN, 1, dash="4 4")
    c.dim(P0(120, 9), P0(120, 56))
    c.dim(P0(120, 0), P0(120, 9))
    c.text(P0(124, 0)[0], P0(0, 31)[1], "오금 높이", size=18)
    c.text(P0(124, 0)[0], P0(0, 2.5)[1], "발받침대 높이", size=18)
    return c.svg("옆에서 본 앉은 자세. 의자 높이에서 오금 높이를 뺀 만큼이 발받침대 높이")


def footrest_check():
    c = Canvas(760, 330)
    c.text(200, 30, "옆에서 본 높이", size=18, anchor="middle", fill=INK, weight=700)
    c.line((40, 260), (360, 260))
    c.poly([(125, 260), (137, 260), (150, 214), (138, 217)])                # 앞다리
    c.poly([(258, 260), (272, 260), (272, 158), (258, 162)])                # 뒷다리
    c.poly([(100, 220), (290, 146), (294, 156), (104, 230)], fill=TINT)     # 발판
    c.poly([(290, 156), (290, 122), (300, 122), (300, 156)])                # 틀 끝
    c.dim((322, 122), (322, 260))
    c.text(332, 186, "맨 위", size=17)
    c.dim((82, 224), (82, 260))
    c.text(72, 248, "발판", size=17, anchor="end")
    c.text(200, 300, "표기 높이가 어느 쪽인지 확인", size=17, anchor="middle")
    c.text(570, 30, "위에서 본 너비", size=18, anchor="middle", fill=INK, weight=700)
    c.rect(450, 84, 240, 150, rx=10, fill=TINT)
    for x in (510, 590):
        c.rect(x - 3, 96, 46, 124, rx=22)
    c.dim((450, 258), (690, 258))
    c.text(570, 300, "두 발이 나란히 올라가는지", size=17, anchor="middle")
    return c.svg("발받침대를 고를 때 볼 곳. 맨 위 높이와 발판 높이는 다를 수 있고, 너비는 두 발이 나란히 올라가야 한다")


def _monitor_side(c, Q, x, top, h=32, foot=0, stroke=INK):
    """옆에서 본 모니터. top = 화면 윗줄 높이(책상 면 기준 cm), foot = 스탠드 발이 놓인 높이."""
    X, Y = Q(x + 3, top - h * 0.45); c.rect(X, Y, 3 * c.K, (top - h * 0.45 - foot) * c.K)
    X, Y = Q(x - 5, foot + 1.6); c.rect(X, Y, 19 * c.K, 1.6 * c.K, rx=2)
    X, Y = Q(x, top); c.rect(X, Y, 3 * c.K, h * c.K, rx=2)


def stand_calc():
    """눈높이 − 화면 윗줄 = 받침대 높이. 책상 64cm, 눈높이는 책상 위 약 50cm(그림 비율에 맞춤)."""
    c = Canvas(760, 470); c.K = K = 5.6
    base = 400
    Q = lambda x, y: (150 + x * K, base - y * K)
    X, Y = Q(-22, 0); c.rect(X, Y, 118 * K * 0.92, 3 * K, rx=2)              # 책상 상판
    # 사람: 머리와 어깨만
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in (Q(-7, 7), Q(-6, 27)))
    c.add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{17 * K:.1f}"/>')
    c.add(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{17 * K - 2.2:.1f}"/>')
    hx, hy = Q(-5, 49)
    c.circle((hx, hy), round(12.5 * K, 1))
    eye = Q(2, 50); c.circle(eye, 3, fill=INK)
    c.limb([Q(-4, 26), Q(2, 5.5), Q(22, 4.5)], w=9 * K)
    # 받침대 10cm 위의 모니터
    X, Y = Q(42, 10); c.rect(X, Y, 26 * K, 1.4 * K, rx=2, fill=TINT)
    for x in (43, 65.6):
        X, Y = Q(x, 8.6); c.rect(X, Y, 1.4 * K, 8.6 * K, fill=TINT)
    _monitor_side(c, Q, 50, 50, foot=10)
    c.line(eye, Q(84, 50), GREEN, 1.3, dash="6 5")
    c.text(*Q(18, 52), "눈높이 = 화면 윗줄", size=18)
    c.dim(Q(82, 0), Q(82, 10)); c.dim(Q(82, 10), Q(82, 50))
    c.text(Q(84, 0)[0], Q(0, 32)[1], "지금 화면", size=17); c.text(Q(84, 0)[0], Q(0, 28)[1], "윗줄 높이", size=17)
    c.text(Q(84, 0)[0], Q(0, 6)[1], "받침대", size=17); c.text(Q(84, 0)[0], Q(0, 2)[1], "높이", size=17)
    c.dim(Q(30, 0), Q(30, 50))
    c.text(Q(28.5, 0)[0], Q(0, 35)[1], "책상에서", size=17, anchor="end"); c.text(Q(28.5, 0)[0], Q(0, 31)[1], "눈까지", size=17, anchor="end")
    return c.svg("옆에서 본 받침대 높이 계산. 책상 면에서 눈까지 높이에서 지금 화면 윗줄 높이를 빼면 받침대 높이")


def stand_compare():
    c = Canvas(760, 400); K = 4.0
    base = 310
    eye_y = base - 50 * K
    for i, (h, t) in enumerate(((5, "조금 낮아요"), (10, "딱 맞아요"), (15, "너무 높아요"))):
        cx = 135 + i * 245
        c.rect(cx - 112, base, 224, 9, rx=2)
        c.rect(cx - 75, base - h * K, 150, 5, rx=2, fill=TINT)
        for x in (cx - 73, cx + 67):
            c.rect(x, base - h * K + 5, 6, h * K - 5, fill=TINT)
        y = base - h * K
        c.rect(cx - 8, y - 14 * K, 16, 14 * K - 5)
        c.rect(cx - 42, y - 6, 84, 6, rx=2)
        c.rect(cx - 106, y - 40 * K, 212, 30 * K, rx=4)
        c.text(cx, 28, f"받침대 {h}cm", size=19, anchor="middle", fill=INK, weight=700)
        c.text(cx, 360, t, size=18, anchor="middle")
    c.line((16, eye_y), (744, eye_y), GREEN, 1.6, dash="7 5")
    c.text(744, eye_y - 9 - 0, "", size=16, anchor="end")
    c.text(380, 390, "점선 = 눈높이", size=16, anchor="middle", weight=500)
    return c.svg("같은 모니터를 5cm, 10cm, 15cm 받침대에 올린 비교. 5cm는 화면 윗줄이 눈높이보다 낮고 10cm는 맞고 15cm는 눈높이보다 높다")


def stand_check():
    c = Canvas(760, 330)
    c.text(200, 30, "위에서 본 상판", size=18, anchor="middle", fill=INK, weight=700)
    c.rect(50, 80, 300, 150, rx=8, fill=TINT)
    c.rect(130, 108, 140, 94, rx=10)
    c.text(200, 161, "스탠드 발", size=17, anchor="middle", fill=INK)
    c.dim((366, 80), (366, 230)); c.text(376, 161, "깊이", size=17)
    c.dim((50, 248), (350, 248)); c.text(200, 274, "가로", size=17, anchor="middle")
    c.text(200, 312, "발이 상판 안에 들어오는지", size=17, anchor="middle")
    c.text(580, 30, "앞에서 본 높이", size=18, anchor="middle", fill=INK, weight=700)
    c.line((440, 230), (725, 230))
    c.rect(470, 120, 220, 16, rx=2, fill=TINT)
    for x in (474, 674):
        c.rect(x, 136, 12, 94, fill=TINT)
    c.rect(506, 214, 148, 15, rx=3)
    c.text(580, 206, "키보드", size=16, anchor="middle", fill=INK)
    c.dim((454, 120), (454, 230)); c.text(446, 112, "표기 높이", size=16, anchor="middle")
    c.dim((662, 137), (662, 229)); c.text(655, 172, "안쪽 높이", size=16, anchor="end")
    c.text(580, 312, "키보드가 들어가는지", size=17, anchor="middle")
    return c.svg("받침대를 고를 때 볼 곳. 모니터 스탠드 발이 상판 안에 들어오는지, 상판 두께를 뺀 안쪽 높이가 충분한지 확인")


def _merged(c, limbs):
    """여러 막대(점들, 굵기)를 하나의 실루엣으로 합쳐 그린다."""
    for white in (False, True):
        for pts, w in limbs:
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            c.add(f'<path d="{d}" fill="none" stroke="{"#fff" if white else INK}" stroke-width="{w - 2.2 if white else w:.1f}"/>')


def _low_keyboard(c, P, x0=7, front=2.0, back=2.5, n=6):
    c.poly([P(x0, 0), P(x0 + 13, 0), P(x0 + 13, back), P(x0, front)])
    for i in range(n):
        x = x0 + 0.8 + i * 2; y = front + (x - x0) * (back - front) / 13
        c.poly([P(x, y), P(x + 1.6, y), P(x + 1.6, y + 0.8), P(x, y + 0.8)])


def palm_use():
    """치는 동안은 손을 띄우고, 쉴 때는 손바닥 아래쪽을 받침대에 얹는다."""
    K = 10
    c = Canvas(760, 330)
    base = 262
    for x0, title, note, rest in ((160, "치는 동안", "손을 띄워요", False), (548, "쉬는 동안", "손바닥 아래쪽을 얹어요", True)):
        P = lambda x, y, x0=x0: (x0 + x * K, base - y * K)
        c.line(P(-13, 0), P(21, 0))
        X, Y = P(-1.5, 2); c.rect(X, Y, 8 * K, 2 * K, rx=9, fill=TINT)
        _low_keyboard(c, P)
        if rest:
            _merged(c, [([P(-13, 6.6), P(-2.5, 5.2)], 5.2 * K), ([P(-2.5, 5.0), P(4.6, 4.3)], 4.4 * K), ([P(4.6, 4.6), P(12.5, 4.2)], 1.7 * K)])
            m = P(2.5, 2.1)
        else:
            _merged(c, [([P(-13, 6.8), P(-1, 6.3)], 5.2 * K), ([P(-1, 6.2), P(7, 6.1)], 4.4 * K), ([P(7, 6.2), P(11.8, 5.6), P(12.6, 4.2)], 1.7 * K)])
            c.dim(P(2.5, 2.1), P(2.5, 3.9), tick=5)
            m = P(1.5, 3.9)
        cx = P(4, 0)[0]
        c.text(cx, 34, title, size=20, anchor="middle", fill=INK, weight=700)
        c.text(cx, 64, note, size=18, anchor="middle")
        c.text(P(2.5, 0)[0], base + 28, "받침대", size=17, anchor="middle", fill=INK)
        c.text(P(13.5, 0)[0], base + 28, "키보드", size=17, anchor="middle", fill=INK)
        if rest:
            c.circle(m, 4, fill=GREEN, stroke="none")
    return c.svg("옆에서 본 손목받침대 사용법. 치는 동안은 손을 받침대에서 띄우고, 쉬는 동안은 손바닥 아래쪽을 받침대에 얹는다")


def palm_height():
    K = 11
    c = Canvas(760, 250)
    base = 160
    for i, (h, t) in enumerate(((0.9, "너무 낮아요"), (2.4, "딱 맞아요"), (4.6, "너무 높아요"))):
        x0 = 30 + i * 248
        P = lambda x, y, x0=x0: (x0 + x * K, base - y * K)
        c.line(P(-1, 0), P(20, 0))
        X, Y = P(0, h); c.rect(X, Y, 6.6 * K, h * K, rx=min(9, h * K / 2), fill=TINT)
        _low_keyboard(c, P, x0=6.8, front=2.4, back=2.9)
        c.line(P(-1, 2.4), P(20, 2.4), GREEN, 1.6, dash="6 4")
        c.text(P(9.5, 0)[0], 40, t, size=19, anchor="middle", fill=INK, weight=700)
        c.text(P(3.3, 0)[0], base + 26, "받침대", size=16, anchor="middle")
        c.text(P(13.3, 0)[0], base + 26, "키보드", size=16, anchor="middle")
    c.text(380, 232, "점선 = 키보드 앞쪽 높이", size=17, anchor="middle")
    return c.svg("받침대 높이 비교. 받침대 윗면이 키보드 앞쪽 높이보다 낮은 경우, 같은 경우, 높은 경우")


def arm_measure():
    """모니터암 클램프를 달기 전에 재는 네 곳 (책상 뒤쪽 끝을 옆에서 본 모습)."""
    c = Canvas(760, 400)
    E, T, B = 500, 170, 208                                   # 상판 뒤쪽 끝, 윗면, 아랫면
    c.rect(600, 40, 22, 330, fill=TINT); c.text(634, 70, "벽", size=18, fill=INK)
    c.rect(40, T, E - 40, B - T)
    c.rect(E - 2, 30, 14, T - 40, fill="#fff")                # 기둥
    c.rect(E - 84, T - 11, 98, 11)                            # 위판
    c.rect(E, T, 14, 124)                                     # 뒤판
    c.rect(E - 84, 280, 98, 14)                               # 아래 팔
    c.rect(E - 54, B + 9, 10, 100); c.rect(E - 72, B, 46, 9)  # 조임 나사와 받침
    c.dim((150, T), (150, B), tick=6); c.text(166, T + 26, "① 상판 두께", size=18)
    c.dim((E + 14, 330), (600, 330), tick=6); c.text(E + 50, 360, "② 뒤 공간", size=18, anchor="middle")
    c.dim((E - 84, 140), (E - 4, 140), tick=6); c.text(E - 96, 146, "③ 물리는 깊이", size=18, anchor="end")
    c.dim((350, B), (350, 308), tick=6); c.text(338, 266, "④ 아래쪽 여유", size=18, anchor="end")
    return c.svg("모니터암을 달기 전에 재는 네 곳. 상판 두께, 책상 뒤 공간, 클램프가 물리는 깊이, 상판 아래 여유")


def _clamp_side(c, x0, pad_y, pad_w=52):
    """상판(두께 34) 뒤쪽 끝에 물린 클램프. pad_y: 아래 받침이 닿는 높이."""
    E, T = x0 + 270, 130
    c.rect(x0, T, 270, 34)
    c.rect(E - 2, 74, 13, T - 84)
    c.rect(E - 90, T - 10, 103, 10)
    c.rect(E, T, 13, 126)
    c.rect(E - 90, 244, 103, 12)
    c.rect(E - 61, pad_y + 8, 10, 264 - pad_y - 8 + 8)
    return E, T + 34


def arm_frame():
    c = Canvas(760, 330)
    for x0, title, ok in ((30, "프레임에 걸렸어요", False), (420, "받침목으로 평평하게", True)):
        E, B = _clamp_side(c, x0, 196 if ok else 192)
        c.rect(E - 78, B, 28, 32, fill="#fff")
        if ok:
            c.rect(E - 50, B, 44, 32, fill=TINT); c.rect(E - 82, B + 32, 62, 8)
            c.text(E - 28, 306, "받침목", size=17, anchor="middle"); c.line((E - 28, 288), (E - 28, B + 22), GREEN)
        else:
            c.poly([(E - 84, 203), (E - 22, 178), (E - 19, 186), (E - 81, 211)])
        c.text(E - 150, 226, "프레임", size=17, anchor="middle", fill=INK); c.line((E - 122, 218), (E - 70, B + 16), INK)
        c.text(x0 + 150, 42, title, size=20, anchor="middle", fill=INK, weight=700)
    return c.svg("책상 밑 프레임에 클램프가 비스듬히 걸린 모습과, 프레임과 같은 높이의 받침목을 대서 평평하게 물린 모습")


def arm_plate():
    c = Canvas(760, 330)
    for x0, title, ok in ((30, "보강판 없이", False), (420, "보강판을 대면", True)):
        E, B = _clamp_side(c, x0, 172 if ok else 164)
        c.rect(E - 78, B + (8 if ok else 0), 44, 8)
        if ok:
            c.rect(E - 160, 122, 160, 8, fill=TINT); c.rect(E - 90, 112, 103, 10)
            c.rect(E - 116, B, 116, 8, fill=TINT)
            xs = [E - 150 + i * 28 for i in range(6)]
        else:
            xs = [E - 82, E - 66, E - 50, E - 34]
        for x in xs:
            c.line((x, 137), (x, 153), GREEN, 1.8); c.line((x - 4, 148), (x, 154), GREEN, 1.8); c.line((x + 4, 148), (x, 154), GREEN, 1.8)
        c.text(x0 + 150, 42, title, size=20, anchor="middle", fill=INK, weight=700)
        c.text(x0 + 130, 306, "넓은 면으로 나뉘어요" if ok else "좁은 곳에 힘이 몰려요", size=18, anchor="middle")
    return c.svg("클램프가 상판을 누르는 힘 비교. 보강판이 없으면 좁은 곳에 몰리고, 보강판을 대면 넓은 면으로 나뉜다")


def _slab(c, x, y, length, deg, depth=9, fill="#fff"):
    """(x, y)에서 deg 방향으로 뻗는 얇은 판(위에서 본 모니터·받침대). 두께는 뒤쪽(위)으로."""
    a = math.radians(deg); ux, uy = math.cos(a), math.sin(a); nx, ny = (uy, -ux) if ux > 0 else (-uy, ux)
    e = (x + ux * length, y + uy * length)
    c.poly([(x, y), e, (e[0] + nx * depth, e[1] + ny * depth), (x + nx * depth, y + ny * depth)], fill=fill)
    return e


def _head_top(c, x, y):
    c.limb([(x - 34, y + 24), (x + 34, y + 24)], 28); c.circle((x, y), 17)


def dual_angle():
    c = Canvas(760, 400)
    W, Y = 150, 130
    cx = 104
    c.line((cx, Y + 4), (cx, 288), GREEN, 1.2, dash="4 5")
    _slab(c, cx - W / 2, Y, W, 0); e = _slab(c, cx + W / 2 + 3, Y, W, 30)
    c.line((cx + W / 2 + 3, Y), (e[0] + 30, Y), GREEN, 1.2, dash="4 5")
    c.dim((e[0] + 14, Y), (e[0] + 14, e[1]), tick=6)
    c.text(e[0] + 24, (Y + e[1]) / 2 + 6, "폭의 절반", size=17)
    c.text(cx + W / 2 + 62, Y + 24, "30°", size=16)
    _head_top(c, cx, 310)
    c.text(cx, 104, "주 화면", size=17, anchor="middle", fill=INK); c.text(cx + 126, 226, "보조 화면", size=17, anchor="middle", fill=INK)
    c.text(180, 40, "한 화면을 주로 쓸 때", size=20, anchor="middle", fill=INK, weight=700)
    c.text(180, 384, "주 화면이 정면", size=18, anchor="middle")
    cx = 594
    c.line((cx, Y + 4), (cx, 288), GREEN, 1.2, dash="4 5")
    _slab(c, cx + 2, Y, W, 15); _slab(c, cx - 2, Y, W, 165)
    _head_top(c, cx, 310)
    c.text(cx + 96, Y - 8, "15°", size=16, anchor="middle"); c.text(cx - 96, Y - 8, "15°", size=16, anchor="middle")
    c.text(cx, 40, "비슷하게 쓸 때", size=20, anchor="middle", fill=INK, weight=700)
    c.text(cx, 384, "만나는 곳이 정면", size=18, anchor="middle")
    return c.svg("위에서 본 듀얼 모니터 배치. 한 화면을 주로 쓰면 주 화면을 정면에 두고 보조 화면을 30도로, 비슷하게 쓰면 두 화면이 만나는 곳을 정면에 두고 양쪽을 15도로 꺾는다")


def dual_height():
    c = Canvas(760, 320)
    K, base = 2.8, 250
    for x0, title, note, lift in ((14, "아래를 맞추면", "윗변이 어긋나요", 0), (398, "윗변을 맞추면", "시선이 그대로 이어져요", 7)):
        c.line((x0, base), (x0 + 348, base))
        for x, w, h, up, name in ((x0 + 10, 60, 34, 0, "27인치"), (x0 + 10 + 60 * K + 6, 49, 27, lift, "22인치")):
            w, h, y = w * K, h * K, base - (12 + up) * K
            m = x + w / 2
            if up: c.rect(m - 40, base - up * K, 80, up * K, fill=TINT)
            c.rect(m - 6, y, 12, 12 * K - 5); c.rect(m - 28, base - up * K - 5, 56, 5)
            c.rect(x, y - h, w, h, rx=3)
            c.text(m, y - h / 2 + 6, name, size=17, anchor="middle", fill=INK)
        top = base - 46 * K
        c.line((x0, top), (x0 + 348, top), GREEN, 1.6, dash="6 4")
        c.text(x0 + 174, 40, title, size=20, anchor="middle", fill=INK, weight=700)
        c.text(x0 + 174, 72, note, size=18, anchor="middle")
    c.text(380, 298, "점선 = 큰 모니터의 윗변", size=17, anchor="middle")
    return c.svg("크기가 다른 두 모니터. 아래를 맞추면 윗변이 어긋나고, 작은 모니터를 올려 윗변을 맞추면 시선이 이어진다")


def dual_stand():
    c = Canvas(760, 270)
    K = 2.7
    x, y = 26, 110
    _slab(c, 190, y + 58, 52 * K, 165, 22 * K, fill=TINT); _slab(c, 172, y + 58, 52 * K, 15, 22 * K, fill=TINT)
    _slab(c, 178, y + 34, 50 * K, 165, 8); _slab(c, 184, y + 34, 50 * K, 15, 8)
    c.rect(410, y, 110 * K, 23 * K, fill=TINT)
    _slab(c, 418, y + 34, 52 * K, 0, 8); _slab(c, 418 + 53 * K, y + 34, 52 * K, 0, 8)
    c.text(181, 40, "두 판으로 나뉜 받침대", size=20, anchor="middle", fill=INK, weight=700); c.text(181, 246, "꺾고 줄일 수 있어요", size=18, anchor="middle")
    c.text(558, 40, "한 판 받침대", size=20, anchor="middle", fill=INK, weight=700); c.text(558, 246, "일자로만 놓여요", size=18, anchor="middle")
    return c.svg("위에서 본 듀얼 모니터 받침대. 두 판으로 나뉜 받침대는 안쪽으로 꺾어 놓을 수 있고, 한 판 받침대는 일자로만 놓인다")


if __name__ == "__main__":
    open("kbd-top.svg", "w", encoding="utf-8").write(kbd_top())
    open("kbd-side.svg", "w", encoding="utf-8").write(kbd_side())
    open("guide-eye-level.svg", "w", encoding="utf-8").write(eye_level())
    open("guide-dual-layout.svg", "w", encoding="utf-8").write(dual_layout())
    open("mouse-grip.svg", "w", encoding="utf-8").write(mouse_grip())
    open("mouse-hand-size.svg", "w", encoding="utf-8").write(hand_size())
    open("stand-write.svg", "w", encoding="utf-8").write(stand_write())
    open("stand-space.svg", "w", encoding="utf-8").write(stand_space())
    open("priority-steps.svg", "w", encoding="utf-8").write(priority_steps())
    open("chair-check.svg", "w", encoding="utf-8").write(chair_check())
    open("height-calc.svg", "w", encoding="utf-8").write(height_calc())
    open("height-fixed-desk.svg", "w", encoding="utf-8").write(height_fixed_desk())
    open("cushion-depth.svg", "w", encoding="utf-8").write(cushion_depth())
    open("cushion-size.svg", "w", encoding="utf-8").write(cushion_size())
    open("footrest-decide.svg", "w", encoding="utf-8").write(footrest_decide())
    open("footrest-height.svg", "w", encoding="utf-8").write(footrest_height())
    open("footrest-check.svg", "w", encoding="utf-8").write(footrest_check())
    open("stand-calc.svg", "w", encoding="utf-8").write(stand_calc())
    open("stand-compare.svg", "w", encoding="utf-8").write(stand_compare())
    open("stand-check.svg", "w", encoding="utf-8").write(stand_check())
    open("palm-use.svg", "w", encoding="utf-8").write(palm_use())
    open("palm-height.svg", "w", encoding="utf-8").write(palm_height())
    open("arm-measure.svg", "w", encoding="utf-8").write(arm_measure())
    open("arm-frame.svg", "w", encoding="utf-8").write(arm_frame())
    open("arm-plate.svg", "w", encoding="utf-8").write(arm_plate())
    open("dual-angle.svg", "w", encoding="utf-8").write(dual_angle())
    open("dual-height.svg", "w", encoding="utf-8").write(dual_height())
    open("dual-stand.svg", "w", encoding="utf-8").write(dual_stand())
