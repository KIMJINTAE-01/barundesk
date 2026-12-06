"""theme/barundesk 를 업로드용 zip으로 묶는다 → dist/barundesk-<버전>.zip

    python scripts/setup/build_theme_zip.py
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THEME = ROOT / "theme" / "barundesk"
SKIP = {"README.md", ".DS_Store", "Thumbs.db"}


def main() -> int:
    header = (THEME / "style.css").read_text(encoding="utf-8")
    m = re.search(r"^Version:\s*(\S+)", header, re.M)
    version = m.group(1) if m else "dev"
    out = ROOT / "dist" / f"barundesk-{version}.zip"
    out.parent.mkdir(exist_ok=True)
    files = sorted(p for p in THEME.rglob("*") if p.is_file() and p.name not in SKIP)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, Path("barundesk") / p.relative_to(THEME))
    print(f"{out.relative_to(ROOT)}  ({len(files)}개 파일)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
