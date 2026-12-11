"""content/drafts/<slug>.html 을 워드프레스 임시글(draft)로 올린다.

    python scripts/publish/upload_draft.py content/drafts/dual-monitor-arm-compare.html          # 확인만
    python scripts/publish/upload_draft.py content/drafts/dual-monitor-arm-compare.html --apply  # 올리기

초안 파일 형식
- 맨 위 HTML 주석 안의 JSON: title, slug, category(카테고리 슬러그), excerpt
- 그다음은 블록 마크업. {{svg:<이름>}} 은 assets/illustrations/<이름>.svg 내용으로 바뀐다.

원칙
- 상태는 언제나 draft. 공개는 운영자가 확인 후 직접 한다.
- 같은 슬러그의 글이 이미 공개(또는 예약)되어 있으면 아무것도 하지 않는다.
- 같은 슬러그의 임시글이 있으면 --apply 시 내용을 교체한다 (워드프레스 리비전에 이전 내용이 남는다).
- 올리기 전에 글 규칙을 검사한다 (위반이 하나라도 있으면 올리지 않는다):
  대가성 문구 상자, 채우지 않은 {{…}}, 진료 권고, 금지 표현, 써보지 않은 제품 섹션의 체험 표현,
  정확한 가격, 그림 출처 표시, 쿠팡 외 이미지, 쿠팡 링크 rel=sponsored, 표의 출처 링크.
  제목의 [광고]는 2026-12-09부터 쓰지 않는다 (표시는 본문 첫머리 상자).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

from wpapi import ROOT, WPError, connect  # noqa: E402

DISCLOSURE = "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
ANY_STATUS = "publish,future,draft,pending,private"
BANNED = ["소정의 수수료", "허리 디스크가 낫", "통증이 사라", "통증이 없어", "완치", "낫습니다", "낫는다",
          "교정됩니다", "치료 효과", "[광고]"]
SPEC_HEADING = "스펙과 구매 후기로 본 특징"
SPEC_FIRST_LINE = "제조사 사양과 공개된 구매 후기를 바탕으로 정리했습니다."
# 써보지 않은 제품 섹션에서 쓰면 안 되는 체험 표현
EXPERIENCE = ["써보니", "써 보니", "써봤", "써 봤", "써본", "써 본", "사용해 보니", "사용해보니", "사용해 보면",
              "사용해보면", "사용해 봤", "사용해봤", "직접 사용", "제가 쓰", "제가 사용"]
# 쿠팡 제공 이미지, 그리고 운영자 사진(upload_photo.py로 올린 우리 사이트 미디어)만
IMG_OK = re.compile(r"https://(?:[a-z0-9.-]*coupang(?:cdn)?\.com/|barundesk\.com/wp-content/uploads/)")


def parse(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", text, re.S)
    if not m:
        raise WPError("초안 맨 위에 JSON 주석(title, slug, category, excerpt)이 없습니다.")
    meta = json.loads(m.group(1))
    body = text[m.end():]

    def svg(match):
        f = ROOT / "assets" / "illustrations" / f"{match.group(1)}.svg"
        if not f.exists():
            raise WPError(f"그림 파일이 없습니다: {f.relative_to(ROOT)}")
        return f.read_text(encoding="utf-8").strip()

    body = re.sub(r"\{\{svg:([a-z0-9-]+)\}\}", svg, body)
    return meta, body


def check_rules(meta: dict, body: str) -> list[str]:
    problems = []
    if "coupang" in body.lower() or "쿠팡" in body:
        if not re.search(r'^\s*<!-- wp:group \{"className":"bd-disclosure"\}', body):
            problems.append("제휴 링크 글인데 본문 맨 앞이 대가성 문구 상자(bd-disclosure)가 아닙니다.")
        first_p = re.search(r"<p[^>]*>(.*?)</p>", body, re.S)
        if not first_p or DISCLOSURE not in first_p.group(1):
            problems.append("본문 첫 문단에 대가성 문구가 없습니다.")
    left = sorted(set(re.findall(r"\{\{[^}]{0,80}\}\}", body)))
    if left:
        problems.append("채우지 않은 자리 표시가 있습니다: " + ", ".join(left[:5]) + (" …" if len(left) > 5 else ""))
    if "진료" not in body:
        problems.append("진료 권고 문장이 없습니다.")
    text = re.sub(r"<svg.*?</svg>", "", body, flags=re.S)  # 그림 속 라벨은 검사에서 뺀다
    for word in BANNED:
        if word in text or word in meta.get("title", ""):
            problems.append(f"금지 표현: '{word}'")
    problems += check_spec_sections(text)
    prices = sorted(set(re.findall(r"\d{1,3}(?:,\d{3})+\s*원|\d{4,}\s*원", text)))
    if prices:
        problems.append("정확한 가격 대신 가격대(예: 5만 원대)로 쓰세요: " + ", ".join(prices[:5]))
    figs = [f for f in re.findall(r"<figure[^>]*>.*?</figure>", body, re.S) if "<svg" in f or "<img" in f]
    for i, fig in enumerate(figs, 1):
        if not re.search(r'<span class="bd-credit">이미지: (AI 제작|직접 촬영)</span>', fig):
            problems.append(f"{i}번째 그림·사진에 출처 표시(이미지: AI 제작 / 직접 촬영)가 없습니다.")
        elif "bd-ai" in fig:          # 운영자가 생성형 AI로 만든 그림 (2026-12-12 허용)
            if "이미지: AI 제작" not in fig:
                problems.append(f"{i}번째 그림은 AI로 만든 그림이므로 '이미지: AI 제작'으로 표시합니다.")
        elif "<img" in fig and "barundesk.com/wp-content/uploads/" in fig and "이미지: 직접 촬영" not in fig:
            problems.append(f"{i}번째 사진은 운영자 사진이므로 '이미지: 직접 촬영'으로 표시합니다.")
    for src in re.findall(r'<img[^>]*\ssrc="([^"]+)"', text):
        if not IMG_OK.match(src):
            problems.append(f"쿠팡 제공 이미지가 아닌 그림 파일: {src[:80]}")
    for tag in re.findall(r'<a\s[^>]*href="https://link\.coupang\.com[^"]*"[^>]*>', text):
        if "sponsored" not in tag:
            problems.append("쿠팡 링크에 rel=\"sponsored\"가 없습니다: " + tag[:80])
    if "<table" in text and not re.search(r'class="bd-source">.*?<a\s', text, re.S):
        problems.append("표가 있는데 출처 링크(bd-source 문단)가 없습니다.")
    return problems


def check_spec_sections(text: str) -> list[str]:
    """'스펙과 구매 후기로 본 특징' 섹션(다음 h2 전까지)에 체험 표현이 없는지."""
    problems = []
    parts = re.split(r"(<h2[^>]*>.*?</h2>)", text, flags=re.S)
    for i in range(1, len(parts) - 1, 2):
        heading = re.sub(r"<[^>]+>", "", parts[i])
        if SPEC_HEADING not in heading:
            continue
        section = parts[i + 1]
        first = re.search(r"<p[^>]*>(.*?)</p>", section, re.S)
        if not first or SPEC_FIRST_LINE not in first.group(1):
            problems.append(f"'{heading.strip()}' 첫 줄은 \"{SPEC_FIRST_LINE}\" 이어야 합니다.")
        for word in EXPERIENCE:
            if word in section:
                problems.append(f"'{heading.strip()}'(써보지 않은 제품)에 체험 표현: '{word}'")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="초안을 워드프레스 임시글로 올리기")
    ap.add_argument("draft", type=Path)
    ap.add_argument("--apply", action="store_true", help="실제로 올리기 (없으면 확인만)")
    args = ap.parse_args()

    try:
        meta, body = parse(args.draft)
        problems = check_rules(meta, body)
        blanks = sorted(set(re.findall(r"\[(?!광고\])[^\]\n]{1,200}\]", body)))
        print(f"제목: {meta['title']}\n슬러그: {meta['slug']}  카테고리: {meta['category']}")
        if problems:
            for p in problems:
                print(f"  ! {p}")
            print("규칙 위반이 있어 올리지 않습니다.")
            return 1
        print(f"규칙 검사 통과. 운영자가 채울 빈칸 {len(blanks)}개:")
        for b in blanks:
            print(f"  - {b}")

        wp = connect()
        cats = wp.get("/wp/v2/categories", slug=meta["category"])
        if not cats:
            raise WPError(f"카테고리 '{meta['category']}'가 없습니다.")
        found = wp.get("/wp/v2/posts", slug=meta["slug"], status=ANY_STATUS, context="edit")
        post = found[0] if found else None
        if post and post["status"] != "draft":
            print(f"이미 '{post['status']}' 상태의 글이 있어 건드리지 않습니다: {post['link']}")
            return 1

        data = {
            "title": meta["title"],
            "slug": meta["slug"],
            "excerpt": meta.get("excerpt", ""),
            "content": body,
            "categories": [cats[0]["id"]],
            "status": "draft",
            "comment_status": "closed",
            "ping_status": "closed",
        }
        action = f"임시글 내용 교체 (id {post['id']})" if post else "새 임시글 만들기"
        if not args.apply:
            print(f"\n[예정] {action}. 확인 후 --apply 로 다시 실행하세요.")
            return 0
        route = f"/wp/v2/posts/{post['id']}" if post else "/wp/v2/posts"
        r = wp.post(route, data)
        saved = r["content"]["raw"]
        print(f"\n[적용] {action}: id {r['id']}, 상태 {r['status']}")
        print(f"  편집: {wp.url}/wp-admin/post.php?post={r['id']}&action=edit")
        if "<svg" in body and "<svg" not in saved:
            print("  ! 저장된 본문에서 <svg>가 지워졌습니다 (unfiltered_html 권한 없음).")
    except WPError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
