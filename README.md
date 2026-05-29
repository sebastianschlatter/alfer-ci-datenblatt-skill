# alfer Technisches Datenblatt Generator

Automatische Erstellung technischer Produktdatenblätter (A4-PDF) im alfer Corporate Design
aus der PIM-Excel-Exportdatei.

---

## Schnellstart

### 1. Abhängigkeiten installieren

```bash
pip install pandas openpyxl jinja2 weasyprint Pillow
```

> Windows: Für WeasyPrint zusätzlich GTK3 Runtime installieren
> → https://weasyprint.readthedocs.io/en/stable/install.html

### 2. Einzelnen Artikel exportieren

```bash
# Schritt 1: Artikeldaten aus Excel lesen
python scripts/read_excel.py \
  --input "Datenexport_Pe_Artikel_Attribute_Bilder_2025-22.xlsx" \
  --artnr 70284

# Schritt 2: HTML-Datenblatt generieren
python scripts/generate_html.py \
  --data artikel_70284.json \
  --output datenblatt_70284.html

# Schritt 3: PDF exportieren
python scripts/export_pdf.py \
  --input datenblatt_70284.html \
  --output datenblatt_70284_de.pdf
```

### 3. Mehrere Artikel auf einmal (Batch)

```bash
# Alle aktiven Artikel aus Excel lesen
python scripts/read_excel.py \
  --input "Datenexport_Pe_Artikel_Attribute_Bilder_2025-22.xlsx" \
  --all --filter-active \
  --output-dir ./json/

# HTML für alle generieren
python scripts/generate_html.py \
  --data-dir ./json/ \
  --output-dir ./html/

# PDFs erzeugen und als ZIP packen
python scripts/export_pdf.py \
  --batch \
  --input-dir ./html/ \
  --output-dir ./pdf/ \
  --output-zip datenblaetter_de.zip
```

---

## Dateistruktur

```
alfer-datenblatt-skill/
├── SKILL.md                    ← Claude Code Skill (Hauptdatei)
├── README.md                   ← Diese Datei
│
├── scripts/
│   ├── read_excel.py           ← Excel → JSON
│   ├── generate_html.py        ← JSON → HTML (Template + CI-Design)
│   └── export_pdf.py           ← HTML → PDF (A4, druckfertig)
│
├── references/
│   ├── field_mapping.md        ← Welche Excel-Spalte → welches Feld
│   ├── material_care.md        ← Pflegehinweis-Textbausteine je Material
│   └── layout_spec.md          ← CI-Farben, Typografie, Abmessungen
│
└── assets/
    └── logos_b64.json          ← Sortimentslogos als base64-SVG
                                   (orditech, combitech, element, coaxis, clipstech)
```

---

## Anpassungen — wo was geändert wird

| Was anpassen                    | Datei                              |
|---------------------------------|------------------------------------|
| Felder hinzufügen / entfernen   | `references/field_mapping.md`      |
|                                 | + `scripts/generate_html.py` (FIELD_MAP + render_html) |
| Pflegehinweis-Texte             | `references/material_care.md`      |
|                                 | + `scripts/generate_html.py` (CARE_TEXTS) |
| Farben / Layout                 | `references/layout_spec.md`        |
|                                 | + `scripts/generate_html.py` (CSS in render_html) |
| Belagshöhen-Tabelle             | `scripts/generate_html.py` (BELAGSHOEHEN) |
| Sortimentslogos                 | `assets/logos_b64.json`            |
|                                 | + `scripts/read_excel.py` (LOGO_MAP) |
| Bildpfade (Netzwerk)            | `scripts/read_excel.py` (get_image_paths) |
| Neue Sprache                    | `scripts/read_excel.py` (LANG)     |
|                                 | + `references/material_care.md` (neuen Sprachkey ergänzen) |

---

## Wichtige Regeln (aus Validierungsphase)

1. **Keine Werte erfinden** — Nur Felder aus der Excel werden angezeigt.
   Leere Felder (NaN) werden nicht gerendert.

2. **Belastung nur wenn vorhanden** — Feld `A_PIM_Belastung` wird nur
   angezeigt wenn ein Wert existiert. Fliesen-Profile haben i.d.R. keinen Wert.

3. **Bildpfade EAN-basiert** — Produktbild: `\\pim01\Anlagen\EAN_Produktbilder\{EAN}.jpg`
   Maßzeichnung: `\\pim01\Anlagen\EAN_Produktgrafik\{EAN}.jpg`

4. **Sortimentslogo automatisch** — Aus `de#A_PIM_Marke` Feld, nicht manuell.

5. **Maße nicht im Titelbalken** — Produktname ohne H/L-Angaben.
   Maße stehen in der Technische-Daten-Tabelle.

---

## CI-Design

| Bereich         | Farbe     |
|-----------------|-----------|
| Header          | `#0A2B40` Dunkelblau |
| Titelbalken     | `#00C3FF` Hellblau   |
| Meta-Leiste     | `#0A2B40` Dunkelblau |
| Body            | `#FFFFFF` Weiß       |
| Footer          | `#0A2B40` Dunkelblau |
| Akzente         | `#00C3FF` Hellblau   |

Schriftart: **Lexend** (300 / 400 / 600 / 700 / 800)

---

## Erweiterungen (geplant)

- [ ] Mehrsprachige PDFs (EN / FR / IT / ES / PT)
- [ ] Pflegehinweis-Textbausteine für alle Materialtypen ergänzen
- [ ] Crossselling-Sektion (optional, aktuell deaktiviert)
- [ ] Web-App mit Drag & Drop Excel-Import (Phase 2)
- [ ] Batch 500–6000 Artikel mit Fortschrittsanzeige
