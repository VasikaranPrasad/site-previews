"""Generate a one-page preview website for each business in businesses/*.json.

Output: docs/<slug>/index.html (served by GitHub Pages) + docs/index.html (noindex hub).
Run: python build.py
"""
import json, html, re, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
STUDIO_WA = "917397300000"  # placeholder, replaced from config.json
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

THEMES = {
    "dental": {"accent": "#0f766e", "accent2": "#14b8a6", "soft": "#ecfdf5", "icon": "🦷"},
    "salon": {"accent": "#9d174d", "accent2": "#ec4899", "soft": "#fdf2f8", "icon": "✂️"},
    "clinic": {"accent": "#1d4ed8", "accent2": "#3b82f6", "soft": "#eff6ff", "icon": "🩺"},
    "gym": {"accent": "#b45309", "accent2": "#f59e0b", "soft": "#fffbeb", "icon": "💪"},
    "default": {"accent": "#334155", "accent2": "#64748b", "soft": "#f8fafc", "icon": "⭐"},
}

e = html.escape


def digits(p):
    d = re.sub(r"\D", "", p or "")
    if d.startswith("0"):
        d = d[1:]
    if len(d) == 10:
        d = "91" + d
    return d


def page(b):
    t = THEMES.get(b.get("theme", "default"), THEMES["default"])
    wa = digits(b["phone"])
    wa_msg = urllib.parse.quote(f"Hi {b['name']}, I'd like to book an appointment.")
    tel = "+" + wa
    maps_q = urllib.parse.quote(b["name"] + ", " + b["address"])
    services = "".join(
        f'<div class="card"><div class="ic">{e(s.get("icon", t["icon"]))}</div><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></div>'
        for s in b["services"]
    )
    reviews = "".join(
        f'<figure class="rev"><div class="stars">★★★★★</div><blockquote>“{e(r["text"])}”</blockquote><figcaption>{e(r["who"])} · Google review</figcaption></figure>'
        for r in b["reviews"]
    )
    why = "".join(f"<li>{e(w)}</li>" for w in b.get("why", []))
    hours = e(b.get("hours", "Mon–Sat · call for timings"))
    preview_wa = urllib.parse.quote(f"Hi, I saw the website preview you made for {b['name']}. ")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{e(b['name'])} · {e(b['tagline'])}</title>
