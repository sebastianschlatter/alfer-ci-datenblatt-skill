# Excel → Datenblatt Feldmapping

## Identifikation
| Datenblatt          | Excel-Spalte                          | Beispielwert          |
|---------------------|---------------------------------------|-----------------------|
| Art.-Nr.            | `EXTERNAL KEY`                        | 70284                 |
| EAN                 | `A_PIM_EAN`                           | 4001116702846         |
| Internes ID         | `ID`                                  | 27180                 |
| Artikelgruppe-Nr.   | `A_PIM_Artikelgruppe_Nummer`          | AG_BS_22_12000        |

## Bezeichnungen
| Datenblatt               | Excel-Spalte (DE)                        |
|--------------------------|------------------------------------------|
| Produktname (Titelzeile) | `de#A_PIM_PRINT_Artikel_Bezeichnung`     |
| Produktname (Shop)       | `de#A_PIM_OXID_Artikel_Bezeichnung`      |
| Artikelgruppe (lesbar)   | `de#A_PIM_OXID_Artikelgruppe_Bezeichnung`|
| Breadcrumb               | `PFAD` (split auf ` > `, letzten 3 Teile)|
| Kategorie Print          | `A_PIM_PRINTACTIV_Kategorie`             |

## Technische Daten
| Datenblatt              | Excel-Spalte              | Einheit  |
|-------------------------|---------------------------|----------|
| Typ                     | `de#A_PIM_Typ`            | —        |
| Material                | `de#A_PIM_Material`       | —        |
| Oberfläche / Ausführung | `A_PIM_PIC_MATERIAL_FLS`  | —        |
| Farbe                   | `de#A_PIM_Farbe`          | —        |
| RAL-Farbe               | `A_PIM_RAL_Farbe`         | —        |
| Länge                   | `A_PIM_Laenge`            | m        |
| Länge min/max           | `A_PIM_Laenge_min_max`    | m        |
| Maß a                   | `A_PIM_Mass_a`            | mm       |
| Maß a min               | `A_PIM_Mass_a_min`        | mm       |
| Maß a max               | `A_PIM_Mass_a_max`        | mm       |
| Maß b                   | `A_PIM_Mass_b`            | mm       |
| Maß c                   | `A_PIM_Mass_c`            | mm       |
| Maß d                   | `A_PIM_Mass_d`            | mm       |
| Maß h                   | `A_PIM_Mass_h`            | mm       |
| Stärke                  | `A_PIM_Staerke`           | mm       |
| Stärke min              | `A_PIM_Staerke_min`       | mm       |
| Stärke max              | `A_PIM_Staerke_max`       | mm       |
| Materialstärke          | `A_PIM_Materialstaerke`   | mm       |
| Plattenst.              | `A_PIM_Plattenstaerke`    | mm       |
| Belagshöhe min          | `A_PIM_Belagshoehe_min`   | mm       |
| Belagshöhe max          | `A_PIM_Belagshoehe_max`   | mm       |
| Belastung               | `A_PIM_Belastung`         | N/mm²    |
| Belastung je Haken      | `A_PIM_Belastung_je_Haken`| kg       |
| Einbaumaß               | `A_PIM_Einbaumass`        | mm       |
| Gewicht                 | `A_PIM_Gewicht`           | kg       |

## Verpackung
| Datenblatt        | Excel-Spalte                    |
|-------------------|---------------------------------|
| Verkaufseinheit   | `A_PIM_Verkaufseinheit`         |
| VE-Code           | `A_PIM_Verkaufseinheitencode`   |
| Verpackung        | `de#A_PIM_Verpackung`           |
| Verpackungseinheit| `de#A_PIM_Verpackungseinheit`   |
| Nettogewicht      | `A_PIM_Nettogewicht`            |

## Texte & Anwendung
| Datenblatt     | Excel-Spalte (DE)              |
|----------------|--------------------------------|
| Anwendung      | `de#A_PIM_FLS_Anwendung`       |
| Inhalt         | `de#A_PIM_Inhalt`              |
| Variante       | `de#A_PIM_Variante`            |
| Marke          | `de#A_PIM_Marke`               |

## Bilder & Assets
| Datenblatt          | Excel-Spalte / Pfad-Regel                             |
|---------------------|-------------------------------------------------------|
| Produktfoto         | `\\pim01\Anlagen\EAN_Produktbilder\{EAN}.jpg`        |
| Maßzeichnung        | `\\pim01\Anlagen\EAN_Produktgrafik\{EAN}.jpg`        |
| Print-Bild (intern) | `A_PIM_PRINT_Bild`                                    |
| OXID-Bild           | `A_PIM_OXPIC`                                         |
| Piktogramme         | `A_PIM_PIC` (pipe-getrennte Dateinamen)               |
| Artikelgruppe-Grafik| `A_PIM_PRINT_Artikelgruppe_Grafik`                    |

## Dokumente
| Datenblatt          | Excel-Spalte            |
|---------------------|-------------------------|
| Produktfolder DE    | `de#A_PIM_PDF_DATENBLATT`|
| Produktfolder EN    | `en#A_PIM_PDF_DATENBLATT`|
| Ausschreibungstext  | `de#A_PIM_PDF_AUSSCHREIBUNGSTEXT` |

## Sortimentslogo — Mapping
```python
# Feld: de#A_PIM_Marke — Beispiel: "ALFER|ALFERFIX|ROSTFREI"
LOGO_MAP = {
    "ORDITECH":  "orditech",   # gelb  — Fliesen-Profile, Baustoffe
    "COMBITECH": "combitech",  # orange — combitech®-System
    "ELEMENT":   "element",    # lila  — element System®
    "COAXIS":    "coaxis",     # türkis — coaxis®
    "CLIPSTECH": "clipstech",  # rot   — clipstech®
}
```

## Mehrsprachigkeit
Alle sprachspezifischen Felder folgen dem Schema `{lang}#A_PIM_...`:
- `de#` Deutsch (primär)
- `en#` Englisch
- `fr#` Französisch
- `it#` Italienisch
- `es#` Spanisch
- `pt#` Portugiesisch

Beim Generieren einfach das Sprachpräfix tauschen.
Felder ohne Sprachpräfix (z.B. `A_PIM_EAN`) sind sprachneutral.
