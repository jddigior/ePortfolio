"""Static site generator for jonathandigiorgio.com.

Run:  python build.py
Writes index.html, projects/<slug>/index.html, 404.html and resized images in assets/img/.
Source images live in _src/. Content lives in content.py.
"""
import html
import os
import re

from PIL import Image

import content as C

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "_src")
OUT_IMG = os.path.join(ROOT, "assets", "img")
SITE = "https://www.jonathandigiorgio.com"

# --------------------------------------------------------------------------- images

_meta = {}


def process_images():
    os.makedirs(OUT_IMG, exist_ok=True)
    wanted = set()
    for key, spec in C.IMAGES.items():
        src = os.path.join(SRC, spec["src"])
        im = Image.open(src).convert("RGB")
        if spec.get("crop"):
            l, t, r, b = spec["crop"]
            W, H = im.size
            im = im.crop((int(l * W), int(t * H), int(r * W), int(b * H)))
        W, H = im.size
        widths = [w for w in spec.get("widths", (800, 1600)) if w < W]
        widths.append(min(W, max(spec.get("widths", (800, 1600)))))
        widths = sorted(set(widths))
        files = []
        for w in widths:
            name = f"{key}-{w}.webp"
            wanted.add(name)
            path = os.path.join(OUT_IMG, name)
            if not os.path.exists(path) or os.path.getmtime(path) < os.path.getmtime(src) or os.path.getmtime(path) < os.path.getmtime(os.path.join(ROOT, "content.py")):
                h = round(H * w / W)
                im.resize((w, h), Image.LANCZOS).save(path, "WEBP", quality=spec.get("q", 80), method=6)
            files.append((w, name))
        _meta[key] = {"w": W, "h": H, "files": files}
    for f in os.listdir(OUT_IMG):
        if f not in wanted:
            os.remove(os.path.join(OUT_IMG, f))


def img(key, alt, sizes="100vw", cls="", eager=False, prefix=""):
    m = _meta[key]
    srcset = ", ".join(f"{prefix}assets/img/{n} {w}w" for w, n in m["files"])
    default = m["files"][min(1, len(m["files"]) - 1)][1] if len(m["files"]) > 1 else m["files"][0][1]
    attrs = [
        f'src="{prefix}assets/img/{default}"',
        f'srcset="{srcset}"',
        f'sizes="{sizes}"',
        f'width="{m["w"]}" height="{m["h"]}"',
        f'alt="{html.escape(alt, quote=True)}"',
        'decoding="async"',
        'fetchpriority="high"' if eager else 'loading="lazy"',
    ]
    if cls:
        attrs.append(f'class="{cls}"')
    return f"<img {' '.join(attrs)}>"


def largest(key, prefix=""):
    return f"{prefix}assets/img/{_meta[key]['files'][-1][1]}"


def plate(key, alt, caption="", n=None, prefix="", sizes="(min-width: 1100px) 900px, 100vw", fill=False, zoom=True, cls="", eager=False):
    """A figure on a neutral plate. Small images are never stretched past native width."""
    m = _meta[key]
    inner = img(key, alt, sizes=sizes, prefix=prefix, eager=eager)
    style = "" if fill else f' style="--nat:{m["w"]}px"'
    if zoom:
        inner = f'<a class="zoom" href="{largest(key, prefix)}" data-caption="{html.escape(caption, quote=True)}" aria-label="Open full size: {html.escape(alt, quote=True)}">{inner}</a>'
    label = f'<span class="fig-n">FIG. {n}</span> ' if n else ""
    cap = f"<figcaption>{label}{caption}</figcaption>" if caption or n else ""
    klass = "plate" + (" fill" if fill else "") + (f" {cls}" if cls else "")
    return f'<figure class="{klass}"{style}>{inner}{cap}</figure>'


# --------------------------------------------------------------------------- layout

