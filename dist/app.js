'use strict';
// SR Aqua Water Purifiers: enquiry forms that prepare a WhatsApp message, the header
// menu, the product photo viewer and the offline page for the installed web app.

function buildWhatsAppMessage(type, data = {}) {
  const service = type === 'repair';
  const chimney = /chimney/i.test(data.interest || '');
  const te = data.language === 'te';
  const lines = [te
    ? (service ? 'నమస్కారం SR Aqua Water Purifiers! నాకు సర్వీస్ లేదా రిపేర్ కావాలి.' : chimney ? 'నమస్కారం SR Aqua Water Purifiers! కిచెన్ చిమ్నీ గురించి వివరాలు కావాలి.' : 'నమస్కారం SR Aqua Water Purifiers! కొత్త వాటర్ ప్యూరిఫైయర్ గురించి వివరాలు కావాలి.')
    : (service ? 'Hello SR Aqua Water Purifiers! I would like to request service.' : chimney ? 'Hello SR Aqua Water Purifiers! I am interested in a kitchen chimney.' : 'Hello SR Aqua Water Purifiers! I am interested in a water purifier.')];
  const fields = [
    ['name', te ? 'పేరు' : 'Name'],
    ['locality', te ? 'గ్రామం / ప్రాంతం' : 'Locality'],
    ['interest', te ? 'కావలసినది' : 'Interested in'],
    ['issue', te ? 'సమస్య / సర్వీస్' : 'Service required'],
    ['model', te ? 'బ్రాండ్ / మోడల్' : 'Brand / model'],
    ['source', te ? 'నీటి వనరు' : 'Water source'],
    ['people', te ? 'ఇంట్లో ఎంతమంది' : 'People at home'],
    ['details', te ? 'వివరాలు' : 'Details'],
  ];
  fields.forEach(([key, label]) => {
    // Choices from a list are sent in Telugu when the customer picks Telugu.
    const value = String((te && data[key + '_te']) || data[key] || '').trim();
    if (value) lines.push(`${label}: ${value}`);
  });
  lines.push(te
    ? (service ? 'సర్వీస్ అందుబాటు మరియు ఛార్జీలు తెలియజేయండి.' : 'ధర, మోడల్ వివరాలు, అందుబాటు మరియు ఇన్‌స్టాలేషన్ వివరాలు తెలియజేయండి.')
    : (service ? 'Please share service availability and charges.' : 'Please share the price, specifications, availability, and installation details.'));
  return lines.join('\n');
}

function buildWhatsAppURL(type, data, config) {
  const number = String((type === 'repair' ? config.repairNumber || config.enquiryNumber : config.enquiryNumber) || '').replace(/\D/g, '');
  if (!/^[1-9]\d{7,14}$/.test(number)) return null;
  return `https://wa.me/${number}?text=${encodeURIComponent(buildWhatsAppMessage(type, data))}`;
}

const query = new URLSearchParams(window.location.search);

document.querySelectorAll('[data-contact-form]').forEach((form) => {
  // Prefill from links such as /service?issue=Filter%20replacement or ?model=Dolphin.
  ['model', 'issue', 'interest'].forEach((key) => {
    const field = form.elements.namedItem(key);
    const value = query.get(key);
    if (!field || !value) return;
    if (field.tagName !== 'SELECT' || [...field.options].some((option) => option.value === value)) {
      field.value = value.slice(0, 150);
    }
  });

  // Older iPhone Safari versions do not report which submit button was pressed,
  // so remember it on click as well.
  let language = 'en';
  form.querySelectorAll('button[type="submit"]').forEach((button) => {
    button.addEventListener('click', () => { language = button.value === 'te' ? 'te' : 'en'; });
  });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const pressed = event.submitter && event.submitter.value;
    const data = Object.fromEntries(new FormData(form));
    data.language = (pressed || language) === 'te' ? 'te' : 'en';
    let type = form.dataset.contactForm;
    form.querySelectorAll('select').forEach((select) => {
      const option = select.options[select.selectedIndex];
      if (!option) return;
      if (option.dataset.te) data[select.name + '_te'] = option.dataset.te;
      // The contact page has one list for buying and for service: a service choice makes it a service request.
      if (option.dataset.kind === 'repair') type = 'repair';
    });
    // Fixed values (such as "Help choosing a water purifier") carry their Telugu text too.
    form.querySelectorAll('input[type="hidden"][data-te]').forEach((input) => {
      data[input.name + '_te'] = input.dataset.te;
    });
    if (type === 'repair' && data.interest && !data.issue) {
      data.issue = data.interest;
      data.issue_te = data.interest_te;
      delete data.interest;
      delete data.interest_te;
    }
    const url = buildWhatsAppURL(type, data, window.SR_FILTERS_CONFIG || {});
    if (!url) {
      form.querySelector('.form-status').textContent = 'WhatsApp is unavailable. Please call 93978 86776. / వాట్సాప్ అందుబాటులో లేదు. దయచేసి 93978 86776 కి కాల్ చేయండి.';
      return;
    }
    window.location.href = url;
  });
});

