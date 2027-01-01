"""Put the site navigation (tools/nav.py) into the Kenya analysis pages and their templates, and into
the M-Pesa tool.

    python tools/kenya_nav.py [--repos ..]

The analysis pages live in their own repositories and carry their CSS inline, so each still opens
as a single file. This writes the side bar, Back, and the Kenya series links into each template and
into the page built from it (the page is the template with data filled in, so both get the same
change and the next rebuild keeps it). Run it again whenever tools/nav.py changes: the block sits
between mp-nav markers and is replaced in place. The first run replaces the older top header.

The M-Pesa tool (its own repository) has a content security policy that allows no inline CSS or
script, so it gets the same navigation markup between the same markers, with the CSS and script
written beside it as lib/nav.css and lib/nav.js.
"""
import argparse, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nav import SITE, KENYA, CLAIMS, MPESA, NAV_CSS, NAV_JS, nav_html, series_html

PAGES = [("lossmap", "Loss map", "ira-kenya-insurance/page/kenya-insurance-loss-map.html", ["ira-kenya-insurance/page/template.html"]),
         ("structure", "Market structure", "ira-kenya-insurance/page/kenya-insurance-market-structure.html", ["ira-kenya-insurance/page/structure_template.html"]),
         ("flows", "Reinsurance flows", "ira-kenya-insurance/page/kenya-insurance-reinsurance-flows.html", ["ira-kenya-insurance/page/reinsurance_template.html"]),
         ("scorecard", "Cedant scorecard", "ira-kenya-reinsurance/page/kenya-cedant-scorecard.html", ["ira-kenya-reinsurance/page/template.html"]),
         ("explorer", "Insurer explorer", "ira-kenya-data/explorer/kenya-insurer-explorer.html", ["ira-kenya-data/explorer/template.html"]),
         # analysis 2: one page, so it has no series strip
         ("claims", "Claims settlement", "ira-kenya-insurance/page/kenya-claims-settlement.html", ["ira-kenya-insurance/page/claims_template.html"])]

NURU = (Path(__file__).resolve().parent.parent / "assets" / "nuru.css").read_text(encoding="utf-8")


def theme_css(font_url=None):
    """The NuruOps theme for the analysis pages, from assets/nuru.css: the typeface, the neutral and gold tokens
    of both themes, and the navigation. The gain, loss and grade colors of the charts stay each page's own."""
    font = re.search(r"@font-face\{.*?\}", NURU, re.S).group(0).replace('url("/assets/', f'url("{SITE}/assets/')
    if font_url:
        font = re.sub(r'url\("[^"]*"\)', f'url("{font_url}")', font)
    keep = ("ground", "surface", "sunk", "ink", "ink-2", "muted", "rule", "rule-soft", "rule-strong", "accent", "accent-soft", "on-accent", "side")

    def tokens(sel):
        body = NURU[NURU.index(sel):]
        body = body[body.index("{") + 1:body.index("}")]
        return "".join(f"{m.group(0)};" for m in re.finditer(r"--([\w-]+):[^;]+", body) if m.group(1) in keep)

    stack = '"Archivo","Helvetica Neue",Arial,sans-serif'
    fonts = "".join(f"--{f}:{stack};" for f in ("serif", "ui", "display", "display-sc", "script", "label"))
    nav = NURU[NURU.index("/* navigation */"):NURU.index("@media print")]
    return f"""
/* the NuruOps theme, from assets/nuru.css */
{font}
:root,:root[data-theme="dark"]{{{tokens(':root,:root[data-theme="dark"]')}}}
:root[data-theme="light"]{{{tokens(':root[data-theme="light"],')}--series:#c77a00}}
:root,:root[data-theme="light"],:root[data-theme="dark"]{{{fonts}--grain:none;--fox:transparent;--hatch-line:transparent}}
body{{background-image:none}}body::before{{display:none}}
h1,h2{{font-stretch:80%;font-weight:800;letter-spacing:-.012em;line-height:1.04}}
h3{{font-stretch:88%;font-weight:700}}
.mp-nm,.bn .v,.stat .v,.kpi .v{{font-stretch:80%;font-weight:800;letter-spacing:-.01em}}.mp-ch-line{{font-style:normal}}
.eyebrow{{letter-spacing:0;text-transform:none;font-size:15px;font-weight:600;color:var(--accent)}}
th,.stat .k{{letter-spacing:0;text-transform:none}}
.sechead{{border-top:2.5px solid var(--ink)}}footer{{border-top:2.5px solid var(--ink)}}
.panel,.detail,.stat,.seg,.seg button,.formula,.chip{{border-radius:0;outline:0}}
{nav}"""


