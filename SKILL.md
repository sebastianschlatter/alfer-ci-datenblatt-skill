---
name: alfer-datenblatt-generator
description: >
  Erstellt technische Produktdatenblätter (PDF, A4) für alfer aluminium GmbH
  im Corporate Design. Wird ausgelöst wenn der Nutzer ein Datenblatt, einen
  Produktsteckbrief, eine technische Produktinfo oder ein PDF für Artikel aus
  der alfer PIM-Excel erstellen möchte. Importiert die Excel-Datei
  (Datenexport_Pe_Artikel_Attribute_Bilder), liest die Artikeldaten aus und
  generiert für jeden gewählten Artikel ein print-ready PDF im alfer CI-Layout
  (Dunkelblau / Hellblau / Dunkelblau Farbstruktur, Lexend-Schrift,
  Orditech®/combitech® Logos automatisch aus Marke-Feld). Unterstützt
  Einzelexport und Batch-Export (1–20 Artikel). Sprache DE (EN/FR/IT/ES/PT
  folgen). Immer verwenden wenn Artikeldatenblätter, technische PDFs oder
  Produktinformationen für alfer-Artikel erstellt werden sollen.
---

# alfer Technisches Datenblatt Generator

Generiert druckfertige A4-PDFs im alfer Corporate Design aus der PIM-Excel.

## Schnellstart

1. Excel einlesen → `scripts/read_excel.py`
2. Artikel auswählen (Einzeln oder Batch)
3. HTML-Template befüllen → `scripts/generate_html.py`
4. PDF exportieren → `scripts/export_pdf.py`

Lies bei Bedarf die Detaildokumentation in `references/`:
- `field_mapping.md` — Welche Excel-Spalte → welches Datenblatt-Feld
- `material_care.md` — Pflegehinweis-Textbausteine je Materialtyp
- `layout_spec.md` — CI-Farben, Typografie, Abmessungen

---

## Workflow

### Schritt 1 — Excel einlesen

```bash
python scripts/read_excel.py \
  --input "Datenexport_Pe_Artikel_Attribute_Bilder_2025-22.xlsx" \
  --artnr 70284
```

Gibt einen JSON-Datensatz für den Artikel zurück. Für Batch:
```bash
python scripts/read_excel.py --input "..." --all --filter-active
```

### Schritt 2 — HTML generieren

```bash
python scripts/generate_html.py \
  --data artikel_70284.json \
  --output datenblatt_70284.html \
  --lang de
```

### Schritt 3 — PDF exportieren

```bash
python scripts/export_pdf.py \
  --input datenblatt_70284.html \
  --output datenblatt_70284.pdf
```

Für Batch-Export (ZIP):
```bash
python scripts/export_pdf.py --batch --input-dir ./html/ --output-zip datenblaetter.zip
```

---

## Datenfelder — Mapping-Übersicht

| Datenblatt-Feld            | Excel-Spalte                        | Pflicht |
|----------------------------|-------------------------------------|---------|
| Artikelbezeichnung (Titel) | `de#A_PIM_PRINT_Artikel_Bezeichnung`| ja      |
| Breadcrumb                 | `PFAD` (aufgeteilt)                 | ja      |
| Art.-Nr.                   | `EXTERNAL KEY`                      | ja      |
| EAN                        | `A_PIM_EAN`                         | ja      |
| Produktgruppe              | `de#A_PIM_OXID_Artikelgruppe_Bezeichnung` | ja |
| Sortimentslogo             | `de#A_PIM_Marke` → Logo-Mapping     | ja      |
| Typ                        | `de#A_PIM_Typ`                      | nein    |
| Material                   | `de#A_PIM_Material`                 | ja      |
| Oberfläche                 | `A_PIM_PIC_MATERIAL_FLS`            | nein    |
| Farbe                      | `de#A_PIM_Farbe`                    | nein    |
| Länge                      | `A_PIM_Laenge`                      | nein    |
| Maß a                      | `A_PIM_Mass_a`                      | nein    |
| Maß b                      | `A_PIM_Mass_b`                      | nein    |
| Stärke / Materialstärke    | `A_PIM_Staerke` / `A_PIM_Materialstaerke` | nein |
| Belastung                  | `A_PIM_Belastung`                   | nein    |
| Verkaufseinheit            | `A_PIM_Verkaufseinheit`             | nein    |
| Verpackung                 | `de#A_PIM_Verpackung`               | nein    |
| Nettogewicht               | `A_PIM_Nettogewicht`                | nein    |
| Anwendung                  | `de#A_PIM_FLS_Anwendung`            | nein    |
| Pflegehinweis              | Textbaustein je Material (s. material_care.md) | nein |
| Eigenschaften / Pictos     | `A_PIM_PIC` (Dateinamen parsen)     | nein    |
| Produktfoto Pfad           | `A_PIM_OXPIC` → EAN_Produktbilder  | nein    |
| Maßzeichnung Pfad          | EAN aus Artikel → EAN_Produktgrafik | nein    |
| Produktfolder              | `de#A_PIM_PDF_DATENBLATT`           | nein    |

**Regel:** Felder ohne Wert (NaN / leer) werden im PDF **nicht gerendert** —
die Zeile in der Tabelle entfällt automatisch.

---

## Sortimentslogo-Logik

Das Sortimentslogo wird automatisch aus dem Feld `de#A_PIM_Marke` bestimmt:

