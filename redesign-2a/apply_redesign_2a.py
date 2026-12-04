#!/usr/bin/env python3
"""redesign-2a（2026-12-04 オーナー承認）を fire-blog に適用する。何度実行しても同じ結果になる（冪等）。

使い方: python3 apply_redesign_2a.py <fire-blogのパス> <素材フォルダ>
素材フォルダ: redesign_2a.css / store-bar.js / store.html / hero-street.jpg
記事本文・題名・メタ情報・計測タグには触れない。変えるのは、全ページ共通のヘッダー・バナー・フッター、
style.css の末尾、トップの最初の画面と本の棚、新しい store.html、記事への store-bar.js の読み込みだけ。
"""
import re, sys, shutil, pathlib

root = pathlib.Path(sys.argv[1]); assets = pathlib.Path(sys.argv[2])
MARK_S = '/* ==== redesign-2a'

HEADER = '''<header class="site-head"><div class="site-head-inner">
<a class="site-brand" href="index.html"><img src="avatar.png" alt="" width="40" height="40"><span class="site-brand-text"><span class="site-brand-name">Taisha</span><span class="site-brand-sub">金沢の暮らしとお金の記録</span></span></a>
<nav class="global-nav" aria-label="サイトナビ">
<a class="site-store-link" href="store.html">ストア</a>
<button type="button" class="nav-toggle" id="navToggle" aria-label="メニューを開く" aria-expanded="false" aria-controls="globalNavInner">
<span class="nav-toggle-bars"><span class="nav-toggle-bar"></span><span class="nav-toggle-bar"></span><span class="nav-toggle-bar"></span></span>
メニュー
</button>
<div class="global-nav-inner" id="globalNavInner">
<a href="index.html">ホーム</a>
<a href="complete-guide.html#cat-relocation">移住</a>
<a href="complete-guide.html#cat-money">お金・FIRE</a>
<a href="complete-guide.html#cat-work">仕事・ブログ運営</a>
<a href="complete-guide.html#cat-kanazawa">金沢の暮らし</a>
<a href="fire-simulator.html">無料のFIREシミュレーター</a>
<a href="store.html">ストア（本と道具）</a>
<a href="profile.html">プロフィール</a>
<a href="https://x.com/Taisha_ordinary" target="_blank" rel="noopener" class="x-sidebar-handle">Xでフォロー（@Taisha_ordinary）</a>
</div>
</nav>
</div></header>'''

FOOTER_INNER = '''
      © Taisha ／ <a href="store.html" class="product-cta-link" id="footer_products_link">ストア</a> ／ <a href="profile.html">プロフィール</a> ／ <a href="privacy-policy.html">プライバシーポリシー</a> ／ <a href="tokushoho.html">特定商取引法に基づく表記</a>
    '''

HERO = '''<section class="r2-hero" aria-label="このブログについて">
<div class="r2-hero-visual">
<img src="hero-street.jpg" alt="金沢・ひがし茶屋街の石畳と柳" width="355" height="500" fetchpriority="high" decoding="async">
<span class="r2-hero-line" aria-hidden="true"></span>
<h1>金沢の暮らしと、<br>お金を、AIで回す。</h1>
</div>
<p class="r2-hero-lead">東京から金沢へ移って三年。家計の記録も、資産の試算も、このブログの運営も、いまはAIと分け合っています。任せたこと、任せなかったこと、その理由を書き留めていきます。</p>
<div class="r2-profile">
<img src="avatar.png" alt="Taishaのアイコン" width="52" height="52">
<span class="r2-profile-text"><b>Taisha</b><span>@Taisha_ordinary</span></span>
<a class="r2-follow" href="https://x.com/Taisha_ordinary" target="_blank" rel="noopener">Xでフォロー</a>
</div>
<p class="r2-profile-note">新しい記事は、Xで更新をお知らせしています。</p>
</section>
<section class="r2-shelf" aria-labelledby="r2-shelf-title">
<h2 id="r2-shelf-title">手元に置く本と道具</h2>
<p>このブログで書いてきた仕組みを、本とテンプレートにしました。</p>
<a class="r2-item product-cta-link" data-cta-id="home_shelf_kdp1" href="kindle-books.html"><img src="books/kindle-book-01-cover.jpg" alt="" loading="lazy"><span class="r2-item-body"><span class="r2-item-where">Kindle・読み放題対象</span><span class="r2-item-name">地方移住 手続きの全順序</span><span class="r2-item-foot"><b>¥680</b><span>詳しく見る</span></span></span></a>
<a class="r2-item product-cta-link" data-cta-id="home_shelf_excel" href="products.html"><span class="r2-cover" style="background:#7a5a1e"></span><span class="r2-item-body"><span class="r2-item-where">note</span><span class="r2-item-name">FIRE到達年齢シミュレーターExcel</span><span class="r2-item-foot"><b>¥500〜</b><span>詳しく見る</span></span></span></a>
<a class="r2-item product-cta-link" data-cta-id="home_shelf_templates01" href="kindle-books.html"><img src="books/kindle-templates-01-cover.jpg" alt="" loading="lazy"><span class="r2-item-body"><span class="r2-item-where">Kindle・読み放題対象</span><span class="r2-item-name">AIエージェント運用テンプレート集</span><span class="r2-item-foot"><b>¥500</b><span>詳しく見る</span></span></span></a>
<a class="r2-more" href="store.html">ストアをすべて見る</a>
</section>'''

NAV_RE = re.compile(r'<nav class="global-nav" aria-label="サイトナビ">.*?</nav>', re.S)
HEAD_RE = re.compile(r'<header class="site-head">.*?</div></header>', re.S)
BANNER_RE = re.compile(r'\n?<div class="banner">\s*<img src="banner\.jpg"[^>]*>\s*</div>\n?', re.S)
FOOT_RE = re.compile(r'(<footer class="site-footer">)(.*?)(</footer>)', re.S)
HERO_RE = re.compile(r'<section class="r2-hero".*?</section>\s*<section class="r2-shelf".*?</section>', re.S)

for f in ['store-bar.js', 'store.html', 'hero-street.jpg']:
    shutil.copyfile(assets / f, root / f)
changed = []
for p in sorted(root.glob('*.html')):
    s = o = p.read_text(encoding='utf-8')
    if 'global-nav' not in s and 'site-head' not in s:
        continue  # 検証用ファイルなどは触らない
    if HEAD_RE.search(s):
        s = HEAD_RE.sub(lambda m: HEADER, s, count=1)
    else:
        s = NAV_RE.sub(lambda m: HEADER, s, count=1)
    if p.name == 'index.html':
        if HERO_RE.search(s):
            s = HERO_RE.sub(lambda m: HERO, s, count=1)
        else:
            s = BANNER_RE.sub(lambda m: '\n' + HERO + '\n', s, count=1)
    else:
        s = BANNER_RE.sub('\n', s, count=1)
    s = FOOT_RE.sub(lambda m: m.group(1) + FOOTER_INNER + m.group(3), s, count=1)
    if 'class="article-header"' in s and 'store-bar.js' not in s:
        s = s.replace('</body>', '<script src="store-bar.js" defer></script>\n</body>', 1)
    if s != o:
        p.write_text(s, encoding='utf-8'); changed.append(p.name)

css = root / 'style.css'; c = css.read_text(encoding='utf-8')
i = c.find(MARK_S)
if i >= 0:
    c = c[:i].rstrip() + '\n'
c = c.rstrip() + '\n\n' + (assets / 'redesign_2a.css').read_text(encoding='utf-8')
css.write_text(c, encoding='utf-8')
print('pages changed:', len(changed))
