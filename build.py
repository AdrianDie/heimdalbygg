"""Bygger hele nettsiden fra innhold.py.  Kjør:  python build.py"""
import json
import re
import struct
from datetime import date
from html import escape
from pathlib import Path

from innhold import FLERE, FOTO, PARTNERE, PROSJEKTER, TJENESTER

ROOT = Path(__file__).parent
BASE = "https://www.heimdalbygg.no/"
PRO = {p["slug"]: p for p in PROSJEKTER}
KVAL = [
    ("Godkjent våtromsbedrift", "Vi bygger bad etter Byggebransjens våtromsnorm (BVN)."),
    ("Sentralt godkjent foretak", "Vi har sentral godkjenning for ansvarsrett i byggesaker."),
    ("Godkjent lærebedrift", "Vi er godkjent for å ta inn lærlinger."),
    ("Registrert i Boligmappa", "Vi laster opp dokumentasjon av arbeidet og produktene vi har brukt."),
]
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


def linje(navn, under=""):
    return f'<span class="teaser__linje"><span><strong>{navn}</strong>{f"<small>{under}</small>" if under else ""}</span><span class="pil">{ikon("pil")}</span></span>'


def prosjektkort(r, slugs, cls="teasere teasere--rolig"):
    sizes = "(max-width: 699px) 76vw, 30vw" if "sveip" in cls else "(max-width: 699px) 45vw, 23vw"
    return f'<div class="{cls}">' + "".join(
        f'<a class="teaser" href="{r}prosjekter/{p["slug"]}/"><span class="teaser__foto">{img(r, p["kort"], sizes, alt="")}</span>{linje(p["name"], p["sted"])}</a>'
        for p in (PRO[s] for s in slugs)) + "</div>"


def prosjektrad(r, slugs, tittel="Prosjekter"):
    return (f'<section class="seksjon natt"><div class="ramme"><div class="rad"><h2>{tittel}</h2>'
            f'<a class="mer" href="{r}prosjekter/">Se alle<span class="pil">{ikon("pil")}</span></a></div>{prosjektkort(r, slugs, "sveip")}</div></section>')


TFOTO = {"bad-og-vatrom": "bad-terrazzo", "tilbygg-og-pabygg": "inngang-trapp", "vinduer-og-dorer": "tak-inngang", "oppussing": "gang-garderobe"}


def tjenestekort(r, skip=None):
    return f'<div class="{"sveip" if skip else "teasere teasere--vokser"}">' + "".join(
        f'<a class="teaser" href="{r}{t["slug"]}/"><span class="teaser__foto">{img(r, TFOTO[t["slug"]], "(max-width: 700px) 90vw, (max-width: 1000px) 45vw, 30vw", alt="")}</span>{linje(t["name"], t["card"] if not skip else "")}</a>'
        for t in TJENESTER if t["slug"] != skip) + "</div>"


def partnere(r):
    return '<ul class="partnere">' + "".join(
        "<li>" + (f'<img src="{r}assets/partnere/{f}" alt="{escape(n)}" width="{w}" height="{h}" loading="lazy">' if f else f"<strong>{escape(n)}</strong>")
        + f"<span>{fag}</span></li>" for f, n, fag, w, h in PARTNERE) + "</ul>"


def kval():
    rader = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in KVAL)
    return f'<section class="seksjon lys"><div class="ramme"><h2>Godkjenninger</h2><dl class="liste">{rader}</dl></div></section>'


def folk():
    def rad(lenke, ik, stor, liten):
        return f'<a href="{lenke}"><span class="pil">{ikon(ik)}</span><span><strong>{stor}</strong><small>{liten}</small></span></a>'
    return ('<div class="folk">' + rad("tel:+4741449843", "tlf", "414 49 843", "Håkon Stavelie") + rad("tel:+4792431505", "tlf", "924 31 505", "Eirik Stavelie")
            + rad("mailto:stavelie@heimdalbygg.no", "post", "stavelie@heimdalbygg.no", "Legg gjerne ved bilder") + "</div>")


