<?php
/**
 * Title: 바른데스크 히어로
 * Slug: barundesk/hero
 * Categories: featured
 * Description: 제목·설명·버튼 2개와 책상 선 그림
 * Inserter: no
 *
 * @package barundesk
 */

?>
<!-- wp:group {"align":"wide","className":"bd-hero"} -->
<div class="wp-block-group alignwide bd-hero">
	<!-- wp:group {"className":"bd-hero__text"} -->
	<div class="wp-block-group bd-hero__text">
		<!-- wp:heading {"level":1} -->
		<h1 class="wp-block-heading">허리 편한 책상,<br>직접 비교해 드립니다</h1>
		<!-- /wp:heading -->

		<!-- wp:paragraph -->
		<p>모니터암, 키보드, 마우스, 의자, 책상까지. 직접 써본 제품은 솔직한 후기로, 써보지 않은 제품은 스펙과 구매 후기로 구분해 비교합니다.</p>
		<!-- /wp:paragraph -->

		<!-- wp:buttons -->
		<div class="wp-block-buttons">
			<!-- wp:button -->
			<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/category/setup-guide/' ) ); ?>">셋업 가이드 보기</a></div>
			<!-- /wp:button -->

			<!-- wp:button {"className":"is-style-outline"} -->
			<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/about/' ) ); ?>">블로그 소개</a></div>
			<!-- /wp:button -->
		</div>
		<!-- /wp:buttons -->
	</div>
	<!-- /wp:group -->

	<!-- wp:html -->
	<figure class="bd-fig"><?php echo barundesk_svg( 'hero' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- 테마에 포함된 정적 SVG ?></figure>
	<!-- /wp:html -->
</div>
<!-- /wp:group -->
