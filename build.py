"""Bygger hele nettsiden fra innhold.py.  Kjør:  python build.py"""
import hashlib
import json
import re
import struct
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

from innhold import FAQ, FLERE, FOTO, INSTAGRAM, OMTALER, PARTNERE, PARTNERLENKER, PROSJEKTER, STEG, TJENESTER, VURDERING

ROOT = Path(__file__).parent
BASE = "https://www.heimdalbygg.no/"
PRO = {p["slug"]: p for p in PROSJEKTER}
FFV = "https://ffv.no/godkjente-vatromsbedrifter/"
KVAL = [
    ("Godkjent våtromsbedrift", f'Vi bygger bad etter Byggebransjens våtromsnorm (BVN) og står i <a href="{FFV}" target="_blank" rel="noopener">listen til Fagrådet for våtrom</a>.'),
    ("Dokumentasjon i Boligmappa", "Vi laster opp dokumentasjon av arbeidet og produktene vi har brukt. Boligmappa er et digitalt arkiv for boligen, så papirene er lette å finne igjen hvis du skal selge eller pusse opp mer."),
    ("Én kontaktperson", "Vi koordinerer rørlegger, elektriker og de andre fagene for deg."),
]
OM = "Heimdal Bygg AS er en tømrer- og murerbedrift på Heimdal i Trondheim, etablert i 2012. Bedriften har tre håndverkere og pusser opp bad, kjøkken og hele boliger, og bygger tilbygg og tak for privatpersoner og entreprenører i Trondheim og omegn."
GOOGLE = "https://www.google.com/maps?cid=8697622353520765162&amp;hl=no"
GOOGLE_SKRIV = "https://search.google.com/local/writereview?placeid=ChIJoxViJh4tbUYR6iga1HIptHg"
STJERNER = '<svg class="stjerner" viewBox="0 0 120 24" aria-hidden="true">' + "".join(
    f'<path transform="translate({i * 24})" d="M12 2.5l2.9 6.1 6.6.9-4.8 4.6 1.2 6.6L12 17.5l-5.9 3.2 1.2-6.6L2.5 9.5l6.6-.9z"/>' for i in range(5)) + "</svg>"
EPOST = "mailto:stavelie@heimdalbygg.no?subject=" + quote("Forespørsel om tilbud") + "&amp;body=" + quote(
    "Hei!\r\n\r\nHva skal gjøres: \r\nSted: \r\nOmtrentlig størrelse: \r\nØnsket oppstart: \r\n\r\nNavn: \r\nTelefon: \r\n\r\n(Legg gjerne ved bilder)")
# Valgene i skjemaet. Beløpene er eksempler: Eirik bør bestemme grensene.
TYPER = ["Bad og våtrom", "Tilbygg og påbygg", "Vinduer og dører", "Oppussing", "Annet"]
BUDSJETT = ["Vet ikke ennå", "Under 50 000 kr", "50 000–100 000 kr", "100 000–200 000 kr", "200 000–350 000 kr", "350 000–500 000 kr", "Over 500 000 kr"]
OPPSTART = ["Så snart som mulig", "Innen tre måneder", "Om tre til seks måneder", "Senere"]
FAKTA = [
    ("Etablert", "2012"), ("Ansatte", "Tre håndverkere"), ("Fag", "Tømrer- og murerarbeid"),
    ("Område", "Trondheim og omegn"), ("Godkjenning", "Godkjent våtromsbedrift (BVN)"),
    ("Daglig leder", "Eirik Stavelie"), ("Adresse", "Industriveien 39c, 7080 Heimdal"), ("Org.nr.", "999 136 001"), ("Google", f"{VURDERING[0]} av 5 ({VURDERING[1]} anmeldelser, desember 2026)"),
]
VER = hashlib.md5((ROOT / "style.css").read_bytes() + (ROOT / "app.js").read_bytes()).hexdigest()[:8]
IDAG = date.today().isoformat()
IKON = {
    "tlf": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A15 15 0 0 1 4 5a1 1 0 0 1 1-1z"/>',
    "sted": '<path d="M12 21s7-6 7-11a7 7 0 1 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "post": '<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="m3.5 7 8.5 6 8.5-6"/>',
    "ned": '<path d="m6 9 6 6 6-6"/>',
    "lukk": '<path d="M6 6l12 12M18 6 6 18"/>',
    "forrige": '<path d="m15 5-7 7 7 7"/>',
    "pil": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "neste": '<path d="m9 5 7 7-7 7"/>',
}


def ikon(n):
    return f'<svg class="ikon" viewBox="0 0 24 24" aria-hidden="true">{IKON[n]}</svg>'


def webp(n):
    b = (ROOT / "assets/foto" / f"{n}.webp").read_bytes()[:30]
    assert b[12:16] == b"VP8 ", n
    w, h = struct.unpack("<HH", b[26:30])
    return w & 0x3FFF, h & 0x3FFF


