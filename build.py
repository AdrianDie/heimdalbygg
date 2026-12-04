"""Genererer tjenestesidene (bad-og-vatrom/, tilbygg-og-pabygg/, vinduer-og-dorer/, oppussing/)
og sitemap.xml. Forsiden (index.html) redigeres for hånd.

Kjør:  python build.py
"""
import json
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://www.heimdalbygg.no/"

CHECK = '<svg viewBox="0 0 24 24"><path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5L12 1zm-1 16l-4-4 1.41-1.41L11 14.17l6.59-6.59L19 9l-8 8z" fill="currentColor"/></svg>'

FAKTA = [
    ("BVN-godkjent", "våtromsbedrift"),
    ("Sentralt godkjent", "foretak"),
    ("Faste partnere", "på VVS og elektro"),
    ("Etablert 2012", "Industriveien 39c, Heimdal"),
]

PAGES = [
    {
        "slug": "bad-og-vatrom",
        "card": "Komplett oppussing av bad som BVN-godkjent våtromsbedrift, med faste partnere på rør og elektro.",
        "name": "Bad og våtrom",
        "title": "Oppussing av bad i Trondheim | BVN-godkjent | Heimdal Bygg",
        "description": "Heimdal Bygg pusser opp bad og våtrom i Trondheim. BVN-godkjent våtromsbedrift med faste partnere på rør og elektro. Ett tilbud og én kontaktperson.",
        "h1": "Oppussing av bad<br><span class=\"accent\">i Trondheim</span>",
        "lead": "Vi er BVN-godkjent våtromsbedrift og tar hele jobben: riving, membran, flis, innredning og koordinering av rørlegger og elektriker. Du får ett tilbud og én kontaktperson.",
        "hero": ("prosjekt-4.jpg", "Bad med frittstående badekar og rundt baklyst speil", "50% 60%"),
        "intro_h2": "Totalansvar for badet ditt",
        "intro": [
            "Badet er rommet i boligen der feil blir dyrest. Fukt som slipper forbi tettesjiktet, oppdages ofte først når skaden har skjedd. Derfor bygger vi alle våtrom etter Byggebransjens våtromsnorm (BVN), og vi er godkjent våtromsbedrift.",
            "Med faste samarbeidspartnere innen VVS og elektro tar vi totalansvaret for hele badet, fra riving til ferdig rom. Du slipper å koordinere flere håndverkere selv.",
        ],
        "list_h3": "Dette gjør vi på badet",
        "list": [
            "Riving og klargjøring av gammelt bad",
            "Membran og tettesjikt etter BVN",
            "Flislegging av gulv og vegger",
            "Montering av innredning, dusjvegger og speil",
            "Rør og elektro gjennom faste samarbeidspartnere",
        ],
        "outro": "Vi er registrert i Boligmappa, der dokumentasjon av arbeidet kan lagres på boligen.",
        "steg": [
            ("Samtale og tilbud", "Vi går gjennom ønskene dine og gir et uforpliktende tilbud."),
            ("Riving og forarbeid", "Det gamle badet rives, og gulv og vegger klargjøres."),
            ("Membran og flis", "Tettesjiktet bygges etter BVN før flisene legges."),
            ("Ferdig bad", "Innredningen monteres, og rør og elektro kobles opp av våre faste partnere. Til avtalt pris og avtalt tid."),
        ],
        "galleri": [
            ("bad-speil.jpg", "Moderne bad med runde LED-speil og dobbel vask"),
            ("bad.jpg", "Bad med baklyst speil og tresprinkel-dobbeltservant"),
            ("prosjekt-1.jpg", "Bad med walk-in dusj, takdusj og innredning i lys eik"),
            ("prosjekt-3.jpg", "Bad med innfelt dusjhjørne og rundt LED-speil"),
            ("prosjekt-10.jpg", "Frittstående badekar under skråtak"),
            ("prosjekt-19.jpg", "Innredet dusjhjørne med trebenk og nisje med lys"),
            ("prosjekt-9.jpg", "Dusjhjørne i steinlook flis med svart armatur"),
            ("prosjekt-21.jpg", "Membranarbeid med rørgjennomføringer i bad"),
        ],
        "faq": [
            ("Hva betyr det at dere er BVN-godkjent?",
             "BVN står for Byggebransjens våtromsnorm, bransjens regler for hvordan våtrom skal bygges for å unngå fuktskader. Som godkjent våtromsbedrift bygger vi bad etter disse reglene."),
            ("Ordner dere rørlegger og elektriker?",
             "Ja. Vi har faste samarbeidspartnere innen VVS og elektro og koordinerer dem for deg, så du har én kontaktperson gjennom hele jobben."),
            ("Hva koster det å pusse opp et bad?",
             "Det avhenger av størrelsen på badet, valg av flis og innredning og hvor mye som må gjøres med rør og elektro. Ta kontakt, så gir vi deg et uforpliktende tilbud på akkurat ditt bad."),
            ("Hvor holder dere til?",
             "Vi holder til i Industriveien 39c på Heimdal og tar oppdrag i Trondheim og omegn."),
        ],
    },
    {
        "slug": "tilbygg-og-pabygg",
        "card": "Tilbygg, påbygg, garasjer og nye boliger, fra grunnmur til tak.",
        "name": "Tilbygg og påbygg",
        "title": "Tilbygg og påbygg i Trondheim | Tømrer | Heimdal Bygg",
        "description": "Trenger du mer plass? Heimdal Bygg bygger tilbygg, påbygg, garasjer og nye boliger i Trondheim, fra grunnmur til tak. Sentralt godkjent foretak.",
        "h1": "Tilbygg og påbygg<br><span class=\"accent\">i Trondheim</span>",
        "lead": "Trenger du mer plass? Vi bygger tilbygg, påbygg, garasjer og nye boliger, fra grunnmur til tak. Med faste partnere på VVS og elektro tar vi totalansvaret.",
        "hero": ("prosjekt-18.jpg", "Tilbygg med nytt glasstak over stue", "50% 35%"),
        "intro_h2": "Fra grunnmur til tak",
        "intro": [
            "Heimdal Bygg er sentralt godkjent foretak og har holdt til på Heimdal siden 2012. Vi tar på oss alt fra mindre tilbygg til nye boliger, og vi koordinerer de andre fagene gjennom vårt faste nettverk av samarbeidspartnere.",
            "Vi er tre håndverkere som har jobbet sammen i over ti år. Det betyr kort vei fra planlegging til ferdig bygg, og at du vet hvem som står på byggeplassen.",
        ],
        "list_h3": "Dette kan vi hjelpe med",
        "list": [
            "Tilbygg og påbygg på eksisterende bolig",
            "Nye boliger og garasjer",
            "Tak, undertak og fasade",
            "Bærende konstruksjoner, også med stålbjelker",
            "Glasstak og større lysinnslipp",
            "Koordinering av VVS og elektro",
        ],
        "outro": "",
        "steg": [
            ("Samtale og tilbud", "Vi går gjennom prosjektet og ønskene dine og gir et uforpliktende tilbud."),
            ("Planlegging", "Vi avklarer løsninger, materialer og fremdrift før vi starter."),
            ("Bygging", "Vi bygger, og koordinerer rørlegger og elektriker underveis."),
            ("Overlevering", "Du får et ferdig bygg, til avtalt pris og avtalt tid."),
        ],
        "galleri": [
            ("prosjekt-11.jpg", "Løft av stålbjelke med kran på byggeplass"),
            ("prosjekt-13.jpg", "Nytt undertak med lekter klargjort for takstein"),
            ("prosjekt-14.jpg", "Tetting rundt pipe på nytt undertak"),
            ("prosjekt-15.jpg", "Ferdig fasade og pipe på enebolig"),
        ],
        "faq": [
            ("Må jeg søke kommunen om tilbygg?",
             "Mange tilbygg og påbygg er søknadspliktige, mens noen mindre tiltak kan være unntatt. Reglene finner du hos Trondheim kommune. Ta kontakt, så ser vi på prosjektet ditt sammen med deg."),
            ("Ordner dere rørlegger og elektriker?",
             "Ja. Vi har faste samarbeidspartnere innen VVS og elektro og koordinerer dem for deg, så du har én kontaktperson gjennom hele prosjektet."),
            ("Hva koster et tilbygg?",
             "Det avhenger av størrelse, grunnforhold, materialvalg og hvor mye av de andre fagene som skal inn. Ta kontakt, så gir vi deg et uforpliktende tilbud."),
            ("Hvor holder dere til?",
             "Vi holder til i Industriveien 39c på Heimdal og tar oppdrag i Trondheim og omegn."),
        ],
    },
    {
        "slug": "vinduer-og-dorer",
        "card": "Utskifting og montering av vinduer og dører. Bedre isolasjon, lavere strømregning.",
        "name": "Vinduer og dører",
        "title": "Bytte vinduer og dører i Trondheim | Heimdal Bygg",
        "description": "Heimdal Bygg skifter og monterer vinduer og dører i Trondheim. Riktig montering gir bedre isolasjon, mindre trekk og lavere strømregning.",
        "h1": "Vinduer og dører<br><span class=\"accent\">i Trondheim</span>",
        "lead": "Vi skifter og monterer vinduer og dører. Riktig montert gir nye vinduer bedre isolasjon, mindre trekk og lavere strømregning.",
        "hero": ("prosjekt-15.jpg", "Ferdig fasade og pipe på enebolig", "50% 70%"),
        "intro_h2": "Riktig montering er halve jobben",
        "intro": [
            "Et nytt vindu blir aldri bedre enn monteringen. Tetting mot vind og vann, isolering rundt karmen og nøyaktig innkledning avgjør om vinduet holder tett i mange år.",
            "Dette er tømrerarbeid vi har gjort siden 2012. Vi tar både enkeltvinduer og utskifting av alle vinduene i boligen, og vi monterer ytterdører, terrassedører og innvendige dører.",
        ],
        "list_h3": "Dette kan vi hjelpe med",
        "list": [
            "Utskifting av gamle vinduer",
            "Ny ytterdør og terrassedør",
            "Innvendige dører og karmer",
            "Tetting, isolering og innkledning rundt nye vinduer og dører",
        ],
        "outro": "",
        "steg": [
            ("Samtale og tilbud", "Vi går gjennom hvilke vinduer og dører som skal byttes, og gir et uforpliktende tilbud."),
            ("Bestilling", "Vinduer og dører bestilles etter riktige mål."),
            ("Montering", "Gamle vinduer og dører tas ut, og de nye monteres, tettes og isoleres."),
            ("Innkledning", "Vi kler inn rundt, så jobben blir ferdig både ute og inne."),
        ],
        "galleri": [],
        "faq": [
            ("Lønner det seg å bytte vinduer?",
             "Gamle vinduer med dårlig isolasjon slipper ut mye varme. Nye vinduer gir som regel bedre isolasjon og mindre trekk, men hvor mye du sparer, avhenger av boligen. Vi hjelper deg å vurdere hva som lønner seg i ditt tilfelle."),
            ("Tar dere også innkledningen?",
             "Ja. Vi tetter, isolerer og kler inn rundt nye vinduer og dører, både ute og inne."),
            ("Hvor holder dere til?",
             "Vi holder til i Industriveien 39c på Heimdal og tar oppdrag i Trondheim og omegn."),
        ],
    },
    {
        "slug": "oppussing",
        "card": "Kjøkken, stue, soverom, gang og trapp, med én kontaktperson for alle fagene.",
        "name": "Oppussing",
        "title": "Oppussing i Trondheim | Kjøkken, stue og gang | Heimdal Bygg",
        "description": "Heimdal Bygg pusser opp kjøkken, stue, soverom, gang og trapp i Trondheim. Ett tilbud, én kontaktperson og faste partnere på VVS og elektro.",
        "h1": "Oppussing<br><span class=\"accent\">i Trondheim</span>",
        "lead": "Kjøkken, stue, soverom, gang eller trapp. Vi pusser opp hele eller deler av boligen og tar totalansvaret, med faste partnere på VVS og elektro.",
        "hero": ("prosjekt-2.jpg", "Gang med trapp i tre og innfelt LED-belysning i trinnene", "50% 55%"),
        "intro_h2": "Én kontaktperson for hele oppussingen",
        "intro": [
            "Oppussing involverer ofte flere fag: tømrer, murer, rørlegger og elektriker. Vi koordinerer alle sammen, så du slipper å følge opp flere håndverkere selv. Du får ett tilbud og én kontaktperson.",
            "Vi er tre håndverkere som har jobbet sammen i over ti år, og vi bruker de samme samarbeidspartnerne fra jobb til jobb.",
        ],
        "list_h3": "Dette kan vi hjelpe med",
        "list": [
            "Kjøkken: riving, nye vegger og klargjøring",
            "Stue og soverom: gulv, vegger og tak",
            "Gang og trapp",
            "Flislegging, pussing og murerarbeid",
            "Bad og våtrom, som BVN-godkjent våtromsbedrift",
        ],
        "outro": "Skal du pusse opp badet? Les mer om <a class=\"text-link\" href=\"../bad-og-vatrom/\">bad og våtrom</a>.",
        "steg": [
            ("Samtale og tilbud", "Vi går gjennom ønskene dine og gir et uforpliktende tilbud."),
            ("Planlegging", "Vi avklarer løsninger, materialer og rekkefølge på fagene."),
            ("Utførelse", "Vi gjør jobben og koordinerer rørlegger og elektriker underveis."),
            ("Ferdig", "Du får et ferdig rom, til avtalt pris og avtalt tid."),
        ],
        "galleri": [
            ("prosjekt-16.jpg", "Oppusset gang med synlig teglstein"),
            ("prosjekt-17.jpg", "Glassgulv med innsyn til rommet under"),
            ("prosjekt-18.jpg", "Stue med nytt glasstak"),
            ("bad-dusj.jpg", "Dusj med glassvegg og store fliser"),
        ],
        "faq": [
            ("Kan dere ta hele oppussingen?",
             "Ja. Vi gjør tømrer- og murerarbeidet selv og koordinerer rørlegger og elektriker gjennom våre faste samarbeidspartnere."),
            ("Hva koster oppussing?",
             "Det avhenger av hvor mye som skal gjøres og hvilke materialer du velger. Ta kontakt, så gir vi deg et uforpliktende tilbud."),
            ("Hvor holder dere til?",
             "Vi holder til i Industriveien 39c på Heimdal og tar oppdrag i Trondheim og omegn."),
        ],
    },
]

