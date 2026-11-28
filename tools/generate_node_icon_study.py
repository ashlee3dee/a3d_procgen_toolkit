"""Build a small SVG icon study; no Blender or documentation build required."""

from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "node_icons" / "study-01"
INK = "#191a18"
RED = "#ed3024"
PAPER = "#f1f0eb"


def path(d, color=INK, *, dashed=False, width=2.5):
    dash = ' stroke-dasharray="3 4"' if dashed else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dash}/>'


def dot(x, y, color=RED, radius=2.8):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'


def square(x, y, color=RED, size=5):
    return f'<rect x="{x-size/2}" y="{y-size/2}" width="{size}" height="{size}" fill="{color}"/>'


def arrow(x1, y1, x2, y2, color=RED):
    from math import atan2, cos, sin

    a = atan2(y2-y1, x2-x1)
    x3, y3 = x2 - 5*cos(a-.6), y2 - 5*sin(a-.6)
    x4, y4 = x2 - 5*cos(a+.6), y2 - 5*sin(a+.6)
    return path(f'M{x1} {y1} L{x2} {y2} M{x3:.2f} {y3:.2f} L{x2} {y2} L{x4:.2f} {y4:.2f}', color)


def icon(name, description, body):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" '
        'viewBox="0 0 64 64" fill="none" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(name)}</title>\n'
        f'<desc id="desc">{escape(description)}</desc>\n'
        '<g stroke-linecap="square" stroke-linejoin="miter">\n'
        f'{body}\n</g>\n</svg>\n'
    )


def designs():
    """Each drawing is explicit; shared primitives keep the visual grammar uniform."""
    result = []

    def add(name, concept, body):
        result.append((name, concept, body))

    add(
        "Straight Skeleton",
        "Boundary in ink; inward collapse branches in red.",
        path("M8 16 H56 V48 H8 Z")
        + path("M8 16 L24 32 L8 48 M24 32 H40 M56 16 L40 32 L56 48", RED),
    )
    add(
        "Wavefront Offset",
        "A concave outline and its inward parallel offset.",
        path("M10 12 H54 V52 H36 V38 H10 Z")
        + path("M17 19 H47 V45 H43 V31 H17 Z", RED),
    )
    points = [(12, 16), (39, 10), (54, 28), (44, 52), (14, 50), (28, 30)]
    # Interior point connects the five hull vertices: a simple planar triangulation.
    add(
        "Delaunay Triangulation",
        "Points connected into a planar triangle mesh.",
        path("M12 16 L39 10 L54 28 L44 52 L14 50 Z")
        + path("M12 16 L28 30 L39 10 M54 28 L28 30 L44 52 M14 50 L28 30", RED)
        + "".join(dot(x, y, INK, 2.3) for x, y in points),
    )
    add(
        "Triangles to Quads",
        "Two triangles become a quad when their shared edge is removed.",
        path("M9 17 H55 V47 H9 Z", RED)
        + path("M9 47 L55 17", INK, dashed=True, width=2)
        + path("M27 26 L37 36 M37 26 L27 36", RED)
        + "".join(square(x, y, INK, 4) for x, y in [(9, 17), (55, 17), (55, 47), (9, 47)]),
    )
    points = [(10, 20), (28, 10), (53, 16), (25, 33), (12, 52), (48, 49)]
    add(
        "Minimum Spanning Tree",
        "A sparse connected network with no cycles.",
        path("M10 20 L28 10 L53 16 M28 10 L25 33 L12 52 M25 33 L48 49")
        + "".join(square(x, y, RED, 5) for x, y in points),
    )
    from math import cos, pi, sin, sqrt

    # A phyllotaxis pattern, using the golden angle rather than decorative rings.
    seeds = []
    for i in range(34):
        radius = 4.1 * sqrt(i)
        angle = i * pi * (3-sqrt(5))
        seeds.append(dot(round(32+radius*cos(angle), 3), round(32+radius*sin(angle), 3), RED if i < 8 else INK, 1.8))
    add("Fermat Spiral", "Even radial point packing at the golden angle.", "".join(seeds))
    add(
        "ARAP Deform",
        "A pinned mesh bends toward a moved handle.",
        path("M10 50 L10 34 L12 18 M10 50 L27 49 L43 41 L53 26 "
             "M10 34 L27 33 L39 27 L45 13 M12 18 L27 18 L32 12 "
             "M27 18 V33 L27 49 M32 12 L39 27 L43 41 M45 13 L53 26")
        + square(10, 50, INK, 6)
        + arrow(45, 13, 53, 8)
        + square(45, 13, RED, 6),
    )
    add(
        "XPBD Distance Constraint",
        "Two endpoints move toward a rest-length constraint.",
        path("M12 32 H52")
        + path("M23 46 V50 H41 V46", RED)
        + dot(12, 32, INK, 4)
        + dot(52, 32, INK, 4)
        + arrow(10, 17, 24, 17)
        + arrow(54, 17, 40, 17),
    )
    return result


