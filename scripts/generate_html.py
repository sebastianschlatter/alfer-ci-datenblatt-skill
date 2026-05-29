"""
generate_html.py — Generiert HTML-Datenblatt aus Artikel-JSON.

Verwendung:
  python generate_html.py --data artikel_70284.json --output datenblatt_70284.html
  python generate_html.py --data-dir ./json/ --output-dir ./html/ --lang de
"""

import argparse
import base64
import json
import os
import re
from pathlib import Path

# ── Pflegehinweis-Textbausteine ──────────────────────────────────────────────
CARE_TEXTS = {
    "EDELSTAHL": {
        "de": (
            "Reinigung mit chlorfreien, haushaltsüblichen Reinigungsmitteln oder "
            "alkoholischen Lösemitteln wie Spiritus oder Aceton. "
            "Kein Kontakt mit Salzsäure oder anderen Chlorverbindungen — "
            "es besteht Korrosionsgefahr. Eisenpartikel sofort entfernen."
        ),
        "en": (
            "Clean with chlorine-free household cleaners or alcoholic solvents "
            "such as methylated spirits or acetone. Avoid contact with hydrochloric "
            "acid or chlorine compounds. Remove iron particles immediately."
        ),
    },
    "ALUMINIUM": {
        "de": (
            "Reinigung mit milden, pH-neutralen Reinigungsmitteln und klarem Wasser. "
            "Keine aggressiven Säuren oder Laugen verwenden. "
            "Eloxierte Oberflächen nicht mit Scheuermitteln behandeln."
        ),
        "en": (
            "Clean with mild, pH-neutral detergents and clean water. "
            "Do not use aggressive acids or alkalis. "
            "Do not treat anodised surfaces with abrasives."
        ),
    },
    "PVC": {
        "de": (
            "Reinigung mit haushaltsüblichen, lösemittelfreien Reinigungsmitteln. "
            "Keine organischen Lösemittel (Aceton, Benzin) verwenden."
        ),
        "en": (
            "Clean with standard household, solvent-free cleaners. "
            "Do not use organic solvents (acetone, petrol)."
        ),
    },
    "MESSING": {
        "de": (
            "Reinigung mit milden Reinigungsmitteln und weichem Tuch. "
            "Keine abrasiven Mittel oder Stahlwolle verwenden."
        ),
        "en": (
            "Clean with mild detergents and a soft cloth. "
            "Do not use abrasive agents or steel wool."
        ),
    },
    "ZINK": {
        "de": (
            "Reinigung mit klarem Wasser und weichem Tuch. "
            "Keine säurehaltigen oder stark alkalischen Reinigungsmittel verwenden."
        ),
        "en": (
            "Clean with clean water and a soft cloth. "
            "Do not use acidic or strongly alkaline cleaners."
        ),
    },
}

BELAGSHOEHEN = [
    (3.0,  4.5,  "4,5 mm"),
    (5.0,  6.0,  "6,0 mm"),
    (7.0,  8.0,  "8,0 mm"),
    (9.0,  10.0, "10,0 mm"),
    (11.0, 12.5, "12,5 mm"),
    (13.0, 15.0, "15,0 mm"),
]

# Piktogramm-Label-Mapping
PICTO_LABELS = {
    "CLIP_KRATZFEST":       "Kratzfest",
    "CLIP_LICHTBESTAENDIG": "Lichtbeständig",
    "CLIP_WASSERFEST":      "Wasserfest",
    "EDELSTAHL":            "Rostfrei V2A",
    "CLIP_ROSTFREI":        "Rostfrei",
    "CLIP_ELOXIERT":        "Eloxiert",
    "CLIP_PULVERBESCHICHTET": "Pulverbeschichtet",
}

# Logos-Datei
LOGOS_PATH = Path(__file__).parent.parent / "assets" / "logos_b64.json"


def load_logos() -> dict:
    if LOGOS_PATH.exists():
        with open(LOGOS_PATH, "r") as f:
            return json.load(f)
    return {}


def get_care_text(material: str | None, lang: str = "de") -> str | None:
    if not material:
        return None
    m = material.upper()
    for key, texts in CARE_TEXTS.items():
        if key in m:
            return texts.get(lang)
    return None


