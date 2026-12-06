#!/usr/bin/env python3
"""Link-Seite für KartenKompass (Profil-Link des YouTube-Kanals @kartenkompass).

  python3 build_links.py      → schreibt index.html neben dieses Skript

Look: TCG-Marktplatz (Listen, Kategorie-Chips, Seltenheits-Badges, Set-Leiste) + bunter Sammelkarten-Stil.
Nur eigene Grafiken (Maskottchen „Kompi“, Typ-Symbole, Holo-Effekte) – kein offizielles Pokémon-Artwork,
keine Kartenscans, keine Amazon-Bilder, keine Preise. Links rel="sponsored". Ohne JavaScript voll nutzbar.
"""
import html
from pathlib import Path
from urllib.parse import quote_plus

TAG = "pgg00-21"   # TODO: eigene KartenKompass-Tracking-ID aus dem PartnerNet eintragen (z. B. kk-yt-21)
IMPRESSUM = "https://playgearguide.com/impressum"
DATENSCHUTZ = "https://playgearguide.com/datenschutz"
YT = "https://www.youtube.com/@kartenkompass"

# Typ → Farben (eigene Palette) + Symbol
TYPES = {
    "feuer":   ("#ff5a3c", "#ffb04a"), "wasser": ("#2f7cf0", "#7cc8ff"), "pflanze": ("#2fb35a", "#9be36e"),
    "blitz":   ("#ffc61a", "#fff08a"), "psycho": ("#9a4ad8", "#e7a0ff"), "kampf":   ("#c2672f", "#f0aa72"),
}

# slug: (Name, Amazon-Suche, Beschreibung, Kategorie, Typ, Badge)
PRODUCTS = {
    "ttb":       ("Top-Trainer-Box", "pokemon top trainer box deutsch",
                  "Meist 9 Booster, dazu Hüllen, Würfel, Energiekarten und stabile Box. Das Geschenk-Paket.",
                  "Sets", "feuer", "Geschenk-Tipp"),
    "bundle":    ("Booster-Bundle", "pokemon booster bundle deutsch",
                  "Nur Booster-Packs, meist 6 Stück. Zum Öffnen.", "Sets", "wasser", "Beliebt"),
    "display":   ("Display", "pokemon display deutsch 36 booster",
                  "Der große Karton mit vielen Boostern. Für Viel-Öffner.", "Sets", "psycho", "Für Sammler"),
    "kollektion": ("Kollektion mit Promokarte", "pokemon kollektion deutsch promo",
                   "Booster plus Promokarte, oft mit Figur oder Anstecker.", "Sets", "pflanze", "Promo"),
    "sleeves":   ("Penny Sleeves", "penny sleeves kartenhüllen trading cards",
                  "Weiche Hülle für jede gute Karte. Der Grundschutz.", "Schutz", "wasser", "Pflicht"),
    "toploader": ("Toploader 35pt", "toploader 35pt trading cards",
                  "Harte Hülle über der Sleeve für deine besten Karten.", "Schutz", "blitz", "Top-Karten"),
    "magnet":    ("Magnet-Kartenhalter 35pt", "magnetic card holder 35pt",
                  "Zum Ausstellen deiner Highlights.", "Schutz", "psycho", "Showcase"),
    "ordner":    ("Sammelordner 9 Fächer", "sammelordner 9 pocket reißverschluss side loading karten",
                  "Ohne Ringe, seitlich befüllt, mit Reißverschluss.", "Aufbewahrung", "pflanze", "Empfohlen"),
    "deckbox":   ("Deckbox", "deckbox trading card",
                  "Zum Mitnehmen deines Decks.", "Aufbewahrung", "kampf", "Zum Spielen"),
}

