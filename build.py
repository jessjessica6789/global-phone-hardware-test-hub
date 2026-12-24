#!/usr/bin/env python3
"""Static site builder.  python build.py        -> builds dist/
                         python build.py ping   -> IndexNow (run AFTER the site is live)
Env: WHATSAPP, OFFER_CONFIRMED=1, MAX_PAGES, DATA_DATE=YYYY-MM-DD"""
import csv, json, os, html, re, hashlib, random, math, sys, urllib.request, datetime

BASE = "https://global-phone-hardware-test-hub.onrender.com"
SITE = "Global Smartphone Hardware Test, Speaker Water-Eject Cleaner & Repair Cost Hub"
KEY = "7eb957f3545445daae0adcbab99f28df"
PLACEHOLDER = "919876543210"
WA = re.sub(r"\D", "", os.getenv("WHATSAPP", PLACEHOLDER))
LIVE = WA != PLACEHOLDER
OFFER = os.getenv("OFFER_CONFIRMED") == "1"
COUPON = "VIP300FIX"
DATE = os.getenv("DATA_DATE") or datetime.date.today().isoformat()
NICE = datetime.date.fromisoformat(DATE).strftime("%d %B %Y")
OUT, PER_MAP, PER_HUB = "dist", 10000, 500
E = lambda s: html.escape(str(s or ""), quote=True)

def slugify(s):
    s = str(s or "").lower().replace("+", " plus ")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:120] or hashlib.md5(s.encode()).hexdigest()[:10]

def write(path, text):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)

CSS = """:root{--bg:#fff;--fg:#14211a;--card:#f1f6f3;--line:#cfdcd4;color-scheme:light dark}
@media(prefers-color-scheme:dark){:root{--bg:#101713;--fg:#e7f0ea;--card:#19231d;--line:#304036}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif;padding-bottom:84px}
main{max-width:760px;margin:auto;padding:16px}h1{font-size:1.6rem;line-height:1.2}a{color:inherit}
.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin:14px 0}
button,.btn{background:#16a34a;color:#fff;border:0;border-radius:8px;padding:12px 16px;font:700 1rem system-ui;margin:4px 4px 4px 0;text-decoration:none;display:inline-block}
select{width:100%;padding:11px;margin:4px 0;font-size:1rem}canvas#wave{width:100%;height:70px;display:block}
#test{position:fixed;inset:0;z-index:30;display:none;touch-action:none}#test canvas{width:100%;height:100%}
#bar{position:fixed;bottom:0;left:0;right:0;display:flex;gap:8px;padding:8px 8px calc(8px + env(safe-area-inset-bottom));background:var(--bg);z-index:20}
#bar a{flex:1;text-align:center}table{width:100%;border-collapse:collapse}td,th{border:1px solid var(--line);padding:7px;text-align:left}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px}.grid a{background:var(--card);padding:10px;border-radius:8px}
[hidden]{display:none!important}"""

