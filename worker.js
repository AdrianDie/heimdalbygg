// Tar imot skjemaet på /kontakt/ og sender det som e-post. Alt annet er vanlige filer.
// Filtypen leses fra selve innholdet. Filnavnet og typen avsenderen oppgir kan forfalskes, og brukes ikke.
const bildetype = (buffer) => {
  const b = new Uint8Array(buffer);
  const har = (start, ...bytes) => bytes.every((x, i) => b[start + i] === x);
  if (har(0, 0xff, 0xd8, 0xff)) return 'jpg';
  if (har(0, 0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a)) return 'png';
  if (har(0, 0x52, 0x49, 0x46, 0x46) && har(8, 0x57, 0x45, 0x42, 0x50)) return 'webp';
  return null;
};
// Samme valg som i skjemaet (TYPER, BUDSJETT og OPPSTART i build.py). Alt annet avvises.
const VALG = {
  type: ['Bad og våtrom', 'Tilbygg og påbygg', 'Vinduer og dører', 'Oppussing', 'Annet'],
  budsjett: ['Vet ikke ennå', 'Under 50 000 kr', '50 000–100 000 kr', '100 000–200 000 kr', '200 000–350 000 kr', '350 000–500 000 kr', 'Over 500 000 kr'],
  oppstart: ['Så snart som mulig', 'Innen tre måneder', 'Om tre til seks måneder', 'Senere'],
};
const MAKS = 15 * 1024 * 1024;
const svar = (tekst, status = 200) => new Response(tekst, { status, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== '/api/kontakt') return env.ASSETS.fetch(request);
    if (request.method !== 'POST') return svar('Bruk skjemaet på kontaktsiden.', 405);
    if (request.headers.get('Origin') !== url.origin) return svar('Ugyldig forespørsel.', 403);
    if (!(await env.GRENSE.limit({ key: request.headers.get('CF-Connecting-IP') || 'lokal' })).success) return svar('For mange forsøk. Vent et minutt og prøv igjen.', 429);
    if (Number(request.headers.get('Content-Length')) > MAKS + 100000) return svar('Bildene er for store. Prøv med færre bilder.', 413);

    let data;
    try { data = await request.formData(); } catch { return svar('Ugyldig forespørsel.', 400); }
    const felt = (navn, maks) => String(data.get(navn) || '').trim().slice(0, maks);
    const takk = 'Takk! Vi har fått meldingen din og tar kontakt.';
    if (felt('nettsted', 10)) return svar(takk); // skjult felt som bare roboter fyller ut

    const navn = felt('navn', 100).replace(/\s+/g, ' ');
    const telefon = felt('telefon', 30).replace(/\s+/g, ' ');
    const jobb = felt('jobb', 4000);
    const epost = felt('epost', 120);
    if (epost && !/^[^\s@<>,;"]+@[^\s@<>,;"]+\.[a-z]{2,}$/i.test(epost)) return svar('Sjekk e-postadressen.', 400);
    const type = felt('type', 40);
    const budsjett = felt('budsjett', 40);
    const oppstart = felt('oppstart', 40);
    // Valgfrie felt: tomme er greit, men bare verdier fra listene godtas
    if ([['type', type], ['budsjett', budsjett], ['oppstart', oppstart]].some(([k, v]) => v && !VALG[k].includes(v))) return svar('Ugyldig valg i skjemaet.', 400);
    if (!navn || !jobb || telefon.replace(/\D/g, '').length < 8) return svar('Fyll ut navn, telefonnummer og hva du vil ha gjort.', 400);

    const bilder = data.getAll('bilder').filter((b) => typeof b !== 'string' && b.size);
    if (bilder.length > 5) return svar('Du kan legge ved opptil fem bilder.', 400);
    if (bilder.reduce((sum, b) => sum + b.size, 0) > MAKS) return svar('Bildene er for store. Prøv med færre bilder.', 413);
    const filer = await Promise.all(bilder.map((b) => b.arrayBuffer()));
    if (!filer.every(bildetype)) return svar('Du kan bare legge ved bilder (JPG, PNG eller WebP).', 415);

    const melding = {
      from: { email: 'nettside@heimdalbygg.no', name: 'Heimdal Bygg nettside' },
      to: env.MOTTAKER, // settes i wrangler.jsonc
      ...(epost && { replyTo: { email: epost, name: navn } }),
      subject: [type, budsjett, oppstart, navn].filter(Boolean).join(' | '),
      text: `Navn: ${navn}\nTelefon: ${telefon}\nE-post: ${epost || 'Ikke oppgitt'}\nType jobb: ${type || 'Ikke oppgitt'}\nBudsjett: ${budsjett || 'Ikke oppgitt'}\nOppstart: ${oppstart || 'Ikke oppgitt'}\n\n${jobb}\n\nBilder: ${bilder.length}\n\nSendt fra skjemaet på heimdalbygg.no. ${epost ? 'Trykk Svar for å svare kunden på e-post.' : 'Kunden oppga ikke e-post, så ring for å svare.'}`,
      attachments: filer.map((content, i) => {
        const type = bildetype(content);
        return { content, filename: `bilde-${i + 1}.${type}`, type: `image/${type.replace('jpg', 'jpeg')}`, disposition: 'attachment' };
      }),
    };
    // Én ny runde ved midlertidige feil, så kunden sjelden trenger å sende på nytt
    for (let forsok = 1; ; forsok++) {
      try {
        await env.EMAIL.send(melding);
        break;
      } catch (e) {
        console.error('Skjemaet ble ikke sendt', forsok, e.code, e.message);
        if (forsok === 2) return svar('Noe gikk galt, så meldingen ble ikke sendt. Trykk «Send forespørsel» en gang til. Virker det fortsatt ikke, send en e-post til stavelie@heimdalbygg.no.', 502);
        await new Promise((ok) => setTimeout(ok, 1000));
      }
    }
    return svar(takk);
  },
};