<meta name="description" content="{e(b['tagline'])} in {e(b['area'])}. Rated {b['rating']}★ by {b['reviews_count']} patients on Google.">
<style>
:root{{--a:{t['accent']};--a2:{t['accent2']};--soft:{t['soft']};--ink:#0f172a;--mut:#475569}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);line-height:1.6;background:#fff}}
a{{color:inherit}}.wrap{{max-width:1100px;margin:0 auto;padding:0 20px}}
.pv{{background:#111827;color:#e5e7eb;font-size:13px;text-align:center;padding:8px 12px}}.pv a{{color:#fff;font-weight:600}}
header{{position:sticky;top:0;background:rgba(255,255,255,.92);backdrop-filter:blur(8px);border-bottom:1px solid #e2e8f0;z-index:10}}
header .wrap{{display:flex;align-items:center;justify-content:space-between;height:64px}}.logo{{font-weight:800;font-size:19px;display:flex;gap:8px;align-items:center}}
.logo span{{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--a),var(--a2));display:grid;place-items:center;color:#fff;font-size:17px}}
nav a{{text-decoration:none;color:var(--mut);margin-left:22px;font-size:15px}}nav a:hover{{color:var(--a)}}
.btn{{white-space:nowrap;display:inline-flex;align-items:center;gap:8px;padding:13px 22px;border-radius:999px;font-weight:600;text-decoration:none;font-size:15px}}
.btn-p{{background:var(--a);color:#fff;box-shadow:0 8px 24px -8px var(--a)}}.btn-p:hover{{filter:brightness(1.1)}}.btn-o{{border:1.5px solid #cbd5e1;color:var(--ink);background:#fff}}
.hero{{background:radial-gradient(1200px 500px at 85% -10%,var(--soft),transparent),linear-gradient(180deg,#fff,var(--soft));padding:72px 0 64px}}
.hero .wrap{{display:grid;grid-template-columns:1.2fr .8fr;gap:48px;align-items:center}}
.badge{{display:inline-flex;gap:8px;align-items:center;background:#fff;border:1px solid #e2e8f0;border-radius:999px;padding:6px 14px;font-size:14px;color:var(--mut)}}.badge b{{color:#f59e0b}}
h1{{font-size:clamp(34px,5vw,54px);line-height:1.1;margin:18px 0;letter-spacing:-.02em}}h1 em{{font-style:normal;color:var(--a)}}
.lead{{font-size:18px;color:var(--mut);max-width:560px}}.cta{{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}}
.hcard{{background:#fff;border:1px solid #e2e8f0;border-radius:24px;padding:28px;box-shadow:0 30px 60px -30px rgba(15,23,42,.25)}}
.hcard h3{{font-size:16px;margin-bottom:14px}}.row{{display:flex;gap:12px;padding:10px 0;border-top:1px solid #f1f5f9;font-size:15px;color:var(--mut)}}.row:first-of-type{{border:0}}.row b{{color:var(--ink);min-width:70px}}
section{{padding:72px 0}}.eyebrow{{color:var(--a);font-weight:700;font-size:13px;letter-spacing:.12em;text-transform:uppercase}}
h2{{font-size:clamp(28px,3.5vw,38px);letter-spacing:-.02em;margin:8px 0 12px}}.sub{{color:var(--mut);max-width:620px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:36px}}
.card{{border:1px solid #e2e8f0;border-radius:18px;padding:24px;background:#fff;transition:.2s}}.card:hover{{border-color:var(--a2);transform:translateY(-2px)}}
.card .ic{{font-size:26px;width:52px;height:52px;border-radius:14px;background:var(--soft);display:grid;place-items:center;margin-bottom:14px}}.card h3{{font-size:17px;margin-bottom:6px}}.card p{{color:var(--mut);font-size:15px}}
.why{{background:var(--soft)}}.why ul{{list-style:none;display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:28px}}
.why li{{background:#fff;border-radius:14px;padding:16px 18px 16px 48px;position:relative;font-weight:500}}.why li:before{{content:"✓";position:absolute;left:18px;color:var(--a);font-weight:800}}
.revs{{columns:3 300px;column-gap:18px;margin-top:36px}}.rev{{break-inside:avoid;border:1px solid #e2e8f0;border-radius:18px;padding:22px;margin-bottom:18px}}
.stars{{color:#f59e0b;letter-spacing:2px}}.rev blockquote{{margin:10px 0;color:#334155;font-size:15px}}.rev figcaption{{font-size:13px;color:#94a3b8}}
.visit .wrap{{display:grid;grid-template-columns:1fr 1fr;gap:32px;align-items:stretch}}iframe{{width:100%;min-height:340px;border:0;border-radius:18px}}
.cbox{{background:linear-gradient(135deg,var(--a),var(--a2));color:#fff;border-radius:24px;padding:36px}}.cbox h2{{color:#fff}}.cbox p{{opacity:.9;margin-bottom:8px}}.cbox .btn{{background:#fff;color:var(--a);margin-top:16px}}
footer{{border-top:1px solid #e2e8f0;padding:28px 0;color:#94a3b8;font-size:14px}}
.fab{{position:fixed;right:18px;bottom:18px;width:58px;height:58px;border-radius:50%;background:#25d366;display:grid;place-items:center;box-shadow:0 10px 30px -6px rgba(0,0,0,.35);z-index:20}}
@media(max-width:820px){{.hero .wrap,.visit .wrap{{grid-template-columns:1fr}}.grid{{grid-template-columns:1fr}}.why ul{{grid-template-columns:1fr}}nav{{display:none}}header .btn{{padding:9px 16px;font-size:14px}}.logo{{font-size:16px}}.hero{{padding:44px 0}}section{{padding:52px 0}}}}
</style></head><body>
<div class="pv">Free website preview made for <b>{e(b['name'])}</b>. This is not yet their official site. <a href="https://wa.me/{CFG['studio_wa']}?text={preview_wa}">Owner? Make it yours →</a></div>
<header><div class="wrap"><div class="logo"><span>{t['icon']}</span>{e(b['short'])}</div>
<nav><a href="#services">Services</a><a href="#reviews">Reviews</a><a href="#visit">Visit</a></nav>
<a class="btn btn-p" href="https://wa.me/{wa}?text={wa_msg}">Book now</a></div></header>
<div class="hero"><div class="wrap"><div>
<div class="badge"><b>★ {b['rating']}</b> · {b['reviews_count']} Google reviews · {e(b['area'])}</div>
<h1>{b['headline']}</h1><p class="lead">{e(b['intro'])}</p>
<div class="cta"><a class="btn btn-p" href="https://wa.me/{wa}?text={wa_msg}">Book on WhatsApp</a><a class="btn btn-o" href="tel:{tel}">Call {e(b['phone'])}</a></div></div>
<div class="hcard"><h3>Visit us</h3><div class="row"><b>Where</b><span>{e(b['address'])}</span></div><div class="row"><b>When</b><span>{hours}</span></div><div class="row"><b>Call</b><span>{e(b['phone'])}</span></div></div></div></div>
<section id="services"><div class="wrap"><div class="eyebrow">What we do</div><h2>{e(b['services_title'])}</h2><p class="sub">{e(b['services_sub'])}</p><div class="grid">{services}</div></div></section>
<section class="why"><div class="wrap"><div class="eyebrow">Why patients choose us</div><h2>Care you can feel from the first visit</h2><ul>{why}</ul></div></section>
<section id="reviews"><div class="wrap"><div class="eyebrow">Reviews</div><h2>Rated {b['rating']}★ by {b['reviews_count']} people on Google</h2><div class="revs">{reviews}</div></div></section>
<section id="visit" class="visit"><div class="wrap"><iframe loading="lazy" src="https://maps.google.com/maps?q={maps_q}&output=embed" title="Map"></iframe>
<div class="cbox"><h2>Book your visit</h2><p>{e(b['address'])}</p><p>{hours}</p><a class="btn" href="https://wa.me/{wa}?text={wa_msg}">Message us on WhatsApp</a></div></div></section>
<footer><div class="wrap">© {e(b['name'])} · {e(b['area'])}, Chennai</div></footer>
<a class="fab" href="https://wa.me/{wa}?text={wa_msg}" aria-label="WhatsApp"><svg width="30" height="30" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.8-1.1-4.6-4-4.8-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2.1 1-2.4c.3-.3.6-.3.8-.3h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 2 1.1 1 2 1.3 2.3 1.4.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l2 1c.3.1.5.2.5.3.1.1.1.6-.1 1.2z"/></svg></a>
</body></html>"""


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    items = []
    for f in sorted((ROOT / "businesses").glob("*.json")):
        b = json.loads(f.read_text(encoding="utf-8"))
        d = OUT / b["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(b), encoding="utf-8")
        items.append(b)
    (OUT / "index.html").write_text(
        '<!doctype html><meta name="robots" content="noindex"><title>Previews</title><p>Website previews.</p>',
        encoding="utf-8",
    )
    print("built", [b["slug"] for b in items])


if __name__ == "__main__":
    main()
