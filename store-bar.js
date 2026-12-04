/*
 * redesign-2a（2026-12-04）：記事ページに「書き手（Taisha）」の行と、画面下の購入バーを足す。
 * 記事本文には手を入れず、パンくずのカテゴリから、その記事に合う商品を1つだけ出す。
 * 計測：購入バーのリンクは .product-cta-link（nav-toggle.js の click_product_cta）で拾う。
 */
(function () {
  var header = document.querySelector('.article-header');
  if (!header) return;

  // 書き手の行（題名の直後）
  var title = header.querySelector('.article-title');
  if (title && !document.querySelector('.r2-author')) {
    var a = document.createElement('a');
    a.className = 'r2-author';
    a.setAttribute('data-cta-id', 'article_author_x');
    a.href = 'https://x.com/Taisha_ordinary';
    a.target = '_blank';
    a.rel = 'noopener';
    a.innerHTML = '<img src="avatar.png" alt="Taishaのアイコン" width="36" height="36">' +
      '<span><b>Taisha</b><br><small>@Taisha_ordinary・Xで更新をお知らせ</small></span>';
    title.insertAdjacentElement('afterend', a);
  }

  // カテゴリ → 商品（Taisha名義のもののみ）
  var crumbs = header.querySelectorAll('.breadcrumb li');
  var cat = crumbs.length > 1 ? crumbs[1].textContent.trim() : '';
  var items = {
    '移住': { lead: '移住の手続きを順番に', name: '地方移住 手続きの全順序 ¥680', href: 'kindle-books.html', id: 'sticky_bar_relocation' },
    'お金・FIRE': { lead: '自分の数字でFIREを試算', name: 'FIRE到達年齢シミュレーターExcel ¥500〜', href: 'products.html', id: 'sticky_bar_money' },
    '仕事・ブログ運営': { lead: 'このブログの運用で使っている雛形', name: 'AIエージェント運用テンプレート集 ¥500', href: 'kindle-books.html', id: 'sticky_bar_work' },
    '金沢の暮らし': { lead: '移住後3年の実額と判断の記録', name: '資産形成の途中で、金沢に移住した', href: 'kindle-books.html', id: 'sticky_bar_kanazawa' }
  };
  var it = items[cat] || { lead: 'このブログの本と道具', name: 'Taishaのストア ¥500〜', href: 'store.html', id: 'sticky_bar_store' };

  var bar = document.createElement('div');
  bar.className = 'r2-bar';
  bar.setAttribute('role', 'complementary');
  bar.setAttribute('aria-label', '関連する本と道具');
  bar.innerHTML = '<span class="r2-bar-text">' + it.lead + '<br><b>' + it.name + '</b></span>' +
    '<a class="product-cta-link" data-cta-id="' + it.id + '" href="' + it.href + '">見てみる</a>';
  document.body.appendChild(bar);
  document.body.classList.add('has-r2-bar');

  // 冒頭を読んでいる間は出さない（記事の先頭から600px進んだら出す）
  function onScroll() {
    if (window.scrollY > 600) bar.classList.add('is-shown');
    else bar.classList.remove('is-shown');
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
})();