def head(title, desc, prefix, path, og_img):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="color-scheme" content="light dark">
<script>document.documentElement.classList.add("js")</script>
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="{SITE}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}favicon.ico?v=4" sizes="48x48">
<link rel="icon" href="{prefix}favicon.svg?v=4" type="image/svg+xml">
<link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">
<link rel="preload" href="{prefix}assets/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}assets/site.css?v={C.VERSION}">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-ZJ9CX0GBKX"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-ZJ9CX0GBKX');</script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
"""


ICONS = {
    "up-right": "M5 19 19 5M5 5h14v14",
    "right": "M3 12h18m-7-7 7 7-7 7",
    "down": "M12 3v18m-7-7 7 7 7-7",
    "mail": "M2 5h20v14H2z M2 5l10 8 10-8",
    "cube": "m12 2 9 5v10l-9 5-9-5V7z M3 7l9 5 9-5m-9 5v10",
    "play": "M9 7.5v9l7-4.5z M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0",
    "close": "M5 5l14 14M5 19 19 5",
    "menu": "M2 8h20M2 16h20",
    "linkedin": "M3 3h18v18H3z M7 10v7m0-10v.25M11 17v-7m0 3a3 3 0 0 1 6 0v4",
    "github": ("M9 22v-3.5c-3.6 1-4-1.6-4-1.6-.5-1.2-1.4-1.6-1.4-1.6M15 22v-3.7c0-1-.3-1.7-.8-2.1"
               " 2.9-.4 5.9-1.4 5.9-6.3 0-1.4-.5-2.6-1.3-3.5.1-.4.6-1.8-.1-3.6 0 0-1.1-.4-3.7 1.3"
               "a13 13 0 0 0-6 0C6.4 2.4 5.3 2.8 5.3 2.8c-.7 1.8-.2 3.2-.1 3.6a5 5 0 0 0-1.3 3.5"
               "c0 4.9 3 5.9 5.9 6.3-.5.4-.8 1.2-.8 2.3"),
}


def icon(name):
    return (f'<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[name]}"/></svg>')


def header(prefix, current=""):
    home = prefix or "./"
    selected = ' aria-current="page"' if current == "projects" else ""
    return f"""<header class="site-head">
  <div class="wrap head-row">
    <a class="wordmark" href="{home}" aria-label="JDG. Jonathan Di Giorgio home">JDG<span>.</span></a>
    <button class="menu-toggle" aria-label="Menu" aria-controls="nav" aria-expanded="false">{icon("menu")}{icon("close")}</button>
    <nav class="nav" id="nav" aria-label="Main">
      <a href="{prefix}projects/"{selected}>Projects</a>
      <a href="{prefix}#work">Experience</a>
      <a href="{prefix}#about">About</a>
      <a href="#contact">Contact</a>
    </nav>
    <a class="nav-cta" href="{prefix}{C.RESUME}" target="_blank" rel="noopener">Resume {icon("up-right")}</a>
  </div>
</header>
"""


def footer(prefix):
    return f"""<footer class="site-foot" id="contact">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <p class="foot-line">I'm looking for full-time robotics and mechanical design roles starting summer 2027.</p>
        <a class="foot-mail" href="mailto:{C.EMAIL}">{C.EMAIL}</a>
      </div>
      <ul class="foot-links">
        <li><a href="{C.LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li>
        <li><a href="{prefix}{C.RESUME}" target="_blank" rel="noopener">Resume (PDF)</a></li>
        <li><a href="{C.GITHUB}" target="_blank" rel="noopener">GitHub</a></li>
      </ul>
    </div>
    <div class="foot-base"><span>© 2026 Jonathan Di Giorgio</span><a href="#top">Back to top ↑</a></div>
  </div>
</footer>
<dialog class="lightbox" aria-label="Image viewer">
  <button class="lb-close" type="button">Close</button>
  <button class="lb-prev" type="button" aria-label="Previous image">←</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-next" type="button" aria-label="Next image">→</button>
</dialog>
<script src="{prefix}assets/site.js?v={C.VERSION}" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------- home

def project_grid(projects, prefix=""):
    cards = []
    for i, pr in enumerate(projects):
        cover = pr.get("index_cover", pr["cover"])
        media = img(cover, "", sizes="(max-width: 640px) 92vw, (max-width: 930px) 44vw, 400px",
                    prefix=prefix, eager=i < 3) if cover else C.COLLAR_SVG
        cards.append(f"""<li data-category="{pr['category']}">
      <a class="card" href="{prefix}projects/{pr['slug']}/">
        <div class="card-media {pr['slug']}">{media}</div>
        <p class="card-type">{pr['kind']}</p>
        <h3>{pr['title']} {icon('up-right')}</h3>
        <p class="card-desc">{pr['short']}</p>
      </a>
    </li>""")
    return f'<ul class="project-grid">{"".join(cards)}</ul>'