JS = r"""(function(){
var B=document.body,d=B.dataset,$=function(i){return document.getElementById(i)};
window.EMPIRE_ACTIVE_WA=d.defaultWa;window.EMPIRE_ACTIVE_PHONE=d.defaultWa;window.EMPIRE_COUPON=d.coupon||"";
function on(i,f){var e=$(i);if(e)e.onclick=f}
/* speaker cleaner: 165-450 Hz sweep */
var ac,osc,raf,stopT;
function stop(){if(!ac)return;clearTimeout(stopT);cancelAnimationFrame(raf);osc.stop();ac.close();ac=null;$("snd").textContent="Start cleaning sound"}
on("snd",function(){if(ac)return stop();var C=window.AudioContext||window.webkitAudioContext;if(!C)return alert("Audio is not supported in this browser");
ac=new C();osc=ac.createOscillator();var g=ac.createGain(),an=ac.createAnalyser(),t=ac.currentTime;osc.type=$("shape").value;g.gain.value=.8;
for(var i=0;i<15;i++){osc.frequency.setValueAtTime(165,t+i*4);osc.frequency.linearRampToValueAtTime(450,t+i*4+4)}
osc.connect(g);g.connect(an);an.connect(ac.destination);osc.start();$("snd").textContent="Stop sound";stopT=setTimeout(stop,60000);
var c=$("wave"),x=c.getContext("2d"),a=new Uint8Array(an.fftSize);(function draw(){an.getByteTimeDomainData(a);x.clearRect(0,0,c.width,c.height);x.strokeStyle="#16a34a";x.lineWidth=2;x.beginPath();
for(var i=0;i<c.width;i++)x.lineTo(i,a[i*3%a.length]/255*c.height);x.stroke();raf=requestAnimationFrame(draw)})()});
/* dead pixel: tap changes colour; touch test: paint every area; X button exits */
var box=$("test");if(box){var cv=box.querySelector("canvas"),x=cv.getContext("2d"),cols=["#f00","#0f0","#00f","#fff","#000"],n=0,mode;
function fill(c){x.fillStyle=c;x.fillRect(0,0,cv.width,cv.height)}
function open(m){mode=m;n=0;box.style.display="block";cv.width=innerWidth;cv.height=innerHeight;fill(m=="px"?cols[0]:"#111");if(box.requestFullscreen)box.requestFullscreen().catch(function(){})}
on("px",function(){open("px")});on("touch",function(){open("touch")});
on("exit",function(){box.style.display="none";if(document.fullscreenElement)document.exitFullscreen()});
cv.onpointerdown=function(){if(mode=="px")fill(cols[++n%5])};
cv.onpointermove=function(e){if(mode!="touch")return;x.fillStyle="#16a34a";x.beginPath();x.arc(e.clientX,e.clientY,18,0,7);x.fill()}}
document.querySelectorAll("[data-copy]").forEach(function(b){b.onclick=function(){navigator.clipboard.writeText(b.dataset.copy).then(function(){b.textContent="Copied"})}});
var part=$("part");function est(){if(part)$("est").textContent=part.selectedOptions[0].dataset.price}if(part){part.onchange=est;est()}
var unlocked=false;
window.updateLead=function(o){o=o||{};
if(o.wa)window.EMPIRE_ACTIVE_WA=String(o.wa).replace(/\D/g,"");if(o.phone)window.EMPIRE_ACTIVE_PHONE=String(o.phone).replace(/\D/g,"");if(o.coupon)window.EMPIRE_COUPON=o.coupon;
var live=window.EMPIRE_ACTIVE_WA!="919876543210";
var msg="Hi, I need a repair quote.\nPhone: "+(d.model||"")+"\nProblem: "+($("dmg")?$("dmg").value:"")+"\nWhen: "+($("urg")?$("urg").value:"")+"\nArea: "+[d.locality,d.landmark,d.pincode].filter(Boolean).join(", ")+(unlocked?"\nCoupon: "+window.EMPIRE_COUPON:"");
document.querySelectorAll(".wa").forEach(function(a){a.href="https://wa.me/"+window.EMPIRE_ACTIVE_WA+"?text="+encodeURIComponent(msg);a.hidden=!live});
document.querySelectorAll(".call").forEach(function(a){a.href="tel:+"+window.EMPIRE_ACTIVE_PHONE;a.hidden=!live})};
["dmg","urg"].forEach(function(i){var e=$(i);if(e)e.onchange=function(){updateLead()}});
on("share",function(){window.open("https://wa.me/?text="+encodeURIComponent("Free phone speaker cleaner and screen test: "+location.href),"_blank");
setTimeout(function(){unlocked=true;$("code").textContent=window.EMPIRE_COUPON;updateLead()},2500)});
updateLead();
})();"""

def extra_snippet():
    if os.path.exists("snippet.html"):
        with open("snippet.html", encoding="utf-8") as f:
            return f.read()
    return ""
SNIPPET = extra_snippet()

