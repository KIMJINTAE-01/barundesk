<?php
/**
 * 바른데스크 자식 테마
 *
 * 부모(Twenty Twenty-Five)는 자기 style.css를 직접 불러오므로,
 * 여기서는 글꼴(Pretendard)과 자식 테마 style.css만 추가한다.
 *
 * @package barundesk
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'BARUNDESK_PRETENDARD_CSS', 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css' );

add_action(
	'wp_enqueue_scripts',
	function () {
		wp_enqueue_style( 'barundesk-pretendard', BARUNDESK_PRETENDARD_CSS, array(), null );
		wp_enqueue_style(
			'barundesk-style',
			get_stylesheet_uri(),
			array( 'barundesk-pretendard' ),
			wp_get_theme()->get( 'Version' )
		);
	}
);

add_action(
	'after_setup_theme',
	function () {
		// 블록 편집기에서도 같은 모양으로 보이게.
		add_editor_style( array( BARUNDESK_PRETENDARD_CSS, 'style.css' ) );
	}
);

/**
 * 검색엔진 소유 확인 메타 태그.
 * 구글 서치콘솔·네이버 서치어드바이저의 "HTML 태그" 방식에서 받은 content 값만 넣는다.
 * 비어 있으면 출력하지 않는다. (공개되는 값이라 비밀 정보가 아니다.)
 */
const BARUNDESK_SITE_VERIFICATION = array(
	'google-site-verification' => 'k8JbVweRmXJaIni5D7dF45ovlCnNmrlnsT7vEKKCeLg',
	'naver-site-verification'  => '95c3bffb9196901c3aa407f63dcf0aa730679019',
);

add_action(
	'wp_head',
	function () {
		foreach ( BARUNDESK_SITE_VERIFICATION as $name => $content ) {
			if ( '' !== $content ) {
				printf( '<meta name="%s" content="%s" />' . "\n", esc_attr( $name ), esc_attr( $content ) );
			}
		}
	},
	1
);

/**
 * 구글 애널리틱스(GA4) 측정 ID. 공개되는 값이라 비밀 정보가 아니다.
 * 비우면 추적 코드를 출력하지 않는다. 로그인한 사용자(운영자)의 방문은 통계에서 뺀다.
 */
const BARUNDESK_GA4_ID = 'G-CRRR1N49ZQ';

add_action(
	'wp_head',
	function () {
		if ( '' === BARUNDESK_GA4_ID || is_user_logged_in() || is_preview() ) {
			return;
		}
		$id = esc_js( BARUNDESK_GA4_ID );
		printf( '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>' . "\n", esc_attr( BARUNDESK_GA4_ID ) );
		echo "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','{$id}');</script>\n"; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	},
	2
);

/**
 * 검색 결과 설명문(meta description)과 공유 미리보기(Open Graph) 태그.
 * - 글·페이지: 요약(excerpt), 카테고리: 카테고리 설명, 그 밖: 사이트 태그라인
 * - 상품·운영자 사진을 쓰지 않으므로 og:image는 넣지 않는다 (SVG는 공유 미리보기에서 지원되지 않음).
 * - SEO 플러그인을 설치하면 중복되지 않도록 출력하지 않는다.
 */
function barundesk_meta_description() {
	if ( is_singular() ) {
		$text = get_the_excerpt( get_queried_object_id() );
	} elseif ( is_category() || is_tag() || is_tax() ) {
		$text = term_description();
	} else {
		$text = get_bloginfo( 'description' );
	}
	$text = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( (string) $text ) ) );
	if ( mb_strlen( $text ) > 160 ) {
		$text = mb_substr( $text, 0, 157 ) . '…';
	}
	return $text;
}

add_action(
	'wp_head',
	function () {
		if ( defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) || defined( 'AIOSEO_VERSION' ) || is_404() || is_search() ) {
			return;
		}
		$desc = barundesk_meta_description();
		$url  = is_singular() ? wp_get_canonical_url() : '';
		if ( ! $url ) {
			$url = is_front_page() ? home_url( '/' ) : ( is_category() || is_tag() || is_tax() ? get_term_link( get_queried_object() ) : '' );
		}
		$tags = array(
			array( 'name', 'description', $desc ),
			array( 'property', 'og:locale', 'ko_KR' ),
			array( 'property', 'og:site_name', get_bloginfo( 'name' ) ),
			array( 'property', 'og:type', is_singular( 'post' ) ? 'article' : 'website' ),
			array( 'property', 'og:title', wp_get_document_title() ),
			array( 'property', 'og:description', $desc ),
			array( 'property', 'og:url', is_wp_error( $url ) ? '' : $url ),
			array( 'name', 'twitter:card', 'summary' ),
		);
		foreach ( $tags as $t ) {
			if ( '' !== (string) $t[2] ) {
				printf( '<meta %s="%s" content="%s" />' . "\n", $t[0], esc_attr( $t[1] ), esc_attr( $t[2] ) );
			}
		}
	},
	5
);

