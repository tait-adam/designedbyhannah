const header = document.querySelector('.site-header');
const nav = document.getElementById('mobile-nav');
const toggle = document.querySelector('.menu-toggle');
const paint = () => header.classList.toggle('solid', scrollY > 8 || nav.classList.contains('open'));
addEventListener('scroll', paint, { passive: true });
toggle.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  toggle.setAttribute('aria-expanded', open);
  toggle.setAttribute('aria-label', open ? toggle.dataset.close : toggle.dataset.open);
  toggle.querySelector('.i-open').classList.toggle('hidden', open);
  toggle.querySelector('.i-close').classList.toggle('hidden', !open);
  paint();
});
paint();

const menus = [...document.querySelectorAll('.lang')];
addEventListener('click', e => menus.forEach(m => m.contains(e.target) || (m.open = false)));
addEventListener('keydown', e => e.key === 'Escape' && menus.forEach(m => (m.open = false)));

// Photo gallery. Without JavaScript each photo is a plain link to the large image.
const photos = [...document.querySelectorAll('a[data-photo]')].sort((a, b) => a.dataset.photo - b.dataset.photo);
photos.forEach((a, index) => a.addEventListener('click', async e => {
  if (e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  const { default: PhotoSwipe } = await import('./photoswipe.esm.js');
  new PhotoSwipe({
    dataSource: photos.map(p => ({ src: p.href, srcset: p.dataset.srcset, width: +p.dataset.w, height: +p.dataset.h, alt: p.querySelector('img').alt })),
    index, bgOpacity: 0.96, loop: false, showHideAnimationType: 'zoom',
  }).init();
}));

// Contact form
const form = document.getElementById('contact-form');
if (form) {
  const t = JSON.parse(form.dataset.text);
  const toast = document.getElementById('toast');
  const show = (title, body, error) => {
    toast.className = 'toast' + (error ? ' error' : '');
    toast.querySelector('strong').textContent = title;
    toast.querySelector('p').textContent = body;
    toast.hidden = false;
    setTimeout(() => (toast.hidden = true), 6000);
  };
  form.querySelectorAll('[required]').forEach(f => {
    f.addEventListener('invalid', () => f.setCustomValidity(t.validation[f.name]));
    f.addEventListener('input', () => f.setCustomValidity(''));
  });
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const d = new FormData(form);
    if (!form.dataset.endpoint) {
      const body = `${d.get('message')}\n\n${d.get('firstName')} ${d.get('lastName')}\n${d.get('email')}${d.get('subscribe') ? '\n' + t.subscribe : ''}`;
      location.href = `mailto:${form.dataset.email}?subject=${encodeURIComponent(d.get('subject'))}&body=${encodeURIComponent(body)}`;
      return;
    }
    const button = form.querySelector('[type=submit]');
    button.disabled = true; button.textContent = t.submitting;
    try {
      const r = await fetch(form.dataset.endpoint, { method: 'POST', body: d, headers: { Accept: 'application/json' } });
      if (!r.ok) throw new Error(r.status);
      show(t.toast.successTitle, t.toast.successBody); form.reset();
    } catch { show(t.toast.errorTitle, t.toast.errorBody, true); }
    button.disabled = false; button.textContent = t.submit;
  });
}