def page(url, title, desc, body, crumbs, attrs=None, faqs=None):
    canon = BASE + url
    graph = [{"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u}
                for i, (n, u) in enumerate([("Home", "/")] + crumbs)]},
             {"@type": "WebApplication", "name": title, "url": canon, "applicationCategory": "UtilitiesApplication",
              "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}},
             {"@type": "FAQPage" if faqs else "WebPage", "url": canon, "dateModified": DATE}]
    if faqs:
        graph[2]["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")
    a = {"default-wa": WA, "coupon": COUPON if OFFER else ""}
    a.update(attrs or {})
    data = " ".join(f'data-{k}="{E(v)}"' for k, v in a.items())
    return (f'<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">'
            f'<style>{CSS}</style><script type="application/ld+json">{ld}</script></head><body {data}><main>'
            f'<a href="/">Home</a>{body}<p><small>Page data updated {NICE}. Prices are estimates; confirm with the shop.</small></p></main>'
            f'<script src="/app.js"></script>{SNIPPET}</body></html>')

def device_page(r, related, nearby):
    model = f'{r["brand"]} {r["device_model"]}'.strip()
    city, pin = r["city"], r["pincode"]
    title = f'{model} Speaker Cleaner, Screen Test & Repair Cost in {city} {pin}'
    scr, bat = r["screen_repair_range"] or "Ask for quote", r["battery_repair_range"] or "Ask for quote"
    codes = [c.strip() for c in re.split(r"[|;,]", r["ussd_codes"]) if c.strip()]
    answer = (f'{model} in {r["locality"]}, {city} {pin}: estimated screen replacement {scr}, battery {bat}, '
              f'typical turnaround {r["turnaround"] or "varies"}. Codes to try: {", ".join(codes[:3]) or "none listed"}.')
    code_html = "".join(f'<p><code>{E(c)}</code> <button data-copy="{E(c)}">Copy</button></p>' for c in codes) or "<p>No codes listed.</p>"
    faqs = [(r["faq_q"], r["faq_a"])] if r["faq_q"] and r["faq_a"] else []
    faq_html = "".join(f"<h2>{E(q)}</h2><p>{E(a)}</p>" for q, a in faqs)
    offer = ('<div class="box"><h2>₹300 off + free tempered glass</h2><p>WhatsApp group mein share karein, phir code unlock hoga.</p>'
             '<button id="share">Share on WhatsApp</button> <b id="code">Code locked</b></div>') if OFFER else ""
    links = "".join(f'<a href="/{x["slug"]}/">{E(x["brand"]+" "+x["device_model"])}, {E(x["city"])}</a>' for x in related)
    links += "".join(f'<a href="/city/{slugify(c)}/">Repairs in {E(c)}</a>' for c in nearby)
    body = f'''<h1>{E(title)}</h1><p class="box">{E(answer)}</p>
<div id="empire-sponsor-slot" class="box"><b>Repair shop in {E(city)}?</b> This partner spot is open.<br>Apni dukaan yahan list karein.
<a class="wa" hidden rel="nofollow sponsored">Enquire on WhatsApp</a></div>
<div class="box"><h2>Speaker water and dust cleaner</h2><p>Remove headphones, turn volume up and point the speaker down. It may help push out droplets; it does not repair water damage. Stops after 60 seconds.</p>
<select id="shape" aria-label="Wave type"><option value="sine">Sine (gentler)</option><option value="square">Square (stronger)</option></select>
<canvas id="wave" width="600" height="70"></canvas><button id="snd">Start cleaning sound</button></div>
<div class="box"><h2>Screen test</h2><button id="px">Dead pixel colours</button><button id="touch">Touch test</button></div>
<div id="test"><canvas></canvas><button id="exit" style="position:absolute;top:40%;right:8px">Exit</button></div>
<div class="box"><h2>Secret codes for {E(model)}</h2><p>Codes vary by model and software. Never run a code you don't understand: some erase data.</p>{code_html}</div>
<div class="box"><h2>Repair cost estimate</h2><select id="part" aria-label="Part"><option data-price="{E(scr)}">Display</option><option data-price="{E(bat)}">Battery</option><option data-price="Ask for quote">Charging port</option></select><p><b id="est"></b></p></div>
<div class="box"><h2>Get a quote</h2><label>1. What is damaged?<select id="dmg"><option>Screen</option><option>Battery</option><option>Charging port</option><option>Water damage</option></select></label>
<label>2. How urgent?<select id="urg"><option>Today</option><option>This week</option><option>Just checking price</option></select></label><a class="btn wa" hidden rel="nofollow">Send on WhatsApp</a></div>
{offer}<h2>Before you pay any repair shop</h2><table><tr><th>Ask</th><th>Good answer</th></tr><tr><td>Is the part original, OEM or copy?</td><td>Written on the bill</td></tr><tr><td>What warranty?</td><td>Period stated in writing</td></tr><tr><td>Do I get the old part?</td><td>Yes, unless exchanged for a discount</td></tr></table>
{faq_html}<h2>Related</h2><div class="grid">{links}</div>
<div id="bar"><a class="btn call" hidden>Call</a><a class="btn wa" hidden rel="nofollow">WhatsApp</a></div>'''
    attrs = {"slug": r["slug"], "locality": r["locality"], "service": r["service"], "pincode": pin,
             "landmark": r["landmark"], "city": city, "model": model}
    crumbs = [(r["brand"], f'/brand/{slugify(r["brand"])}/'), (city, f'/city/{slugify(city)}/'), (model, f'/{r["slug"]}/')]
    return page(f'/{r["slug"]}/', title, answer[:155], body, crumbs, attrs, faqs)