def img(r, n, sizes="(max-width: 700px) 90vw, 30vw", lazy=True, cls="", alt=None):
    (w, h), sw = webp(n), webp(n + "-s")[0]
    srcset = (f"{r}assets/foto/{n}-s.webp {sw}w, " if w > sw else "") + f"{r}assets/foto/{n}.webp {w}w"
    return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{r}assets/foto/{n}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{escape(FOTO[n] if alt is None else alt)}" {"loading=" + chr(34) + "lazy" + chr(34) if lazy else "fetchpriority=" + chr(34) + "high" + chr(34)}>')


def bilder(r, navn):
    sizes = "90vw" if len(navn) == 1 else f"(max-width: 700px) 45vw, {90 // min(len(navn), 3)}vw"
    return f'<div class="bilder bilder--{len(navn)}">' + "".join(
        f'<button type="button" class="bilde" data-full="{r}assets/foto/{n}.webp">{img(r, n, sizes)}</button>' for n in navn) + "</div>"


def linje(navn, under="", gjort=""):
    return f'<span class="teaser__linje"><span><strong>{navn}</strong>{f"<small>{under}</small>" if under else ""}{f"<small>{gjort}</small>" if gjort else ""}</span><span class="pil">{ikon("pil")}</span></span>'


FILTER = [("", "Alle"), ("bad", "Bad"), ("ute", "Tak og fasade"), ("inne", "Innvendig")]


def prosjektkort(r, slugs, cls="teasere teasere--rolig"):
    sizes = "(max-width: 699px) 76vw, 30vw" if "sveip" in cls else "(max-width: 699px) 45vw, 23vw"
    return f'<div class="{cls}">' + "".join(
        f'<a class="teaser" data-kat="{p["kat"]}" href="{r}prosjekter/{p["slug"]}/"><span class="teaser__foto">{img(r, p["kort"], sizes, alt="")}</span>{linje(p["name"], p["sted"], p["gjort"])}</a>'
        for p in (PRO[s] for s in slugs)) + "</div>"


def prosjektrad(r, slugs, tittel="Prosjekter"):
    return (f'<section class="seksjon natt"><div class="ramme"><div class="rad"><h2>{tittel}</h2>'
            f'<a class="mer" href="{r}prosjekter/">Se alle {len(PROSJEKTER)} prosjekter<span class="pil">{ikon("pil")}</span></a></div>{prosjektkort(r, slugs, "sveip")}</div></section>')


TFOTO = {"bad-og-vatrom": "bad-terrazzo", "tilbygg-og-pabygg": "inngang-trapp", "vinduer-og-dorer": "tak-inngang", "oppussing": "trapp-led"}


def tjenestekort(r, skip=None):
    return f'<div class="{"sveip" if skip else "teasere teasere--vokser"}">' + "".join(
        f'<a class="teaser" href="{r}{t["slug"]}/"><span class="teaser__foto">{img(r, TFOTO[t["slug"]], "(max-width: 700px) 90vw, (max-width: 1000px) 45vw, 30vw", alt="")}</span>{linje(t["name"], t["card"] if not skip else "")}</a>'
        for t in TJENESTER if t["slug"] != skip) + "</div>"


def partnere(r):
    def inn(f, n, fag, w, h):
        merke = f'<img src="{r}assets/partnere/{f}" alt="{escape(n)}" width="{w}" height="{h}" loading="lazy">' if f else f"<strong>{escape(n)}</strong>"
        lenke = PARTNERLENKER.get(n)
        return f'<a href="{lenke}" target="_blank" rel="noopener">{merke}<span>{fag}</span></a>' if lenke else f"{merke}<span>{fag}</span>"
    return '<ul class="partnere">' + "".join(f"<li>{inn(*p)}</li>" for p in PARTNERE) + "</ul>"


def steg(punkt):
    return '<ol class="steg">' + "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in punkt) + "</ol>"


def faq(punkt):
    return '<section class="seksjon"><div class="ramme"><h2>Spørsmål og svar</h2><div class="faq">' + "".join(
        f'<details><summary>{q}{ikon("ned")}</summary><p>{a}</p></details>' for q, a in punkt) + "</div></div></section>"


def faq_ld(punkt):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in punkt]}


def omtalekort(navn=None):
    return '<div class="sveip">' + "".join(f'<figure class="omtale">{STJERNER}<blockquote>«{t}»</blockquote><figcaption><strong>{n}</strong>{f"<span>{hva}</span>" if hva else ""}</figcaption></figure>'
        for t, n, hva in (OMTALER if navn is None else [o for k in navn for o in OMTALER if o[1] == k])) + "</div>"