TEMPLATE = """<!DOCTYPE html>
<html lang="no">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#000000">
  <link rel="icon" type="image/png" href="../assets/favicon.png">
  <link rel="apple-touch-icon" href="../assets/favicon.png">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:locale" content="nb_NO">
  <meta property="og:site_name" content="Heimdal Bygg AS">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../style.css">
  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>

  <!-- Header -->
  <header class="header" id="header">
    <div class="container header__inner">
      <a href="../" class="header__logo" aria-label="Heimdal Bygg AS, til forsiden">
        <img src="../assets/logo-fb.jpg" alt="Heimdal Bygg AS" class="logo-img">
      </a>
      <nav class="header__nav" id="nav">
        <div class="nav-item">
          <a href="../#tjenester" class="nav-link nav-link--parent">Tjenester</a>
          <div class="nav-dropdown">
            <a href="../oppussing/" class="nav-dropdown__link">Oppussing</a>
            <a href="../bad-og-vatrom/" class="nav-dropdown__link">Bad og våtrom</a>
            <a href="../vinduer-og-dorer/" class="nav-dropdown__link">Vinduer og dører</a>
            <a href="../tilbygg-og-pabygg/" class="nav-dropdown__link">Tilbygg og påbygg</a>
          </div>
        </div>
        <a href="../#galleri" class="nav-link">Galleri</a>
        <a href="../#om-oss" class="nav-link">Om oss</a>
        <a href="../#kontakt" class="nav-link">Kontakt</a>
      </nav>
      <a href="../#kontakt" class="header__cta btn btn--primary">Ta kontakt</a>
      <button class="hamburger" id="hamburger" aria-label="Meny" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
    </div>
  </header>

  <!-- Mobile menu -->
  <div class="mobile-menu" id="mobileMenu">
    <nav class="mobile-menu__nav">
      <a href="../#tjenester" class="mobile-menu__link">Tjenester</a>
      <div class="mobile-menu__sub">
        <a href="../oppussing/" class="mobile-menu__sublink">Oppussing</a>
        <a href="../bad-og-vatrom/" class="mobile-menu__sublink">Bad og våtrom</a>
        <a href="../vinduer-og-dorer/" class="mobile-menu__sublink">Vinduer og dører</a>
        <a href="../tilbygg-og-pabygg/" class="mobile-menu__sublink">Tilbygg og påbygg</a>
      </div>
      <a href="../#galleri" class="mobile-menu__link">Galleri</a>
      <a href="../#om-oss" class="mobile-menu__link">Om oss</a>
      <a href="../#kontakt" class="mobile-menu__link">Kontakt</a>
      <a href="../#kontakt" class="btn btn--primary mobile-menu__cta">Ta kontakt</a>
    </nav>
  </div>

  <main>

    <!-- Hero -->
    <section class="hero hero--page">
      <img src="../assets/galleri/{hero_src}" alt="{hero_alt}" class="hero__bg" style="object-position: {hero_pos}" fetchpriority="high">
      <div class="hero__overlay"></div>
      <div class="hero__inner">
        <nav class="breadcrumb" aria-label="Brødsmulesti">
          <a href="../">Forside</a><span aria-hidden="true">/</span>{name}
        </nav>
        <h1 class="hero__title">{h1}</h1>
        <p class="hero__lead">{lead}</p>
        <div class="hero__actions">
          <a href="../#kontakt" class="btn btn--primary btn--lg">Få et uforpliktende tilbud</a>
          <a href="tel:41449843" class="btn btn--ghost btn--lg">Ring 414 49 843</a>
        </div>
      </div>
    </section>

    <!-- Intro -->
    <section class="tjeneste-intro">
      <div class="container tjeneste-intro__inner">
        <div class="prose">
          <h2>{intro_h2}</h2>
{intro}
          <h3>{list_h3}</h3>
          <ul>
{list}
          </ul>
{outro}
        </div>
        <aside class="fakta-boks">
          <h2>Hvorfor Heimdal Bygg?</h2>
          <ul>
{fakta}
          </ul>
          <a href="../#kontakt" class="btn btn--primary">Få et uforpliktende tilbud</a>
          <p class="fakta-boks__tel">Eller ring <a href="tel:41449843">414 49 843</a></p>
        </aside>
      </div>
    </section>

    <!-- Steg -->
    <section class="steg">
      <div class="container">
        <div class="section-header">
          <p class="section-label">Slik jobber vi</p>
          <h2 class="section-title">Fra første samtale til ferdig jobb</h2>
        </div>
        <div class="steg__grid">
{steg}
        </div>
      </div>
    </section>
{galleri}
    <!-- FAQ -->
    <section class="faq">
      <div class="container">
        <div class="section-header">
          <p class="section-label">Spørsmål og svar</p>
          <h2 class="section-title">Ofte stilte spørsmål</h2>
        </div>
        <div class="faq__list">
{faq}
        </div>
      </div>
    </section>

    <!-- Relaterte -->
    <section class="relaterte">
      <div class="container">
        <div class="section-header">
          <p class="section-label">Flere tjenester</p>
          <h2 class="section-title">Dette gjør vi også</h2>
        </div>
        <div class="tjenester__grid">
{relaterte}
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta-section">
      <div class="container cta-section__inner">
        <h2>Klar for å komme i gang?</h2>
        <p>
          Ring Håkon på <a href="tel:41449843">414&nbsp;49&nbsp;843</a> eller Eirik på
          <a href="tel:92431505">924&nbsp;31&nbsp;505</a>, eller send oss en e-post.
          Vi gir deg et uforpliktende tilbud.
        </p>
        <a href="../#kontakt" class="btn btn--primary btn--lg">Ta kontakt</a>
      </div>
    </section>

  </main>

  <!-- Footer -->
  <footer class="footer">
    <div class="container footer__inner">
      <div class="footer__brand">
        <span class="footer__logo-badge">
          <img src="../assets/logo-fb.jpg" alt="Heimdal Bygg AS" class="footer__logo">
        </span>
        <p>Kvalitetshåndverk i Trondheim siden 2012.</p>
      </div>
      <div class="footer__links footer__links--services">
        <a href="../bad-og-vatrom/">Bad og våtrom</a>
        <a href="../tilbygg-og-pabygg/">Tilbygg og påbygg</a>
        <a href="../vinduer-og-dorer/">Vinduer og dører</a>
        <a href="../oppussing/">Oppussing</a>
      </div>
      <div class="footer__links">
        <a href="../#tjenester">Tjenester</a>
        <a href="../#galleri">Galleri</a>
        <a href="../#om-oss">Om oss</a>
        <a href="../#kontakt">Kontakt</a>
      </div>
      <div class="footer__bottom">
        <p>&copy; 2026 Heimdal Bygg AS. Alle rettigheter reservert.</p>
        <p class="footer__credit">Nettside levert av <a href="https://dmarketing.no" target="_blank" rel="noopener">Dietrichs Marketing</a></p>
      </div>
    </div>
  </footer>
{lightbox}
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js"></script>
  <script src="../app.js"></script>
</body>
</html>
"""