def load():
    rows, seen = [], {"brand", "city", "pincode"}
    cap = int(os.getenv("MAX_PAGES", "0"))
    with open("data.csv", newline="", encoding="utf-8-sig") as f:
        for raw in csv.DictReader(f):
            r = {k: (v or "").strip() for k, v in raw.items() if k}
            s = slugify(r.get("slug"))
            if not r.get("slug") or s in seen or not r.get("device_model"):
                continue
            seen.add(s); r["slug"] = s; rows.append(r)
            if cap and len(rows) >= cap:
                break
    return rows

def hubs(kind, groups, urls):
    for key, (name, items) in groups.items():
        total = math.ceil(len(items) / PER_HUB)
        for n in range(total):
            root = f"/{kind}/{key}/"
            url = root if n == 0 else f"{root}{n+1}/"
            links = "".join(f'<a href="/{x["slug"]}/">{E(x["brand"]+" "+x["device_model"])}, {E(x["locality"])}</a>' for x in items[n*PER_HUB:(n+1)*PER_HUB])
            pages = " ".join(f'<a href="{root if i == 0 else root + str(i+1) + "/"}">{i+1}</a>' for i in range(total))
            title = f"{name} phone tests and repair estimates" + (f" (page {n+1})" if n else "")
            write(url.strip("/") + "/index.html", page(url, title, title, f'<h1>{E(title)}</h1><div class="grid">{links}</div><p>{pages}</p>', [(name, url)]))
            urls.append(url)