def omtaler():
    return f'''<section class="seksjon" id="anmeldelser"><div class="ramme"><div class="omtaletopp"><div><h2>Hva kundene sier</h2><p class="snitt"><strong>{VURDERING[0]}</strong>{STJERNER}<span>{VURDERING[1]} anmeldelser på Google</span></p></div>
<div class="knapper"><a class="knapp knapp--bla" href="{GOOGLE}" target="_blank" rel="noopener">Se alle anmeldelser{ikon("pil")}</a><a class="knapp knapp--omriss" href="{GOOGLE_SKRIV}" target="_blank" rel="noopener">Skriv en anmeldelse</a></div></div>
{omtalekort()}</div></section>'''


def cta(r, tittel="Planlegger du et prosjekt?"):
    return f'''<section class="cta"><div class="ramme"><div><h2>{tittel}</h2>
<p class="stor">Send en forespørsel med bilder, budsjett og når du vil starte. Vi går gjennom alle forespørslene.</p></div><div class="knapper"><a class="knapp knapp--lys" href="{r}kontakt/">Send forespørsel{ikon("pil")}</a></div></div></section>'''


def helt(r, foto, h1, tekst, knapper, side=True):
    return f'''<section class="helt{" helt--side" if side else ""}">{img(r, foto, "(max-width: 999px) 100vw, 50vw", lazy=False)}
<div class="helt__tekst"><h1>{h1}</h1><p>{tekst}</p><div class="knapper">{knapper}</div></div></section>'''


def par(r, a, b):
    return f'<div class="par{" par--oppe" if a == "varebil" else ""}">{img(r, a, "(max-width: 900px) 75vw, 38vw", cls="par__stor")}{img(r, b, "(max-width: 900px) 40vw, 20vw", cls="par__liten")}</div>'


def ld(*objs):
    return "".join('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **o}, ensure_ascii=False) + "</script>\n" for o in objs)


def smuler(ledd):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + s} for i, (n, s) in enumerate([("Forside", "")] + ledd)]}


def brod(r, ledd):
    return (f'<nav class="brod ramme" aria-label="Brødsmulesti"><a href="{r}">Forside</a>'
            + "".join(f'<a href="{r}{s}">{n}</a>' for n, s in ledd[:-1]) + f'<span aria-current="page">{ledd[-1][0]}</span></nav>')


BEDRIFT = {
    "@type": "GeneralContractor", "@id": BASE + "#bedrift", "name": "Heimdal Bygg AS", "url": BASE,
    "logo": BASE + "assets/favicon.png", "image": BASE + "assets/og.jpg",
    "description": "Tømrer- og murerbedrift i Trondheim. Oppussing av bad og våtrom, tilbygg og påbygg, vinduer og dører, murerarbeid og totalentreprise. Godkjent våtromsbedrift (BVN).",
    "telephone": "+4792431505", "email": "stavelie@heimdalbygg.no", "foundingDate": "2012-11-07", "taxID": "999136001",
    "address": {"@type": "PostalAddress", "streetAddress": "Industriveien 39c", "postalCode": "7080", "addressLocality": "Heimdal", "addressRegion": "Trøndelag", "addressCountry": "NO"},
    "areaServed": {"@type": "City", "name": "Trondheim", "sameAs": "https://www.wikidata.org/wiki/Q25804"},
    "geo": {"@type": "GeoCoordinates", "latitude": 63.34665, "longitude": 10.35643},
    "numberOfEmployees": {"@type": "QuantitativeValue", "value": 3},
    "employee": [{"@type": "Person", "name": "Eirik Stavelie", "jobTitle": "Daglig leder"}, {"@type": "Person", "name": "Håkon Stavelie"}],
    "hasCredential": {"@type": "EducationalOccupationalCredential", "name": "Godkjent våtromsbedrift", "recognizedBy": {"@type": "Organization", "name": "Fagrådet for våtrom (FFV)", "url": "https://ffv.no/"}},
    "knowsAbout": ["Oppussing av bad", "Våtrom og membran", "Flislegging", "Tilbygg og påbygg", "Tak og undertak", "Vinduer og dører", "Oppussing av bolig", "Murerarbeid"],
    "contactPoint": [{"@type": "ContactPoint", "name": n, "telephone": t, "contactType": "customer service", "areaServed": "NO", "availableLanguage": "Norwegian"}
                     for n, t in (("Eirik Stavelie", "+4792431505"),)],
    "sameAs": ["https://www.facebook.com/Heimdalbygg/", "https://www.instagram.com/heimdalbygg/", "https://www.snapchat.com/add/heimdalbygg"],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Tjenester", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t["name"], "url": BASE + t["slug"] + "/"}} for t in TJENESTER]},
}

sider = []