// Header menu on phones (a <details> element, so it also opens without JavaScript):
// close it when tapping elsewhere, on Escape, and when coming back to the page.
const menu = document.querySelector('details.menu');
if (menu) {
  document.addEventListener('click', (event) => {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  window.addEventListener('pageshow', () => { menu.open = false; });
}

const dialog = document.querySelector('.photo-dialog');
if (dialog) {
  let trigger;
  document.querySelectorAll('[data-photo]').forEach((button) => button.addEventListener('click', () => {
    if (typeof dialog.showModal !== 'function') { // very old browsers: just open the photo
      window.location.href = button.dataset.photo;
      return;
    }
    trigger = button;
    const img = dialog.querySelector('img');
    img.src = button.dataset.photo;
    img.alt = button.dataset.title + ' water purifier';
    dialog.showModal();
  }));
  dialog.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (event) => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => trigger && trigger.focus());
}

const year = document.querySelector('#year');
if (year) year.textContent = new Date().getFullYear();

// Hide the fixed Call/WhatsApp bar while the phone keyboard is open for a form field.
document.addEventListener('focusin', (event) => {
  document.body.classList.toggle('contact-editing', !!event.target.closest('input,select,textarea'));
});
document.addEventListener('focusout', () => requestAnimationFrame(() => {
  const active = document.activeElement;
  document.body.classList.toggle('contact-editing', !!(active && active.closest && active.closest('input,select,textarea')));
}));

// Offline page for the installed web app (Android "Install app", iPhone "Add to Home Screen").
if ('serviceWorker' in navigator && window.isSecureContext) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  });
}

// Home page: show whether the shop is open now, by the time in India (UTC+5:30).
(function openNow() {
  const el = document.querySelector('.open-now[data-hours]');
  if (!el) return;
  let hours;
  try { hours = JSON.parse(el.dataset.hours); } catch (e) { return; }
  const te = el.dataset.lang === 'te';
  const ist = new Date(Date.now() + 330 * 60000);
  const day = ist.getUTCDay(), mins = ist.getUTCHours() * 60 + ist.getUTCMinutes();
  const toMin = t => { const [h, m] = t.split(':').map(Number); return h * 60 + m; };
  const label = t => { const [h, m] = t.split(':').map(Number); return `${(h % 12) || 12}:${String(m).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`; };
  const names = te ? ['ఆదివారం', 'సోమవారం', 'మంగళవారం', 'బుధవారం', 'గురువారం', 'శుక్రవారం', 'శనివారం']
    : ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const today = hours.find(h => h[0] === day);
  const span = el.querySelector('span');
  const b = document.createElement('b');
  let rest;
  if (today && mins >= toMin(today[1]) && mins < toMin(today[2])) {
    el.classList.add('is-open');
    b.textContent = te ? 'ఇప్పుడు తెరిచి ఉంది' : 'Open now';
    rest = te ? `· ${label(today[2])} వరకు` : `· closes ${label(today[2])}`;
  } else {
    let next = null;
    for (let i = 0; i < 8 && !next; i++) {
      const d = (day + i) % 7, h = hours.find(x => x[0] === d);
      if (h && (i > 0 || mins < toMin(h[1]))) next = [i, d, h[1]];
    }
    if (!next) return;
    el.classList.add('is-closed');
    b.textContent = te ? 'ఇప్పుడు మూసి ఉంది' : 'Closed now';
    const when = next[0] === 0 ? (te ? 'ఈరోజు' : 'today') : next[0] === 1 ? (te ? 'రేపు' : 'tomorrow') : names[next[1]];
    rest = te ? `· ${when} ${label(next[2])}కి తెరుస్తాం` : `· opens ${when} at ${label(next[2])}`;
  }
  span.textContent = rest;
  span.before(b);
})();

// The bottom Call / WhatsApp bar on phones repeats the page's own big buttons, so it
// stays out of the way while those buttons are on screen and slides in once they are not.
(function quietActionBar() {
  const bar = document.querySelector('.actionbar');
  if (!bar || !('IntersectionObserver' in window)) return;
  const groups = [...document.querySelectorAll('.hero-actions, .btn-row, .visit-actions')]
    .filter(g => g.querySelector('a[href^="tel:"], a[href^="https://wa.me/"]:not([href^="https://wa.me/?"])'));
  if (!groups.length) return;
  const seen = new Set();
  const set = hide => {
    bar.classList.toggle('is-tucked', hide);
    if (hide) { bar.setAttribute('aria-hidden', 'true'); bar.inert = true; }
    else { bar.removeAttribute('aria-hidden'); bar.inert = false; }
  };
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target));
    set(seen.size > 0);
  }, { rootMargin: '0px 0px -80px 0px' });
  groups.forEach(g => io.observe(g));
})();
