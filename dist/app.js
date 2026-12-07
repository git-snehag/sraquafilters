'use strict';
function buildWhatsAppMessage(type, data = {}) {
  const service = type === 'repair';
  const chimney = /chimney/i.test(data.interest || '');
  const te = data.language === 'te';
  const lines = [te
    ? (service ? 'నమస్కారం SR Aqua Water Purifiers! నాకు సర్వీస్ లేదా రిపేర్ కావాలి.' : chimney ? 'నమస్కారం SR Aqua Water Purifiers! కిచెన్ చిమ్నీ గురించి వివరాలు కావాలి.' : 'నమస్కారం SR Aqua Water Purifiers! కొత్త వాటర్ ప్యూరిఫైయర్ గురించి వివరాలు కావాలి.')
    : (service ? 'Hello SR Aqua Water Purifiers! I would like to request service.' : chimney ? 'Hello SR Aqua Water Purifiers! I am interested in a kitchen chimney.' : 'Hello SR Aqua Water Purifiers! I am interested in a water purifier.')];
  const fields = [['name',te ? 'పేరు' : 'Name'],['locality',te ? 'గ్రామం / ప్రాంతం' : 'Locality'],['interest',te ? 'కావలసినది' : 'Interested in'],['issue',te ? 'సమస్య / సర్వీస్' : 'Service required'],['model',te ? 'బ్రాండ్ / మోడల్' : 'Brand / model'],['details',te ? 'వివరాలు' : 'Details']];
  fields.forEach(([key,label]) => { const value = data[key]?.trim(); if(value) lines.push(`${label}: ${value}`); });
  lines.push(te ? (service ? 'సర్వీస్ అందుబాటు మరియు ఛార్జీలు తెలియజేయండి.' : 'ధర, మోడల్ వివరాలు, అందుబాటు మరియు ఇన్‌స్టాలేషన్ వివరాలు తెలియజేయండి.') : (service ? 'Please share service availability and charges.' : 'Please share the price, specifications, availability, and installation details.'));
  return lines.join('\n');
}
function buildWhatsAppURL(type, data, config) {
  const number = String((type === 'repair' ? config.repairNumber || config.enquiryNumber : config.enquiryNumber) || '').replace(/\D/g,'');
  if(!/^[1-9]\d{7,14}$/.test(number)) return null;
  return `https://wa.me/${number}?text=${encodeURIComponent(buildWhatsAppMessage(type,data))}`;
}
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#main-nav');
function closeMenu() { nav.classList.remove('open'); menu.setAttribute('aria-expanded','false'); menu.setAttribute('aria-label','Open navigation'); }
menu?.addEventListener('click', () => { const open=nav.classList.toggle('open'); menu.setAttribute('aria-expanded',String(open)); menu.setAttribute('aria-label',open ? 'Close navigation' : 'Open navigation'); });
nav?.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
document.addEventListener('click',event=>{if(menu&&nav&&!nav.contains(event.target)&&!menu.contains(event.target)) closeMenu();});
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&menu?.getAttribute('aria-expanded')==='true'){closeMenu();menu.focus();}});
const query = new URLSearchParams(window.location.search);
document.querySelectorAll('[data-contact-form]').forEach(form=>{
  ['model','issue','interest'].forEach(key=>{const field=form.elements.namedItem(key);const value=query.get(key);if(field&&value){if(field.tagName!=='SELECT'||[...field.options].some(option=>option.value===value))field.value=value.slice(0,150);}});
  form.addEventListener('submit',event=>{
    event.preventDefault();
    const data=Object.fromEntries(new FormData(form));data.language=event.submitter?.value==='te'?'te':'en';
    const url=buildWhatsAppURL(form.dataset.contactForm,data,window.SR_FILTERS_CONFIG||{});
    if(!url){form.querySelector('.form-status').textContent='WhatsApp is unavailable. Please call 93978 86776.';return;}
    window.location.assign(url);
  });
});
const search=document.querySelector('#product-search');
if(search){
 const cards=[...document.querySelectorAll('[data-product]')];
 search.addEventListener('input',()=>{const term=search.value.trim().toLowerCase();let count=0;cards.forEach(card=>{card.hidden=!card.dataset.product.includes(term);if(!card.hidden)count++;});document.querySelector('#product-count').textContent=count;document.querySelector('#no-results').hidden=count!==0;});
}
const dialog=document.querySelector('.photo-dialog');
if(dialog){
 let trigger;
 document.querySelectorAll('[data-photo]').forEach(button=>button.addEventListener('click',()=>{trigger=button;const img=dialog.querySelector('img');img.src=button.dataset.photo;img.alt=button.dataset.title+' water purifier';dialog.showModal();}));
 dialog.querySelector('.dialog-close').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('click',event=>{if(event.target===dialog){const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();}});
 dialog.addEventListener('close',()=>trigger?.focus());
}
document.querySelector('#year').textContent=new Date().getFullYear();
document.addEventListener('focusin',event=>{document.body.classList.toggle('contact-editing',!!event.target.closest('input,select,textarea'));});
document.addEventListener('focusout',()=>requestAnimationFrame(()=>document.body.classList.toggle('contact-editing',!!document.activeElement?.closest('input,select,textarea'))));