def build_gallery():
    p = "../"
    categories = dict.fromkeys(pr["category"] for pr in C.PROJECTS)
    buttons = "".join(f'<button type="button" aria-pressed="false">{name}</button>' for name in categories)
    write("projects/index.html", head("Projects · Jonathan Di Giorgio", C.SITE_DESC, p, "/projects/", largest("hero"))
          + header(p, "projects") + f"""<main class="wrap gallery" id="main">
    <h1>Projects</h1>
    <div class="filters" role="group" aria-label="Filter projects">
      <button type="button" aria-pressed="true">All</button>{buttons}
      <span role="status">{len(C.PROJECTS)} projects</span>
    </div>
    <h2 class="sr-only">Project list</h2>
    {project_grid(C.PROJECTS, p)}
</main>""" + footer(p))


def arm_demo():
    clips = "".join(f'<button data-video="{name}" data-description="{desc}" aria-pressed="false">{title}</button>'
                    for name, title, desc in C.DEMO)
    return f"""<dialog class="demo" aria-label="Axon V2 test footage">
    <div class="demo-head">Axon V2 in motion<button aria-label="Close demo">{icon('close')}</button></div>
    <video playsinline muted controls preload="none"></video>
    <div class="demo-controls">{clips}</div>
    <p aria-live="polite"></p>
  </dialog>"""


