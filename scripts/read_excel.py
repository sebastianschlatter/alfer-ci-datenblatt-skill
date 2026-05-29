"""
read_excel.py — Liest Artikeldaten aus der alfer PIM-Excel.

Verwendung:
  python read_excel.py --input "Datenexport_Pe_Artikel_Attribute_Bilder_2025-22.xlsx" --artnr 70284
  python read_excel.py --input "..." --all --filter-active
  python read_excel.py --input "..." --artnr 70284 71000 72500

Ausgabe: JSON-Datei(en) mit allen Artikelfeldern, bereinigt und normalisiert.
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

LANG = "de"

# ── Feldmapping: Ausgabeschlüssel → Excel-Spaltenname ──────────────────────
FIELD_MAP = {
    # Identifikation
    "artnr":           "EXTERNAL KEY",
    "ean":             "A_PIM_EAN",
    "id":              "ID",
    "artikelgruppe_nr":"A_PIM_Artikelgruppe_Nummer",

    # Bezeichnungen
    "bezeichnung_print":    f"{LANG}#A_PIM_PRINT_Artikel_Bezeichnung",
    "bezeichnung_shop":     f"{LANG}#A_PIM_OXID_Artikel_Bezeichnung",
    "artikelgruppe_name":   f"{LANG}#A_PIM_OXID_Artikelgruppe_Bezeichnung",
    "pfad":                 "PFAD",
    "kategorie_print":      "A_PIM_PRINTACTIV_Kategorie",

    # Technische Daten
    "typ":             f"{LANG}#A_PIM_Typ",
    "material":        f"{LANG}#A_PIM_Material",
    "material_icon":   "A_PIM_PIC_MATERIAL_FLS",
    "farbe":           f"{LANG}#A_PIM_Farbe",
    "farbe_profil":    f"{LANG}#A_PIM_Farbe_Profil",
    "ral_farbe":       "A_PIM_RAL_Farbe",
    "laenge":          "A_PIM_Laenge",
    "laenge_min_max":  "A_PIM_Laenge_min_max",
    "mass_a":          "A_PIM_Mass_a",
    "mass_a_min":      "A_PIM_Mass_a_min",
    "mass_a_max":      "A_PIM_Mass_a_max",
    "mass_b":          "A_PIM_Mass_b",
    "mass_c":          "A_PIM_Mass_c",
    "mass_d":          "A_PIM_Mass_d",
    "mass_h":          "A_PIM_Mass_h",
    "staerke":         "A_PIM_Staerke",
    "staerke_min":     "A_PIM_Staerke_min",
    "staerke_max":     "A_PIM_Staerke_max",
    "materialstaerke": "A_PIM_Materialstaerke",
    "plattenstaerke":  "A_PIM_Plattenstaerke",
    "belagshoehe_min": "A_PIM_Belagshoehe_min",
    "belagshoehe_max": "A_PIM_Belagshoehe_max",
    "belastung":       "A_PIM_Belastung",
    "belastung_haken": "A_PIM_Belastung_je_Haken",
    "einbaumass":      "A_PIM_Einbaumass",
    "gewicht":         "A_PIM_Gewicht",

    # Verpackung
    "verkaufseinheit":    "A_PIM_Verkaufseinheit",
    "ve_code":            "A_PIM_Verkaufseinheitencode",
    "verpackung":         f"{LANG}#A_PIM_Verpackung",
    "verpackungseinheit": f"{LANG}#A_PIM_Verpackungseinheit",
    "nettogewicht":       "A_PIM_Nettogewicht",

    # Texte
    "anwendung":  f"{LANG}#A_PIM_FLS_Anwendung",
    "inhalt":     f"{LANG}#A_PIM_Inhalt",
    "variante":   f"{LANG}#A_PIM_Variante",
    "marke":      f"{LANG}#A_PIM_Marke",

    # Bilder & Assets
    "bild_print":   "A_PIM_PRINT_Bild",
    "bild_oxid":    "A_PIM_OXPIC",
    "piktogramme":  "A_PIM_PIC",

    # Dokumente
    "pdf_datenblatt":      f"{LANG}#A_PIM_PDF_DATENBLATT",
    "pdf_ausschreibung":   f"{LANG}#A_PIM_PDF_AUSSCHREIBUNGSTEXT",

    # Aktivierungsflags
    "print_aktiv":  "A_PIM_PRINTACTIV",
    "oxid_aktiv":   "A_PIM_OXACTIVE",
}

# Sortimentslogo-Mapping
LOGO_MAP = {
    "ORDITECH":  "orditech",
    "COMBITECH": "combitech",
    "ELEMENT":   "element",
    "COAXIS":    "coaxis",
    "CLIPSTECH": "clipstech",
}

# Belagshöhen-Tabelle (statisch, gilt für alle Winkel-Fliesenprofile)
BELAGSHOEHEN = [
    (3.0,  4.5,  4.5),
    (5.0,  6.0,  6.0),
    (7.0,  8.0,  8.0),
    (9.0,  10.0, 10.0),
    (11.0, 12.5, 12.5),
    (13.0, 15.0, 15.0),
]


def clean(val) -> str | None:
    """Normalisiert einen Zellwert — gibt None zurück wenn leer."""
    if val is None:
        return None
    s = str(val).strip()
    if s.lower() in ("nan", "none", "", "-", "–"):
        return None
    return s


def parse_breadcrumb(pfad: str | None) -> list[str]:
    """Parst 'Produkte > Baustoffe > Winkel-Profile' → ['Baustoffe', 'Winkel-Profile']"""
    if not pfad:
        return []
    parts = [p.strip() for p in pfad.split(">")]
    # Ersten Teil ("Produkte") überspringen, letzten 3 relevante nehmen
    relevant = [p for p in parts if p.lower() not in ("produkte", "products")]
    return relevant[-3:] if len(relevant) >= 3 else relevant


def get_logo(marke: str | None) -> str | None:
    if not marke:
        return None
    parts = marke.upper().split("|")
    for key, logo in LOGO_MAP.items():
        if any(key in p for p in parts):
            return logo
    return None


def get_belagshoehe_aktiv(mass_a: str | None) -> float | None:
    if not mass_a:
        return None
    try:
        return float(str(mass_a).replace("mm", "").replace(",", ".").strip())
    except (ValueError, TypeError):
        return None


def get_image_paths(ean: str | None) -> dict:
    if not ean:
        return {}
    return {
        "produktbild":  rf"\\pim01\Anlagen\EAN_Produktbilder\{ean}.jpg",
        "massgrafik":   rf"\\pim01\Anlagen\EAN_Produktgrafik\{ean}.jpg",
    }


def row_to_dict(row: pd.Series) -> dict:
    """Konvertiert eine Excel-Zeile in ein normalisiertes Artikel-Dict."""
    data = {}

    # Alle gemappten Felder auslesen
    for key, col in FIELD_MAP.items():
        if col in row.index:
            data[key] = clean(row[col])
        else:
            data[key] = None

    # Abgeleitete Felder
    data["breadcrumb"]    = parse_breadcrumb(data.get("pfad"))
    data["sortiment_logo"]= get_logo(data.get("marke"))
    data["bild_pfade"]    = get_image_paths(data.get("ean"))
    data["belagshoehe_aktiv"] = get_belagshoehe_aktiv(data.get("mass_a"))
    data["belagshoehen_tabelle"] = BELAGSHOEHEN

    # Piktogramme als Liste
    pik = data.get("piktogramme")
    if pik:
        data["piktogramme_liste"] = [p.strip() for p in pik.split("|") if p.strip()]
    else:
        data["piktogramme_liste"] = []

    return data


def load_excel(path: str) -> pd.DataFrame:
    print(f"Lese Excel: {path}")
    df = pd.read_excel(path, sheet_name="Sheet0", dtype=str)
    print(f"  → {len(df)} Artikel geladen, {len(df.columns)} Spalten")
    return df


def filter_by_artnr(df: pd.DataFrame, artnr_list: list[str]) -> pd.DataFrame:
    col = "EXTERNAL KEY"
    artnr_str = [str(a) for a in artnr_list]
    mask = df[col].astype(str).isin(artnr_str)
    result = df[mask]
    if result.empty:
        print(f"WARNUNG: Keine Artikel gefunden für {artnr_list}")
    return result


def filter_active(df: pd.DataFrame) -> pd.DataFrame:
    """Filtert nur PRINTACTIV=True Artikel."""
    col = "A_PIM_PRINTACTIV"
    if col not in df.columns:
        return df
    mask = df[col].astype(str).str.lower().isin(["true", "1", "yes"])
    result = df[mask]
    print(f"  → {len(result)} aktive Artikel (PRINTACTIV=True)")
    return result


def save_json(data: dict, output_dir: Path, artnr: str):
    out_path = output_dir / f"artikel_{artnr}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  ✓ Gespeichert: {out_path}")
    return out_path


def main():
    parser = argparse.ArgumentParser(description="alfer PIM Excel → JSON")
    parser.add_argument("--input",  required=True, help="Pfad zur Excel-Datei")
    parser.add_argument("--artnr",  nargs="+",     help="Artikelnummer(n), z.B. 70284 71000")
    parser.add_argument("--all",    action="store_true", help="Alle Artikel exportieren")
    parser.add_argument("--filter-active", action="store_true", help="Nur PRINTACTIV=True")
    parser.add_argument("--output-dir", default=".", help="Ausgabeverzeichnis für JSON")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = load_excel(args.input)

    if args.artnr:
        df = filter_by_artnr(df, args.artnr)
    elif args.all:
        if args.filter_active:
            df = filter_active(df)
    else:
        print("FEHLER: --artnr oder --all angeben.")
        sys.exit(1)

    if df.empty:
        print("Keine Artikel zum Verarbeiten.")
        sys.exit(1)

    results = []
    for _, row in df.iterrows():
        data = row_to_dict(row)
        artnr = data.get("artnr") or "unbekannt"
        out = save_json(data, output_dir, str(artnr))
        results.append(str(out))

    print(f"\n✓ {len(results)} Artikel exportiert.")
    return results


if __name__ == "__main__":
    main()