def skriv(sti, title, desc, body, data=""):
    r = "../" * sti.count("/")
    hjem = r or "./"
    og = f"og/{sti.strip('/').replace('/', '-')}.jpg"
    if not (ROOT / "assets" / og).exists():
        og = "og.jpg"
    if sti:
        data = data + ld({"@type": "WebPage", "@id": BASE + sti, "url": BASE + sti, "name": title, "description": desc, "inLanguage": "nb-NO", "dateModified": IDAG,
                          "isPartOf": {"@id": BASE + "#nettsted"}, "about": {"@id": BASE + "#bedrift"}, "primaryImageOfPage": BASE + "assets/" + og})

    def lenke(navn, s):
        return f'<a href="{r}{s}"{" aria-current=" + chr(34) + "page" + chr(34) if s == sti else ""}>{navn}</a>'

    sub = "".join(lenke(t["name"], t["slug"] + "/") for t in TJENESTER)
    meny = "".join(lenke(n, s) for n, s in (("Prosjekter", "prosjekter/"), ("Om oss", "om-oss/"), ("Kontakt", "kontakt/")))
    html = f'''<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#0b4f9e">
<link rel="icon" type="image/png" href="{r}assets/favicon.png">
<link rel="apple-touch-icon" href="{r}assets/favicon.png">
<link rel="canonical" href="{BASE}{sti}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}{sti}">
<meta property="og:image" content="{BASE}assets/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:locale" content="nb_NO">
<meta property="og:site_name" content="Heimdal Bygg AS">
{data}<link rel="preload" href="{r}assets/sora.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}style.css?v={VER}">
</head>
<body>
<a class="hopp" href="#innhold">Hopp til innholdet</a>
<header class="hode"><div class="ramme">
<a class="hode__logo" href="{hjem}"><img src="{r}assets/logo-bla.png" width="400" height="406" alt="Heimdal Bygg, til forsiden"></a>
<a class="merke" href="{hjem}" aria-label="Heimdal Bygg, til forsiden"><span><img src="{r}assets/merke-bla.png" width="399" height="332" alt=""><img src="{r}assets/merke-hvit.png" width="399" height="332" alt=""></span>Heimdal Bygg</a>
<nav class="hode__nav" aria-label="Hovedmeny"><div class="ned{" ned--her" if sti[:-1] in TFOTO else ""}"><button type="button" aria-expanded="false" aria-controls="tjenestemeny">Tjenester{ikon("ned")}</button><div class="ned__flate" id="tjenestemeny">{sub}</div></div>{meny}</nav>
<a class="knapp knapp--bla hode__cta" href="{r}kontakt/">Send forespørsel</a>
<button type="button" class="menyknapp" aria-expanded="false" aria-controls="mobilmeny" aria-label="Meny"><i></i></button>
</div>
<nav class="mobilmeny" id="mobilmeny" aria-label="Mobilmeny" inert><div class="mobilmeny__lenker"><p>Tjenester</p><div class="mobilmeny__sub">{sub}</div>{meny}</div>
<div class="mobilmeny__bunn"><a class="knapp knapp--lys" href="{r}kontakt/">Send forespørsel{ikon("pil")}</a></div></nav>
</header>
<main id="innhold">
{body}
</main>
<footer class="fot"><div class="ramme">
<div class="fot__lenker"><div><img src="{r}assets/logo-hvit.png" width="400" height="406" alt="Heimdal Bygg" loading="lazy"><p>Industriveien 39c<br>7080 Heimdal</p></div>
<div><h3>Tjenester</h3>{sub}</div><div><h3>Heimdal Bygg</h3>{meny}</div>
<div><h3>Følg oss</h3><a href="https://www.facebook.com/Heimdalbygg/" target="_blank" rel="noopener">Facebook</a><a href="https://www.instagram.com/heimdalbygg/" target="_blank" rel="noopener">Instagram</a><a href="https://www.snapchat.com/add/heimdalbygg" target="_blank" rel="noopener">Snapchat</a></div></div>
<div class="fot__bunn"><p>&copy; 2026 Heimdal Bygg AS. Org.nr. 999 136 001</p><p>Nettside levert av <a href="https://etdconsulting.no" target="_blank" rel="noopener">ETD Consulting</a></p></div>
</div></footer>
<dialog class="lysboks" aria-label="Bilde"><button type="button" data-lukk aria-label="Lukk">{ikon("lukk")}</button><button type="button" data-steg="-1" aria-label="Forrige bilde">{ikon("forrige")}</button><img alt=""><button type="button" data-steg="1" aria-label="Neste bilde">{ikon("neste")}</button></dialog>
<script src="{r}app.js?v={VER}" defer></script>
</body>
</html>
'''
    ut = ROOT / sti / "index.html"
    ut.parent.mkdir(parents=True, exist_ok=True)
    ut.write_text(html, encoding="utf-8", newline="\n")
    sider.append(sti)


