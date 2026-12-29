#!/usr/bin/env python3
"""Génère le site FBM dans public/ : copie les pages, puis construit /actualites/ à partir de articles/*.md.

Format d'un article (articles/AAAA-MM-JJ-slug.md) :
---
title: Titre de l'article
date: 2026-12-08
description: Une phrase de résumé (vignette WhatsApp / Facebook)
image: /img/articles/slug.jpg
---
Texte en Markdown simple : paragraphes, ## sous-titres, listes "- ", **gras**, [liens](url).
"""
import os, re, shutil, html, glob, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
SITE = "https://fondationbuleremoise.org"
SKIP = {"public", "articles", "build.py", "netlify.toml", ".git", ".gitignore", "README.md", "templates", "tools"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
ADH_WA = "https://wa.me/243829962564?text=Bonjour%20Fondation%20Bulere%20Mo%C3%AFse%2C%20j%27ai%20une%20question%20%3A%20"


def date_fr(d):
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m.group(2)}"' + (' target="_blank" rel="noopener"' if m.group(2).startswith("http") else "") + f">{m.group(1)}</a>", t)
    return t


def md(text):
    out, para, lst = [], [], None
    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if lst:
            tag = lst[0]; out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in lst[1]) + f"</{tag}>"); lst = None
    for line in text.splitlines():
        s = line.strip()
        if not s:
            flush(); continue
        if s.startswith("## "):
            flush(); out.append("<h2>" + inline(s[3:]) + "</h2>"); continue
        m = re.match(r"^(- |\d+\. )(.*)", s)
        if m:
            if para: flush()
            tag = "ul" if m.group(1) == "- " else "ol"
            if not lst or lst[0] != tag:
                flush(); lst = (tag, [])
            lst[1].append(m.group(2)); continue
        if lst: flush()
        para.append(s)
    flush()
    return "\n".join(out)


def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    meta = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M))
    meta["body"] = m.group(2)
    meta["slug"] = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", os.path.splitext(os.path.basename(path))[0])
    meta["d"] = datetime.date.fromisoformat(meta["date"])
    return meta


CSS = """
:root{--paper:#F5F8F2;--card:#fff;--ink:#16241A;--muted:#4B5E50;--line:#CBD8C7;--green:#077A0C;--forest:#0D3A17;--on:#EAF5E6;
--display:"Barlow Condensed","Arial Narrow",Impact,sans-serif;--body:"Source Sans 3","Segoe UI",Roboto,Helvetica,Arial,sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:1.08rem/1.65 var(--body)}
a{color:var(--green)}header{background:var(--forest);color:var(--on)}
.wrap{max-width:760px;margin:0 auto;padding:0 1.1rem}.top{display:flex;justify-content:space-between;align-items:center;padding:.8rem 0;gap:1rem}
.brand{display:flex;align-items:center;gap:.6rem;color:var(--on);text-decoration:none;font-family:var(--display);font-size:1.3rem;font-weight:700}
.brand img{width:40px;background:#fff;border-radius:50%;padding:4px}
.btn{display:inline-block;background:#FACC15;color:#16241A;font-weight:700;text-decoration:none;padding:.6rem 1.1rem;border-radius:999px}
.btn.wa{background:#25D366;color:#06301A}.btn.fb{background:#1877F2;color:#fff}
h1{font-family:var(--display);font-size:2.3rem;line-height:1.1;margin:1.6rem 0 .4rem}h2{font-family:var(--display);font-size:1.6rem;margin:1.8rem 0 .3rem}
.meta{color:var(--muted);font-size:.95rem}.cover{width:100%;border-radius:14px;margin:1rem 0;aspect-ratio:1200/630;object-fit:cover}
.share{display:flex;gap:.6rem;flex-wrap:wrap;margin:1.2rem 0}.cta{background:var(--forest);color:var(--on);border-radius:16px;padding:1.3rem;margin:2rem 0}
.cta h2{margin-top:0;color:#FACC15}.cta a{color:#fff}.list{display:grid;gap:1rem;margin:1.5rem 0 3rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;display:block}
.card img{width:100%;aspect-ratio:1200/630;object-fit:cover;display:block}.card div{padding:.9rem 1rem}.card h3{font-family:var(--display);font-size:1.45rem;margin:0 0 .2rem;line-height:1.15}
footer{background:var(--forest);color:var(--on);padding:1.5rem 0;font-size:.9rem;margin-top:3rem}footer a{color:var(--on)}
"""


