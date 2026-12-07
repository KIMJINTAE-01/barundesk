"""바른데스크 초기 세팅 값 (docs/barundesk-handoff.md 4절 기준)."""

# /wp/v2/settings 로 바꿀 수 있는 옵션
SETTINGS = {
    "title": "바른데스크",
    "description": "허리 아픈 직장인을 위한 책상 장비 비교",  # 2026-12-07 운영자 결정: 실제 사이트 문구 유지
    "timezone": "Asia/Seoul",
    "date_format": "Y년 n월 j일",
    "posts_per_page": 9,
    "default_comment_status": "closed",
    "default_ping_status": "closed",
}

# 기본 카테고리("미분류")를 바꿀 이름·슬러그
DEFAULT_CATEGORY = {"name": "기타", "slug": "etc"}

# (이름, 슬러그, 설명)
CATEGORIES = [
    ("모니터·화면", "monitor", "모니터암, 모니터, 받침대"),
    ("키보드·마우스", "input", "손목 부담을 줄이는 입력장치"),
    ("의자·쿠션", "chair", "요추 받침, 방석, 발받침"),
    ("책상·스탠딩 데스크", "desk", "내 키에 맞는 책상 높이"),
    ("거치대·소품", "accessory", "노트북·태블릿 거치대"),
    ("셋업 가이드", "setup-guide", "내 몸에 맞춘 책상 세팅"),
    ("자세 정보", "posture", "바른 자세와 책상 환경에 관한 정보"),
]

# 고정 페이지. 내용은 pages/<slug>.html (블록 마크업). 모두 임시글(draft)로 만든다.
PAGES = [
    ("소개", "about"),
    ("광고·제휴 고지", "disclosure"),
    ("개인정보처리방침", "privacy-policy"),
    ("문의", "contact"),
]

# 메인 메뉴: (라벨, 대상) — 대상은 "home", "category:<slug>", "page:<slug>"
MENU_TITLE = "메인 메뉴"
MENU = [
    ("홈", "home"),
    ("모니터·화면", "category:monitor"),
    ("키보드·마우스", "category:input"),
    ("의자·쿠션", "category:chair"),
    ("책상", "category:desk"),
    ("셋업 가이드", "category:setup-guide"),
    ("소개", "page:about"),
]

# REST API로 할 수 없어 관리자 화면에서 직접 하는 일
MANUAL_STEPS = [
    "외모 → 테마: Twenty Twenty-Five 설치 확인 후 dist/의 바른데스크 테마 zip 업로드·활성화",
    "설정 → 고유주소: '글 이름' (/%postname%/) 선택 후 저장  ※ 메뉴를 만들기 전에 먼저",
    "설정 → 개인정보: '개인정보처리방침' 페이지를 지정",
    "고정 페이지 4개의 [ ] 빈칸을 채운 뒤 직접 공개(발행)",
]
