"""주제 목록에서 새 글 초안을 시작한다.

    python scripts/publish/new_post.py list            # 아직 안 쓴 주제 10개
    python scripts/publish/new_post.py list --n 30 --q 의자
    python scripts/publish/new_post.py start 2 --slug single-monitor-arm-compare          # 확인만
    python scripts/publish/new_post.py start 2 --slug single-monitor-arm-compare --apply  # 파일 만들기

start 가 하는 일
- content/templates/<틀>.html 을 content/drafts/<slug>.html 로 복사 (slug·category·template 채움)
- content/links/<slug>.txt 링크 파일 뼈대 (제품명만, 링크·배너는 운영자가 붙임)
- content/topics/topics.csv 의 해당 주제 상태를 '초안', 메모에 초안 파일 이름

틀은 '글 형식'이 '2종 비교'면 compare, 나머지는 guide. --template 으로 바꿀 수 있다.
카테고리는 '분야'로 짐작하고 --category 로 바꿀 수 있다. 날짜·예약은 다루지 않는다.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOPICS = ROOT / "content" / "topics" / "topics.csv"
CATEGORIES = {"monitor", "desk", "chair", "input", "accessory", "posture", "setup-guide", "etc"}
FIELD_TO_CATEGORY = {
    "의자": "chair", "쿠션·방석": "chair", "모니터·화면": "monitor", "입력장치": "input", "책상": "desk",
    "거치대": "accessory", "정리·소품": "accessory", "조명": "accessory", "정보": "posture",
    "자세 습관": "posture", "목·어깨·손목": "posture", "종합 셋업": "setup-guide",
}


def load() -> tuple[list[str], list[dict]]:
    text = TOPICS.read_text(encoding="utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    return list(reader.fieldnames or []), list(reader)


def save(fields: list[str], rows: list[dict]) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    TOPICS.write_text(buf.getvalue(), encoding="utf-8-sig", newline="")


def cmd_list(args) -> int:
    _, rows = load()
    todo = [r for r in rows if r["상태"] == "예정" and (not args.q or args.q in r["주제 (제목 초안)"] + r["분야"] + r["제품군"])]
    for r in todo[: args.n]:
        print(f"{r['번호']:>4}  [{r['글 형식']}] {r['주제 (제목 초안)']}  ({r['분야']})")
    print(f"-- 남은 주제 {len(todo)}개")
    return 0


def cmd_start(args) -> int:
    fields, rows = load()
    row = next((r for r in rows if r["번호"] == str(args.number)), None)
    if not row:
        print(f"오류: 번호 {args.number} 주제가 없습니다.", file=sys.stderr)
        return 1
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        print("오류: slug 는 영문 소문자·숫자·하이픈만 씁니다.", file=sys.stderr)
        return 1
    template = args.template or ("compare" if row["글 형식"] == "2종 비교" else "guide")
    category = args.category or FIELD_TO_CATEGORY.get(row["분야"], "etc")
    if category not in CATEGORIES:
        print(f"오류: 카테고리는 {', '.join(sorted(CATEGORIES))} 중 하나입니다.", file=sys.stderr)
        return 1
    draft = ROOT / "content" / "drafts" / f"{args.slug}.html"
    links = ROOT / "content" / "links" / f"{args.slug}.txt"
    for f in (draft, links):
        if f.exists():
            print(f"오류: 이미 있습니다: {f.relative_to(ROOT)} (덮어쓰지 않습니다)", file=sys.stderr)
            return 1

    text = (ROOT / "content" / "templates" / f"{template}.html").read_text(encoding="utf-8")
    text = re.sub(r'"slug": "\{\{작성[^"]*\}\}"', f'"slug": "{args.slug}"', text, count=1)
    text = re.sub(r'"category": "\{\{작성[^"]*\}\}"', f'"category": "{category}"', text, count=1)
    topic = f'"topic": {row["번호"]},\n  "topic_title": {json.dumps(row["주제 (제목 초안)"], ensure_ascii=False)},\n  '
    text = text.replace('"template": ', topic + '"template": ', 1)

    a = row["비교 제품 A"] or "{{작성: 제품 A 이름 (운영자가 직접 쓰는 제품)}}"
    b = row["비교 제품 B"] or "{{작성: 제품 B 이름}}"
    link_text = (
        f"# {row['번호']}. {row['주제 (제목 초안)']}\n"
        "# 쿠팡 파트너스에서 상품마다 단축 URL과 배너 iframe HTML을 붙인다. 형식: content/links/_example.txt\n\n"
        f"A: {a}\n링크:\n배너:\n\nB: {b}\n링크:\n배너:\n"
    )

    print(f"주제 {row['번호']}: {row['주제 (제목 초안)']} [{row['글 형식']}]")
    print(f"  틀 {template}  카테고리 {category}")
    print(f"  초안   {draft.relative_to(ROOT)}\n  링크   {links.relative_to(ROOT)}\n  주제 목록 상태 '예정' → '초안'")
    if not args.apply:
        print("[예정] 확인 후 --apply 로 다시 실행하세요.")
        return 0
    draft.write_text(text, encoding="utf-8", newline="")
    links.parent.mkdir(exist_ok=True)
    links.write_text(link_text, encoding="utf-8", newline="")
    row["상태"] = "초안"
    row["메모"] = (row["메모"] + " " if row["메모"] else "") + f"drafts/{args.slug}.html"
    save(fields, rows)
    print("[적용] 만들었습니다.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="새 글 초안 시작")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list", help="아직 안 쓴 주제 보기")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--q", help="주제·분야·제품군에 들어간 말로 거르기")
    p = sub.add_parser("start", help="주제 번호로 초안 시작")
    p.add_argument("number", type=int)
    p.add_argument("--slug", required=True)
    p.add_argument("--template", choices=["compare", "guide"])
    p.add_argument("--category")
    p.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    return cmd_list(args) if args.cmd == "list" else cmd_start(args)


if __name__ == "__main__":
    sys.exit(main())