# Video-Nummer → (Titel, Typ, [Produkte]) – neueste oben
VIDEOS = [
    ("07", "Pokémon-Termine Anfang 2027", "pflanze", ["bundle", "ttb", "kollektion"]),
    ("06", "Der richtige Ordner für deine Karten", "pflanze", ["ordner", "sleeves", "deckbox"]),
    ("05", "Pokémon-Karten online kaufen: 2 Dinge prüfen", "kampf", ["ttb", "bundle", "display"]),
    ("04", "Penny Sleeve oder Toploader?", "blitz", ["sleeves", "toploader", "magnet"]),
    ("08", "Die 5 teuersten Pokémon-Karten", "blitz", ["toploader", "magnet", "sleeves"]),
    ("03", "ETB, Bundle oder Display?", "psycho", ["ttb", "bundle", "display"]),
    ("02", "5 Geschenke für Pokémon-Fans", "feuer", ["ttb", "bundle", "ordner", "sleeves", "kollektion"]),
    ("01", "3 Fehler, die deine Karten ruinieren", "wasser", ["sleeves", "ordner", "toploader"]),
]

ICONS = {  # eigene, einfache Symbole (viewBox 0 0 24 24, weiß)
    "feuer": '<path d="M12 3c1 3 4 4.5 4 8.5A4 4 0 0 1 8 12c0-1.5.6-2.6 1.5-3.5.2 1.5 1 2.3 1.8 2.5C11 8 11.5 5.5 12 3z"/>',
    "wasser": '<path d="M12 3c2.5 3.5 5 6.4 5 9.5a5 5 0 0 1-10 0C7 9.4 9.5 6.5 12 3z"/>',
    "pflanze": '<path d="M12 3c4 2 6 5.5 6 9.5 0 4-3 6.5-6 6.5s-6-2.5-6-6.5C6 8.5 8 5 12 3zm-.6 4v12h1.2V7z"/>',
    "blitz": '<path d="M13.5 2 5 13.5h5.5L9.5 22 19 9.5h-5.5z"/>',
    "psycho": '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12zm10-3.2a3.2 3.2 0 1 0 0 6.4 3.2 3.2 0 0 0 0-6.4z"/>',
    "kampf": '<path d="M6 9h12v8a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3zm1-4h2v4H7zm3-1h2v5h-2zm3 0h2v5h-2zm3 1h2v4h-2z"/>',
}

# Maskottchen „Kompi“: eigene Figur (Kompass-Wesen), kein bestehender Charakter
MASCOT = """<svg class="mascot" viewBox="0 0 160 160" aria-hidden="true">
 <ellipse cx="80" cy="148" rx="42" ry="7" fill="#000" opacity=".25"/>
 <path d="M42 120c-8 10-6 20 6 20h12l4-14z" fill="#e0a514"/><path d="M118 120c8 10 6 20-6 20h-12l-4-14z" fill="#e0a514"/>
 <circle cx="80" cy="80" r="56" fill="#ffc828" stroke="#fff" stroke-width="6"/>
 <circle cx="80" cy="80" r="44" fill="#fff6d6"/>
 <g stroke="#e0a514" stroke-width="4" stroke-linecap="round">
  <path d="M80 40v8M80 112v8M40 80h8M112 80h8"/></g>
 <path d="M80 18 70 34h20z" fill="#ff5a3c"/>
 <ellipse cx="64" cy="76" rx="7" ry="9" fill="#101736"/><ellipse cx="96" cy="76" rx="7" ry="9" fill="#101736"/>
 <circle cx="66" cy="73" r="2.6" fill="#fff"/><circle cx="98" cy="73" r="2.6" fill="#fff"/>
 <ellipse cx="54" cy="92" rx="7" ry="4" fill="#ff9aa8" opacity=".8"/><ellipse cx="106" cy="92" rx="7" ry="4" fill="#ff9aa8" opacity=".8"/>
 <path d="M72 94q8 8 16 0" fill="none" stroke="#101736" stroke-width="4" stroke-linecap="round"/>
 <path d="M24 70q-12-8-8-22 10 4 14 16z" fill="#7cc8ff" stroke="#fff" stroke-width="3"/>
 <path d="M136 70q12-8 8-22-10 4-14 16z" fill="#7cc8ff" stroke="#fff" stroke-width="3"/>
</svg>"""