def forside():
    skriv("", "Heimdal Bygg AS | Tømrer, murer og oppussing i Trondheim",
          "Heimdal Bygg pusser opp bad, kjøkken og hele boliger i Trondheim. Tømrer- og murerarbeid, tilbygg, vinduer og dører. Godkjent våtromsbedrift, etablert 2012.",
          f'''{helt("", "eldre-ferdig", "Tømrer, murer og oppussing i&nbsp;Trondheim", "Vi er tre håndverkere som tar totalansvaret for bad, kjøkken, hele boliger, tilbygg og tak. Til avtalt pris og avtalt tid.", '<a class="knapp knapp--lys" href="prosjekter/">Se prosjekter' + ikon("pil") + '</a><a class="knapp knapp--stille" href="kontakt/">Send forespørsel</a></div><div class="helt__google"><a href="#anmeldelser">' + STJERNER + f'<span>{VURDERING[0]} av 5 på Google, {VURDERING[1]} anmeldelser</span></a>', side=False)}
<section class="trygt" aria-label="Trygghet"><ul class="ramme"><li><a href="{FFV}" target="_blank" rel="noopener">Godkjent våtromsbedrift</a><span>Bad etter våtromsnormen (BVN)</span></li><li><strong>Dokumentert i Boligmappa</strong><span>Både arbeid og produkter</span></li><li><strong>Etablert i 2012</strong><span>Samme gjeng i over ti år</span></li></ul></section>
<section class="seksjon" id="tjenester"><div class="ramme"><div class="apning"><h2>Hva skal du ha gjort?</h2><p>Vi gjør tømrer- og murerarbeidet selv, for både privatpersoner og entreprenører.</p></div>{tjenestekort("")}</div></section>
{prosjektrad("", ["bad-med-badekar-og-glassvegg", "leilighet-med-teglvegg", "bad-pa-byasen"])}
{omtaler()}
<section class="seksjon lys"><div class="ramme delt"><div class="tekst"><h2>Fra vannlekkasje til ny kjeller</h2><p class="stor">Etter en vannlekkasje måtte denne kjelleren bygges opp igjen. Vi avrettet gulvene, la ny laminat og monterte lister og terskler.</p><p><a class="knapp knapp--bla" href="prosjekter/kjeller-etter-vannlekkasje/" style="color:#fff">Se hele prosjektet</a></p></div>
{foretter("", [("kjeller-for-1", "kjeller-etter-1")]).replace('class="foretter"', 'class="foretter foretter--en"')}</div></section>
<section class="seksjon"><div class="ramme"><div class="apning"><h2>Én kontaktperson for hele jobben</h2><p>Du får ett tilbud og én å ringe til, også når flere fag er involvert.</p></div>
{steg(STEG)}
<h3 class="partnertittel">Samarbeidspartnere</h3>{partnere("")}</div></section>
{cta("")}''', ld(BEDRIFT, {"@type": "WebSite", "@id": BASE + "#nettsted", "url": BASE, "name": "Heimdal Bygg", "inLanguage": "nb-NO", "publisher": {"@id": BASE + "#bedrift"}}))


def tjeneste(t):
    r, sti = "../", t["slug"] + "/"
    ledd = [(t["name"], sti)]
    intro = "".join(f"<p>{x}</p>" for x in t["intro"])
    liste = "".join(f"<li>{x}</li>" for x in t["list"])
    outro = f"<p>{t['outro']}</p>" if t["outro"] else ""
    sagt = f'<section class="seksjon"><div class="ramme"><div class="rad"><h2>Hva kundene sier</h2><a class="mer" href="{GOOGLE}" target="_blank" rel="noopener">Se alle på Google<span class="pil">{ikon("pil")}</span></a></div>{omtalekort(t["omtaler"])}</div></section>' if t.get("omtaler") else ""
    plan = ""
    if t.get("plan"):
        h, ingress, punkt = t["plan"]
        plan = f'<section class="seksjon seksjon--tett"><div class="ramme"><div class="apning"><h2>{h}</h2><p>{ingress}</p></div><dl class="liste liste--4">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in punkt)}</dl></div></section>'
    membran = ""
    if t.get("membran"):
        h, avsnitt, (b1, b2) = t["membran"]
        membran = f'<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h2>{h}</h2>{"".join(f"<p>{x}</p>" for x in avsnitt)}</div><figure>{par(r, b1, b2)}</figure></div></section>'
    galleri = f'<section class="seksjon"><div class="ramme"><h2>Bilder fra jobber</h2>{bilder(r, t["galleri"])}</div></section>' if t["galleri"] else ""
    skriv(sti, t["title"], t["description"], f'''{helt(r, t["hero"], t["h1"], t["lead"], '<a class="knapp knapp--lys" href="../kontakt/">Send forespørsel' + ikon("pil") + '</a>')}
{brod(r, ledd)}
<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h2>{t["intro_h2"]}</h2>{intro}<h3>{t["list_h3"]}</h3><ul>{liste}</ul>{outro}</div><figure>{par(r, *t["par"])}{f"<figcaption class={chr(34)}partekst{chr(34)}>{t["partekst"]}</figcaption>" if t.get("partekst") else ""}</figure></div></section>
{plan}<section class="seksjon lys"><div class="ramme"><h2>Slik foregår jobben</h2>{steg(t["steg"])}</div></section>
{membran}
{galleri}
{prosjektrad(r, t["prosjekter"])}
{faq(t["faq"]).replace('class="seksjon"', 'class="seksjon lys"')}
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Andre tjenester</h2>{tjenestekort(r, t["slug"])}</div></section>
{cta(r)}''',
          ld({"@type": "Service", "name": t["name"], "serviceType": t["name"], "description": t["description"], "url": BASE + sti, "areaServed": {"@type": "City", "name": "Trondheim"},
              "provider": {"@type": "GeneralContractor", "@id": BASE + "#bedrift", "name": "Heimdal Bygg AS", "telephone": "+4792431505", "url": BASE}},
             smuler(ledd),
             faq_ld(t["faq"])))