def cta(tittel="Vil du ha et tilbud?"):
    return f'''<section class="cta"><div class="ramme"><div><h2>{tittel}</h2>
<p class="stor">Ring en av oss eller send en e-post, og fortell kort hva du vil ha gjort. Tilbudet er uforpliktende.</p></div>{folk()}</div></section>'''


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
    "description": "Tømrer- og murerbedrift i Trondheim. Oppussing av bad og våtrom, tilbygg og påbygg, vinduer og dører, murerarbeid og totalentreprise. BVN-godkjent våtromsbedrift og sentralt godkjent foretak.",
    "telephone": "+4741449843", "email": "stavelie@heimdalbygg.no", "foundingDate": "2012-11-07", "taxID": "999136001",
    "address": {"@type": "PostalAddress", "streetAddress": "Industriveien 39c", "postalCode": "7080", "addressLocality": "Heimdal", "addressRegion": "Trøndelag", "addressCountry": "NO"},
    "areaServed": {"@type": "City", "name": "Trondheim"},
    "contactPoint": [{"@type": "ContactPoint", "name": n, "telephone": t, "contactType": "customer service", "areaServed": "NO", "availableLanguage": "Norwegian"}
                     for n, t in (("Håkon Stavelie", "+4741449843"), ("Eirik Stavelie", "+4792431505"))],
    "sameAs": ["https://www.facebook.com/Heimdalbygg/", "https://www.instagram.com/heimdalbygg/"],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Tjenester", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t["name"], "url": BASE + t["slug"] + "/"}} for t in TJENESTER]},
}

sider = []


