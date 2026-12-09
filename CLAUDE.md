# CLAUDE.md — 바른데스크

허리가 좋지 않은 사무직 직장인(JIN)이 운영하는 워드프레스 제휴 블로그. 바른 자세에 도움이 되는 데스크 용품을 2종씩 비교하고 쿠팡 파트너스 링크로 수익을 낸다.
자세한 배경과 결정 이력은 `docs/barundesk-handoff.md`를 먼저 읽는다.

## 현재 상태
- 디자인 시안은 WordPress Playground에서 완성. 실제 사이트는 아직 없음.
- 카페24 뉴매니지드 워드프레스(비즈니스) + `barundesk.com` 결제 예정. 결제·로그인은 운영자가 직접 한다.
- 발행 빈도(매일 / 평일 주 5회)는 미정. 정해지기 전에는 날짜 관련 자동화를 만들지 않는다.

## 이 저장소에서 할 일
1. Twenty Twenty-Five **자식 테마**로 시안 디자인을 코드화 (`theme/barundesk/`)
2. 카테고리·메뉴·고정 페이지·옵션 초기 세팅 스크립트 (`scripts/setup/`)
3. 주제 목록 → 초안 → 워드프레스 REST API **임시글(draft)** 업로드 파이프라인 (`scripts/publish/`)
4. 선 그림 일러스트 생성기 (`assets/illustrations/`)

## 폴더 구조 (목표)
```
theme/barundesk/        자식 테마 (style.css, theme.json, templates/, parts/, assets/svg/)
scripts/setup/          초기 세팅 (WP-CLI 또는 REST API)
scripts/publish/        초안 업로드
assets/illustrations/   iso.py, hero.py, cards.py, *.svg
content/topics/         365개 주제 목록 (xlsx → csv)
content/drafts/         글 초안 (블록 마크업 .html)
docs/                   인수인계 문서
```

## 디자인 규칙
- 색: ink `#26272A`, paper `#F3F3F0`(배경), surface `#FAFAF8`(카드), line `#DADAD5`, muted `#6B6E73`, green `#2F6B4F`(포인트는 이것 하나만)
- 글꼴: `Pretendard, 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif`, 본문 1.0625rem / 줄간격 1.8, 제목 700
- 버튼은 먹색 알약형, 카드·그림 상자 radius 10px, 테두리 1px `#DADAD5`
- 일러스트: 흰 면 + 먹색 1.1px 선, 30° 아이소메트릭, 설명선·라벨은 green. 남의 그림·상품 사진을 가져오지 않는다.
- 클래스 접두사 `bd-` (`bd-hero`, `bd-fig`, `bd-cats`, `bd-cat`)
- 모바일 860px / 520px에서 한 단계씩 단 수를 줄인다.

## 글 작성 규칙 (반드시 지킬 것)
- 제휴 링크가 있는 글은 **본문 맨 첫머리(`bd-disclosure` 상자)**에 다음 문구를 본문보다 작지 않은 굵은 글씨로 둔다. 제목의 `[광고]`는 쓰지 않는다 (공정위 추천·보증 심사지침: 표시는 "제목 또는 첫 부분", 2026-12-09 운영자 결정):
  `이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.`
- 모호한 표현("소정의 수수료를 받을 수 있음") 금지.
- **써보지 않은 제품에 체험 표현("써보니", "사용해 보면") 금지.** 섹션 제목은 "스펙과 구매 후기로 본 특징", 첫 줄은 "제조사 사양과 공개된 구매 후기를 바탕으로 정리했습니다."
- 직접 써본 제품만 "직접 사용 중"으로 표시. 운영자 경험은 지어내지 말고 `[ ]` 자리로 비워 둔다.
- 건강 효과 단정 금지("허리 디스크가 낫는다" X). "바른 자세를 유지하기 쉽게 돕는다" 수준. 글 끝에 진료 권고 한 줄.
- 가격은 "5만 원대"처럼 가격대만. 스펙 출처를 표 아래에 링크로 밝힌다.
- 상품 이미지는 쿠팡 파트너스가 제공하는 이미지 링크 HTML만 사용. 운영자 사진도 쓰지 않는다 — 이미지는 쿠팡 제공 이미지와 직접 그린 그림뿐.
- 본문 그림마다 출처를 적는다. Claude가 만든 그림은 figcaption 끝에 `<br><span class="bd-credit">이미지: AI 제작</span>`. (운영자가 직접 찍은 사진을 쓰게 되면 "이미지: 직접 촬영")
- 비교 글 구조: 대가성 문구 → 대표 그림 → 후크(제목의 "한 가지") → 운영자 스토리 → 비교표 → 직접 사용 제품 후기 → 스펙 기반 제품 → 어떤 걸 고를까요 표(+쿠팡 링크) → 구매 전 체크리스트 → 그림 + 진료 권고 → 다음으로 읽을 글

## 워드프레스 작업 시 주의
- 권한 없는 `wp_update_post`는 kses가 `<svg>`를 지운다. 인라인 SVG는 테마 파일(템플릿·패턴)에 넣거나 관리자 권한으로 저장한다.
- 템플릿·스타일 변경은 DB가 아니라 자식 테마 파일로 관리해서 재현 가능하게 한다.
- 고유주소 `/%postname%/`, 댓글 기본 닫힘, 시간대 `Asia/Seoul`.

## 보안·운영 원칙
- 워드프레스 애플리케이션 비밀번호, API 키는 운영자가 `.env`에 직접 넣는다. **코드·커밋·로그·채팅에 남기지 않는다.** `.env`는 `.gitignore`에 포함.
- 자동화는 **`status: draft`까지만**. 공개 발행(publish)은 운영자가 확인한 뒤 직접 한다.
- 운영 중인 사이트의 글·페이지 삭제, 플러그인 설치·삭제, 설정 변경은 실행 전에 운영자에게 확인받는다.
- 결제, 로그인, 계정 생성은 대신하지 않는다.

## 참고 링크
- 첫 글 초안 (Claude Docs): https://claude.ai/artifact/XQwaUGgA2w2skYnLiHsjSW
- 365개 주제 목록 (Claude Sheets): https://claude.ai/artifact/GXoVQgTGxUBr5uizkaVzLk
