"""임시글을 공개하고, 캐시를 지우고, 로그아웃 화면으로 확인한다.

    python scripts/publish/publish_post.py <slug>             # 발행 전 점검만
    python scripts/publish/publish_post.py <slug> --apply     # 공개 발행 + 캐시 삭제 + 확인
    python scripts/publish/publish_post.py <slug> --check     # 이미 공개된 글: 캐시 삭제 + 확인만

원칙
- 운영자가 "발행해 줘"라고 한 글에만 --apply 를 쓴다. 예약·날짜 지정은 하지 않는다.
- 발행 전: 상태가 draft/pending 인지, 남은 [운영자: …] 빈칸, 규칙 검사(upload_draft 와 같은 검사),
  마지막 수정 시각·리비전 수를 보여 준다. 빈칸이나 규칙 위반이 있으면 발행하지 않는다.
- 발행 후: WP Super Cache 전체 삭제 → 로그아웃 상태로 글 주소를 열어 대가성 문구·그림·출처 표시·
  쿠팡 배너·빈칸을 확인 → content/topics/topics.csv 상태 '발행'과 발행 URL 기록.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

from upload_draft import DISCLOSURE, check_rules  # noqa: E402
from wpapi import ROOT, WPError, connect  # noqa: E402

BLANK = re.compile(r"\[(?!광고\])[^\]\n]{1,200}\]")


def find_post(wp, slug: str) -> dict:
    found = wp.get("/wp/v2/posts", slug=slug, status="publish,future,draft,pending,private", context="edit")
    if not found:
        raise WPError(f"슬러그 '{slug}' 글이 없습니다.")
    return found[0]


def preflight(wp, post: dict) -> list[str]:
    raw = post["content"]["raw"]
    revs = wp.get(f"/wp/v2/posts/{post['id']}/revisions", context="edit", per_page=100)
    print(f"글 {post['id']}: {post['title']['raw']}")
    print(f"  상태 {post['status']}  마지막 수정 {post['modified']}  리비전 {len(revs)}개")
    problems = check_rules({"title": post["title"]["raw"]}, raw)
    blanks = sorted(set(BLANK.findall(re.sub(r"<svg.*?</svg>", "", raw, flags=re.S))))
    problems += [f"남은 빈칸: {b}" for b in blanks]
    return problems


def fetch_logged_out(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (barundesk-check)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def verify(url: str, post: dict) -> list[str]:
    html = fetch_logged_out(url)
    raw = post["content"]["raw"]
    want = {
        "대가성 문구": DISCLOSURE in html if "쿠팡" in raw or "coupang" in raw else True,
        "그림(svg)": html.count("<svg") >= raw.count("<svg"),
        "그림 출처 표시": html.count("bd-credit") >= raw.count("bd-credit"),
        "쿠팡 배너": ("bd-coupang-rail" in html) if "bd-coupang-rail" in raw else True,
        "빈칸 없음": "[운영자" not in html,
        "애널리틱스": "googletagmanager.com/gtag/js" in html,
    }
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    print(f"  로그아웃 화면: {title.group(1).strip() if title else '(제목 없음)'}")
    for k, ok in want.items():
        print(f"    {'OK ' if ok else '!! '} {k}")
    return [k for k, ok in want.items() if not ok]


def record_topic(slug: str, url: str) -> None:
    draft = ROOT / "content" / "drafts" / f"{slug}.html"
    if not draft.exists():
        return
    m = re.search(r'"topic":\s*(\d+)', draft.read_text(encoding="utf-8")[:2000])
    if not m:
        return
    import new_post  # 같은 폴더

    fields, rows = new_post.load()
    for r in rows:
        if r["번호"] == m.group(1):
            r["상태"] = "발행"
            r["발행 URL"] = url
            new_post.save(fields, rows)
            print(f"  주제 목록 {m.group(1)}번: 상태 '발행', URL 기록")
            return


def main() -> int:
    ap = argparse.ArgumentParser(description="임시글 공개 발행과 확인")
    ap.add_argument("slug")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--apply", action="store_true", help="공개 발행까지 진행")
    g.add_argument("--check", action="store_true", help="이미 공개된 글의 캐시 삭제와 확인만")
    args = ap.parse_args()
    try:
        wp = connect()
        post = find_post(wp, args.slug)
        if args.check:
            if post["status"] != "publish":
                raise WPError(f"공개된 글이 아닙니다 (상태 {post['status']}).")
        else:
            if post["status"] not in ("draft", "pending"):
                raise WPError(f"임시글이 아닙니다 (상태 {post['status']}). 이미 공개된 글은 --check 를 쓰세요.")
            problems = preflight(wp, post)
            if problems:
                for p in problems:
                    print(f"  ! {p}")
                print("발행하지 않습니다.")
                return 1
            print("  발행 전 점검 통과.")
            if not args.apply:
                print("[예정] 운영자가 발행을 요청했다면 --apply 로 다시 실행하세요.")
                return 0
            post = wp.post(f"/wp/v2/posts/{post['id']}", {"status": "publish"})
            post = wp.get(f"/wp/v2/posts/{post['id']}", context="edit")
            print(f"[적용] 공개 발행: {post['link']}  ({post['date']})")

        wp.post("/wp-super-cache/v1/cache", {"all": True})
        print("  캐시 삭제 완료")
        failed = verify(post["link"], post)
        if args.apply:
            record_topic(args.slug, post["link"])
            print(f"  네이버 서치어드바이저 → 요청 → 웹 페이지 수집에 {post['link']} 를 넣어 주세요.")
        if failed:
            print("확인 실패: " + ", ".join(failed))
            return 1
    except WPError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