def gallery(entries):
    cards = []
    for i, entry in enumerate(entries, 1):
        svg = (OUTPUT / entry["file"]).read_text(encoding="utf-8")
        # IDs remain unique when several accessible SVGs share one HTML document.
        svg = svg.replace('id="title"', f'id="title-{i}"').replace('id="desc"', f'id="desc-{i}"').replace('aria-labelledby="title desc"', f'aria-labelledby="title-{i} desc-{i}"')
        samples = "".join(f'<span><img src="{entry["file"]}" width="{s}" height="{s}" alt=""/><b>{s}</b></span>' for s in [24, 32, 48])
        cards.append(f'''<article data-name="{escape(entry['name'])}">
          <div class="index"><span>GN / {i:02d}</span><a href="{entry['file']}" download>SVG ↗</a></div>
          <div class="symbol">{svg}</div>
          <h2>{escape(entry['name'])}</h2>
          <p>{escape(entry['concept'])}</p>
          <div class="sizes">{samples}</div>
        </article>''')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>A3D / Node icon study 01</title>
<style>
@font-face{font-family:Plex;src:url('fonts/ibm-plex-mono-400.ttf')}
@font-face{font-family:Orbitron;src:url('fonts/orbitron-variable.ttf')}
:root{--paper:#f1f0eb;--ink:#191a18;--red:#ed3024;--rule:#c8c8c0;--muted:#64655e}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Plex,monospace}
main{max-width:1560px;margin:auto;padding:28px 48px 36px}header{border-top:5px solid var(--ink);border-bottom:1px solid var(--ink);padding:18px 0 22px}
.running,.meta,.index,footer{display:flex;justify-content:space-between;gap:20px;font-size:10px;letter-spacing:.06em;text-transform:uppercase}
.wordmark{font-size:15px;letter-spacing:-.05em}.wordmark em{font-style:normal;color:var(--paper);background:var(--red);padding:3px 6px;margin-left:4px}
h1{font-family:Orbitron,sans-serif;font-weight:400;font-size:clamp(30px,4.5vw,64px);letter-spacing:-.055em;margin:28px 0 18px;line-height:1.1}h1 span{color:var(--red)}
.meta{align-items:center;color:var(--muted);line-height:1.7}.controls{display:flex;gap:6px}button{cursor:pointer;border:1px solid var(--rule);background:transparent;padding:7px 11px;font:10px Plex,monospace;text-transform:uppercase;color:var(--ink)}button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}button:focus-visible,a:focus-visible{outline:2px solid var(--red);outline-offset:3px}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin-top:24px;border-left:1px solid var(--rule);border-top:1px solid var(--rule)}
article{padding:18px 20px 16px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule);min-width:0}.index{color:var(--muted);font-size:9px}.index a{color:var(--red);text-decoration:none}
.symbol{height:147px;display:flex;align-items:center;justify-content:center}.symbol svg{width:104px;height:104px;overflow:visible}
h2{font-family:Plex,monospace;font-size:13px;line-height:1.4;font-weight:400;margin:0 0 9px;min-height:36px}p{font-size:10px;line-height:1.65;color:var(--muted);margin:0 0 18px;min-height:34px}
.sizes{border-top:1px solid var(--rule);padding-top:12px;display:flex;gap:24px;align-items:end}.sizes span{display:flex;flex-direction:column;align-items:center;gap:6px}.sizes b{font-size:8px;font-weight:400;color:var(--muted)}
footer{font-size:9px;margin-top:22px;color:var(--muted);line-height:1.7}.accent{color:var(--red)}
body[data-mode=mono] .symbol svg *[stroke="#ed3024"]{stroke:var(--ink)}body[data-mode=mono] .symbol svg *[fill="#ed3024"]{fill:var(--ink)}body[data-mode=mono] .sizes img{filter:grayscale(1) brightness(.15)}
body[data-mode=dark]{--paper:#191a18;--ink:#f1f0eb;--rule:#474842;--muted:#adada3}
body[data-mode=dark] .symbol svg *[stroke="#191a18"]{stroke:#f1f0eb}body[data-mode=dark] .symbol svg *[fill="#191a18"]{fill:#f1f0eb}body[data-mode=dark] .sizes img{filter:url(#reverse-ink)}
@media(max-width:1000px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}main{padding:24px}.meta{align-items:start;flex-direction:column}}@media(max-width:540px){.grid{grid-template-columns:1fr}.running>span:last-child{display:none}.symbol{height:130px}h2,p{min-height:0}footer{flex-direction:column}}
@media print{.controls{display:none}article{break-inside:avoid}main{padding:0}.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
</style>
<body data-mode="color"><main><header>
<div class="running"><span class="wordmark">ashlee<em>3dee</em></span><span>Art × Systems / A3D Procgen Toolkit</span><span>Visual study / 01</span></div>
<h1>FORM <span>×</span> FUNCTION.</h1>
<div class="meta"><span>Eight node icons / Ink, paper, signal red<br>64-unit grid · Transparent SVG · No fonts or embedded images</span>
<div class="controls" role="group" aria-label="Preview palette"><button data-mode="color" aria-pressed="true">Signal</button><button data-mode="mono" aria-pressed="false">Mono</button><button data-mode="dark" aria-pressed="false">Dark</button></div></div>
</header><section class="grid" aria-label="Icon samples">''' + "".join(cards) + '''</section>
<footer><span>01 / Construction in ink. Operation or result in red.</span><span>Size checks: 24 / 32 / 48 px. Main symbols: 104 px.</span></footer>
</main><svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><filter id="reverse-ink" color-interpolation-filters="sRGB"><feComponentTransfer><feFuncR type="table" tableValues="1 .72"/><feFuncG type="table" tableValues="1 0"/><feFuncB type="table" tableValues="1 0"/></feComponentTransfer></filter></defs></svg>
<script>for(const button of document.querySelectorAll('button[data-mode]')){button.onclick=()=>{document.body.dataset.mode=button.dataset.mode;for(const b of document.querySelectorAll('button[data-mode]'))b.setAttribute('aria-pressed',String(b===button));};}</script>
</body></html>'''


def main():
    import shutil
    import xml.etree.ElementTree as ET

    OUTPUT.mkdir(parents=True, exist_ok=True)
    assets = json.loads((ROOT / "nodegroups/assets.json").read_text(encoding="utf-8"))
    entries = []
    for name, concept, body in designs():
        source_name = "A3D_" + name
        if source_name not in assets:
            raise ValueError(f"Unknown node: {source_name}")
        filename = assets[source_name]["module"] + ".svg"
        svg = icon(name, concept, body)
        tree = ET.fromstring(svg)
        assert tree.attrib["viewBox"] == "0 0 64 64"
        assert not tree.findall(".//{http://www.w3.org/2000/svg}image")
        assert not tree.findall(".//{http://www.w3.org/2000/svg}text")
        (OUTPUT / filename).write_text(svg, encoding="utf-8")
        entries.append({"name": name, "node": source_name, "file": filename, "concept": concept})
    (OUTPUT / "manifest.json").write_text(json.dumps({"study": 1, "palette": {"paper": PAPER, "ink": INK, "signal": RED}, "viewBox": [0, 0, 64, 64], "stroke_width": 2.5, "icons": entries}, indent=2)+"\n", encoding="utf-8")
    # Fonts are only for the review page. Individual icon files need no fonts.
    font_source = Path("T:/dev/portfolio/theme/static/assets/fonts")
    (OUTPUT / "fonts").mkdir(exist_ok=True)
    for name in ["ibm-plex-mono-400.ttf", "orbitron-variable.ttf", "ibmplexmono-OFL.txt", "orbitron-OFL.txt"]:
        if (font_source / name).is_file():
            shutil.copyfile(font_source / name, OUTPUT / "fonts" / name)
    (OUTPUT / "index.html").write_text(gallery(entries), encoding="utf-8")
    print(f"Built and XML-validated {len(entries)} SVG icons: {OUTPUT}")


if __name__ == "__main__":
    main()
