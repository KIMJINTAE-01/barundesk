# 글 틀

새 글은 틀을 `content/drafts/<slug>.html`로 복사해서 채운다.

| 틀 | 쓰는 때 | 본보기 |
|---|---|---|
| `compare.html` | 제품 2종 비교 (하나는 운영자가 직접 쓰는 제품) | `drafts/dual-monitor-arm-compare.html` |
| `guide.html` | 공식 기준을 정리하는 정보형 글 + 관련 제품 소개 | `drafts/monitor-eye-level-rules.html` |

## 자리 표시 세 가지

| 표시 | 누가 채우나 | 남아 있으면 |
|---|---|---|
| `{{작성: …}}` | Claude (자료 확인 후 작성). 안내문대로 채우거나 문단째 삭제 | **올리기 거부** |
| `{{product:A:name}}` · `{{product:A:link}}` · `{{coupang:rail}}` · `{{coupang:buttons}}` | 쿠팡 링크 넣기 스크립트 (링크 파일에서) | **올리기 거부** |
| `[운영자: …]` | 운영자. 경험은 지어내지 않는다 | 올라가지만 빈칸 목록으로 알림 |

## 쿠팡 링크 채우기
1. `content/links/_example.txt`를 `content/links/<slug>.txt`로 복사하고, 쿠팡 파트너스에서 상품마다 **단축 URL**과 **배너 iframe HTML**을 붙인다.
2. `python scripts/publish/fill_links.py content/drafts/<slug>.html` 로 확인, `--apply`로 초안에 쓴다.
   - 링크는 `link.coupang.com`, 배너는 `coupa.ng` 주소만 받는다.

`{{svg:이름}}`은 `assets/illustrations/이름.svg`로 바뀐다. 틀의 `{{svg:작성-기준-그림}}`은 새 그림 이름으로 바꾼다.

## 꼭 지킬 것 (CLAUDE.md 요약)
- 맨 앞은 대가성 문구 상자. 제목에 [광고] 없음.
- 직접 써보지 않은 제품: "스펙과 구매 후기로 본 특징", 체험 표현 금지.
- 가격은 가격대만, 스펙·기준은 출처 링크.
- 그림마다 `이미지: AI 제작`.
- 효과 단정 금지, 진료 권고 한 줄.

## 올리기 전 자동 검사 (`upload_draft.py`)
하나라도 걸리면 올리지 않는다.
- 맨 앞 대가성 문구 상자, 채우지 않은 `{{…}}`, 진료 권고 문장
- 금지 표현: 모호한 수수료 문구, 건강 효과 단정("낫습니다", "통증이 없어", "완치" 등), 제목의 [광고]
- "스펙과 구매 후기로 본 특징" 섹션: 첫 줄 고정 문구, 체험 표현("써보니", "사용해 보면", "직접 사용" 등) 금지
- 정확한 가격(59,900원) 금지 → 가격대
- 그림마다 `이미지: AI 제작`/`이미지: 직접 촬영`, 쿠팡 제공이 아닌 `<img>` 금지
- 쿠팡 링크는 `rel`에 `sponsored`, 표가 있으면 `bd-source` 출처 링크

## 발행 (`publish_post.py`) — 운영자가 요청한 글만
- `python scripts/publish/publish_post.py <slug>`: 발행 전 점검 (빈칸·규칙·마지막 수정)
- `--apply`: 공개 발행 → 캐시 삭제 → 로그아웃 화면 확인 → 주제 목록 '발행'·URL
- `--check`: 이미 공개된 글을 고친 뒤 캐시 삭제와 확인만
