const icon = (d) =>
  `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;

/** Gives a side-scrolling row of photos Previous and Next buttons, for anyone without a touchscreen. */
export function addArrows(row) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const arrows = document.createElement('div');
  arrows.className = 'arrows';
  arrows.innerHTML = `<button type="button" data-go="-1" aria-label="Previous photos">${icon('M14.5 5.5 8 12l6.5 6.5')}</button>
    <button type="button" data-go="1" aria-label="Next photos">${icon('M9.5 5.5 16 12l-6.5 6.5')}</button>`;
  const [back, next] = arrows.children;

  const go = (way) =>
    row.scrollBy({ left: way * row.clientWidth * 0.7, behavior: calm.matches ? 'instant' : 'smooth' });
  const refresh = () => {
    const end = row.scrollWidth - row.clientWidth;
    arrows.hidden = row.hidden || end < 8;
    back.disabled = row.scrollLeft < 8;
    next.disabled = row.scrollLeft > end - 8;
  };

  arrows.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (button) go(Number(button.dataset.go));
  });
  row.addEventListener('keydown', (event) => {
    const way = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!way) return;
    event.preventDefault();
    go(way);
  });
  row.addEventListener('scroll', refresh, { passive: true });
  new ResizeObserver(refresh).observe(row);
  for (const picture of row.querySelectorAll('img')) picture.addEventListener('load', refresh);
  row.after(arrows);
  refresh();
}