# The side bar and series strip come from nav.py; these two only matter on the analysis pages.
SUB_CSS = """
.tip{z-index:40}
@media print{body::before{display:none}body{background-image:none}}
"""
# Each page goes to one column below a viewport width of its own (900px, or 860px for the explorer).
# From 861px the side bar takes 240px, so the same rules must also apply while the space left beside
# the side bar is below that width: up to 900 + 240 = 1140px (1100px for the explorer).
_ONE_COL = ".hero,.grid2,.method{grid-template-columns:minmax(0,1fr)}.stamp{text-align:left}"
SIDE_CSS = {
    "lossmap": f"@media (min-width:861px) and (max-width:1140px){{{_ONE_COL}}}\n",
    "structure": f"@media (min-width:861px) and (max-width:1140px){{{_ONE_COL}}}\n",
    "flows": f"@media (min-width:861px) and (max-width:1140px){{{_ONE_COL}}}\n",
    "claims": f"@media (min-width:861px) and (max-width:1140px){{{_ONE_COL}}}\n",
    "scorecard": ("@media (min-width:861px) and (max-width:1140px){.split{grid-template-columns:1fr}.detail{position:static}"
                  ".summary{grid-template-columns:repeat(2,minmax(0,1fr))}.summary .kpi:first-child{grid-column:1 / -1}"
                  ".grid2,.method{grid-template-columns:1fr}.stamp{text-align:left}}\n"
                  # its sticky detail panel stays below the top bar and the series strip
                  "@media (min-width:861px){.detail{top:calc(var(--mp-top) + var(--mp-sub) + 12px)}}\n"),
    "explorer": ("@media (min-width:861px) and (max-width:1100px){.grid2{grid-template-columns:1fr}"
                 ".kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.tabs{margin-left:0}.stamp{text-align:left}}\n"),
}
CSS_START, CSS_END = "/* mp-nav start */\n", "/* mp-nav end */\n"
HTML_START, HTML_END = "<!-- mp-nav start -->\n", "<!-- mp-nav end -->\n"
OLD_CSS = re.compile(r"/\* portfolio header \*/\n.*?@media print\{\.mp-head,\.mp-sub\{display:none\}body::before\{display:none\}body\{background-image:none\}\}\n", re.S)
OLD_HTML = re.compile(r'<header class="mp-head">.*?</header>\n<nav class="mp-sub".*?</nav>\n', re.S)
OLD_JS = re.compile(r"<script>\(function\(\)\{var b=document\.querySelector\('\.mp-theme'\).*?</script>\n?", re.S)
NEW_JS = re.compile(r'<script id="mp-nav-js">.*?</script>', re.S)


def block(key):
    path = (KENYA.get(key) or CLAIMS[key])[0]
    strip = series_html(key, base=SITE) + "\n" if key in KENYA else ""   # the series strip, on the Kenya series pages
    # a skip link first and a target after the navigation, both inside the markers so re-runs stay clean
    return (HTML_START + '<a class="mp-skip" href="#mp-content">Skip to content</a>\n'
            + nav_html(path, "data", base=SITE, up="/kenya-insurance/" if key in KENYA else "/#data") + "\n"
            + strip + '<span id="mp-content" tabindex="-1"></span>\n' + HTML_END)


