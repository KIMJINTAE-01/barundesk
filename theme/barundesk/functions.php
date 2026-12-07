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
	'google-site-verification' => '',
	'naver-site-verification'  => '',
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