GALLERI = """
    <!-- Galleri -->
    <section class="galleri galleri--side" id="galleri">
      <div class="container">
        <div class="section-header">
          <p class="section-label">Fra våre prosjekter</p>
          <h2 class="section-title">Utført av Heimdal Bygg</h2>
        </div>
        <div class="galleri__grid">
{items}
        </div>
      </div>
    </section>
"""

LIGHTBOX = """
  <!-- Lightbox -->
  <div class="lightbox" id="lightbox" aria-hidden="true">
    <button type="button" class="lightbox__close" id="lightboxClose" aria-label="Lukk">
      <svg viewBox="0 0 24 24" width="22" height="22"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
    <button type="button" class="lightbox__nav lightbox__nav--prev" id="lightboxPrev" aria-label="Forrige bilde">
      <svg viewBox="0 0 24 24" width="26" height="26"><path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
    <button type="button" class="lightbox__nav lightbox__nav--next" id="lightboxNext" aria-label="Neste bilde">
      <svg viewBox="0 0 24 24" width="26" height="26"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
    <div class="lightbox__stage" id="lightboxStage"></div>
  </div>
"""


def jsonld(page, url):
    data = [
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": page["name"],
            "serviceType": page["name"],
            "description": page["description"],
            "url": url,
            "areaServed": {"@type": "City", "name": "Trondheim"},
            "provider": {"@id": BASE + "#bedrift", "@type": "GeneralContractor",
                         "name": "Heimdal Bygg AS", "url": BASE, "telephone": "+4741449843"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Forside", "item": BASE},
                {"@type": "ListItem", "position": 2, "name": page["name"], "item": url},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in page["faq"]
            ],
        },
    ]
    text = json.dumps(data, ensure_ascii=False, indent=2)
    return "\n".join("  " + line for line in text.splitlines())


