# 바른데스크 자식 테마

Twenty Twenty-Five(부모 테마)가 먼저 설치되어 있어야 한다.

| 파일 | 역할 |
| --- | --- |
| `theme.json` | 색·글꼴·제목·버튼 토큰, 넓은 폭 1180px / 본문 폭 720px |
| `style.css` | `bd-` 컴포넌트 CSS (히어로, 그림 상자, 카테고리 카드, 글 카드, 푸터, 860/520px 반응형) |
| `functions.php` | Pretendard(CDN)와 style.css 불러오기, `barundesk_svg()` |
| `templates/home.html` | 홈: 헤더 → 히어로 → 카테고리 카드 → 최신 비교 글(9개) → 푸터 |
| `parts/footer.html` | 먹색 푸터 + 제휴 고지 상시 노출 + 필수 페이지 링크 |
| `patterns/hero.php`, `patterns/categories.php` | 인라인 SVG를 테마 파일에서 출력 (kses에 지워지지 않음) |
| `assets/svg/` | `assets/illustrations/`에서 생성한 SVG 사본 |

## 그림 바꾸기
```
cd assets/illustrations
python hero.py
python cards.py
copy hero.svg, card-*.svg → theme/barundesk/assets/svg/
```

## 설치
`theme/barundesk` 폴더를 zip으로 묶어 **외모 → 테마 → 새로 추가 → 테마 업로드**. 관리자 화면에서 템플릿을 수정하면 DB 사본이 파일보다 우선하니, 수정은 이 폴더에서 하고 다시 올린다.

## 전제 (세팅 스크립트가 만들 것)
- 카테고리 슬러그 `monitor`, `input`, `chair`, `desk`, `accessory`, `setup-guide` (카드 링크 `/category/<slug>/`)
- 고정 페이지 `about`, `disclosure`, `privacy-policy`, `contact` (푸터 링크)
- 고유주소 `/%postname%/`, 한 페이지 글 수 9
