(() => {
  const root = document.documentElement;
  const labels = {
    prev: ['이전 쪽', '前のページ'],
    pprev: ['이전 쪽', '前のページ'],
    next: ['다음 쪽', '次のページ'],
    pnext: ['다음 쪽', '次のページ'],
    pexit: ['발표 종료', 'スライドショーを終了'],
  };
  function updateLabels() {
    const ja = root.dataset.lang === 'ja';
    for (const [id, names] of Object.entries(labels)) {
      document.getElementById(id)?.setAttribute('aria-label', names[ja ? 1 : 0]);
    }
    document.getElementById('pres')?.setAttribute('title', ja ? 'スライドショーを開始' : '슬라이드 보기');
    document.querySelector('[data-cover-description]')?.setAttribute('aria-label', ja
      ? 'FLYING JAPANとなんばの提携を表す図'
      : 'FLYING에서 CONNECT를 거쳐 NAMBA로 이어지는 협업 접점');
  }
  updateLabels();
  new MutationObserver(updateLabels).observe(root, { attributes: true, attributeFilter: ['data-lang'] });
})();