def build_home():
    p = ""
    out = [head("Jonathan Di Giorgio · Mechanical Engineering & Robotics", C.SITE_DESC, p, "/", largest("hero"))]
    out.append(header(p))
    by_slug = {pr["slug"]: pr for pr in C.PROJECTS}
    featured = [by_slug[slug] for slug in C.FEATURED]
    out.append(f"""<main id="main">
<section class="hero">
  <div class="wrap hero-layout">
    <div class="intro">
      <p class="discipline">{C.PITCH}</p>
      <h1>Jonathan<br>Di Giorgio<span>.</span></h1>
      <p class="pitch">{C.HERO_SUB}</p>
      <div class="hero-links">
        <a class="btn" href="#projects">View projects {icon("down")}</a>
        <div class="social">
          <a href="{C.LINKEDIN}" target="_blank" rel="noopener" aria-label="LinkedIn">{icon('linkedin')}</a>
          <a href="{C.GITHUB}" target="_blank" rel="noopener" aria-label="GitHub">{icon('github')}</a>
          <a href="mailto:{C.EMAIL}" aria-label="Email Jonathan">{icon('mail')}</a>
        </div>
      </div>
    </div>
    <figure class="drawing">
      <!-- Follow the CAD silhouette so the drawing grid stops at the part edges. -->
      <svg width="0" height="0" aria-hidden="true" style="position:absolute">
        <defs><clipPath id="arm-outline" clipPathUnits="objectBoundingBox">
          <path transform="scale(.001 .0013226) translate(-8 -8)" fill-rule="evenodd" clip-rule="evenodd"
            d="M26 586 L50 513 109 462 Q120 451 141 454 L321 491 262 358 Q242 311 282 283 L330 243 348 234
               468 96 Q470 83 486 68 L516 43 Q529 33 547 32 Q575 18 606 39 Q633 60 636 98 L645 106
               661 102 681 129 701 143 697 151 709 161 716 156 Q727 165 748 170 Q766 175 788 199
               L879 286 Q902 318 872 350 L873 363 865 377 875 379 Q913 368 927 440 Q952 432 951 455
               L946 457 951 478 959 479 961 496 992 561 991 589 985 600 970 594 933 518 942 511 940 498
               925 501 912 515 902 565 912 564 950 641 948 650 928 649 907 641 879 584 884 580 858 550
               Q843 555 846 536 L851 510 819 470 795 476 781 448 811 416 826 409 Q796 420 766 399
               L663 322 Q640 306 622 270 L624 262 611 253 606 258 559 227 560 214 550 204 493 267 487 269
               438 323 450 329 475 390 475 406 487 411 506 458 516 478 534 539 567 676 538 709
               Q531 720 509 724 L429 738 Q415 740 391 733 L277 705 31 595 Q24 593 26 586 Z"/>
        </clipPath></defs>
      </svg>
      <div class="model">
        {img("axon-iso", "CAD model of the six-axis Axon V2 arm with a parallel gripper", sizes="(max-width: 760px) 78vw, (min-width: 1360px) 560px, 42vw", eager=True)}
        <a class="callout shoulder" href="projects/axon-v2/#sub-2"><span>Cycloidal gearbox</span></a>
        <a class="callout wrist" href="projects/axon-v2/#sub-4"><span>Differential wrist</span></a>
        <a class="callout fingers" href="projects/axon-v2/#sub-5"><span>Fin-ray gripper</span></a>
      </div>
      <figcaption>
        <a href="projects/axon-v2/">{icon("cube")} Axon V2 <span>6-DOF robotic arm</span> {icon('up-right')}</a>
        <a class="watch" href="projects/axon-v2/#verification">{icon("play")} Watch demo</a>
      </figcaption>
    </figure>
  </div>
  {arm_demo()}
</section>
<section class="section wrap" id="projects">
  <header class="sec-head">
    <h2>Featured projects</h2>
    <a href="projects/">View all projects {icon("right")}</a>
  </header>
  {project_grid(featured)}
</section>
""")

    # experience
    roles = []
    for r in C.ROLES:
        figs = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in r.get("figures", []))
        figs = f'<dl class="figures">{figs}</dl>' if figs else ""
        pts = "".join(f"<li>{x}</li>" for x in r["points"])
        link = f'<p class="role-link"><a href="{r["link"][0]}">{r["link"][1]}</a></p>' if r.get("link") else ""
        quote = ""
        if r.get("quote"):
            quote = f'<blockquote class="rec"><p>"{r["quote"][0]}"</p><cite>{r["quote"][1]}</cite></blockquote>'
        anchor = f' id="{r["id"]}"' if r.get("id") else ""
        roles.append(f"""
      <article class="role"{anchor}>
        <p class="role-when"><b>{r["dates"]}</b>{r["place"]}</p>
        <div class="role-body">
          <h3>{r["company"]}</h3>
          <p class="role-title">{r["title"]}</p>
          <p class="role-lead">{r["lead"]}</p>
          {figs}
          <details class="role-more">
            <summary><span class="more">Role details</span><span class="less">Hide details</span></summary>
            <ul class="ticks">{pts}</ul>
            {quote}
            <p class="tools">{r["tools"]}</p>
          </details>
          {link}
        </div>
      </article>""")
    teams = "".join(
        f'<li><span class="t-name">{t["name"]}</span><span class="t-role">{t["role"]}</span><span class="t-when">{t["dates"]}</span>'
        + (f'<a class="t-link" href="{t["href"]}">{t["link"]}</a>' if t.get("href") else f'<span class="t-note">{t["note"]}</span>')
        + "</li>"
        for t in C.TEAMS
    )
    out.append(f"""
<section class="section" id="work">
  <div class="wrap">
    <header class="sec-head">
      <h2>Experience</h2>
      <a href="{C.RESUME}" target="_blank" rel="noopener">Resume (PDF) {icon("up-right")}</a>
    </header>
    <div class="roles">{"".join(roles)}
    </div>
    <div class="teams">
      <h3 class="sub-h">Student design teams</h3>
      <ul class="team-list">{teams}</ul>
    </div>
  </div>
</section>
""")

    # about
    awards = "".join(f"<li>{a}</li>" for a in C.AWARDS)
    certs = "".join(f"<li>{a}</li>" for a in C.CERTS)
    skills = "".join(f"<div><h4>{k}</h4><p>{v}</p></div>" for k, v in C.SKILLS)
    bio = "".join(f"<p>{x}</p>" for x in C.BIO)
    out.append(f"""
<section class="section" id="about">
  <div class="wrap">
    <header class="sec-head">
      <h2>About me</h2>
    </header>
    <div class="about">
      <div class="bio">{bio}
        <p>I graduate in April 2027 and am looking for full-time roles in robotics and mechanical design starting that summer. I’m a Canadian citizen eligible for TN status in the US.</p>
      </div>
      <div class="edu">
        <h3>University of Waterloo</h3>
        <p class="edu-deg">BASc, Mechanical Engineering, Mechatronics option<br>Sept 2022 to April 2027</p>
        <p class="edu-avg"><span>96.0%</span> cumulative average</p>
        <h4>Awards</h4><ul class="plain">{awards}</ul>
        <h4>Certifications</h4><ul class="plain">{certs}</ul>
      </div>
    </div>
    <div class="skills">{skills}</div>
  </div>
</section>
""")
    out.append("</main>")
    out.append(footer(p))
    write("index.html", "".join(out))


# --------------------------------------------------------------------------- project pages