def render(page):
    url = BASE + page["slug"] + "/"
    hero_src, hero_alt, hero_pos = page["hero"]
    galleri = ""
    lightbox = ""
    if page["galleri"]:
        items = "\n".join(
            f"""          <figure class="galleri__item">
            <button type="button" class="galleri__trigger">
              <img src="../assets/galleri/{src}" alt="{escape(alt)}" loading="lazy">
            </button>
          </figure>"""
            for src, alt in page["galleri"]
        )
        galleri = GALLERI.format(items=items)
        lightbox = LIGHTBOX
    relaterte = "\n".join(
        f"""          <a class="tjeneste-card tjeneste-card--link" href="../{p['slug']}/">
            <h3>{p['name']}</h3>
            <p>{p['card']}</p>
            <span class="tjeneste-card__more">Les mer <span aria-hidden="true">&rarr;</span></span>
          </a>"""
        for p in PAGES if p is not page
    )
    return TEMPLATE.format(
        title=escape(page["title"]),
        description=escape(page["description"]),
        url=url,
        og_image=BASE + "assets/galleri/" + hero_src,
        jsonld=jsonld(page, url),
        name=page["name"],
        hero_src=hero_src,
        hero_alt=escape(hero_alt),
        hero_pos=hero_pos,
        h1=page["h1"],
        lead=page["lead"],
        intro_h2=page["intro_h2"],
        intro="\n".join(f"          <p>{t}</p>" for t in page["intro"]),
        list_h3=page["list_h3"],
        list="\n".join(f"            <li>{t}</li>" for t in page["list"]),
        outro=f"          <p>{page['outro']}</p>" if page["outro"] else "",
        fakta="\n".join(f"            <li>{CHECK}<span><strong>{a}</strong> {b}</span></li>" for a, b in FAKTA),
        steg="\n".join(
            f"""          <div class="steg__item">
            <h3>{h}</h3>
            <p>{t}</p>
          </div>"""
            for h, t in page["steg"]
        ),
        galleri=galleri,
        faq="\n".join(
            f"""          <details class="faq__item">
            <summary>{q}</summary>
            <p>{a}</p>
          </details>"""
            for q, a in page["faq"]
        ),
        relaterte=relaterte,
        lightbox=lightbox,
    ).replace(
        f'href="../{page["slug"]}/" class="nav-dropdown__link"',
        f'href="../{page["slug"]}/" class="nav-dropdown__link" aria-current="page"',
    )


def sitemap():
    today = date.today().isoformat()
    urls = [BASE] + [BASE + p["slug"] + "/" for p in PAGES]
    body = "\n".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{today}</lastmod>\n  </url>" for u in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'


if __name__ == "__main__":
    for page in PAGES:
        out = ROOT / page["slug"] / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(page), encoding="utf-8", newline="\n")
        print("skrev", out.relative_to(ROOT))
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8", newline="\n")
    print("skrev sitemap.xml")
