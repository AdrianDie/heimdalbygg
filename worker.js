// Tar imot skjemaet på /kontakt/ og sender det som e-post. Alt annet er vanlige filer.
const TYPER = ['image/jpeg', 'image/png', 'image/webp', 'image/heic', 'image/heif'];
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
    if (!navn || !jobb || telefon.replace(/\D/g, '').length < 8) return svar('Fyll ut navn, telefonnummer og hva du vil ha gjort.', 400);

    const bilder = data.getAll('bilder').filter((b) => typeof b !== 'string' && b.size);
    if (bilder.length > 5 || bilder.some((b) => !TYPER.includes(b.type))) return svar('Du kan legge ved opptil fem bilder.', 400);
    if (bilder.reduce((sum, b) => sum + b.size, 0) > MAKS) return svar('Bildene er for store. Prøv med færre bilder.', 413);

    try {
      await env.EMAIL.send({
        from: { email: 'nettside@heimdalbygg.no', name: 'Heimdal Bygg nettside' },
        to: env.MOTTAKER, // settes med --var ved opplasting
        subject: `Forespørsel fra ${navn}`,
        text: `Navn: ${navn}\nTelefon: ${telefon}\n\n${jobb}\n\nBilder: ${bilder.length}\n\nSendt fra skjemaet på heimdalbygg.no. Ring kunden, denne e-posten kan ikke besvares.`,
        attachments: await Promise.all(bilder.map(async (b, i) => ({
          content: await b.arrayBuffer(), filename: `bilde-${i + 1}.${b.type.split('/')[1].replace('jpeg', 'jpg')}`, type: b.type, disposition: 'attachment',
        }))),
      });
    } catch (e) {
      console.error('Skjemaet ble ikke sendt', e.code, e.message);
      return svar('Meldingen ble ikke sendt. Ring oss på 414 49 843, eller send en e-post.', 502);
    }
    return svar(takk);
  },
};