def foretter(r, parene):
    def fig(n, navn):
        return f'<figure>{img(r, n, "(max-width: 700px) 45vw, 22vw")}<figcaption>{navn}</figcaption></figure>'
    return '<div class="foretter">' + "".join(f'<div>{fig(a, "Før")}{fig(b, "Etter")}</div>' for a, b in parene) + "</div>"


def prosjekt(i, p):
    r, sti = "../../", f'prosjekter/{p["slug"]}/'
    ledd = [("Prosjekter", "prosjekter/"), (p["name"], sti)]
    fe_del, fe_par = p.get("for_etter", (None, []))
    deler = "".join(
        f'<section class="seksjon seksjon--tett"><div class="ramme">{f'<div class="prosjekttekst"><h2>{h}</h2><p>{tekst}</p></div>' if h else ""}'
        f'{foretter(r, fe_par) if h and h == fe_del else ""}{bilder(r, navn)}</div></section>' for h, tekst, navn in p["deler"])
    tnavn = next(t["name"] for t in TJENESTER if t["slug"] == p["tjeneste"]).lower()
    med = f'I samarbeid med {p["partnere"]}. ' if p.get("partnere") else ""
    deler += f'<section class="seksjon seksjon--tett"><div class="ramme"><p class="laget">{med}<a href="{r}{p["tjeneste"]}/">Les mer om {tnavn}</a></p></div></section>'
    if p.get("video"):
        topp = f'''<section class="sidetopp"><div class="ramme delt"><div><h1>{p["name"]}</h1><p class="stor">{p["lead"]}</p></div>
<video class="film" controls muted playsinline preload="none" poster="{r}assets/foto/{p["kort"]}.webp" width="720" height="1280" aria-label="Video av badet fra før til etter"><source src="{r}assets/{p["video"]}" type="video/mp4"></video></div></section>'''
    elif p.get("ved_siden"):
        punkt = "".join(f"<li>{escape(x)}</li>" for x in p["liste"])
        topp = f'<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h1>{p["name"]}</h1><p class="stor">{p["lead"]}</p><h2 class="liten">Dette ble gjort</h2><ul>{punkt}</ul></div>{img(r, p["ved_siden"], "(max-width: 900px) 90vw, 45vw", lazy=False)}</div></section>'
    else:
        foto = img(r, p["hero"], "90vw", lazy=False, cls="foto-bred") if p["hero"] else ""
        topp = f'<section class="sidetopp{"" if foto else " sidetopp--kort"}"><div class="ramme"><div class="apning apning--side"><h1>{p["name"]}</h1><p>{p["lead"]}</p></div>{foto}</div></section>'
    andre = [PROSJEKTER[(i + k) % len(PROSJEKTER)]["slug"] for k in (1, 2, 3)]
    skriv(sti, p["title"], f'{p["lead"]} Se bilder fra prosjektet, utført av Heimdal Bygg.',
          f'{brod(r, ledd)}{topp}{deler}{prosjektrad(r, andre, "Flere prosjekter")}{cta(r, "Planlegger du noe lignende?")}',
          ld(smuler(ledd), *([{"@type": "VideoObject", "name": p["name"] + ", fra før til etter", "description": p["lead"], "thumbnailUrl": f'{BASE}assets/foto/{p["kort"]}.webp', "uploadDate": "2026-12-06", "duration": "PT27S", "contentUrl": f'{BASE}assets/{p["video"]}'}] if p.get("video") else [])))


