"""바른데스크 초기 세팅: 사이트 옵션, 카테고리, 고정 페이지(임시글), 메인 메뉴.

    python scripts/setup/site_setup.py            # 확인만 (아무것도 바꾸지 않음)
    python scripts/setup/site_setup.py --apply    # 실제로 적용

원칙
- 기본은 확인(dry-run). --apply 를 줘야 바뀐다.
- 여러 번 실행해도 안전하다: 이미 있는 카테고리·페이지·메뉴는 건드리지 않는다.
- 고정 페이지는 임시글(draft)로만 만든다. 공개는 운영자가 빈칸을 채운 뒤 직접 한다.
- 이미 공개된 페이지는 어떤 옵션으로도 덮어쓰지 않는다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

from wpapi import WP, WPError, block_attrs, connect  # noqa: E402
import site_spec as spec  # noqa: E402

ANY_STATUS = "publish,future,draft,pending,private"


class Plan:
    def __init__(self, apply: bool):
        self.apply = apply
        self.changes = 0

    def note(self, msg: str):
        print(f"  · {msg}")

    def change(self, msg: str, fn):
        self.changes += 1
        if self.apply:
            result = fn()
            print(f"  [적용] {msg}")
            return result
        print(f"  [예정] {msg}")
        return None


def check_user(wp: WP):
    me = wp.get("/wp/v2/users/me", context="edit")
    roles = me.get("roles", [])
    print(f"접속: {wp.url}  (사용자: {me.get('name')}, 권한: {', '.join(roles) or '알 수 없음'})")
    if "administrator" not in roles:
        raise WPError("관리자 계정의 애플리케이션 비밀번호가 필요합니다.")
    if not wp.pretty:
        print("  ! 고유주소가 아직 '기본'입니다. 설정 → 고유주소에서 '글 이름'으로 바꾼 뒤 다시 실행하세요.")


def setup_settings(wp: WP, plan: Plan) -> dict:
    print("\n[1] 사이트 옵션")
    current = wp.get("/wp/v2/settings")
    diff = {k: v for k, v in spec.SETTINGS.items() if current.get(k) != v}
    if not diff:
        plan.note("모두 설정되어 있음")
    for key, value in diff.items():
        plan.note(f"{key}: {current.get(key)!r} → {value!r}")
    if diff:
        plan.change(f"옵션 {len(diff)}개 변경", lambda: wp.post("/wp/v2/settings", diff))
    return current


def setup_default_category(wp: WP, plan: Plan, settings: dict):
    print("\n[2] 기본 카테고리")
    cat_id = settings.get("default_category")
    if not cat_id:
        plan.note("기본 카테고리를 찾을 수 없어 건너뜀")
        return
    cat = wp.get(f"/wp/v2/categories/{cat_id}", context="edit")
    want = spec.DEFAULT_CATEGORY
    if cat.get("name") == want["name"] and cat.get("slug") == want["slug"]:
        plan.note(f"이미 '{want['name']}' ({want['slug']})")
        return
    plan.change(
        f"'{cat.get('name')}' ({cat.get('slug')}) → '{want['name']}' ({want['slug']})",
        lambda: wp.post(f"/wp/v2/categories/{cat_id}", want),
    )


def find_category(wp: WP, slug: str):
    found = wp.get("/wp/v2/categories", slug=slug, context="edit")
    return found[0] if found else None


def setup_categories(wp: WP, plan: Plan):
    print("\n[3] 카테고리")
    for name, slug, desc in spec.CATEGORIES:
        cat = find_category(wp, slug)
        if cat:
            extra = "" if cat.get("name") == name else f"  (현재 이름 '{cat.get('name')}', 그대로 둠)"
            plan.note(f"있음: {name} ({slug}){extra}")
            continue
        plan.change(
            f"만들기: {name} ({slug})",
            lambda n=name, s=slug, d=desc: wp.post("/wp/v2/categories", {"name": n, "slug": s, "description": d}),
        )


def find_page(wp: WP, slug: str):
    found = wp.get("/wp/v2/pages", slug=slug, status=ANY_STATUS, context="edit")
    return found[0] if found else None


def setup_pages(wp: WP, plan: Plan, update_drafts: bool):
    print("\n[4] 고정 페이지 (임시글)")
    for title, slug in spec.PAGES:
        content = (HERE / "pages" / f"{slug}.html").read_text(encoding="utf-8")
        page = find_page(wp, slug)
        if not page:
            plan.change(
                f"만들기: {title} (/{slug}/, 임시글)",
                lambda t=title, s=slug, c=content: wp.post(
                    "/wp/v2/pages", {"title": t, "slug": s, "status": "draft", "content": c}
                ),
            )
            continue
        status = page.get("status")
        if status == "draft" and update_drafts:
            plan.change(
                f"임시글 내용 교체: {title} (/{slug}/, id {page['id']})",
                lambda pid=page["id"], t=title, c=content: wp.post(f"/wp/v2/pages/{pid}", {"title": t, "content": c}),
            )
        elif status == "draft":
            plan.note(f"있음(임시글): {title} — 내용을 바꾸려면 --update-draft-pages")
        else:
            plan.note(f"있음({status}): {title} — 공개된 페이지는 건드리지 않음")


def menu_markup(wp: WP) -> str:
    links = []
    for label, target in spec.MENU:
        attrs = {"label": label}
        if target == "home":
            attrs.update(url=f"{wp.url}/", kind="custom")
        elif target.startswith("category:"):
            slug = target.split(":", 1)[1]
            cat = find_category(wp, slug)
            if not cat:
                raise WPError(f"메뉴용 카테고리 '{slug}'가 없습니다.")
            attrs.update(type="category", id=cat["id"], url=f"{wp.url}/category/{slug}/", kind="taxonomy")
        elif target.startswith("page:"):
            slug = target.split(":", 1)[1]
            page = find_page(wp, slug)
            if not page:
                raise WPError(f"메뉴용 페이지 '{slug}'가 없습니다.")
            attrs.update(type="page", id=page["id"], url=f"{wp.url}/{slug}/", kind="post-type")
        attrs["isTopLevelLink"] = True
        links.append(f"<!-- wp:navigation-link {block_attrs(attrs)} /-->")
    return "\n".join(links)


def setup_menu(wp: WP, plan: Plan):
    print(f"\n[5] 메인 메뉴 ('{spec.MENU_TITLE}')")
    menus = wp.get("/wp/v2/navigation", search=spec.MENU_TITLE, status=ANY_STATUS, context="edit")
    if any((m.get("title") or {}).get("raw") == spec.MENU_TITLE for m in menus):
        plan.note("이미 있음 — 건드리지 않음")
        return
    if not wp.pretty:
        plan.note("고유주소를 '글 이름'으로 바꾼 뒤 다시 실행하면 만듭니다 (링크 주소가 달라지므로)")
        return
    plan.note(" · ".join(label for label, _ in spec.MENU))
    plan.change(
        "메뉴 만들기 (헤더 내비게이션에 바로 표시됨)",
        lambda: wp.post(
            "/wp/v2/navigation",
            {"title": spec.MENU_TITLE, "status": "publish", "content": menu_markup(wp)},
        ),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="바른데스크 워드프레스 초기 세팅")
    ap.add_argument("--apply", action="store_true", help="실제로 적용 (없으면 확인만)")
    ap.add_argument("--update-draft-pages", action="store_true", help="이미 있는 임시글 페이지의 내용을 pages/*.html로 교체")
    args = ap.parse_args()

    try:
        wp = connect()
        print("== 적용 모드 ==" if args.apply else "== 확인 모드 (바뀌는 것 없음) ==")
        check_user(wp)
        plan = Plan(args.apply)
        settings = setup_settings(wp, plan)
        setup_default_category(wp, plan, settings)
        setup_categories(wp, plan)
        setup_pages(wp, plan, args.update_draft_pages)
        setup_menu(wp, plan)
    except WPError as e:
        print(f"\n오류: {e}", file=sys.stderr)
        return 1

    print("\n[관리자 화면에서 직접 할 일]")
    for i, step in enumerate(spec.MANUAL_STEPS, 1):
        print(f"  {i}. {step}")
    if not args.apply and plan.changes:
        print(f"\n변경 {plan.changes}건이 예정되어 있습니다. 확인 후 --apply 로 다시 실행하세요.")
    elif not plan.changes:
        print("\n바꿀 것이 없습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