def build():
    rows = load()
    if not rows:
        sys.exit("No usable rows in data.csv")
    brands, cities, pins, prefix = {}, {}, {}, {}
    for r in rows:
        for groups, value in ((brands, r["brand"]), (cities, r["city"]), (pins, r["pincode"])):
            if value:
                groups.setdefault(slugify(value), (value, []))[1].append(r)
        if r["city"]:
            prefix.setdefault(r["pincode"][:2], {})[r["city"]] = 1
    prefix = {k: sorted(v) for k, v in prefix.items()}
    all_cities = sorted(name for name, _ in cities.values())
    urls = ["/"]
    for i, r in enumerate(rows):
        rng = random.Random(r["slug"])
        pool = brands.get(slugify(r["brand"]), ("", []))[1]
        related, used = [], {r["device_model"]}
        for x in rng.sample(pool, min(60, len(pool))):
            if x["device_model"] not in used:
                related.append(x); used.add(x["device_model"])
            if len(related) == 3:
                break
        near = [c for c in prefix.get(r["pincode"][:2], []) if c != r["city"]]
        if len(near) < 3:  # fall back to other cities
            near += [c for c in rng.sample(all_cities, min(8, len(all_cities))) if c != r["city"] and c not in near]
        write(f'{r["slug"]}/index.html', device_page(r, related, rng.sample(near, min(3, len(near)))))
        urls.append(f'/{r["slug"]}/')
        if i % 5000 == 0:
            print(f"{i}/{len(rows)} pages", flush=True)
    for kind, g in (("brand", brands), ("city", cities), ("pincode", pins)):
        hubs(kind, g, urls)
    home = f"<h1>{E(SITE)}</h1>"
    for label, kind, g in (("Brands", "brand", brands), ("Cities", "city", cities), ("Pincodes", "pincode", pins)):
        home += f'<h2>{label}</h2><div class="grid">' + "".join(f'<a href="/{kind}/{k}/">{E(v[0])}</a>' for k, v in sorted(g.items())) + "</div>"
    write("index.html", page("/", SITE, "Free phone speaker cleaner, screen test and repair cost estimates.", home, []))
    maps = []
    for n in range(math.ceil(len(urls) / PER_MAP)):
        name = f"sitemap-{n+1}.xml"; maps.append(name)
        body = "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{DATE}</lastmod></url>" for u in urls[n*PER_MAP:(n+1)*PER_MAP])
        write(name, f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>')
    idx = "".join(f"<sitemap><loc>{BASE}/{m}</loc><lastmod>{DATE}</lastmod></sitemap>" for m in maps)
    write("sitemap-index.xml", f'<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{idx}</sitemapindex>')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap-index.xml\n")
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    write(f"{KEY}.txt", KEY)
    write("app.js", JS)
    write("urls.txt", "\n".join(BASE + u for u in urls))
    print(f"Done: {len(urls)} URLs, {len(maps)} sitemaps")
    if not LIVE:
        print("WARNING: placeholder number, so Call/WhatsApp buttons are hidden. Set WHATSAPP=91XXXXXXXXXX")

def ping():
    with open(os.path.join(OUT, "urls.txt"), encoding="utf-8") as f:
        urls = f.read().split("\n")
    for i in range(0, len(urls), PER_MAP):
        payload = {"host": BASE.split("//")[1], "key": KEY, "keyLocation": f"{BASE}/{KEY}.txt", "urlList": urls[i:i+PER_MAP]}
        req = urllib.request.Request("https://api.indexnow.org/indexnow", json.dumps(payload).encode(), {"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=20) as res:
                print("IndexNow", res.status)
        except Exception as exc:
            print("IndexNow failed:", exc)

if __name__ == "__main__":
    ping() if "ping" in sys.argv[1:] else build()

# GOOGLE_SEARCH_CONSOLE_ALL_PAGES
from pathlib import Path as _GSCPath

_gsc_tag = '<meta name="google-site-verification" content="bNEd929pKWnv3eiyLRpK56n4W0SSEIggL_geAzB2jk4">'
_gsc_total = 0
_gsc_skipped = 0

for _gsc_file in _GSCPath("dist").rglob("*.html"):
    try:
        _gsc_html = _gsc_file.read_text(encoding="utf-8")
        if _gsc_tag not in _gsc_html:
            _gsc_head = _gsc_html.lower().find("<head")
            if _gsc_head < 0:
                _gsc_skipped += 1
                continue
            _gsc_end = _gsc_html.find(">", _gsc_head)
            if _gsc_end < 0:
                _gsc_skipped += 1
                continue
            _gsc_html = _gsc_html[:_gsc_end + 1] + "\\n" + _gsc_tag + _gsc_html[_gsc_end + 1:]
            _gsc_file.write_text(_gsc_html, encoding="utf-8")
        _gsc_total += 1
    except Exception as _gsc_error:
        print("GSC error:", _gsc_file, _gsc_error)

print("Google verification pages:", _gsc_total)
print("Pages without head:", _gsc_skipped)
