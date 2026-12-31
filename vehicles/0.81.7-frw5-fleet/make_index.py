"""Generate a local static model catalogue from manifest, model files and actual rendered previews."""
from pathlib import Path
import json,html
R=Path(__file__).resolve().parent
fleet=json.loads((R/'fleet_models.json').read_text())
val=json.loads((R/'validation-report.json').read_text())
reports={r['id']:r for r in val['reports']}
e=html.escape
cards=[]
for d in fleet:
    i=d['id'];r=reports.get(i)
    p=R/'previews'/(i+'-Studio.png')
    if not p.exists():p=R/'previews'/(i+'.png')
    image=f'<img src="previews/{p.name}" alt="Gerendertes Modell {e(i)}" loading="lazy">' if p.exists() and p.stat().st_size>1000 else '<div class="missing">Keine Modellvorschau</div>'
    status={'confirmed':'Vorbild zugeordnet','confirmed-series':'Baureihe bestätigt','provisional':'Zuordnung / Ausführung vorläufig','unresolved':'Offen'}[d['status']]
    txt=f"{e(d.get('make') or 'Nicht bestätigt')} {e(d.get('model') or '')}"
    extra=f'<p class="note">{e(d.get("note",""))}</p>' if d.get('note') else ''
    details=f'<p class="sub">{r["triangles"]:,} Dreiecke · {r["wheel_pivots"]} Rad-Pivots · 4K PBR</p><a class="download" href="models/{r["file"]}">GLB öffnen</a>' if r else '<p>Kein Modell: aktuelles Einzelfahrzeug nicht verifiziert.</p>'
    cards.append(f'<article>{image}<div class="content"><p class="meta">{e(i)} · {status}</p><h2>{e(d["type"])}</h2><p>{txt}</p><p class="sub">Kennzeichen: {e(d["plate"] or "offen")}</p>{details}{extra}<a class="source" href="{e(d["source"],quote=True)}">Fahrzeugreferenz</a></div></article>')
output='''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EMERGENCY Hannover · FRW 5 · Fahrzeugkatalog</title><style>
*{box-sizing:border-box}body{margin:0;background:#111720;color:#e9edf4;font:15px system-ui,sans-serif}main{max-width:1400px;margin:auto;padding:32px}header{border-left:4px solid #e7474b;padding-left:22px;margin-bottom:32px}h1{font-size:clamp(28px,4vw,47px);letter-spacing:-.04em;margin:4px 0}header p{max-width:900px;color:#b1bfcc;line-height:1.55}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}article{border:1px solid #303a47;background:#1a222e;border-radius:12px;overflow:hidden}img,.missing{display:block;width:100%;aspect-ratio:3/2;object-fit:contain;background:#4d5663}.missing{display:grid;place-items:center;color:#e9edf4}.content{padding:16px 18px 22px}h2{font-size:21px;margin:6px 0}p{margin:7px 0}.meta{color:#ff7378;font-size:12px;font-weight:650}.sub,.note{color:#9eafbf;font-size:13px;line-height:1.4}.download{display:inline-block;background:#b8323a;color:white;padding:8px 13px;border-radius:5px;text-decoration:none;margin:9px 0}.source{display:block;color:#9ebde2;font-size:13px;margin-top:8px}</style></head><body><main><header><p>EMERGENCY HANNOVER / 0.81.7</p><h1>FRW 5 · Fahrzeugbestand</h1><p>23 Fahrzeuge · 2 Abrollbehälter · 1 offene Zuordnung. Technisch geprüfte, original erstellte Außenmodelle. Die Studioansichten zeigen die exportierte Geometrie, nicht das Spiel. Der freigegebene RTW nutzt seine eigenen 4K-Karten; die übrigen Modelle einen gemeinsamen 4K-Materialatlas. Die Ingame-Integration steht noch aus.</p></header><section class="grid">'''+''.join(cards)+'''</section></main></body></html>'''
(R/'Fahrzeugkatalog.html').write_text(output)
