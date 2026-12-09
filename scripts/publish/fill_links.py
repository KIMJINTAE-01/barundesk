"""쿠팡 링크 파일을 읽어 초안의 자리 표시를 채운다.

    python scripts/publish/fill_links.py content/drafts/<slug>.html            # 확인만
    python scripts/publish/fill_links.py content/drafts/<slug>.html --apply    # 초안 파일에 쓰기

링크 파일은 기본으로 content/links/<slug>.txt (형식은 content/links/_example.txt).
다른 파일을 쓰려면 --links 경로.

채우는 자리
- {{product:A:name}}  제품명
- {{product:A:link}}  선택표의 "가격 보기" 링크
- {{product:A:url}}   단축 URL 그대로
- {{coupang:rail}}    오른쪽 고정 배너(.bd-coupang-rail) — 모든 제품의 iframe
- {{coupang:buttons}} 글 아래 "쿠팡에서 보기" 버튼 — 모든 제품

링크는 link.coupang.com, 배너는 coupa.ng 주소만 받는다 (다른 주소가 섞이지 않게).
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REL = "noreferrer noopener sponsored nofollow"
LINK_RE = re.compile(r"^https://link\.coupang\.com/a/[A-Za-z0-9]+$")
SRC_RE = re.compile(r'src="(https://coupa\.ng/[A-Za-z0-9]+)"')


class LinkError(Exception):
    pass


def read_links(path: Path) -> dict[str, dict]:
    if not path.exists():
        raise LinkError(f"링크 파일이 없습니다: {path} (content/links/_example.txt 를 복사해서 만드세요)")
    products: dict[str, dict] = {}
    cur = None
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([A-Z])\s*:\s*(.+)$", line)
        if m:
            cur = m.group(1)
            if cur in products:
                raise LinkError(f"{n}줄: 제품 {cur}가 두 번 나옵니다.")
            products[cur] = {"name": m.group(2).strip()}
            continue
        m = re.match(r"^(링크|배너)\s*:\s*(.*)$", line)
        if not m or cur is None:
            raise LinkError(f"{n}줄을 읽을 수 없습니다: {line[:60]}")
        key, val = m.groups()
        if not val.strip():
            continue  # 아직 붙이지 않은 칸 → 아래에서 '비어 있음'으로 알림
        if key == "링크":
            if not LINK_RE.match(val.strip()):
                raise LinkError(f"{n}줄: 링크는 https://link.coupang.com/a/... 형식이어야 합니다.")
            products[cur]["url"] = val.strip()
        else:
            s = SRC_RE.search(val)
            if not s:
                raise LinkError(f"{n}줄: 배너 HTML에서 https://coupa.ng/... 주소를 찾지 못했습니다.")
            products[cur]["iframe"] = s.group(1)
    for k, p in products.items():
        for need, label in (("url", "링크"), ("iframe", "배너")):
            if need not in p:
                raise LinkError(f"제품 {k}({p['name']})의 '{label}:' 칸이 비어 있습니다. 쿠팡 파트너스에서 복사해 붙여 주세요.")
    if not products:
        raise LinkError("링크 파일에 제품이 없습니다.")
    return products


def rail(products: dict[str, dict]) -> str:
    items = "".join(
        f'<div class="bd-coupang"><iframe src="{p["iframe"]}" width="120" height="240" frameborder="0" '
        f'scrolling="no" referrerpolicy="unsafe-url" title="{html.escape(p["name"])} 쿠팡 상품"></iframe></div>'
        for p in products.values()
    )
    return (
        "<!-- wp:html -->\n"
        f'<div class="bd-coupang-rail"><p class="bd-rail-label">광고 · 쿠팡 파트너스</p>{items}</div>\n'
        "<!-- /wp:html -->"
    )


def buttons(products: dict[str, dict]) -> str:
    one = []
    for p in products.values():
        one.append(
            f'<!-- wp:button {{"linkTarget":"_blank","rel":"{REL}"}} -->\n'
            f'<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="{p["url"]}" '
            f'target="_blank" rel="{REL}">{html.escape(p["name"])} 쿠팡에서 보기</a></div>\n'
            "<!-- /wp:button -->"
        )
    return "<!-- wp:buttons -->\n<div class=\"wp-block-buttons\">" + "\n\n".join(one) + "</div>\n<!-- /wp:buttons -->"


def fill(text: str, products: dict[str, dict]) -> tuple[str, list[str]]:
    used: list[str] = []

    def product(m):
        k, field = m.group(1), m.group(2)
        if k not in products:
            raise LinkError(f"초안에 {m.group(0)} 가 있는데 링크 파일에 제품 {k}가 없습니다.")
        p = products[k]
        used.append(m.group(0))
        if field == "name":
            return html.escape(p["name"])
        if field == "url":
            return p["url"]
        return f'<a href="{p["url"]}" target="_blank" rel="{REL}">가격 보기</a>'

    text = re.sub(r"\{\{product:([A-Z]):(name|link|url)\}\}", product, text)
    for key, make in (("{{coupang:rail}}", rail), ("{{coupang:buttons}}", buttons)):
        if key in text:
            used.append(key)
            text = text.replace(key, make(products))
    return text, used


def main() -> int:
    ap = argparse.ArgumentParser(description="쿠팡 링크 자리 채우기")
    ap.add_argument("draft", type=Path)
    ap.add_argument("--links", type=Path, help="링크 파일 (기본: content/links/<초안 이름>.txt)")
    ap.add_argument("--apply", action="store_true", help="초안 파일에 쓰기 (없으면 확인만)")
    args = ap.parse_args()
    links = args.links or ROOT / "content" / "links" / f"{args.draft.stem}.txt"
    try:
        products = read_links(links)
        before = args.draft.read_text(encoding="utf-8")
        after, used = fill(before, products)
    except LinkError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1

    for k, p in products.items():
        print(f"{k}: {p['name']}\n   링크 {p['url']}\n   배너 {p['iframe']}")
    if not used:
        print("채울 자리 표시가 없습니다.")
        return 0
    counts: dict[str, int] = {}
    for u in used:
        counts[u] = counts.get(u, 0) + 1
    print("채우는 자리: " + ", ".join(f"{k} ×{v}" for k, v in counts.items()))
    if not args.apply:
        print("[예정] 확인 후 --apply 로 다시 실행하세요.")
        return 0
    args.draft.write_text(after, encoding="utf-8", newline="")
    print(f"[적용] {args.draft} 에 썼습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