def skriv(sti, title, desc, body, data=""):
    r = "../" * sti.count("/")
    hjem = r or "./"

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
<meta name="theme-color" content="#0b4f9e">
<link rel="icon" type="image/png" href="{r}assets/favicon.png">
<link rel="apple-touch-icon" href="{r}assets/favicon.png">
<link rel="canonical" href="{BASE}{sti}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}{sti}">
<meta property="og:image" content="{BASE}assets/og.jpg">
<meta property="og:locale" content="nb_NO">
<meta property="og:site_name" content="Heimdal Bygg AS">
{data}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600&amp;display=swap">
<link rel="stylesheet" href="{r}style.css">
</head>
<body>
<a class="hopp" href="#innhold">Hopp til innholdet</a>
<header class="hode"><div class="ramme">
<a class="hode__logo" href="{hjem}"><img src="{r}assets/logo-bla.png" width="400" height="406" alt="Heimdal Bygg, til forsiden"></a>
<a class="merke" href="{hjem}" aria-label="Heimdal Bygg, til forsiden"><span><img src="{r}assets/merke-bla.png" width="399" height="332" alt=""><img src="{r}assets/merke-hvit.png" width="399" height="332" alt=""></span>Heimdal Bygg</a>
<nav class="hode__nav" aria-label="Hovedmeny"><div class="ned{" ned--her" if sti[:-1] in TFOTO else ""}"><button type="button" aria-expanded="false" aria-controls="tjenestemeny">Tjenester{ikon("ned")}</button><div class="ned__flate" id="tjenestemeny">{sub}</div></div>{meny}</nav>
<a class="knapp knapp--bla hode__cta" href="{r}kontakt/">Få et tilbud</a>
<a class="ring" href="tel:+4741449843" aria-label="Ring Heimdal Bygg på 414 49 843">{ikon("tlf")}</a>
<button type="button" class="menyknapp" aria-expanded="false" aria-controls="mobilmeny" aria-label="Meny"><i></i></button>
</div>
<nav class="mobilmeny" id="mobilmeny" aria-label="Mobilmeny" inert><div class="mobilmeny__lenker"><button type="button" aria-expanded="false" aria-controls="mobiltjenester">Tjenester{ikon("ned")}</button><div class="mobilmeny__sub" id="mobiltjenester" inert><div>{sub}</div></div>{meny}</div>
<div class="mobilmeny__bunn"><a class="knapp knapp--lys" href="{r}kontakt/">Få et tilbud{ikon("pil")}</a><a href="tel:+4741449843">{ikon("tlf")}414 49 843</a></div></nav>
</header>
<main id="innhold">
{body}
</main>
<footer class="fot"><div class="ramme">
<div class="fot__lenker"><div><img src="{r}assets/logo-hvit.png" width="400" height="406" alt="Heimdal Bygg" loading="lazy"><p>Industriveien 39c<br>7080 Heimdal</p></div>
<div><h3>Tjenester</h3>{sub}</div><div><h3>Heimdal Bygg</h3>{meny}</div>
<div><h3>Følg oss</h3><a href="https://www.facebook.com/Heimdalbygg/" target="_blank" rel="noopener">Facebook</a><a href="https://www.instagram.com/heimdalbygg/" target="_blank" rel="noopener">Instagram</a></div></div>
<div class="fot__bunn"><p>&copy; 2026 Heimdal Bygg AS. Org.nr. 999 136 001</p><p>Nettside levert av <a href="https://dmarketing.no" target="_blank" rel="noopener">Dietrichs Marketing</a></p></div>
</div></footer>
<dialog class="lysboks" aria-label="Bilde"><button type="button" data-lukk aria-label="Lukk">{ikon("lukk")}</button><button type="button" data-steg="-1" aria-label="Forrige bilde">{ikon("forrige")}</button><img alt=""><button type="button" data-steg="1" aria-label="Neste bilde">{ikon("neste")}</button></dialog>
<script src="{r}app.js"></script>
</body>
</html>
'''
    ut = ROOT / sti / "index.html"
    ut.parent.mkdir(parents=True, exist_ok=True)
    ut.write_text(html, encoding="utf-8", newline="\n")
    sider.append(sti)


def forside():
    skriv("", "Heimdal Bygg AS | Tømrer og oppussing i Trondheim",
          "Heimdal Bygg pusser opp bad, kjøkken og hele boliger i Trondheim. Tømrer- og murerarbeid, tilbygg, vinduer og dører. Godkjent våtromsbedrift, etablert 2012.",
          f'''{helt("", "trapp-led", "Tømrer og oppussing i&nbsp;Trondheim", "Tre håndverkere som har jobbet sammen i over ti år. Vi tar bad, kjøkken, hele boliger, tilbygg og tak.", '<a class="knapp knapp--lys" href="kontakt/">Få et tilbud' + ikon("pil") + '</a><a class="knapp knapp--stille" href="prosjekter/">Se prosjekter</a>', side=False)}