def build_project(i, pr):
    p = "../../"
    slug = pr["slug"]
    og = largest(pr["cover"]) if pr["cover"] else largest("hero")
    out = [head(f'{pr["title"]} · Jonathan Di Giorgio', pr["short"], p, f"/projects/{slug}/", og)]
    out.append(header(p, "projects"))
    meta = "".join(f'<div class="tb-cell"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in pr["meta"])
    figs = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in pr.get("figures", []))
    figs = f'<dl class="figures big">{figs}</dl>' if figs else ""
    if "hero_html" in pr:
        hero = pr["hero_html"]
    elif pr["cover"]:
        hero = plate(pr.get("hero", pr["cover"]), pr.get("hero_alt", pr["cover_alt"]), pr.get("hero_caption", ""), n=1, prefix=p, fill=pr.get("hero_fill", True), sizes="(min-width: 900px) 580px, 100vw", eager=True)
    else:
        hero = ""
    body = pr["body"](lambda *a, **k: plate(*a, prefix=p, **k), p)
    links = "".join(f'<a href="{(p + h) if not h.startswith("http") else h}" target="_blank" rel="noopener">{t}</a>' for t, h in pr.get("links", []))
    links = f'<div class="ext">{links}</div>' if links else ""
    if slug == "axon-v2":
        links += '<div class="ext"><a href="#subsystems">Explore subsystems ↓</a><a href="#verification">Test results ↓</a></div>'
    prev_p = C.PROJECTS[i - 1]
    next_p = C.PROJECTS[(i + 1) % len(C.PROJECTS)]
    out.append(f"""<main id="main" class="proj">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}projects/">← All projects</a><span>{i + 1:02d} of {len(C.PROJECTS):02d}</span></nav>
    <div class="overview">
      <header class="proj-head">
        <p class="proj-kind">{pr["kind"]}</p>
        <h1>{pr["title"]}</h1>
        <p class="proj-lede">{pr["lede"]}</p>
        <dl class="title-block">{meta}</dl>
{links}
      </header>
      <div class="proj-hero">{hero}</div>
    </div>
    {figs}
  </div>
  <div class="wrap proj-body">
    {body}
  </div>
  <nav class="wrap pager" aria-label="More projects">
    <a href="../{prev_p["slug"]}/"><span>Previous</span>{prev_p["title"]}</a>
    <a href="../{next_p["slug"]}/" class="next"><span>Next</span>{next_p["title"]}</a>
  </nav>
</main>
""")
    out.append(footer(p))
    page = "".join(out)
    write(f"projects/{slug}/index.html", page)


def build_404():
    p = "/"
    out = [head("Page not found · Jonathan Di Giorgio", C.SITE_DESC, p, "/404", largest("hero"))]
    out.append(header(p))
    out.append(f"""<main id="main" class="proj"><div class="wrap nf">
<h1>That page doesn't exist.</h1>
<p>It may have moved when I rebuilt the site. <a href="/">Go to the home page</a> or <a href="/projects/">browse projects</a>.</p>
</div></main>""")
    out.append(footer(p))
    write("404.html", "".join(out))


def write(rel, text):
    # Figure numbers ("FIG. 3") read as template chrome on a portfolio; captions stand on their own.
    text = re.sub(r'<span class="fig-n">[^<]*</span>\s*', "", text)
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


if __name__ == "__main__":
    process_images()
    C.bind(img=img, largest=largest)
    # Remove the generated page for a project marked hidden.
    published = {pr["slug"] for pr in C.PROJECTS}
    for slug in C.HIDDEN_SLUGS - published:
        old_page = os.path.join(ROOT, "projects", slug, "index.html")
        if os.path.isfile(old_page):
            os.remove(old_page)
    build_home()
    build_gallery()
    for i, pr in enumerate(C.PROJECTS):
        build_project(i, pr)
    build_404()
    urls = ["/", "/projects/"] + [f"/projects/{p['slug']}/" for p in C.PROJECTS]
    NL = "\n"
    locs = "".join(f"  <url><loc>{SITE}{u}</loc></url>{NL}" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>{NL}<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{NL}{locs}</urlset>{NL}')
    write("robots.txt", f"User-agent: *{NL}Allow: /{NL}Sitemap: {SITE}/sitemap.xml{NL}")
    print("built", 3 + len(C.PROJECTS), "pages,", sum(len(m["files"]) for m in _meta.values()), "images")
