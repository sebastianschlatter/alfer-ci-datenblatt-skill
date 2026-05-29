# Pflegehinweis-Textbausteine je Materialtyp

Diese Textbausteine werden automatisch anhand von `de#A_PIM_Material` ausgewählt.
Sie können hier jederzeit angepasst oder ergänzt werden.

## Zuordnungs-Logik

```python
def get_care_text(material: str, lang: str = "de") -> str | None:
    """
    Gibt den passenden Pflegehinweis zurück.
    material: Wert aus de#A_PIM_Material, z.B. "Edelstahl V2A"
    lang: Sprachcode, z.B. "de", "en"
    Gibt None zurück wenn kein Baustein hinterlegt → Feld wird nicht gerendert.
    """
    material_upper = str(material).upper()
    for key, texts in CARE_TEXTS.items():
        if key in material_upper:
            return texts.get(lang)
    return None
```

---

## Textbausteine

### Edelstahl V2A / Edelstahl V4A
**Erkennungsmerkmal:** `"EDELSTAHL"` im Material-Feld

```python
"EDELSTAHL": {
    "de": (
        "Reinigung mit chlorfreien, haushaltsüblichen Reinigungsmitteln oder "
        "alkoholischen Lösemitteln wie Spiritus oder Aceton. "
        "Kein Kontakt mit Salzsäure oder anderen Chlorverbindungen — "
        "es besteht Korrosionsgefahr. Eisenpartikel von Werkzeugen oder "
        "Gerüsten sofort entfernen."
    ),
    "en": (
        "Clean with chlorine-free household cleaners or alcoholic solvents "
        "such as methylated spirits or acetone. "
        "Avoid contact with hydrochloric acid or other chlorine compounds — "
        "risk of corrosion. Remove iron particles from tools or scaffolding immediately."
    ),
}
```

### Aluminium / Aluminium eloxiert
**Erkennungsmerkmal:** `"ALUMINIUM"` oder `"ALU"` im Material-Feld

```python
"ALUMINIUM": {
    "de": (
        "Reinigung mit milden, pH-neutralen Reinigungsmitteln und klarem Wasser. "
        "Keine aggressiven Säuren oder Laugen verwenden. "
        "Eloxierte Oberflächen nicht mit Scheuermitteln behandeln. "
        "Nach der Reinigung gründlich abspülen und trocknen."
    ),
    "en": (
        "Clean with mild, pH-neutral detergents and clean water. "
        "Do not use aggressive acids or alkalis. "
        "Do not treat anodised surfaces with abrasives. "
        "Rinse thoroughly and dry after cleaning."
    ),
}
```

### PVC / Kunststoff
**Erkennungsmerkmal:** `"PVC"` oder `"KUNSTSTOFF"` im Material-Feld

```python
"PVC": {
    "de": (
        "Reinigung mit haushaltsüblichen, lösemittelfreien Reinigungsmitteln. "
        "Keine organischen Lösemittel (Aceton, Benzin) verwenden — "
        "diese können die Oberfläche angreifen. "
        "UV-Beständigkeit gemäß Produktspezifikation beachten."
    ),
    "en": (
        "Clean with standard household, solvent-free cleaners. "
        "Do not use organic solvents (acetone, benzene) — "
        "these may damage the surface. "
        "Note UV resistance according to product specification."
    ),
}
```

### Messing
**Erkennungsmerkmal:** `"MESSING"` im Material-Feld

```python
"MESSING": {
    "de": (
        "Reinigung mit milden Reinigungsmitteln und weichem Tuch. "
        "Keine abrasiven Mittel oder Stahlwolle verwenden. "
        "Für polierten Messing: Messingpolitur zur Auffrischung empfohlen. "
        "Anlaufschutz durch regelmäßige Pflege erhalten."
    ),
    "en": (
        "Clean with mild detergents and a soft cloth. "
        "Do not use abrasive agents or steel wool. "
        "For polished brass: brass polish recommended for restoration. "
        "Maintain tarnish protection through regular care."
    ),
}
```

### Zink / Verzinkt
**Erkennungsmerkmal:** `"ZINK"` oder `"VERZINKT"` im Material-Feld

```python
"ZINK": {
    "de": (
        "Reinigung mit klarem Wasser und weichem Tuch. "
        "Keine säurehaltigen oder stark alkalischen Reinigungsmittel verwenden. "
        "Weißrostbildung durch gute Belüftung und Trockenhaltung vermeiden."
    ),
    "en": (
        "Clean with clean water and a soft cloth. "
        "Do not use acidic or strongly alkaline cleaners. "
        "Prevent white rust formation by ensuring good ventilation and keeping dry."
    ),
}
```

---

## Noch nicht hinterlegt

Die folgenden Materialien kommen im PIM vor, haben aber noch keinen Textbaustein.
Bitte ergänzen sobald verfügbar:

- [ ] Stahl (unbeschichtet)
- [ ] Stahl (pulverbeschichtet)
- [ ] Glas
- [ ] Holz / Holzverbund
- [ ] Gummi / EPDM
- [ ] Verbundwerkstoff

---

## Anpassungshinweis

Diese Datei kann jederzeit ohne Programmierkenntnisse bearbeitet werden.
Neue Materialien einfach nach dem obigen Muster ergänzen.
Das Erkennungsmerkmal (KEY) muss in Großbuchstaben im Material-Feld enthalten sein.
