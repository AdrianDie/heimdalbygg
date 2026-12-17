/* Mobilmeny */
const hode = document.querySelector('.hode');
const knapp = document.querySelector('.menyknapp');
const meny = document.getElementById('mobilmeny');
const settMeny = (apen) => {
  hode.classList.toggle('apen', apen);
  knapp.setAttribute('aria-expanded', apen);
  knapp.setAttribute('aria-label', apen ? 'Lukk meny' : 'Meny');
  meny.inert = !apen;
  document.body.style.overflow = apen ? 'hidden' : '';
};
knapp.addEventListener('click', () => settMeny(meny.inert));
meny.addEventListener('click', (e) => { if (e.target.closest('a')) settMeny(false); });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !meny.inert) { settMeny(false); knapp.focus(); }
});
matchMedia('(min-width: 1000px)').addEventListener('change', () => settMeny(false));

/* Tjenestemeny på PC */
const ned = document.querySelector('.ned');
const nedknapp = ned.querySelector('button');
const settNed = (apen) => nedknapp.setAttribute('aria-expanded', apen);
nedknapp.addEventListener('click', () => settNed(nedknapp.getAttribute('aria-expanded') !== 'true'));
ned.addEventListener('mouseleave', () => settNed(false));
ned.addEventListener('focusout', (e) => { if (!ned.contains(e.relatedTarget)) settNed(false); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') settNed(false); });

/* Lysboks */
const boks = document.querySelector('.lysboks');
const bilder = [...document.querySelectorAll('.bilde')];
const stort = boks.querySelector(':scope > img');
let nr = 0;
const vis = (i) => {
  nr = (i + bilder.length) % bilder.length;
  stort.src = bilder[nr].dataset.full;
  stort.alt = bilder[nr].querySelector('img').alt;
};
bilder.forEach((b, i) => b.addEventListener('click', () => { vis(i); boks.showModal(); }));
boks.addEventListener('click', (e) => {
  const steg = e.target.closest('[data-steg]');
  if (steg) vis(nr + Number(steg.dataset.steg));
  else if (e.target !== stort) boks.close();
});
boks.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowLeft') vis(nr - 1);
  if (e.key === 'ArrowRight') vis(nr + 1);
});

/* Sveiperad på mobil: strek som viser hvor du er, piler, og et lite dytt første gang den vises */
const pil = (d) => `<svg class="ikon" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
document.querySelectorAll('.sveip').forEach((rad) => {
  const kort = [...rad.children];
  const styring = document.createElement('div');
  styring.className = 'sveipstyring';
  styring.innerHTML = `<span class="sveipstyring__strek">${kort.map(() => '<i></i>').join('')}</span>
    <button type="button" aria-label="Forrige">${pil('M19 12H5M11 6l-6 6 6 6')}</button>
    <button type="button" aria-label="Neste">${pil('M5 12h14M13 6l6 6-6 6')}</button>`;
  rad.after(styring);
  const [forrige, neste] = styring.querySelectorAll('button');
  const deler = styring.querySelectorAll('i');
  let nr = 0;
  const oppdater = () => {
    const slutt = rad.scrollWidth - rad.clientWidth;
    nr = slutt > 0 ? Math.round((rad.scrollLeft / slutt) * (kort.length - 1)) : 0;
    deler.forEach((d, i) => d.classList.toggle('her', i === nr));
    forrige.disabled = nr === 0;
    neste.disabled = nr === kort.length - 1;
  };
  const ga = (i) => rad.scrollTo({ left: kort[i].offsetLeft - kort[0].offsetLeft, behavior: 'smooth' });
  forrige.addEventListener('click', () => ga(nr - 1));
  neste.addEventListener('click', () => ga(nr + 1));
  rad.addEventListener('scroll', oppdater, { passive: true });
  oppdater();

  const mobil = matchMedia('(max-width: 699px) and (prefers-reduced-motion: no-preference)');
  const vakt = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting || !mobil.matches) return;
    vakt.disconnect();
    if (rad.scrollLeft > 0) return;
    kort.forEach((k) => k.animate(
      [{ transform: 'none' }, { transform: 'translateX(-44px)', offset: .4 }, { transform: 'none' }],
      { duration: 1000, delay: 250, easing: 'ease-in-out' }));
  }, { threshold: .6 });
  vakt.observe(rad);
});

/* Prosjektfilter */
const filter = document.querySelector('.filter');
if (filter) {
  filter.hidden = false;
  const prosjekter = filter.nextElementSibling.querySelectorAll('[data-kat]');
  filter.addEventListener('click', (e) => {
    const valgt = e.target.closest('button');
    if (!valgt) return;
    filter.querySelectorAll('button').forEach((k) => k.setAttribute('aria-pressed', k === valgt));
    prosjekter.forEach((p) => { p.hidden = Boolean(valgt.dataset.vis) && p.dataset.kat !== valgt.dataset.vis; });
  });
}

/* Kontaktskjema: bildene gjøres mindre på telefonen før de sendes */
const skjema = document.querySelector('.skjema');
if (skjema) {
  const melding = skjema.querySelector('.skjema__svar');
  const send = skjema.querySelector('button');
  const si = (tekst, feil) => { melding.textContent = tekst; melding.classList.toggle('feil', feil); };
  const krymp = async (fil) => {
    try {
      const b = await createImageBitmap(fil);
      const skala = Math.min(1, 1800 / Math.max(b.width, b.height));
      const c = document.createElement('canvas');
      c.width = b.width * skala;
      c.height = b.height * skala;
      const flate = c.getContext('2d');
      flate.fillStyle = '#fff';
      flate.fillRect(0, 0, c.width, c.height);
      flate.drawImage(b, 0, 0, c.width, c.height);
      return (await new Promise((ok) => c.toBlob(ok, 'image/jpeg', .82))) || fil;
    } catch { return fil; }
  };
  skjema.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = new FormData(skjema);
    const filer = data.getAll('bilder').filter((f) => f.size);
    if (filer.length > 5) { si('Du kan legge ved opptil fem bilder.', true); return; }
    send.disabled = true;
    si('Sender …', false);
    try {
      data.delete('bilder');
      for (const f of filer) data.append('bilder', await krymp(f), f.name);
      const s = await fetch(skjema.action, { method: 'POST', body: data });
      const tekst = s.headers.get('Content-Type')?.startsWith('text/plain') ? await s.text() : '';
      if (!s.ok || !tekst) throw new Error(tekst);
      si(tekst, false);
      skjema.classList.add('skjema--sendt');
      melding.scrollIntoView({ block: 'center', behavior: 'instant' });
    } catch (f) {
      si(f instanceof TypeError || !f.message ? 'Noe gikk galt, så meldingen ble ikke sendt. Trykk «Send forespørsel» en gang til. Virker det fortsatt ikke, send en e-post til stavelie@heimdalbygg.no.' : f.message, true);
    }
    send.disabled = false;
  });
}