<section class="seksjon" id="tjenester"><div class="ramme"><div class="apning"><h2>Hva skal du ha gjort?</h2><p>Vi gjør tømrer- og murerarbeidet selv, for både privatpersoner og entreprenører.</p></div>{tjenestekort("")}</div></section>
{prosjektrad("", ["bad-pa-byasen", "rehabilitert-gavl", "bad-i-eldre-bolig"])}
<section class="seksjon lys"><div class="ramme delt"><div class="tekst"><h2>Fra vannlekkasje til ny kjeller</h2><p class="stor">Etter en vannlekkasje måtte denne kjelleren bygges opp igjen. Vi avrettet gulvene, la ny laminat og monterte lister og terskler.</p><p><a class="knapp knapp--bla" href="prosjekter/kjeller-etter-vannlekkasje/" style="color:#fff">Se hele prosjektet</a></p></div>
{foretter("", [("kjeller-for-1", "kjeller-etter-1")]).replace('class="foretter"', 'class="foretter foretter--en"')}</div></section>
<section class="seksjon"><div class="ramme"><div class="apning"><h2>Én kontaktperson for hele jobben</h2><p>Vi koordinerer rørlegger, elektriker og de andre fagene, så du får ett tilbud og én å ringe til.</p></div>
<h3>Samarbeidspartnere</h3>{partnere("")}</div></section>
{kval()}
{cta()}''', ld(BEDRIFT))


def tjeneste(t):
    r, sti = "../", t["slug"] + "/"
    ledd = [(t["name"], sti)]
    intro = "".join(f"<p>{x}</p>" for x in t["intro"])
    liste = "".join(f"<li>{x}</li>" for x in t["list"])
    outro = f"<p>{t['outro']}</p>" if t["outro"] else ""
    steg = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["steg"])
    galleri = f'<section class="seksjon"><div class="ramme"><h2>Bilder fra jobber</h2>{bilder(r, t["galleri"])}</div></section>' if t["galleri"] else ""
    faq = "".join(f'<details><summary>{q}{ikon("ned")}</summary><p>{a}</p></details>' for q, a in t["faq"])
    skriv(sti, t["title"], t["description"], f'''{helt(r, t["hero"], t["h1"], t["lead"], '<a class="knapp knapp--lys" href="../kontakt/">Få et tilbud' + ikon("pil") + '</a>')}
{brod(r, ledd)}
<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h2>{t["intro_h2"]}</h2>{intro}<h3>{t["list_h3"]}</h3><ul>{liste}</ul>{outro}</div>{par(r, *t["par"])}</div></section>
<section class="seksjon lys"><div class="ramme"><h2>Slik foregår jobben</h2><ol class="steg">{steg}</ol></div></section>
{galleri}
{prosjektrad(r, t["prosjekter"])}
<section class="seksjon"><div class="ramme smal"><h2>Spørsmål og svar</h2><div class="faq">{faq}</div></div></section>
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Andre tjenester</h2>{tjenestekort(r, t["slug"])}</div></section>
{cta()}''',
          ld({"@type": "Service", "name": t["name"], "serviceType": t["name"], "description": t["description"], "url": BASE + sti, "areaServed": {"@type": "City", "name": "Trondheim"},
              "provider": {"@type": "GeneralContractor", "@id": BASE + "#bedrift", "name": "Heimdal Bygg AS", "telephone": "+4741449843", "url": BASE}},
             smuler(ledd),
             {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in t["faq"]]}))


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
    if p.get("partnere"):
        deler += f'<section class="seksjon seksjon--tett"><div class="ramme"><p class="laget">I samarbeid med {p["partnere"]}.</p></div></section>'
    if p.get("video"):
        topp = f'''<section class="sidetopp"><div class="ramme delt"><div><h1>{p["name"]}</h1><p class="stor">{p["lead"]}</p></div>
<video class="film" controls muted playsinline preload="none" poster="{r}assets/foto/{p["kort"]}.webp" width="720" height="1280" aria-label="Video av badet fra før til etter"><source src="{r}assets/{p["video"]}" type="video/mp4"></video></div></section>'''
    elif p.get("ved_siden"):
        punkt = "".join(f"<li>{escape(x)}</li>" for x in p["liste"])
        topp = f'<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h1>{p["name"]}</h1><p class="stor">{p["lead"]}</p><h3>Dette ble gjort</h3><ul>{punkt}</ul></div>{img(r, p["ved_siden"], "(max-width: 900px) 90vw, 45vw", lazy=False)}</div></section>'
    else:
        foto = img(r, p["hero"], "90vw", lazy=False, cls="foto-bred") if p["hero"] else ""
        topp = f'<section class="sidetopp{"" if foto else " sidetopp--kort"}"><div class="ramme"><div class="apning apning--side"><h1>{p["name"]}</h1><p>{p["lead"]}</p></div>{foto}</div></section>'
    andre = [PROSJEKTER[(i + k) % len(PROSJEKTER)]["slug"] for k in (1, 2, 3)]
    skriv(sti, p["title"], f'{p["lead"]} Se bilder fra prosjektet, utført av Heimdal Bygg.',
          f'{brod(r, ledd)}{topp}{deler}{prosjektrad(r, andre, "Flere prosjekter")}{cta("Planlegger du noe lignende?")}', ld(smuler(ledd)))


def prosjektoversikt():
    r, ledd = "../", [("Prosjekter", "prosjekter/")]
    skriv("prosjekter/", "Prosjekter: bad, tak og oppussing i Trondheim | Heimdal Bygg",
          "Se prosjekter fra Heimdal Bygg: nye bad, kjøkken, kjeller, tak og ombygging, med bilder fra før, underveis og etter.", f'''{brod(r, ledd)}