def get_picto_label(filename: str) -> str:
    fn = filename.upper().replace(".AI", "").replace(".SVG", "").replace(".PNG", "")
    for key, label in PICTO_LABELS.items():
        if key in fn:
            return label
    # Fallback: Dateiname leserlich machen
    return fn.replace("PICTOGRAMM_", "").replace("_", " ").title()


def try_embed_image(path: str | None) -> tuple[str | None, str | None]:
    """
    Versucht Bild vom Netzwerkpfad zu laden und als base64 einzubetten.
    Gibt (data_uri, None) bei Erfolg oder (None, pfad) als Fallback zurück.
    """
    if not path:
        return None, None
    try:
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        ext = Path(path).suffix.lower().lstrip(".")
        mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png"}.get(ext, "jpeg")
        return f"data:image/{mime};base64,{b64}", None
    except (FileNotFoundError, OSError):
        return None, path


def format_val(val) -> str | None:
    if val is None:
        return None
    s = str(val).strip()
    if s.lower() in ("nan", "none", ""):
        return None
    return s


def render_html(data: dict, lang: str = "de", logos: dict = None) -> str:
    """Rendert den vollständigen HTML-String für ein Datenblatt."""
    if logos is None:
        logos = {}

    # Basis-Felder
    artnr        = format_val(data.get("artnr")) or "—"
    ean          = format_val(data.get("ean")) or "—"
    bezeichnung  = format_val(data.get("bezeichnung_print")) or "Artikel"
    ag_name      = format_val(data.get("artikelgruppe_name")) or ""
    breadcrumb   = data.get("breadcrumb") or []
    logo_key     = data.get("sortiment_logo")

    # Technische Daten — nur befüllte Felder
    tech_felder = []
    def add(label, key):
        v = format_val(data.get(key))
        if v:
            tech_felder.append((label, v, False))
    def add_bold(label, key):
        v = format_val(data.get(key))
        if v:
            tech_felder.append((label, v, True))

    add("Typ",                   "typ")
    add_bold("Material",         "material")
    add("Oberfläche",            "material_icon")
    add("Farbe",                 "farbe")
    add_bold("Länge",            "laenge")
    add_bold("Maß a (Profilhöhe H)", "mass_a")
    add_bold("Maß b (Auflageschenkel)", "mass_b")
    add("Maß c",                 "mass_c")
    add("Maß d",                 "mass_d")
    add("Maß h",                 "mass_h")
    add("Stärke / Materialstärke", "staerke")
    if not format_val(data.get("staerke")):
        add("Stärke / Materialstärke", "materialstaerke")
    add("Belagshöhe min",        "belagshoehe_min")
    add("Belagshöhe max",        "belagshoehe_max")
    add("Belastung",             "belastung")

    # Verpackung
    verk_felder = []
    def addv(label, key):
        v = format_val(data.get(key))
        if v:
            verk_felder.append((label, v, False))
    def addvb(label, key):
        v = format_val(data.get(key))
        if v:
            verk_felder.append((label, v, True))

    addv("Verkaufseinheit",  "verkaufseinheit")
    addv("Verpackung",       "verpackung")
    addvb("Nettogewicht",    "nettogewicht")

    # Pflegehinweis
    care = get_care_text(data.get("material"), lang)

    # Anwendung
    anwendung = format_val(data.get("anwendung"))

    # Piktogramme
    pictos = [get_picto_label(p) for p in data.get("piktogramme_liste", [])]

    # Dokumente
    pdf_link  = format_val(data.get("pdf_datenblatt"))

    # Bilder
    bild_pfade   = data.get("bild_pfade") or {}
    img_produkt_uri, img_produkt_fallback = try_embed_image(bild_pfade.get("produktbild"))
    img_mass_uri, img_mass_fallback = try_embed_image(bild_pfade.get("massgrafik"))

    # Belagshöhe aktiv
    bh_aktiv = data.get("belagshoehe_aktiv")
    show_belagshoehen = bool(
        format_val(data.get("belagshoehe_min")) or
        format_val(data.get("belagshoehe_max")) or
        bh_aktiv
    )

    # Logo base64
    logo_b64 = logos.get(logo_key) if logo_key else None
    logo_img = f'data:image/svg+xml;base64,{logo_b64}' if logo_b64 else None

    # Breadcrumb HTML
    bc_html = " › ".join(breadcrumb) if breadcrumb else ag_name

    # ── Technische Daten Zeilen ──────────────────────────────────────────────
    tech_rows_html = ""
    for label, val, bold in tech_felder:
        cls = "vb" if bold else "val"
        tech_rows_html += f'<tr><td class="lbl">{label}</td><td class="{cls}">{val}</td></tr>\n'

    # ── Verpackung Zeilen ────────────────────────────────────────────────────
    verk_rows_html = ""
    for label, val, bold in verk_felder:
        cls = "vb" if bold else "val"
        verk_rows_html += f'<tr><td class="lbl">{label}</td><td class="{cls}">{val}</td></tr>\n'

    # ── Belagshöhen Tabelle ──────────────────────────────────────────────────
    bh_rows_html = ""
    for (bmin, bmax, prof) in BELAGSHOEHEN:
        is_active = bh_aktiv and bmin <= bh_aktiv <= bmax
        row_class = ' class="hl"' if is_active else ""
        marker = " ◀" if is_active else ""
        val_str = prof.replace(".", ",")
        bh_rows_html += f'<tr{row_class}><td>{bmin:.1f} – {bmax:.1f} mm</td><td><b>{val_str}{marker}</b></td></tr>\n' if is_active else f'<tr><td>{bmin:.1f} – {bmax:.1f} mm</td><td>{val_str}</td></tr>\n'

    # ── Piktogramme ──────────────────────────────────────────────────────────
    picto_html = ""
    for label in pictos:
        picto_html += f'<div class="pic"><div class="picd"></div>{label}</div>\n'

    # ── Produktbild ──────────────────────────────────────────────────────────
    if img_produkt_uri:
        produktbild_html = f'<img src="{img_produkt_uri}" style="max-width:100%;max-height:115px;object-fit:contain;" alt="Produktbild">'
    else:
        fallback_path = img_produkt_fallback or bild_pfade.get("produktbild", "")
        produktbild_html = f'''
        <div class="iph">
          <i class="ti ti-photo"></i>
          <div class="ilbl">Produktfoto</div>
          <div class="ipath">{fallback_path}</div>
        </div>'''

    if img_mass_uri:
        massbild_html = f'<img src="{img_mass_uri}" style="max-width:100%;max-height:80px;object-fit:contain;" alt="Maßzeichnung">'
    else:
        fallback_path = img_mass_fallback or bild_pfade.get("massgrafik", "")
        massbild_html = f'''
        <div class="iph">
          <i class="ti ti-ruler-2" style="font-size:18px;"></i>
          <div class="ilbl">Maßzeichnung mit Bemaßung a, b</div>
          <div class="ipath">{fallback_path}</div>
        </div>'''

    # ── Logo HTML ────────────────────────────────────────────────────────────
    if logo_img:
        logo_html = f'<img src="{logo_img}" style="height:22px;display:block;margin-top:2px;" alt="{logo_key}">'
    else:
        logo_html = f'<span style="color:#fff;font-size:9px;font-weight:600;">{logo_key or "—"}</span>'

    # ── Anwendung HTML ───────────────────────────────────────────────────────
    anwendung_html = ""
    if anwendung:
        anwendung_html = f'''
      <div>
        <div class="sec">Anwendung</div>
        <div class="hbox">{anwendung}</div>
      </div>'''

    # ── Pflegehinweis HTML ───────────────────────────────────────────────────
    care_html = ""
    if care:
        care_html = f'''
      <div class="sec">Pflegehinweise</div>
      <div class="hbox">{care}</div>'''

    # ── Belagshöhe HTML ──────────────────────────────────────────────────────
    belag_html = ""
    if show_belagshoehen:
        belag_html = f'''
      <div class="sec">Passende Belagshöhe (Maß a)</div>
      <table class="btbl">
        <thead><tr><td>Fliesenstärke</td><td>Profilhöhe</td></tr></thead>
        <tbody>
          {bh_rows_html}
        </tbody>
      </table>
      <div class="itag">Gilt für alle Winkel-Fliesenprofile · aktueller Artikel hervorgehoben</div>'''

    # ── Eigenschaften HTML ───────────────────────────────────────────────────
    eigen_html = ""
    if pictos:
        eigen_html = f'''
      <div class="sec" style="margin-top:12px;">Eigenschaften</div>
      <div class="picrow">
        {picto_html}
      </div>'''

    # ── Dokumente HTML ───────────────────────────────────────────────────────
    dok_html = ""
    if pdf_link:
        dok_html = f'''
      <div>
        <div class="sec">Dokumente</div>
        <div class="docl">
          <i class="ti ti-file-type-pdf"></i>
          <div>
            <div class="doc-name">Produktfolder {ag_name} DE</div>
            <div class="doc-path">{pdf_link}</div>
          </div>
        </div>
      </div>'''

    # ── VOLLSTÄNDIGES HTML ───────────────────────────────────────────────────
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Technisches Datenblatt · {bezeichnung} · {artnr}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@2.47.0/tabler-icons.min.css" rel="stylesheet">
<style>
/* ── Reset & Base ── */
*{{box-sizing:border-box;margin:0;padding:0;}}
body{{font-family:'Lexend',sans-serif;background:#fff;}}

/* ── A4 Page ── */
@page{{size:A4 portrait;margin:0;}}
.page{{width:210mm;min-height:297mm;display:flex;flex-direction:column;background:#fff;}}

/* ── Header ① Dunkelblau ── */
.hdr{{background:#0A2B40;padding:12px 24px;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:8px;}}
.logo-t{{color:#00C3FF;font-size:22px;font-weight:700;line-height:1;}}
.logo-r{{font-size:9px;font-weight:300;vertical-align:super;}}
.logo-sub{{color:#00C3FF;font-size:6.5px;font-weight:300;letter-spacing:4px;text-transform:uppercase;opacity:0.65;margin-top:2px;}}
.hdr-mid{{text-align:center;}}
.hdr-t{{color:#fff;font-size:13px;font-weight:700;letter-spacing:0.3px;}}
.hdr-st{{color:#00C3FF;font-size:7px;font-weight:300;letter-spacing:2px;text-transform:uppercase;margin-top:3px;opacity:0.9;}}
.hdr-r{{text-align:right;}}
.stand-l{{color:rgba(255,255,255,0.45);font-size:6px;font-weight:300;letter-spacing:1.5px;text-transform:uppercase;}}
.stand-v{{color:#fff;font-size:15px;font-weight:800;line-height:1.05;margin-top:1px;}}

/* ── Titelbalken ② Hellblau ── */
.titlebar{{background:#00C3FF;padding:12px 24px 10px;}}
.prod-name{{color:#0A2B40;font-size:17px;font-weight:800;line-height:1.2;}}
.breadcrumb{{color:#0A2B40;font-size:7.5px;font-weight:400;margin-top:4px;opacity:0.6;}}

/* ── Meta-Leiste ③ Dunkelblau ── */
.mbar{{background:#0A2B40;padding:9px 24px;display:grid;grid-template-columns:90px 170px 1fr auto;align-items:end;gap:0;}}
.mi{{display:flex;flex-direction:column;gap:2px;}}
.ml{{color:rgba(0,195,255,0.6);font-size:6px;font-weight:500;letter-spacing:1.8px;text-transform:uppercase;}}
.mv{{color:#fff;font-size:10px;font-weight:600;}}
.mv-lg{{color:#fff;font-size:14px;font-weight:800;line-height:1;}}
.mv-xl{{color:#fff;font-size:13px;font-weight:800;}}
.sort-wrap{{display:flex;flex-direction:column;gap:3px;align-items:flex-end;}}

/* ── Body ── */
.body{{display:grid;grid-template-columns:1fr 1fr;flex:1;}}
.col-l{{padding:14px 14px 14px 24px;border-right:0.5px solid #ebebeb;}}
.col-r{{padding:14px 24px 14px 14px;display:flex;flex-direction:column;gap:12px;}}

/* ── Sektionen ── */
.sec{{font-size:6.5px;font-weight:700;letter-spacing:2.5px;text-transform:uppercase;color:#0A2B40;margin-bottom:7px;padding-bottom:3px;border-bottom:1.5px solid #00C3FF;}}

/* ── Datentabellen ── */
.dtbl{{width:100%;border-collapse:collapse;margin-bottom:12px;}}
.dtbl tr{{border-bottom:0.5px solid #f0f0f0;}}
.dtbl tr:last-child{{border-bottom:none;}}
.dtbl td{{padding:3px 0;font-size:9px;vertical-align:middle;}}
.dtbl .lbl{{color:#888;font-weight:400;width:53%;}}
.dtbl .val{{color:#0A2B40;font-weight:600;text-align:right;}}
.dtbl .vb{{color:#0A2B40;font-weight:800;text-align:right;}}

/* ── Belagshöhe ── */
.btbl{{width:100%;border-collapse:collapse;font-size:8.5px;margin-bottom:3px;}}
.btbl thead tr{{background:#0A2B40;}}
.btbl thead td{{color:#00C3FF;font-weight:600;padding:4px 8px;font-size:7px;}}
.btbl thead td:last-child{{text-align:right;}}
.btbl tbody td{{padding:3px 8px;color:#555;border-bottom:0.5px solid #f0f0f0;}}
.btbl tbody tr:nth-child(even) td{{background:#f7fbff;}}
.btbl tbody tr.hl td{{background:#d4eeff;color:#0A2B40;font-weight:800;}}
.btbl tbody td:last-child{{text-align:right;}}

/* ── Info-Boxen ── */
.hbox{{background:#edf6ff;border-left:2.5px solid #00C3FF;padding:7px 10px;font-size:8.5px;color:#0A2B40;line-height:1.6;border-radius:0 3px 3px 0;}}
.hbox b{{font-weight:700;}}

/* ── Piktogramme ── */
.picrow{{display:flex;gap:6px;flex-wrap:wrap;}}
.pic{{display:flex;align-items:center;gap:4px;font-size:8px;color:#0A2B40;font-weight:500;}}
.picd{{width:8px;height:8px;border-radius:50%;background:#00C3FF;flex-shrink:0;}}

/* ── Bildboxen ── */
.imgbox{{background:#f6f7f9;border:0.5px solid #e0e0e0;border-radius:3px;display:flex;align-items:center;justify-content:center;padding:10px 8px;}}
.iph{{display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center;}}
.iph i{{font-size:22px;color:#00C3FF;opacity:0.3;}}
.ilbl{{font-size:7.5px;color:#bbb;line-height:1.4;}}
.ipath{{font-size:6.5px;font-family:monospace;color:#aec6d8;background:#eef2f6;padding:2px 5px;border-radius:2px;line-height:1.5;margin-top:2px;}}

/* ── Dokumente ── */
.docl{{display:flex;align-items:flex-start;gap:7px;padding:3px 0;}}
.docl i{{font-size:15px;color:#00C3FF;flex-shrink:0;margin-top:1px;}}
.doc-name{{font-size:8.5px;font-weight:600;color:#0A2B40;}}
.doc-path{{font-size:6.5px;color:#bbb;font-family:monospace;margin-top:1px;}}

/* ── Footer ── */
.footer{{background:#0A2B40;padding:7px 24px;display:flex;align-items:center;justify-content:space-between;margin-top:auto;}}
.ftext{{color:rgba(255,255,255,0.38);font-size:6.5px;font-weight:300;}}
.ftext a{{color:rgba(0,195,255,0.6);text-decoration:none;}}
.fright{{color:rgba(255,255,255,0.22);font-size:6.5px;white-space:nowrap;}}
.itag{{font-size:6.5px;color:#bbb;font-style:italic;margin-top:3px;}}

/* ── Druck ── */
@media print{{
  body{{-webkit-print-color-adjust:exact;print-color-adjust:exact;}}
  .page{{page-break-after:always;}}
}}
</style>
</head>
<body>
<div class="page">

  <!-- ① HEADER -->
  <div class="hdr">
    <div>
      <div class="logo-t">alfer<span class="logo-r">®</span></div>
      <div class="logo-sub">aluminium</div>
    </div>
    <div class="hdr-mid">
      <div class="hdr-t">Technisches Datenblatt</div>
      <div class="hdr-st">Produkt-Information · {ag_name}</div>
    </div>
    <div class="hdr-r">
      <div class="stand-l">Stand</div>
      <div class="stand-v">2025 · DE</div>
    </div>
  </div>

  <!-- ② TITELBALKEN -->
  <div class="titlebar">
    <div class="prod-name">{bezeichnung}</div>
    <div class="breadcrumb">{bc_html}</div>
  </div>

  <!-- ③ META-LEISTE -->
  <div class="mbar">
    <div class="mi">
      <div class="ml">Art.-Nr.</div>
      <div class="mv-lg">{artnr}</div>
    </div>
    <div class="mi">
      <div class="ml">EAN</div>
      <div class="mv">{ean}</div>
    </div>
    <div class="mi">
      <div class="ml">Produktgruppe</div>
      <div class="mv-xl">{ag_name}</div>
    </div>
    <div class="sort-wrap">
      <div class="ml">Sortiment</div>
      {logo_html}
    </div>
  </div>

  <!-- BODY -->
  <div class="body">

    <!-- LINKE SPALTE -->
    <div class="col-l">

      <div class="sec">Technische Daten</div>
      <table class="dtbl">
        {tech_rows_html}
      </table>

      {belag_html}

      <div class="sec" style="margin-top:12px;">Verpackung</div>
      <table class="dtbl">
        {verk_rows_html}
      </table>

      {care_html}

      {eigen_html}

    </div>

    <!-- RECHTE SPALTE -->
    <div class="col-r">

      <div>
        <div class="sec">Produktbild</div>
        <div class="imgbox" style="min-height:115px;">
          {produktbild_html}
        </div>
        <div style="height:6px;"></div>
        <div class="imgbox" style="min-height:82px;">
          {massbild_html}
        </div>
      </div>

      {anwendung_html}

      {dok_html}

    </div>
  </div>

  <!-- FOOTER -->
  <div class="footer">
    <div class="ftext">
      alfer aluminium GmbH · Industriestraße 7 · D-79793 Wutöschingen-Horheim
      &nbsp;|&nbsp; +49 7746 9201-0 &nbsp;|&nbsp; info@alfer.com &nbsp;|&nbsp; www.alfer.com
    </div>
    <div class="fright">{artnr} · Rev. 1.0</div>
  </div>

</div>
</body>
</html>"""
    return html


def main():
    parser = argparse.ArgumentParser(description="alfer Artikel-JSON → HTML Datenblatt")
    parser.add_argument("--data",       help="Einzelne JSON-Datei")
    parser.add_argument("--data-dir",   help="Verzeichnis mit JSON-Dateien (Batch)")
    parser.add_argument("--output",     help="Ausgabe HTML-Datei (Einzel)")
    parser.add_argument("--output-dir", default="./html", help="Ausgabeverzeichnis (Batch)")
    parser.add_argument("--lang",       default="de", help="Sprache: de, en, fr, it, es, pt")
    args = parser.parse_args()

    logos = load_logos()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = []
    if args.data:
        files = [Path(args.data)]
    elif args.data_dir:
        files = sorted(Path(args.data_dir).glob("artikel_*.json"))
    else:
        print("FEHLER: --data oder --data-dir angeben.")
        return

    for json_path in files:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        html = render_html(data, lang=args.lang, logos=logos)
        artnr = data.get("artnr") or "unbekannt"

        if args.output and len(files) == 1:
            out_path = Path(args.output)
        else:
            out_path = out_dir / f"datenblatt_{artnr}_{args.lang}.html"

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  ✓ {out_path}")

    print(f"\n✓ {len(files)} HTML-Datei(en) generiert.")


if __name__ == "__main__":
    main()
