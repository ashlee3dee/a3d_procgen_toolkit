"""Generate the full SVG icon pack and a standalone local review sheet.

Run: python tools/generate_node_icons.py
The node source, documentation, website and Blender assets are never changed.
"""

from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

from generate_node_icon_study import INK, RED, PAPER, ROOT, icon
from node_icon_designs import all_designs


OUTPUT = ROOT / "assets" / "node_icons"
FONT_SOURCE = ROOT / "tools" / "site" / "fonts"


def categories():
    result = {}
    for line in (ROOT / "blender_assets.cats.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and line.count(":") >= 2:
            uuid, category, _ = line.split(":", 2)
            result[uuid] = category.rsplit("/", 1)[-1]
    return result


def inline(svg, prefix, size):
    return (svg.replace('id="title"', f'id="{prefix}-title"')
            .replace('id="desc"', f'id="{prefix}-desc"')
            .replace('aria-labelledby="title desc"', f'aria-labelledby="{prefix}-title {prefix}-desc"')
            .replace('width="64" height="64"', f'width="{size}" height="{size}"'))


def gallery(entries, output=OUTPUT):
    sections = []
    for number, category in enumerate(sorted({e["category"] for e in entries}), 1):
        cards = []
        for e in entries:
            if e["category"] != category:
                continue
            svg = (output / e["file"]).read_text(encoding="utf-8")
            samples = "".join(f'<span>{inline(svg,e["module"]+str(s),s)}<b>{s}</b></span>' for s in (24,32,48))
            cards.append(f'''<article data-search="{escape((e['name']+' '+e['description']).lower(),quote=True)}">
<div class="index"><span>GN / {e['index']:03d}</span><a href="{e['file']}" download aria-label="Download {escape(e['name'])} SVG">SVG ↗</a></div>
<div class="symbol">{inline(svg,e['module'],104)}</div><h3>{escape(e['name'])}</h3>
<p>{escape(e['concept'])}</p><div class="sizes">{samples}<a href="{e['monochrome']}" download>MONO ↗</a></div></article>''')
        sections.append(f'<section data-category="{escape(category,quote=True)}"><h2><span>{number:02d} /</span> {escape(category)} <small>{len(cards):02d}</small></h2><div class="grid">'+"".join(cards)+"</div></section>")
    options = "".join(f'<option>{escape(c)}</option>' for c in sorted({e["category"] for e in entries}))
    html = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A3D Procgen Toolkit / Node icons</title><style>
@font-face{font-family:Plex;src:url('fonts/ibm-plex-mono-400.ttf')}@font-face{font-family:Orbitron;src:url('fonts/orbitron-variable.ttf')}
:root{--paper:#f1f0eb;--ink:#191a18;--red:#ed3024;--rule:#c8c8c0;--muted:#64655e}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Plex,monospace}main{max-width:1600px;margin:auto;padding:28px 48px 40px}header{border-top:5px solid var(--ink);padding:20px 0 26px;border-bottom:1px solid var(--ink)}
.running,.index,footer{display:flex;justify-content:space-between;gap:20px;font-size:10px;letter-spacing:.06em;text-transform:uppercase}.wordmark{font-size:15px;letter-spacing:-.05em}.wordmark em{font-style:normal;background:var(--red);color:var(--paper);padding:3px 6px;margin-left:4px}
h1{font:400 clamp(30px,4.5vw,64px)/1.1 Orbitron,sans-serif;letter-spacing:-.055em;margin:30px 0 18px}h1 span,h2 span{color:var(--red)}.intro{font-size:10px;color:var(--muted);line-height:1.8;margin:0;max-width:750px}.toolbar{position:sticky;top:0;background:var(--paper);z-index:2;padding:15px 0;display:flex;align-items:center;gap:10px;border-bottom:1px solid var(--ink);flex-wrap:wrap}input,select,button{border:1px solid var(--rule);background:var(--paper);color:var(--ink);font:10px Plex,monospace;padding:9px 11px;border-radius:0}input{width:230px}select{max-width:310px}button{cursor:pointer;text-transform:uppercase}button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}.modes{display:flex;gap:5px;margin-left:auto}.count{font-size:10px;color:var(--muted);white-space:nowrap}a{color:var(--red);text-decoration:none}a:hover{text-decoration:underline}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--red);outline-offset:3px}
h2{font:400 14px/1.6 Plex,monospace;margin:35px 0 15px;display:flex;gap:12px;align-items:baseline}h2 small{margin-left:auto;font:10px Plex,monospace;color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-left:1px solid var(--rule);border-top:1px solid var(--rule)}article{padding:18px 20px 16px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule);min-width:0}.index{font-size:9px;color:var(--muted)}.symbol{height:144px;display:flex;align-items:center;justify-content:center}.symbol svg{overflow:visible}h3{font:400 13px/1.5 Plex,monospace;min-height:39px;margin:0 0 9px}p{font-size:10px;line-height:1.7;min-height:51px;margin:0 0 18px;color:var(--muted)}.sizes{border-top:1px solid var(--rule);padding-top:12px;display:flex;align-items:end;gap:20px}.sizes span{display:flex;flex-direction:column;align-items:center;gap:6px}.sizes b{font-size:8px;font-weight:400;color:var(--muted)}.sizes a{font-size:8px;margin-left:auto;padding-bottom:2px}footer{font-size:9px;color:var(--muted);margin-top:30px;line-height:1.8}[hidden]{display:none!important}
body[data-mode=mono] article svg *[stroke="#ed3024"]{stroke:var(--ink)}body[data-mode=mono] article svg *[fill="#ed3024"]{fill:var(--ink)}body[data-mode=dark]{--paper:#191a18;--ink:#f1f0eb;--rule:#474842;--muted:#adada3}body[data-mode=dark] article svg *[stroke="#191a18"]{stroke:#f1f0eb}body[data-mode=dark] article svg *[fill="#191a18"]{fill:#f1f0eb}
.empty{padding:70px 0;font-size:14px}@media(max-width:1100px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}.sizes{gap:12px}.sizes a{font-size:7px}}@media(max-width:850px){main{padding:24px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.modes{margin-left:0}.running>span:last-child{display:none}}@media(max-width:520px){.grid{grid-template-columns:1fr}input,select{width:100%;max-width:none}.toolbar{position:static}.running>span:nth-child(2){font-size:8px}.symbol{height:130px}h3,p{min-height:0}footer{flex-direction:column}}
@media print{.toolbar{display:none}.grid{grid-template-columns:repeat(4,minmax(0,1fr))}article{break-inside:avoid}main{padding:0}section{break-before:page}}
</style><body data-mode="color"><main><header><div class="running"><span class="wordmark">ashlee<em>3dee</em></span><span>Art × Systems / A3D Procgen Toolkit</span><span>Icon system / 01</span></div>
<h1>FORM <span>×</span> FUNCTION.</h1><p class="intro">__ICON_COUNT__ node icons / Ink, paper, signal red<br>64-unit grid · Transparent SVG · Font-free icons · 24 / 32 / 48 px size checks</p></header>
<div class="toolbar"><input type="search" id="search" placeholder="Search nodes…" aria-label="Search nodes"><select id="category" aria-label="Category"><option value="">All categories</option>''' + options + '''</select><span class="count" aria-live="polite">__ICON_COUNT__ / __ICON_COUNT__</span><div class="modes" role="group" aria-label="Preview palette"><button data-mode="color" aria-pressed="true">Signal</button><button data-mode="mono" aria-pressed="false">Mono</button><button data-mode="dark" aria-pressed="false">Dark</button></div></div>
''' + "".join(sections) + '''<div class="empty" hidden>No matching nodes.</div><footer><span>Construction in ink. Operation or result in red.</span><span>Standalone vector artwork / Blender integration is a separate step.</span></footer></main>
<script>
const search=document.querySelector('#search'),category=document.querySelector('#category');
function filter(){let total=0;for(const section of document.querySelectorAll('section[data-category]')){let count=0;for(const card of section.querySelectorAll('article')){card.hidden=!!((category.value&&category.value!==section.dataset.category)||!card.dataset.search.includes(search.value.toLowerCase().trim()));if(!card.hidden)count++;}section.hidden=count===0;section.querySelector('small').textContent=String(count).padStart(2,'0');total+=count;}document.querySelector('.count').textContent=total+' / __ICON_COUNT__';document.querySelector('.empty').hidden=total!==0;}
search.addEventListener('input',filter);category.addEventListener('change',filter);
for(const button of document.querySelectorAll('button[data-mode]'))button.onclick=()=>{document.body.dataset.mode=button.dataset.mode;for(const b of document.querySelectorAll('button[data-mode]'))b.setAttribute('aria-pressed',String(b===button));};
</script></body></html>'''
    return html.replace('__ICON_COUNT__', str(len(entries)))


def overview(entries, output=OUTPUT):
    """A compact, label-bearing overview suitable for raster rendering or print."""
    cols, cell_w, cell_h = 10, 160, 112
    height = 142 + ((len(entries)+cols-1)//cols)*cell_h
    body = [f'<rect width="1680" height="{height}" fill="{PAPER}"/>',
            f'<path d="M40 30 H1640" stroke="{INK}" stroke-width="5"/>',
            f'<text x="40" y="67" fill="{INK}" font-family="monospace" font-size="22">A3D / PROCGEN TOOLKIT</text>',
            f'<text x="40" y="91" fill="{RED}" font-family="monospace" font-size="11">{len(entries)} NODE ICONS / ART × SYSTEMS / 01</text>']
    for i, e in enumerate(entries):
        x, y = 40+(i%cols)*cell_w, 116+(i//cols)*cell_h
        svg = ET.fromstring((output/e["file"]).read_text(encoding="utf-8"))
        drawing = ET.tostring(list(svg)[2],encoding="unicode")
        body.append(f'<path d="M{x} {y} h{cell_w}" stroke="#c8c8c0" stroke-width="1"/>')
        body.append(f'<g transform="translate({x+48},{y+6})">{drawing}</g>')
        words=e["name"].replace("_"," ").split()
        lines=[""]
        for word in words:
            if len(lines[-1])+len(word)>24:
                lines.append("")
            lines[-1]+=(" " if lines[-1] else "")+word
        for j,line in enumerate(lines):
            body.append(f'<text x="{x+80}" y="{y+84+j*11}" text-anchor="middle" fill="{INK}" font-family="monospace" font-size="8">{escape(line)}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="{height}" viewBox="0 0 1680 {height}">'+"".join(body)+"</svg>"


def main(output=OUTPUT):
    # An explicit destination also lets setup verify a clean icon generation.
    OUTPUT = Path(output)
    assets=json.loads((ROOT/"nodegroups/assets.json").read_text(encoding="utf-8"))
    designs=all_designs()
    names={name[4:] for name in assets}
    if names != set(designs):
        raise ValueError(f"Missing: {names-set(designs)}; extra: {set(designs)-names}")
    counts=Counter(sha256(body.encode()).hexdigest() for _,body in designs.values())
    if any(count>1 for count in counts.values()):
        raise ValueError("Duplicate icon geometry")
    catalogs=categories()
    (OUTPUT/"svg").mkdir(parents=True,exist_ok=True)
    (OUTPUT/"mono").mkdir(exist_ok=True)
    entries=[]
    for i,(source_name,asset) in enumerate(sorted(assets.items(),key=lambda p:p[0].casefold()),1):
        name=source_name[4:]
        concept,body=designs[name]
        filename=asset["module"]+".svg"
        svg=icon(name,concept,body)
        parsed=ET.fromstring(svg)
        if parsed.findall('.//{http://www.w3.org/2000/svg}text') or parsed.findall('.//{http://www.w3.org/2000/svg}image'):
            raise ValueError(f"Non-vector or font-dependent artwork: {name}")
        (OUTPUT/"svg"/filename).write_text(svg,encoding="utf-8")
        (OUTPUT/"mono"/filename).write_text(svg.replace(RED,INK),encoding="utf-8")
        entries.append({"index":i,"name":name,"node":source_name,"module":asset["module"],
                        "category":catalogs[asset["catalog_id"]],"description":asset["description"],
                        "concept":concept,"file":"svg/"+filename,"monochrome":"mono/"+filename})
    for folder in ["svg","mono"]:
        expected={e["module"]+".svg" for e in entries}
        actual={p.name for p in (OUTPUT/folder).glob('*.svg')}
        if actual != expected:
            raise ValueError(f"Unexpected files in {folder}: {actual-expected}")
    (OUTPUT/"fonts").mkdir(exist_ok=True)
    for src in FONT_SOURCE.iterdir():
        if src.is_file():
            shutil.copyfile(src,OUTPUT/"fonts"/src.name)
    manifest={"schema_version":1,"pack":"A3D Procgen Toolkit","author":"ashlee3dee",
              "count":len(entries),"viewBox":[0,0,64,64],"stroke_width":2.5,
              "palette":{"ink":INK,"signal":RED,"paper":PAPER},"transparent":True,
              "icons":entries}
    (OUTPUT/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (OUTPUT/"index.html").write_text(gallery(entries, OUTPUT),encoding="utf-8")
    (OUTPUT/"overview.svg").write_text(overview(entries, OUTPUT),encoding="utf-8")
    with ZipFile(OUTPUT/"A3D_Node_Icons.zip","w",ZIP_DEFLATED) as archive:
        for folder in ["svg","mono","fonts"]:
            for source in sorted((OUTPUT/folder).iterdir()):
                archive.write(source,source.relative_to(OUTPUT).as_posix())
        for name in ["manifest.json","index.html","overview.svg"]:
            archive.write(OUTPUT/name,name)
    print(f"Generated {len(entries)} unique icons in signal and mono across {len(set(e['category'] for e in entries))} categories.")
    print(OUTPUT)


if __name__=="__main__":
    main()