def between(s, a, b, new):
    i, j = s.index(a), s.index(b) + len(b)
    return s[:i] + new + s[j:]


def apply(path, key):
    s = orig = path.read_text(encoding="utf-8")
    css = CSS_START + NAV_CSS + theme_css() + SUB_CSS + SIDE_CSS[key] + CSS_END
    if CSS_START in s:
        s = between(s, CSS_START, CSS_END, css)
    else:
        s, n = OLD_CSS.subn(lambda m: css, s)
        assert n == 1, f"{path}: old header CSS not found"
    if HTML_START in s:
        s = between(s, HTML_START, HTML_END, block(key))
    else:
        s, n = OLD_HTML.subn(lambda m: block(key), s)
        assert n == 1, f"{path}: old header not found"
    if NEW_JS.search(s):
        s = NEW_JS.sub(lambda m: NAV_JS, s)
    else:
        s, n = OLD_JS.subn(lambda m: NAV_JS + "\n", s)
        assert n == 1, f"{path}: old theme script not found"
    s = re.sub(r'<link rel="preconnect" href="https://fonts\.g[^>]*>\n|<link [^>]*https://fonts\.googleapis\.com/css2[^>]*>\n', "", s)
    # light is the default; the reader's own choice is kept
    s = s.replace("if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}", "document.documentElement.setAttribute('data-theme',t==='dark'?'dark':'light')}")
    s = s.replace(".mp-head,.mp-sub,.wrap{position:relative;z-index:1}", ".mp-sub,.wrap{position:relative;z-index:1}")
    assert "mp-head" not in s, f"{path}: old header left behind"
    bad = sorted({c for c in s if ord(c) > 127} - set(orig))
    assert not bad, f"{path}: new non-ASCII {bad}"
    path.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path}  ok")


# the M-Pesa tool's own boxes and buttons, in the same frames as the rest
MPESA_CSS = """
.card,.drop,.btn,.sechead::before{border-radius:0;outline:0}
.card{background:var(--surface);border:1.5px solid var(--rule-strong)}
.sechead::before{display:none}
.btn{font-weight:700}
"""
MPESA_REPO = "mpesa-statement-to-excel"
GENERATED = "Written by tools/kenya_nav.py in maidenpeter.github.io from tools/nav.py; edit it there, not here."


def mpesa(root):
    """The M-Pesa tool: the navigation markup into index.html, its CSS and script into lib/ as files."""
    repo = root / MPESA_REPO
    if not (repo / "index.html").exists():
        print(f"skip {MPESA_REPO}: not found under {root}")
        return
    page = repo / "index.html"
    s = page.read_text(encoding="utf-8")
    html = (HTML_START + '<a class="mp-skip" href="#mp-content">Skip to content</a>\n'
            + nav_html(MPESA["statement"][0], "data", base=SITE, up="/#mpesa-series") + "\n"
            + '<span id="mp-content" tabindex="-1"></span>\n' + HTML_END)
    s = between(s, HTML_START, HTML_END, html)
    js = re.fullmatch(r'<script id="mp-nav-js">(.*)</script>', NAV_JS, re.S).group(1)
    files = {page: s, repo / "lib" / "nav.css": f"/* The site navigation. {GENERATED} */\n" + NAV_CSS,
             repo / "lib" / "nuru.css": f"/* The NuruOps theme. {GENERATED} */\n" + theme_css("../fonts/archivo.woff2").lstrip() + MPESA_CSS,
             repo / "lib" / "nav.js": f"/* The site navigation: theme switch, Back and the side bar. {GENERATED} */\n" + js + "\n"}
    for path, text in files.items():
        assert all(ord(c) < 128 for c in text), f"{path}: non-ASCII"
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"{path}  ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", default="..", help="folder holding the ira-kenya-* repositories and the M-Pesa tool")
    root = Path(ap.parse_args().repos)
    for key, _, page, templates in PAGES:
        for rel in templates + [page]:
            apply(root / rel, key)
    mpesa(root)


if __name__ == "__main__":
    main()