def prosjektoversikt():
    r, ledd = "../", [("Prosjekter", "prosjekter/")]
    skriv("prosjekter/", "Prosjekter: bad, tak og oppussing i Trondheim | Heimdal Bygg",
          "Se prosjekter fra Heimdal Bygg: nye bad, kjøkken, kjeller, tak og ombygging, med bilder fra før, underveis og etter.", f'''{brod(r, ledd)}
<section class="sidetopp"><div class="ramme"><div class="apning apning--side"><h1>Prosjekter</h1><p>Et utvalg av jobbene våre. Der vi har bilder underveis, ser du også hva som ligger bak flisene.</p></div>
<div class="filter" role="group" aria-label="Vis prosjekter" hidden>{"".join(f'<button type="button" data-vis="{k}" aria-pressed="{"false" if k else "true"}">{n}</button>' for k, n in FILTER)}</div>
{prosjektkort(r, [p["slug"] for p in PROSJEKTER])}</div></section>
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Flere jobber vi har gjort</h2>{bilder(r, FLERE)}</div></section>
<section class="seksjon lys"><div class="ramme"><div class="omtaletopp"><div><h2>Fra Instagram</h2><p class="stor">Følg oss for bilder fra jobbene vi holder på med.</p></div>
<div class="knapper"><a class="knapp knapp--bla" href="https://www.instagram.com/heimdalbygg/" target="_blank" rel="noopener">Følg på Instagram{ikon("pil")}</a><a class="knapp knapp--omriss" href="https://www.facebook.com/Heimdalbygg/" target="_blank" rel="noopener">Se Facebook</a></div></div>
<div class="insta">{"".join(f'<a href="https://www.instagram.com/p/{i}/" target="_blank" rel="noopener" aria-label="{escape(FOTO[n])}, se innlegget på Instagram">{img(r, n, "(max-width: 699px) 45vw, 23vw", alt="")}</a>' for n, i in INSTAGRAM)}</div></div></section>{cta(r)}''', ld(smuler(ledd)))


def om_oss():
    r, ledd = "../", [("Om oss", "om-oss/")]
    skriv("om-oss/", "Om Heimdal Bygg | Tømrer- og murerbedrift på Heimdal",
          "Heimdal Bygg er en tømrer- og murerbedrift på Heimdal i Trondheim, etablert i 2012. Tre håndverkere som har jobbet sammen i over ti år.", f'''{brod(r, ledd)}
<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h1>Om Heimdal Bygg</h1>
<p class="stor">Vi er en tømrer- og murerbedrift på Heimdal i Trondheim, etablert i 2012.</p>
<p>Vi er tre ansatte som har jobbet sammen i over ti år. Godt samarbeid og yrkesstolthet betyr mye for oss, og det skal synes på arbeidet.</p>
<p>Vi jobber for både privatpersoner og større entreprenører. På rør og elektro bruker vi faste samarbeidspartnere, så vi kan ta totalansvaret til avtalt pris og avtalt tid.</p></div>{par(r, "varebil", "stalbjelke")}</div></section>
<section class="seksjon lys"><div class="ramme smal"><h2>Kort om Heimdal Bygg</h2><dl class="fakta">{"".join(f"<div><dt>{a}</dt><dd>{c}</dd></div>" for a, c in FAKTA)}</dl></div></section>
<section class="seksjon"><div class="ramme"><h2>Trygghet i jobben</h2><dl class="liste">{"".join(f"<div><dt>{a}</dt><dd>{c}</dd></div>" for a, c in KVAL)}</dl></div></section>
{omtaler().replace('class="seksjon"', 'class="seksjon seksjon--tett"')}
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Samarbeids&shy;partnere</h2>{partnere(r)}</div></section>{cta(r)}''', ld(smuler(ledd)))


