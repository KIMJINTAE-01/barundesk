"""운영자가 찍은 사진을 정리해서 워드프레스 미디어로 올린다.

    python scripts/publish/upload_photo.py <사진> --name k860-desk --alt "책상 위 K860 키보드"           # 정리만
    python scripts/publish/upload_photo.py <사진> --name k860-desk --alt "책상 위 K860 키보드" --apply   # 올리기

하는 일
- 휴대폰 회전 정보대로 바로 세운 뒤, 위치(GPS)·기기 정보 등 EXIF를 모두 지운다.
- --crop 으로 잘라 내고, --keep 상자 밖(주변 사물·서류 등)은 흐리게 처리할 수 있다.
- 긴 변을 1600px로 줄이고 JPEG(품질 82)로 content/photos/<name>.jpg 에 저장한다.
- --apply: 워드프레스 미디어에 올리고 대체 텍스트를 넣은 뒤, 본문에 붙일 이미지 블록을 출력한다.
  (출처 표시 "이미지: 직접 촬영" 포함)

원칙
- 올리기 전에 Claude가 사진을 직접 보고 얼굴·사원증·화면 속 회사 정보·서류 등이 보이면 올리지 않는다.
- HEIC(아이폰 기본 형식)는 읽지 못한다. 휴대폰에서 JPG로 보내거나 '호환성 우선'으로 찍어 달라고 한다.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

from wpapi import ROOT, WPError, connect  # noqa: E402

MAX_SIDE = 1600
OUT_DIR = ROOT / "content" / "photos"


def parse_box(text: str | None) -> tuple[float, float, float, float] | None:
    """'x0,y0,x1,y1' (0~1 비율) → 튜플."""
    if not text:
        return None
    v = [float(x) for x in text.split(",")]
    if len(v) != 4 or not (0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1):
        raise WPError("상자는 x0,y0,x1,y1 (0~1 사이, 왼쪽 위→오른쪽 아래) 형식입니다.")
    return v[0], v[1], v[2], v[3]


def blur_outside(img: Image.Image, keep: tuple[float, float, float, float]) -> Image.Image:
    """keep 상자 밖을 흐리게. 경계는 부드럽게 이어 붙인다."""
    w, h = img.size
    radius = max(12, int(min(w, h) * 0.025))
    blurred = img.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new("L", img.size, 0)
    box = (int(keep[0] * w), int(keep[1] * h), int(keep[2] * w), int(keep[3] * h))
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=int(min(w, h) * 0.03), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(int(min(w, h) * 0.02)))
    return Image.composite(img, blurred, mask)


def clean(src: Path, name: str, crop=None, keep=None) -> Path:
    img = Image.open(src)
    img = ImageOps.exif_transpose(img)  # 회전 반영
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    if crop:
        w, h = img.size
        img = img.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    if keep:
        img = blur_outside(img, keep)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{name}.jpg"
    # exif 인자를 주지 않으면 EXIF 없이 저장된다
    img.save(out, "JPEG", quality=82, optimize=True, progressive=True)
    check = Image.open(out)
    if check.getexif():
        raise WPError("EXIF가 남아 있습니다. 올리지 않습니다.")
    return out


def upload(wp, path: Path, alt: str) -> dict:
    url = wp._endpoint("/wp/v2/media", None, wp.pretty)
    req = urllib.request.Request(
        url,
        data=path.read_bytes(),
        method="POST",
        headers={
            "Authorization": wp._auth,
            "Content-Type": "image/jpeg",
            "Content-Disposition": f'attachment; filename="{path.name}"',
            "Accept": "application/json",
            "User-Agent": "barundesk-setup/0.1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            media = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise WPError(f"사진 올리기 실패: HTTP {e.code}") from None
    return wp.post(f"/wp/v2/media/{media['id']}", {"alt_text": alt})


def block(media: dict, alt: str, caption: str) -> str:
    sizes = media.get("media_details", {}).get("sizes", {})
    src = (sizes.get("large") or {}).get("source_url") or media["source_url"]
    cap = html.escape(caption) if caption else "{{작성: 사진 설명}}"
    return (
        f'<!-- wp:image {{"id":{media["id"]},"sizeSlug":"large","linkDestination":"none","className":"bd-photo"}} -->\n'
        f'<figure class="wp-block-image size-large bd-photo"><img src="{src}" alt="{html.escape(alt)}" '
        f'class="wp-image-{media["id"]}"/><figcaption class="wp-element-caption">{cap}'
        f'<br><span class="bd-credit">이미지: 직접 촬영</span></figcaption></figure>\n'
        "<!-- /wp:image -->"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="운영자 사진 정리·업로드")
    ap.add_argument("photo", type=Path)
    ap.add_argument("--name", required=True, help="파일 이름 (영문 소문자-하이픈)")
    ap.add_argument("--alt", required=True, help="대체 텍스트: 사진에 무엇이 보이는지 한 문장")
    ap.add_argument("--caption", default="", help="본문 그림 설명")
    ap.add_argument("--crop", help="먼저 잘라 낼 범위 x0,y0,x1,y1 (0~1 비율)")
    ap.add_argument("--keep", help="선명하게 둘 범위 x0,y0,x1,y1 (0~1 비율, 자른 뒤 기준). 밖은 흐리게")
    ap.add_argument("--apply", action="store_true", help="워드프레스에 올리기 (없으면 정리만)")
    args = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.name):
        print("오류: --name 은 영문 소문자·숫자·하이픈만 씁니다.", file=sys.stderr)
        return 1
    try:
        out = clean(args.photo, args.name, parse_box(args.crop), parse_box(args.keep))
        w, h = Image.open(out).size
        print(f"정리: {out.relative_to(ROOT)}  {w}×{h}  {out.stat().st_size // 1024}KB  (EXIF 없음)")
        if not args.apply:
            print("[예정] 사진 내용을 확인한 뒤 --apply 로 올리세요.")
            return 0
        wp = connect()
        media = upload(wp, out, args.alt)
        print(f"[적용] 미디어 id {media['id']}: {media['source_url']}\n")
        print(block(media, args.alt, args.caption))
    except (WPError, OSError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
