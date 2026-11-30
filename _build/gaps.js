/* Проверка «две картинки вместе» по настоящей верстке.
   В браузере на localhost:8770: eval(await (await fetch('/_build/gaps.js')).text()); await gaps()
   Открывает каждую главу в невидимом iframe нужной ширины, берет гравюры, виньетки и портрет Натальи
   и печатает пары, между которыми по вертикали меньше NEAR пикселей. */
window.gaps = async function (widths = [1440, 390], NEAR = { 1440: 360, 390: 280 }) {
  async function measure(path, W) {
    const f = document.createElement('iframe');
    f.style.cssText = `position:absolute;left:-99999px;top:0;width:${W}px;height:1000px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => { f.onload = r; f.src = path + '?g=' + Date.now(); });
    await new Promise(r => setTimeout(r, 400));
    const els = [];
    f.contentDocument.querySelectorAll('.eng, .spot, .who__img, .nat__img').forEach(e => {
      if (e.closest('.tile, .tiles, footer')) return;
      const r = e.getBoundingClientRect();
      if (r.height < 20) return;
      let name = (e.classList.contains('who__img') || e.classList.contains('nat__img')) ? 'Наталья'
        : (e.querySelector('img') || {}).getAttribute?.call(e.querySelector('img'), 'src') || '';
      name = name.split('/').pop().replace(/(-a)?(-800)?\.webp$/, '');
      if (e.classList.contains('spot')) name = 'виньетка ' + name;
      els.push({ name, top: Math.round(r.top), bot: Math.round(r.bottom), w: Math.round(r.width) });
    });
    f.remove();
    els.sort((a, b) => a.top - b.top);
    const out = [];
    for (let i = 1; i < els.length; i++) {
      const a = els[i - 1], b = els[i], g = b.top - a.bot;
      if (g < NEAR[W]) out.push(`${a.name}(${a.w}) → ${g}px → ${b.name}(${b.w})`);
    }
    return out;
  }
  const res = {};
  const pages = ['/', '/prolog/'].concat([1, 2, 3, 4, 5, 6, 7, 8, 9].map(n => `/glava-${n}/`));
  for (const W of widths) for (const path of pages) {
    const r = await measure(path, W);
    if (r.length) res[`${W} ${path}`] = r;
  }
  return res;
};