def page(title, desc, url, image, body, kind="website"):
    img = SITE + image if image.startswith("/") else image
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} – Fondation Bulere Moïse</title>
<meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{url}"><link rel="icon" href="/img/mark.png">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="Fondation Bulere Moïse ASBL">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Source+Sans+3:wght@400;600;700&display=swap">
<style>{CSS}</style></head><body>
<header><div class="wrap top"><a class="brand" href="/"><img src="/img/mark.png" alt="">FBM · Actualités</a><a class="btn" href="/#adherer">Adhérer</a></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">© {datetime.date.today().year} Fondation Bulere Moïse ASBL — Bâtir la paix, construire l'avenir. Beni, Nord-Kivu (RDC).<br>
<a href="/">Accueil</a> · <a href="/actualites/">Actualités</a> · <a href="/liens/">Tous nos réseaux</a> · <a href="/confidentialite/">Confidentialité</a> · WhatsApp +243 829 962 564</div></footer>
</body></html>"""


CTA = f"""<section class="cta"><h2>Jiunge nasi · Rejoignez la FBM</h2>
<p>Carte de membre : <strong>5 $</strong> · Cotisation : <strong>1 $ par mois</strong>.<br>
Paiement : M-Pesa 0829 962 564 ou Airtel Money 0978 498 995 (au nom de Bulere Subiri Moïse, président), puis envoyez la référence sur WhatsApp.</p>
<p><a class="btn" href="/#adherer">Adhérer en ligne</a> <a class="btn wa" href="{ADH_WA}" target="_blank" rel="noopener">Poser une question sur WhatsApp</a></p></section>"""


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for name in os.listdir(ROOT):
        if name in SKIP or name.startswith("."):
            continue
        src = os.path.join(ROOT, name)
        (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, os.path.join(OUT, name))
    if os.path.exists(os.path.join(ROOT, "_headers")):
        shutil.copy2(os.path.join(ROOT, "_headers"), os.path.join(OUT, "_headers"))

    today = datetime.date.today()
    arts = [parse(p) for p in glob.glob(os.path.join(ROOT, "articles", "*.md"))]
    arts = sorted([a for a in arts if a["d"] <= today], key=lambda a: a["d"], reverse=True)
    for a in arts:
        url = f"{SITE}/actualites/{a['slug']}/"
        wa = "https://wa.me/?text=" + __import__("urllib.parse").parse.quote(f"{a['title']}\n{url}")
        fb = "https://www.facebook.com/sharer/sharer.php?u=" + __import__("urllib.parse").parse.quote(url)
        body = f"""<article><h1>{html.escape(a['title'])}</h1><p class="meta">{date_fr(a['d'])} · Fondation Bulere Moïse</p>
<img class="cover" src="{a['image']}" alt="">
<div class="share"><a class="btn wa" href="{wa}" target="_blank" rel="noopener">Partager sur WhatsApp</a><a class="btn fb" href="{fb}" target="_blank" rel="noopener">Partager sur Facebook</a></div>
{md(a['body'])}
{CTA}
<div class="share"><a class="btn wa" href="{wa}" target="_blank" rel="noopener">Partager sur WhatsApp</a></div>
<p><a href="/actualites/">← Toutes les actualités</a></p></article>"""
        d = os.path.join(OUT, "actualites", a["slug"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(a["title"], a["description"], url, a["image"], body, "article"))

    # Accueil : les 3 derniers articles, juste sous la première image
    home = os.path.join(OUT, "index.html")
    h = open(home, encoding="utf-8").read()
    news = "".join(f"""<a href="/actualites/{a['slug']}/"><img src="{a['image']}" alt="" loading="lazy"><div><h3>{html.escape(a['title'])}</h3><span>{date_fr(a['d'])}</span></div></a>""" for a in arts[:3])
    bloc = f'<section id="actualites" class="tint"><div class="wrap"><p class="eyebrow">Actualités</p><h2>Les dernières nouvelles de la FBM</h2><div class="news">{news}</div><p class="news-more"><a class="btn btn-primary" href="/actualites/">Voir toutes les actualités</a></p></div></section>' if arts else ""
    open(home, "w", encoding="utf-8").write(h.replace("<!--ACTUALITES-->", bloc))

    cards = "".join(f"""<a class="card" href="/actualites/{a['slug']}/"><img src="{a['image']}" alt="" loading="lazy"><div>
<h3>{html.escape(a['title'])}</h3><span class="meta">{date_fr(a['d'])}</span><p>{html.escape(a['description'])}</p></div></a>""" for a in arts)
    body = f"<h1>Actualités de la FBM</h1><p class='meta'>Les nouvelles de la Fondation Bulere Moïse et de ses membres à Beni.</p><div class='list'>{cards}</div>{CTA}"
    os.makedirs(os.path.join(OUT, "actualites"), exist_ok=True)
    open(os.path.join(OUT, "actualites", "index.html"), "w", encoding="utf-8").write(
        page("Actualités", "Les nouvelles de la Fondation Bulere Moïse ASBL à Beni, Nord-Kivu.", f"{SITE}/actualites/", "/img/hero.jpg", body))

    urls = [f"{SITE}/", f"{SITE}/actualites/", f"{SITE}/liens/", f"{SITE}/confidentialite/"] + [f"{SITE}/actualites/{a['slug']}/" for a in arts]
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"OK : {len(arts)} article(s) publiés dans public/")


if __name__ == "__main__":
    main()
