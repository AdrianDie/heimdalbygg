/* Mobilmeny */
const hode = document.querySelector('.hode');
const knapp = document.querySelector('.menyknapp');
const meny = document.getElementById('mobilmeny');
const lenker = meny.querySelector('.mobilmeny__lenker');
const tjenesteknapp = lenker.querySelector('button');
const settTjenester = (apen) => {
  tjenesteknapp.setAttribute('aria-expanded', apen);
  document.getElementById('mobiltjenester').inert = !apen;
};
const settMeny = (apen) => {
  hode.classList.toggle('apen', apen);
  knapp.setAttribute('aria-expanded', apen);
  knapp.setAttribute('aria-label', apen ? 'Lukk meny' : 'Meny');
  meny.inert = !apen;
  document.body.style.overflow = apen ? 'hidden' : '';
  if (!apen) settTjenester(false);
};
knapp.addEventListener('click', () => settMeny(meny.inert));
tjenesteknapp.addEventListener('click', () => settTjenester(tjenesteknapp.getAttribute('aria-expanded') !== 'true'));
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