```python
LOGO_MAP = {
    "ORDITECH":   "orditech",
    "COMBITECH":  "combitech",
    "ELEMENT":    "element",
    "COAXIS":     "coaxis",
    "CLIPSTECH":  "clipstech",
}

def get_logo(marke_field: str) -> str:
    """Gibt den Logo-Key zurück. Marke-Feld enthält pipe-getrennte Werte."""
    if not marke_field or str(marke_field) == 'nan':
        return None
    parts = str(marke_field).upper().split("|")
    for key in LOGO_MAP:
        if any(key in p for p in parts):
            return LOGO_MAP[key]
    return None
```

Logo-Dateien liegen in `assets/logos_b64.json` als base64-kodierte SVGs.
Beim HTML-Rendering werden sie als `data:image/svg+xml;base64,...` inline eingebettet.

---

## Bildpfade

```python
BASE_PRODUKTBILD   = r"\\pim01\Anlagen\EAN_Produktbilder"
BASE_PRODUKTGRAFIK = r"\\pim01\Anlagen\EAN_Produktgrafik"

def get_image_paths(ean: str) -> dict:
    return {
        "produktbild":   f"{BASE_PRODUKTBILD}\\{ean}.jpg",
        "massgrafik":    f"{BASE_PRODUKTGRAFIK}\\{ean}.jpg",
    }
```

Da die Pfade auf einem lokalen Netzlaufwerk liegen, prüft das Skript beim
Rendern ob die Datei existiert:
- Datei gefunden → Bild wird als base64 eingebettet
- Datei nicht gefunden → Platzhalter-Box mit Pfadangabe wird gerendert

---

## Belagshöhen-Tabelle

Die Tabelle ist **statisch** (gilt für alle Winkel-Fliesenprofile) und wird
immer angezeigt wenn `A_PIM_Belagshoehe_min` oder `A_PIM_Belagshoehe_max`
einen Wert hat. Die aktuelle Profilhöhe (`A_PIM_Mass_a`) wird in der Tabelle
**hervorgehoben**.

```python
BELAGSHOEHEN = [
    (3.0,  4.5,  4.5),
    (5.0,  6.0,  6.0),
    (7.0,  8.0,  8.0),
    (9.0,  10.0, 10.0),
    (11.0, 12.5, 12.5),
    (13.0, 15.0, 15.0),
]

def get_active_row(mass_a_str: str) -> float | None:
    """Parst '10 mm' → 10.0 und gibt den passenden Zeilenwert zurück."""
    try:
        return float(str(mass_a_str).replace("mm","").strip())
    except:
        return None
```

---

## Belastungs-Logik

Das Feld `A_PIM_Belastung` wird **nur angezeigt wenn ein Wert vorhanden** ist.
Es wird **nie** ein Wert aus anderen Quellen (z.B. PDF-Referenzdokumente)
übernommen. Fliesen-Profile haben i.d.R. keinen getesteten Belastungswert.

---

## CI-Design — Farbstruktur

```
① Dunkelblau  #0A2B40  — Header (alfer Logo · Titel · Stand)
② Hellblau    #00C3FF  — Titelbalken (Produktname · Breadcrumb)
③ Dunkelblau  #0A2B40  — Meta-Leiste (Art.-Nr. · EAN · Produktgruppe · Logo)
   Weiß       #FFFFFF  — Body (Technische Daten · Bilder · Anwendung)
① Dunkelblau  #0A2B40  — Footer (Adresse · Rev.)
```

Schriftart: **Lexend** (Google Fonts)
Gewichte: 300 (Light), 400 (Regular), 600 (SemiBold), 700 (Bold), 800 (ExtraBold)

Hellblauer Akzent `#00C3FF` wird verwendet für:
- Sektions-Titel Unterstrich (1.5px)
- Tabellen-Header Hintergrund (Belagshöhe)
- Piktogramm-Punkte
- Link-Farbe im Footer
- Icon-Farben

---

## Ausgabe-Format

- **Format:** A4 (210 × 297 mm)
- **Auflösung:** 150 dpi (Web-Preview) / 300 dpi (Druck)
- **Dateiname:** `datenblatt_{ARTNR}_{LANG}.pdf` z.B. `datenblatt_70284_de.pdf`
- **Sprachen:** DE primär; Felder mit `de#`-Prefix. Für EN alle `de#` → `en#`

---

## Abhängigkeiten

```
pandas>=2.0          # Excel einlesen
openpyxl>=3.1        # xlsx-Support für pandas
jinja2>=3.1          # HTML-Template-Engine
weasyprint>=60       # HTML → PDF Konvertierung
Pillow>=10           # Bildverarbeitung / base64-Einbettung
```

Installation:
```bash
pip install pandas openpyxl jinja2 weasyprint Pillow
```

> **Hinweis WeasyPrint:** Benötigt system-seitig `libpango` und `libcairo`.
> Auf Windows: GTK3 Runtime installieren (s. weasyprint.readthedocs.io).
> Alternative: `pdfkit` + `wkhtmltopdf` (einfachere Windows-Installation).

---

## Erweiterungen (geplant)

- [ ] Pflegehinweis-Textbausteine je Materialtyp (Edelstahl, Alu, PVC, …) → `references/material_care.md`
- [ ] Mehrsprachige Ausgabe (EN / FR / IT / ES / PT) — alle Felder schon in Excel vorhanden
- [ ] Crossselling-Sektion (optional, deaktiviert bis Datensatz vollständig)
- [ ] Orditech® Übersortimentslogo austauschbar über `assets/logos_b64.json`
- [ ] Batch-Export 500–6000 Artikel mit Fortschrittsanzeige