<section class="sidetopp"><div class="ramme"><div class="apning apning--side"><h1>Prosjekter</h1><p>Et utvalg av jobbene våre. Der vi har bilder underveis, ser du også hva som ligger bak flisene.</p></div>
{prosjektkort(r, [p["slug"] for p in PROSJEKTER])}</div></section>
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Flere jobber vi har gjort</h2>{bilder(r, FLERE)}</div></section>{cta()}''', ld(smuler(ledd)))


def om_oss():
    r, ledd = "../", [("Om oss", "om-oss/")]
    skriv("om-oss/", "Om Heimdal Bygg | Tømrer- og murerbedrift på Heimdal",
          "Heimdal Bygg er en tømrer- og murerbedrift på Heimdal i Trondheim, etablert i 2012. Tre håndverkere som har jobbet sammen i over ti år.", f'''{brod(r, ledd)}
<section class="sidetopp"><div class="ramme delt"><div class="tekst"><h1>Om Heimdal Bygg</h1>
<p class="stor">Vi er en tømrer- og murerbedrift på Heimdal i Trondheim, etablert i 2012.</p>
<p>Vi er tre ansatte som har jobbet sammen i over ti år. Godt samarbeid og yrkesstolthet betyr mye for oss, og det skal synes på arbeidet.</p>
<p>Vi jobber for både privatpersoner og større entreprenører. På rør og elektro bruker vi faste samarbeidspartnere, så vi kan ta totalansvaret til avtalt pris og avtalt tid.</p></div>{par(r, "varebil", "stalbjelke")}</div></section>
{kval()}
<section class="seksjon"><div class="ramme"><h2>Samarbeids&shy;partnere</h2>{partnere(r)}</div></section>{cta()}''', ld(smuler(ledd)))


def kontakt():
    r, ledd = "../", [("Kontakt", "kontakt/")]
    skriv("kontakt/", "Kontakt Heimdal Bygg | Få tilbud på oppussing i Trondheim",
          "Ring Håkon på 414 49 843 eller Eirik på 924 31 505, eller send e-post til stavelie@heimdalbygg.no. Heimdal Bygg, Industriveien 39c, 7080 Heimdal.", f'''{brod(r, ledd)}
<section class="sidetopp"><div class="ramme delt delt--topp"><div><h1>Kontakt oss</h1><p class="stor">Ring en av oss, eller send en e-post med noen bilder og litt om hva du vil ha gjort.</p>
{folk()}</div>
<div class="tekst"><h2>Greit å ha klart</h2><ul><li>Hva som skal gjøres, og i hvilke rom</li><li>Omtrent hvor stort det er</li><li>Når du ønsker at jobben skal starte</li><li>Noen bilder av hvordan det ser ut i dag</li></ul></div></div></section>
<section class="seksjon seksjon--tett"><div class="ramme"><h2>Industriveien&nbsp;39c, Heimdal</h2><iframe class="kart" src="https://www.google.com/maps?q=Industriveien+39c%2C+7080+Heimdal&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="Heimdal Bygg på kart"></iframe></div></section>''', ld(smuler(ledd)))


forside()
for t in TJENESTER:
    tjeneste(t)
prosjektoversikt()
for i, p in enumerate(PROSJEKTER):
    prosjekt(i, p)
om_oss()
kontakt()
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>{BASE}{s}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n" for s in sider) + "</urlset>\n", encoding="utf-8", newline="\n")
print(len(sider), "sider")
