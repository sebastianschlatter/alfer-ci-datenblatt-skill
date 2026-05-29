# Layout-Spezifikation — alfer Technisches Datenblatt

## Format & Abmessungen

| Eigenschaft     | Wert                        |
|-----------------|-----------------------------|
| Format          | A4 Hochformat               |
| Breite          | 210 mm                      |
| Höhe            | 297 mm                      |
| Ränder          | 0 mm (Layout bis zum Rand)  |
| Auflösung Druck | 300 dpi                     |
| Auflösung Web   | 150 dpi                     |

---

## Farbpalette

| Name            | HEX       | RGB            | Verwendung                              |
|-----------------|-----------|----------------|-----------------------------------------|
| alfer Dunkelblau| `#0A2B40` | 10, 43, 64     | Header, Meta-Leiste, Footer, Tabellen-Header |
| alfer Hellblau  | `#00C3FF` | 0, 195, 255    | Titelbalken, Akzentfarben, Links        |
| Weiß            | `#FFFFFF` | 255, 255, 255  | Body-Hintergrund, Text auf Dunkelblau   |
| Textgrau        | `#888888` | 136, 136, 136  | Label-Spalte in Datentabellen           |
| Trennlinie      | `#F0F0F0` | 240, 240, 240  | Tabellenzeilen-Trenner                  |
| Highlight-Bg    | `#D4EEFF` | 212, 238, 255  | Hervorgehobene Tabellenzeile            |
| Info-Box Bg     | `#EDF6FF` | 237, 246, 255  | Anwendungs- und Pflegehinweis-Box       |

---

## Typografie

**Schriftart:** Lexend (Google Fonts)
Einbinden via: `@import url('https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700;800&display=swap');`

| Element                  | Gewicht | Größe  | Farbe              |
|--------------------------|---------|--------|--------------------|
| alfer® Logo              | 700     | 22px   | `#00C3FF`          |
| ALUMINIUM Subtext        | 300     | 6.5px  | `#00C3FF` 65%      |
| Header-Titel             | 700     | 13px   | `#FFFFFF`          |
| Header-Untertitel        | 300     | 7px    | `#00C3FF` 90%      |
| STAND Wert               | 800     | 15px   | `#FFFFFF`          |
| Produktname (Titelbalken)| 800     | 17px   | `#0A2B40`          |
| Breadcrumb               | 400     | 7.5px  | `#0A2B40` 60%      |
| Meta Labels              | 500     | 6px    | `#00C3FF` 60%      |
| Meta Art.-Nr.            | 800     | 14px   | `#FFFFFF`          |
| Meta EAN / Produktgruppe | 600     | 10–13px| `#FFFFFF`          |
| Sektions-Titel           | 700     | 6.5px  | `#0A2B40`          |
| Tabelle Label            | 400     | 9px    | `#888888`          |
| Tabelle Wert             | 600     | 9px    | `#0A2B40`          |
| Tabelle Wert (fett)      | 800     | 9px    | `#0A2B40`          |
| Belagshöhe Header        | 600     | 7px    | `#00C3FF`          |
| Info-Box Text            | 400     | 8.5px  | `#0A2B40`          |
| Footer Adresse           | 300     | 6.5px  | `#FFFFFF` 38%      |
| Fußzeile Rev.            | 300     | 6.5px  | `#FFFFFF` 22%      |

---

## Struktur (von oben nach unten)

```
┌─────────────────────────────────────────────┐
│ ① HEADER  #0A2B40                          │  ~42px
│   alfer®        Technisches Datenblatt  STAND│
│   ALUMINIUM     PRODUKT-INFORMATION     2025·DE│
├─────────────────────────────────────────────┤
│ ② TITELBALKEN  #00C3FF                     │  ~38px
│   Winkel-Profil · Edelstahl V2A glänzend    │
│   Baustoffe › Fliesen-Profile › Winkel-Prof.│
├─────────────────────────────────────────────┤
│ ③ META-LEISTE  #0A2B40                     │  ~36px
│   ART.-NR.  EAN            PRODUKTGRUPPE  SORTIMENT│
│   70284    4001116702846  Fliesen-Profile [logo]│
├──────────────────────┬──────────────────────┤
│ ④ LINKE SPALTE       │ ⑤ RECHTE SPALTE      │
│   Technische Daten   │   Produktbild         │
│   Belagshöhe-Tabelle │   Maßzeichnung        │
│   Verpackung         │   Anwendung           │
│   Pflegehinweise     │   Dokumente           │
│   Eigenschaften      │                       │
├──────────────────────┴──────────────────────┤
│ ⑥ FOOTER  #0A2B40                          │  ~26px
│   alfer aluminium GmbH · Adresse · Kontakt  70284│
└─────────────────────────────────────────────┘
```

---

## Sektions-Trennlinien

Jede Sektionsüberschrift hat:
- `border-bottom: 1.5px solid #00C3FF`
- `padding-bottom: 3px`
- `margin-bottom: 7px`
- Text: UPPERCASE, letter-spacing: 2.5px

---

## Info-Box (Anwendung / Pflegehinweise)

```css
background:  #EDF6FF;
border-left: 2.5px solid #00C3FF;
padding:     7px 10px;
border-radius: 0 3px 3px 0;
font-size:   8.5px;
line-height: 1.6;
```

---

## Bildboxen

```css
background:    #F6F7F9;
border:        0.5px solid #E0E0E0;
border-radius: 3px;
min-height:    120px (Produktfoto) / 82px (Maßzeichnung)
```

---

## Sortimentslogos

Alle 5 Logos liegen als SVG in `assets/logos_b64.json`.

| Key        | Farbe   | Sortiment                    |
|------------|---------|------------------------------|
| orditech   | Gelb    | Baustoffe, Fliesen-Profile   |
| combitech  | Orange  | combitech®-System            |
| element    | Lila    | element System®              |
| coaxis     | Türkis  | coaxis®                      |
| clipstech  | Rot     | clipstech®                   |

Darstellungsgröße im Datenblatt: `height: 22px` (Meta-Leiste)