def kontakt():
    r, ledd = "../", [("Kontakt", "kontakt/")]
    skriv("kontakt/", "Kontakt Heimdal Bygg | Få tilbud på oppussing i Trondheim",
          "Send en forespørsel til Heimdal Bygg, gjerne med bilder og omtrentlig budsjett. Industriveien 39c, 7080 Heimdal.", f'''{brod(r, ledd)}
<section class="sidetopp"><div class="ramme delt delt--topp"><div><h1>Send en forespørsel</h1><p class="stor">Fortell hva du vil ha gjort, så tar vi kontakt. Tilbudet er uforpliktende.</p>
<form class="skjema" action="{r}api/kontakt" method="post" enctype="multipart/form-data">
<label>Navn<input name="navn" autocomplete="name" maxlength="100" required></label>
<label>Telefon<input name="telefon" type="tel" autocomplete="tel" maxlength="30" pattern="[+0-9 ]{{8,}}" title="Skriv telefonnummeret med minst åtte siffer" required></label>
<label>E-post (valgfritt)<input name="epost" type="email" autocomplete="email" maxlength="120"></label>
<label>Hva vil du ha gjort?<textarea name="jobb" rows="5" maxlength="4000" aria-describedby="jobbhjelp" required></textarea></label><small id="jobbhjelp">Skriv gjerne hvor det er og omtrent hvor stort det er.</small>
<label>Bilder (valgfritt)<input name="bilder" type="file" accept="image/jpeg,image/png,image/webp" multiple aria-describedby="bildehjelp"></label><small id="bildehjelp">Opptil fem bilder av hvordan det ser ut i dag.</small>
<fieldset class="skjema__valgfritt"><legend>Valgfritt, men hjelper oss å svare raskere</legend>
<label>Type jobb<select name="type"><option value="">Velg</option>{"".join(f"<option>{v}</option>" for v in TYPER)}</select></label>
<label>Omtrentlig budsjett<select name="budsjett"><option value="">Velg</option>{"".join(f"<option>{v}</option>" for v in BUDSJETT)}</select></label>
<label>Ønsket oppstart<select name="oppstart"><option value="">Velg</option>{"".join(f"<option>{v}</option>" for v in OPPSTART)}</select></label></fieldset>
<label class="skjema__felle" aria-hidden="true">Nettsted<input name="nettsted" tabindex="-1" autocomplete="off"></label>
<button class="knapp knapp--bla">Send forespørsel</button>
<p class="skjema__svar" role="status"></p>
<small>Heimdal Bygg bruker opplysningene til å svare på forespørselen din.</small></form></div>
<div class="tekst"><h2>Slik går det videre</h2><ul><li>Vi leser alle forespørslene</li><li>Vi tar kontakt hvis jobben passer for oss</li><li>Du får et uforpliktende tilbud</li></ul></div></div></section>
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Industriveien&nbsp;39c, Heimdal</h2><iframe class="kart" src="https://www.google.com/maps?q=Industriveien+39c%2C+7080+Heimdal&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="Heimdal Bygg på kart"></iframe>
<details class="andre"><summary>Andre måter å kontakte oss{ikon("ned")}</summary><p>E-post: <a href="{EPOST}">stavelie@heimdalbygg.no</a><br>Telefon: <a href="tel:+4792431505">924&nbsp;31&nbsp;505</a> (Eirik)</p></details></div></section>''', ld(smuler(ledd)))


forside()
for t in TJENESTER:
    tjeneste(t)
prosjektoversikt()
for i, p in enumerate(PROSJEKTER):
    prosjekt(i, p)
om_oss()
kontakt()
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>{BASE}{s}</loc><lastmod>{IDAG}</lastmod></url>\n" for s in sider) + "</urlset>\n", encoding="utf-8", newline="\n")
print(len(sider), "sider")

# llms.txt: kort og korrekt oversikt for AI-tjenester
(ROOT / "llms.txt").write_text("# Heimdal Bygg AS\n\n> " + OM + "\n\n## Fakta\n" + "".join(f"- {a}: {c}\n" for a, c in FAKTA)
    + "\n## Kontakt\n- Eirik Stavelie: 924 31 505\n- E-post: stavelie@heimdalbygg.no\n- Kontaktside: " + BASE + "kontakt/\n"
    + "\n## Tjenester\n" + "".join(f"- [{t['name']}]({BASE}{t['slug']}/): {t['card']}\n" for t in TJENESTER)
    + "\n## Prosjekter\n" + "".join(f"- [{p['name']}]({BASE}prosjekter/{p['slug']}/): {p['lead']}\n" for p in PROSJEKTER)
    + "\n## Spørsmål og svar\n" + "".join(f"\n### {q}\n{re.sub('<[^>]+>', '', a)}\n" for q, a in {**dict(FAQ), **{q: a for t in TJENESTER for q, a in t["faq"]}}.items()), encoding="utf-8", newline="\n")

# 404-siden vises på alle ukjente adresser, så den må bruke lenker fra roten
skriv("404/", "Fant ikke siden | Heimdal Bygg", "Siden finnes ikke. Gå til forsiden, prosjektene eller kontaktsiden til Heimdal Bygg.",
      '<section class="sidetopp"><div class="ramme"><h1>Vi fant ikke siden</h1><p class="stor">Den kan ha fått ny adresse.</p><div class="knapper"><a class="knapp knapp--bla" href="../">Til forsiden</a></div></div></section>' + cta("../"))
side = (ROOT / "404/index.html").read_text(encoding="utf-8").replace("../", "/").replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex"')
side = re.sub(r'<link rel="canonical"[^>]*>\n|<script type="application/ld\+json">.*?</script>\n', "", side)
(ROOT / "404.html").write_text(side, encoding="utf-8", newline="\n")
(ROOT / "404/index.html").unlink()
(ROOT / "404").rmdir()
