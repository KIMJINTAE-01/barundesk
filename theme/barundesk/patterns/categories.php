<?php
/**
 * Title: 바른데스크 카테고리 카드
 * Slug: barundesk/categories
 * Categories: featured
 * Description: "무엇을 바꿔볼까요" 카테고리 카드 6장
 * Inserter: no
 *
 * @package barundesk
 */

$barundesk_cards = array(
	// 카테고리 슬러그 => array( 이름, 한 줄 설명 ).
	'monitor'     => array( '모니터·화면', '모니터암, 모니터, 받침대' ),
	'input'       => array( '키보드·마우스', '손목 부담을 줄이는 입력장치' ),
	'chair'       => array( '의자·쿠션', '요추 받침, 방석, 발받침' ),
	'desk'        => array( '책상·스탠딩 데스크', '내 키에 맞는 책상 높이' ),
	'accessory'   => array( '거치대·소품', '노트북·태블릿 거치대' ),
	'setup-guide' => array( '셋업 가이드', '내 몸에 맞춘 책상 세팅' ),
);
?>
<!-- wp:heading {"align":"wide","className":"bd-section-title"} -->
<h2 class="wp-block-heading alignwide bd-section-title">무엇을 바꿔볼까요</h2>
<!-- /wp:heading -->

<!-- wp:group {"align":"wide"} -->
<div class="wp-block-group alignwide">
	<!-- wp:html -->
	<div class="bd-cats">
	<?php foreach ( $barundesk_cards as $barundesk_slug => $barundesk_card ) : ?>
		<a class="bd-cat" href="<?php echo esc_url( home_url( '/category/' . $barundesk_slug . '/' ) ); ?>"><div class="art"><?php echo barundesk_svg( 'card-' . $barundesk_slug ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- 테마에 포함된 정적 SVG ?></div><strong><?php echo esc_html( $barundesk_card[0] ); ?></strong><span><?php echo esc_html( $barundesk_card[1] ); ?></span></a>
	<?php endforeach; ?>
	</div>
	<!-- /wp:html -->
</div>
<!-- /wp:group -->