/**
 * http 주소로 들어온 방문을 https 같은 주소로 영구 이동(301)한다.
 *
 * 카페24 뉴매니지드 워드프레스는 앞단 프록시(openresty)가 TLS를 처리하고,
 * 워드프레스는 http·https 요청 모두 is_ssl()을 참으로 볼 수 있다.
 * 그래서 is_ssl()이 아니라 프록시가 붙여 주는 X-Forwarded-Proto가 'http'일 때만 옮긴다.
 * 이 헤더가 없으면 아무것도 하지 않는다 (무한 이동 방지).
 */
function barundesk_request_is_plain_http() {
	if ( empty( $_SERVER['HTTP_X_FORWARDED_PROTO'] ) ) {
		return false;
	}
	$proto = strtolower( trim( explode( ',', (string) $_SERVER['HTTP_X_FORWARDED_PROTO'] )[0] ) ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
	return 'http' === $proto;
}

add_action(
	'template_redirect',
	function () {
		// 진단용: ?bd-scheme=1 로 열면 판단에 쓰는 값만 헤더로 보여 준다 (IP 등은 넣지 않음).
		if ( isset( $_GET['bd-scheme'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification
			header(
				sprintf(
					'X-BD-Scheme: xfp=%s; https=%s; port=%s',
					isset( $_SERVER['HTTP_X_FORWARDED_PROTO'] ) ? preg_replace( '/[^a-z,]/i', '', (string) $_SERVER['HTTP_X_FORWARDED_PROTO'] ) : '-', // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
					isset( $_SERVER['HTTPS'] ) ? preg_replace( '/[^a-z0-9]/i', '', (string) $_SERVER['HTTPS'] ) : '-', // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
					isset( $_SERVER['SERVER_PORT'] ) ? (int) $_SERVER['SERVER_PORT'] : 0
				)
			);
		}
		$method = isset( $_SERVER['REQUEST_METHOD'] ) ? strtoupper( (string) $_SERVER['REQUEST_METHOD'] ) : 'GET'; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		if ( ! in_array( $method, array( 'GET', 'HEAD' ), true ) || ! barundesk_request_is_plain_http() ) {
			return;
		}
		$host = wp_parse_url( home_url(), PHP_URL_HOST );
		$uri  = isset( $_SERVER['REQUEST_URI'] ) ? (string) wp_unslash( $_SERVER['REQUEST_URI'] ) : '/'; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		if ( '' === $uri || '/' !== $uri[0] ) {
			$uri = '/';
		}
		wp_safe_redirect( 'https://' . $host . $uri, 301, 'barundesk' );
		exit;
	},
	1
);

/**
 * 첫 화면 기준 주소(canonical). 워드프레스는 글·페이지에만 넣으므로 첫 화면에 따로 넣는다.
 */
add_action(
	'wp_head',
	function () {
		if ( is_front_page() && ! is_singular() && ! is_paged() ) {
			printf( '<link rel="canonical" href="%s" />' . "\n", esc_url( home_url( '/' ) ) );
		}
	},
	6
);

/**
 * 테마 폴더의 SVG를 읽어 인라인으로 돌려준다 (패턴에서 사용).
 * 테마 파일에서 출력하므로 kses가 <svg>를 지우지 않는다.
 *
 * @param string $name assets/svg/ 안의 파일 이름 (확장자 제외).
 * @return string
 */
function barundesk_svg( $name ) {
	$name = sanitize_file_name( $name );
	$path = get_theme_file_path( 'assets/svg/' . $name . '.svg' );
	if ( ! is_readable( $path ) ) {
		return '';
	}
	return (string) file_get_contents( $path ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents
}

/**
 * 맨 위로 버튼. 한 화면 이상 내려가면 오른쪽 아래에 나타난다.
 */
add_action(
	'wp_footer',
	function () {
		?>
<button type="button" class="bd-top" aria-label="맨 위로" title="맨 위로"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></button>
<script>
(function(){var b=document.querySelector('.bd-top');if(!b)return;
var t=0;function u(){t=0;b.classList.toggle('is-shown',window.scrollY>window.innerHeight*0.8);}
window.addEventListener('scroll',function(){if(!t){t=requestAnimationFrame(u);}},{passive:true});u();
b.addEventListener('click',function(){var r=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
window.scrollTo({top:0,behavior:r?'auto':'smooth'});var s=document.querySelector('.wp-site-blocks a, a');if(s){s.focus({preventScroll:true});}});})();
</script>
		<?php
	}
);