def amazon(q):
    return f"https://www.amazon.de/s?k={quote_plus(q)}&tag={TAG}"


def icon(t, cls="ico"):
    c1, c2 = TYPES[t]
    return (f'<span class="{cls}" style="--c1:{c1};--c2:{c2}"><svg viewBox="0 0 24 24" fill="#fff">'
            f'{ICONS[t]}</svg></span>')


def listing(slug):
    name, q, desc, cat, t, badge = PRODUCTS[slug]
    c1, c2 = TYPES[t]
    return (f'<a class="item" style="--c1:{c1};--c2:{c2}" href="{html.escape(amazon(q))}" '
            f'rel="sponsored nofollow noopener" target="_blank">'
            f'<span class="thumb"><span class="mini"><span class="holo"></span><span class="ln"></span><span class="ln s"></span></span>{icon(t, "ico sm")}</span>'
            f'<span class="info"><span class="meta"><span class="cat">{html.escape(cat)}</span>'
            f'<span class="badge">{html.escape(badge)}</span></span>'
            f'<span class="name">{html.escape(name)}</span><span class="desc">{html.escape(desc)}</span></span>'
            f'<span class="buy">Zu Amazon<span class="arr">→</span></span></a>')


def page():
    chips = "".join(f'<a class="chip" href="#nr-{int(nr)}">{icon(t, "ico xs")}Nr. {int(nr)}</a>' for nr, _, t, _ in sorted(VIDEOS, reverse=True))
    vids = "\n".join(
        f'<section class="set" id="nr-{int(nr)}" style="--c1:{TYPES[t][0]};--c2:{TYPES[t][1]}">'
        f'<div class="sethead">{icon(t)}<div><div class="setno">Video Nr. {int(nr)}</div>'
        f'<h2>{html.escape(title)}</h2></div><span class="count">{len(slugs)} Produkte</span></div>'
        + "".join(listing(s) for s in slugs) + "</section>" for nr, title, t, slugs in sorted(VIDEOS, reverse=True))
    cats = {}
    for slug, p in PRODUCTS.items():
        cats.setdefault(p[3], []).append(slug)
    allp = "".join(f'<h3 class="cathead">{html.escape(c)}</h3>' + "".join(listing(s) for s in ss) for c, ss in cats.items())
    typebar = "".join(icon(t, "ico xs") for t in TYPES)
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KartenKompass – Links aus den Videos</title>
<meta name="description" content="Die Produkte aus den KartenKompass-Shorts: Top-Trainer-Boxen, Booster-Bundles, Kartenhüllen, Toploader und Ordner.">
<link rel="icon" href="icon.png">
<style>
:root{{--bg:#0c1230;--bg2:#16205a;--panel:#141d4d;--line:#2a3880;--text:#f4f6ff;--muted:#aeb8e6;--gold:#ffc828;--red:#ff5a3c}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;color:var(--text);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
 background:radial-gradient(1200px 600px at 50% -10%,#3a52d8 0%,transparent 60%),linear-gradient(180deg,#1b2a8f 0%,var(--bg) 420px)}}
a{{color:inherit}}
.top{{position:sticky;top:0;z-index:5;background:rgba(12,18,48,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}}
.topin{{max-width:720px;margin:0 auto;padding:10px 16px;display:flex;align-items:center;gap:10px}}
.brand{{font-weight:900;letter-spacing:-.02em;font-size:1.15rem;text-decoration:none}}
.brand b{{color:var(--gold)}}
.yt{{margin-left:auto;font-size:.85rem;font-weight:700;text-decoration:none;background:var(--red);padding:6px 10px;border-radius:999px}}
main{{max-width:720px;margin:0 auto;padding:0 16px 56px}}
.hero{{position:relative;text-align:center;padding:26px 0 8px;overflow:hidden}}
.hero:before{{content:"";position:absolute;inset:-40% -20% auto;height:520px;z-index:-1;
 background:repeating-conic-gradient(from 0deg at 50% 60%,rgba(255,255,255,.07) 0 6deg,transparent 6deg 14deg)}}
.mascot{{width:132px;height:132px;filter:drop-shadow(0 8px 18px rgba(0,0,0,.35))}}
h1{{margin:6px 0 2px;font-size:clamp(1.7rem,6vw,2.3rem);font-weight:900;letter-spacing:-.03em;
 -webkit-text-stroke:0;text-shadow:0 3px 0 #0c1230}}
h1 span{{color:var(--gold)}}
.sub{{color:var(--muted);margin:0 0 12px}}
.types{{display:flex;justify-content:center;gap:6px;margin:6px 0 4px}}
.ad{{display:flex;gap:10px;align-items:flex-start;background:linear-gradient(90deg,#3a2a05,#2a1f05);border:1px solid var(--gold);
 color:#ffe7a3;border-radius:14px;padding:10px 12px;margin:16px 0;font-size:.9rem}}
.ad strong{{color:var(--gold)}}
.chips{{display:flex;gap:8px;overflow-x:auto;padding:4px 0 10px;scrollbar-width:none}}
.chip{{flex:0 0 auto;display:flex;align-items:center;gap:6px;text-decoration:none;font-weight:800;font-size:.9rem;
 background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:6px 12px 6px 6px}}
.chip:hover{{border-color:var(--gold)}}
.set{{margin:18px 0;background:linear-gradient(180deg,var(--bg2),var(--panel));border:2px solid var(--line);border-radius:18px;
 padding:12px;box-shadow:0 10px 30px rgba(0,0,0,.25);position:relative;overflow:hidden}}
.set:before{{content:"";position:absolute;inset:0 0 auto;height:5px;background:linear-gradient(90deg,var(--c1),var(--c2))}}
.sethead{{display:flex;align-items:center;gap:10px;margin:4px 2px 10px}}
.setno{{font-size:.75rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:var(--c2)}}
h2{{margin:0;font-size:1.1rem;line-height:1.25}}
.count{{margin-left:auto;font-size:.75rem;color:var(--muted);white-space:nowrap}}
.ico{{display:inline-grid;place-items:center;width:38px;height:38px;border-radius:50%;flex:0 0 auto;
 background:radial-gradient(circle at 35% 30%,var(--c2),var(--c1));border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.3)}}
.ico svg{{width:60%;height:60%}}
.ico.sm{{width:26px;height:26px;position:absolute;right:-6px;bottom:-6px}}
.ico.xs{{width:24px;height:24px;border-width:1.5px}}
.item{{display:grid;grid-template-columns:56px 1fr auto;gap:12px;align-items:center;text-decoration:none;
 background:#0f1740;border:1px solid var(--line);border-radius:14px;padding:10px;margin:8px 0;transition:transform .15s,border-color .15s}}
.item:hover,.item:focus{{border-color:var(--gold);transform:translateY(-1px)}}
.thumb{{position:relative;width:48px;height:66px;margin-left:2px}}
.mini{{display:block;width:48px;height:66px;border-radius:6px;padding:3px;background:linear-gradient(160deg,#ffe27a,#d99a00);
 box-shadow:0 3px 8px rgba(0,0,0,.4)}}
.holo{{display:block;height:28px;border-radius:3px;margin:3px 2px 4px;
 background:linear-gradient(115deg,#ff8fb1,#ffe07a,#8fffb0,#7cc8ff,#c99bff,#ff8fb1);background-size:200% 100%;
 animation:shine 4s linear infinite;border:1px solid rgba(255,255,255,.6)}}
.ln{{display:block;height:4px;margin:3px 4px;border-radius:2px;background:linear-gradient(90deg,var(--c1),var(--c2))}}
.ln.s{{width:60%}}
@keyframes shine{{to{{background-position:-200% 0}}}}
@media (prefers-reduced-motion:reduce){{.holo{{animation:none}}}}
.info{{min-width:0}}
.meta{{display:flex;gap:6px;align-items:center;margin-bottom:2px}}
.cat{{font-size:.7rem;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}}
.badge{{font-size:.68rem;font-weight:800;padding:1px 7px;border-radius:999px;color:#0c1230;background:linear-gradient(90deg,var(--c1),var(--c2))}}
.name{{display:block;font-weight:800}}
.desc{{display:block;color:var(--muted);font-size:.86rem}}
.buy{{display:flex;align-items:center;gap:4px;font-weight:900;font-size:.85rem;color:#0c1230;background:var(--gold);
 padding:8px 10px;border-radius:10px;white-space:nowrap;box-shadow:0 3px 0 #b88a00}}
.arr{{font-size:1rem}}
.all{{margin-top:26px}}
.all summary{{cursor:pointer;font-weight:900;font-size:1.05rem;list-style:none;background:var(--panel);border:1px solid var(--line);
 border-radius:14px;padding:12px 14px}}
.all summary::-webkit-details-marker{{display:none}}
.all summary:after{{content:" ▾";color:var(--gold)}}
.cathead{{margin:18px 2px 4px;font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--gold)}}
.tip{{margin:22px 0;background:var(--panel);border:1px dashed var(--line);border-radius:14px;padding:12px 14px;font-size:.9rem;color:var(--muted)}}
.tip b{{color:var(--text)}}
footer{{margin-top:34px;color:var(--muted);font-size:.8rem;border-top:1px solid var(--line);padding-top:14px}}
@media (max-width:420px){{.item{{grid-template-columns:50px 1fr}}.buy{{grid-column:1/-1;justify-content:center}}}}
</style>
</head>
<body>
<div class="top"><div class="topin"><a class="brand" href="#">Karten<b>Kompass</b></a>
<a class="yt" href="{YT}">▶ YouTube</a></div></div>
<main>
<section class="hero">
{MASCOT}
<h1>Karten<span>Kompass</span></h1>
<p class="sub">Die Produkte aus den Shorts. Such die <b>Nummer aus dem Video</b>.</p>
<div class="types">{typebar}</div>
</section>
<p class="ad"><span>💡</span><span><strong>Werbung:</strong> Alle Produktlinks sind Affiliate-Links. Als Amazon-Partner verdiene ich an qualifizierten Verkäufen, für dich bleibt der Preis gleich. Tipp: Achte auf „Verkauf und Versand durch Amazon“. Drittanbieter sind bei Sets oft teurer.</span></p>
<nav class="chips" aria-label="Videos">{chips}</nav>
{vids}
<details class="all"><summary>Alle Produkte nach Kategorie</summary>
{allp}
</details>
<p class="tip"><b>Schutz-Regel:</b> Gute Karte → sofort in die Penny Sleeve → die besten zusätzlich in den Toploader. Nie direkt in den Toploader, sonst kratzt es.</p>
<footer>
<p>Inoffizieller Fan-Kanal, keine Verbindung zu Nintendo, Creatures, GAME FREAK oder The Pokémon Company. Pokémon ist eine Marke von Nintendo, Creatures und GAME FREAK. Maskottchen „Kompi“ und alle Grafiken sind eigene Gestaltung.</p>
<p><a href="{YT}">YouTube @kartenkompass</a> · <a href="{IMPRESSUM}">Impressum</a> · <a href="{DATENSCHUTZ}">Datenschutz</a> · Bereitgestellt über GitHub Pages; keine Cookies, keine externen Skripte.</p>
</footer>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    out = Path(__file__).with_name("index.html")
    out.write_text(page(), encoding="utf-8")
    print(out)
