import math

INK = "#26272A"
C30 = math.cos(math.radians(30))
S30 = 0.5


class Scene:
    def __init__(self, scale=1.0, ox=0, oy=0):
        self.s = scale
        self.ox = ox
        self.oy = oy
        self.parts = []
        self.minX = self.minY = 1e9
        self.maxX = self.maxY = -1e9

    def p(self, x, y, z):
        X = (x - y) * C30 * self.s + self.ox
        Y = (x + y) * S30 * self.s - z * self.s + self.oy
        self.minX, self.maxX = min(self.minX, X), max(self.maxX, X)
        self.minY, self.maxY = min(self.minY, Y), max(self.maxY, Y)
        return X, Y

    def pts(self, ps):
        return " ".join(f"{a:.0f},{b:.0f}" for a, b in (self.p(*q) for q in ps))

    def poly(self, ps, fill="#FFFFFF", sw=1.1, dash=None, stroke=INK):
        a = ""
        if fill != "#FFFFFF": a += f' fill="{fill}"'
        if sw != 1.1: a += f' stroke-width="{sw}"'
        if stroke != INK: a += f' stroke="{stroke}"'
        if dash: a += f' stroke-dasharray="{dash}"'
        self.parts.append(f'<polygon points="{self.pts(ps)}"{a}/>')

    def line(self, a, b, sw=1.1, dash=None, stroke=INK):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        a = ""
        if sw != 1.1: a += f' stroke-width="{sw}"'
        if stroke != INK: a += f' stroke="{stroke}"'
        if dash: a += f' stroke-dasharray="{dash}"'
        self.parts.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}"{a}/>')

    def bar(self, pts3, w=5):
        """Outlined tube: thick ink stroke with white core."""
        d = "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in (self.p(*q) for q in pts3))
        self.parts.append(f'<path d="{d}" fill="none" stroke-width="{w}"/>')
        self.parts.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w-2.2:.1f}"/>')

    def circle_flat(self, cx, cy, z, r, n=12, fill="#FFFFFF"):
        ps = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        self.poly(ps, fill=fill)

    def box(self, x, y, z, dx, dy, dz, fill="#FFFFFF", top=None, sw=1.1):
        # visible faces: x=max (+x), y=max (+y), top
        X, Y, Z = x + dx, y + dy, z + dz
        self.poly([(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], fill=fill, sw=sw)
        self.poly([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], fill=fill, sw=sw)
        self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], fill=top or fill, sw=sw)

    def raw(self, s):
        self.parts.append(s)

    def text(self, X, Y, t, size=13, anchor="start", weight=500, fill=INK):
        self.parts.append(
            f'<text stroke="none" x="{X:.1f}" y="{Y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{t}</text>'
        )

    def svg(self, w=None, h=None, extra="", pad=18, pad_extra=(0,0,0,0)):
        l,t,r,b = pad_extra
        x0, y0 = self.minX - pad - l, self.minY - pad - t
        W, H = self.maxX - self.minX + 2*pad + l + r, self.maxY - self.minY + 2*pad + t + b
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {W:.0f} {H:.0f}" role="img" {extra}><g fill="#fff" stroke="#26272A" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round">' + "".join(self.parts) + "</g></svg>"


# ---------- reusable objects ----------

def keyboard(sc, x, y, z, w=60, d=14, rows=4, cols=13):
    sc.box(x, y, z, w, d, 2.2)
    t = z + 2.2
    p = 1.6
    sc.poly([(x+p, y+p, t), (x+w-p, y+p, t), (x+w-p, y+d-p, t), (x+p, y+d-p, t)], sw=.6)
    for r in range(1, rows):
        yy = y + p + r * (d - 2*p) / rows
        sc.line((x+p, yy, t), (x+w-p, yy, t), sw=.6)
    for c in range(1, cols):
        xx = x + p + c * (w - 2*p) / cols
        sc.line((xx, y+p, t), (xx, y+d-p-(d-2*p)/rows, t), sw=.6)

def mouse(sc, x, y, z):
    sc.box(x, y, z, 7, 11, 2.5)
    sc.line((x + 3.5, y, z + 2.5), (x + 3.5, y + 4, z + 2.5), sw=.7)


def chair(sc, cx, cy, facing="+y", seat_z=44):
    # base star
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        ex, ey = cx + 24 * math.cos(a), cy + 24 * math.sin(a)
        sc.bar([(cx, cy, 8), (ex, ey, 6)], w=4.2)
        sc.circle_flat(ex, ey, 2, 2.6)
    sc.bar([(cx, cy, 8), (cx, cy, seat_z - 4)], w=6)
    # backrest (behind seat on -y side when facing +y)
    sc.box(cx - 24, cy - 26, seat_z + 6, 48, 5, 52, sw=1.1)
    # lumbar bump
    sc.box(cx - 16, cy - 21, seat_z + 12, 32, 3, 12, sw=.9)
    # seat
    sc.box(cx - 24, cy - 22, seat_z - 4, 48, 40, 6)
    # arms
    for sx in (cx - 27, cx + 24):
        sc.box(sx, cy - 16, seat_z + 2, 3, 3, 14, sw=.9)
        sc.box(sx, cy - 18, seat_z + 16, 3, 24, 2.5, sw=.9)


def monitor_back(sc, x, y, z, w, h, t=3):
    """Monitor whose back faces +y (toward viewer)."""
    sc.box(x, y, z, w, t, h)
    cx = x + w / 2
    zc = z + h / 2
    # VESA plate on back
    sc.poly([(cx - 5, y + t, zc - 5), (cx + 5, y + t, zc - 5), (cx + 5, y + t, zc + 5), (cx - 5, y + t, zc + 5)], sw=.8)
    return (cx, y + t, zc)


def monitor_front(sc, x, y, z, w, h, t=3):
    """Monitor whose screen faces +y."""
    sc.box(x, y, z, w, t, h)
    Y = y + t
    m = 1.6
    sc.poly([(x + m, Y, z + m + 2), (x + w - m, Y, z + m + 2), (x + w - m, Y, z + h - m), (x + m, Y, z + h - m)], fill="#F4F5F3", sw=.7)
    return (x + w / 2, y, z + h / 2)
