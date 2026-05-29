"""
export_pdf.py — Konvertiert HTML-Datenblätter in druckfertige A4-PDFs.

Voraussetzungen:
  pip install weasyprint
  (Windows: GTK3 Runtime — https://weasyprint.readthedocs.io/en/stable/install.html)

Verwendung:
  python export_pdf.py --input datenblatt_70284_de.html --output datenblatt_70284_de.pdf
  python export_pdf.py --batch --input-dir ./html/ --output-dir ./pdf/
  python export_pdf.py --batch --input-dir ./html/ --output-zip datenblaetter.zip
"""

import argparse
import os
import sys
import zipfile
from pathlib import Path


def check_weasyprint():
    try:
        import weasyprint
        return True
    except ImportError:
        print("WeasyPrint nicht installiert. Bitte ausführen:")
        print("  pip install weasyprint")
        print()
        print("Windows-Nutzer benötigen zusätzlich GTK3:")
        print("  https://weasyprint.readthedocs.io/en/stable/install.html")
        return False


def html_to_pdf(html_path: Path, pdf_path: Path) -> bool:
    """
    Konvertiert eine HTML-Datei in ein A4-PDF.
    Gibt True bei Erfolg zurück, False bei Fehler.
    """
    try:
        from weasyprint import HTML, CSS
        from weasyprint.text.fonts import FontConfiguration

        font_config = FontConfiguration()
        css = CSS(string="""
            @page {
                size: A4 portrait;
                margin: 0;
            }
            body {
                -webkit-print-color-adjust: exact;
                print-color-adjust: exact;
            }
        """, font_config=font_config)

        html_doc = HTML(filename=str(html_path))
        html_doc.write_pdf(
            str(pdf_path),
            stylesheets=[css],
            font_config=font_config,
            presentational_hints=True,
        )
        return True
    except Exception as e:
        print(f"  FEHLER bei {html_path.name}: {e}")
        return False


def export_single(html_path: Path, pdf_path: Path) -> bool:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"  Konvertiere: {html_path.name} → {pdf_path.name}")
    success = html_to_pdf(html_path, pdf_path)
    if success:
        size_kb = pdf_path.stat().st_size // 1024
        print(f"  ✓ {pdf_path} ({size_kb} KB)")
    return success


def export_batch(input_dir: Path, output_dir: Path, zip_path: Path | None = None) -> list[Path]:
    html_files = sorted(input_dir.glob("datenblatt_*.html"))
    if not html_files:
        print(f"Keine HTML-Dateien gefunden in: {input_dir}")
        return []

    print(f"Batch-Export: {len(html_files)} Dateien")
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = []
    errors = []

    for i, html_path in enumerate(html_files, 1):
        pdf_name = html_path.stem + ".pdf"
        pdf_path = output_dir / pdf_name
        print(f"[{i}/{len(html_files)}] ", end="")
        success = export_single(html_path, pdf_path)
        if success:
            pdf_files.append(pdf_path)
        else:
            errors.append(html_path.name)

    print(f"\n✓ {len(pdf_files)} PDFs erstellt, {len(errors)} Fehler")
    if errors:
        print("Fehler bei:", ", ".join(errors))

    if zip_path and pdf_files:
        print(f"\nErstelle ZIP: {zip_path}")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for pdf in pdf_files:
                zf.write(pdf, pdf.name)
        size_mb = zip_path.stat().st_size / (1024 * 1024)
        print(f"✓ ZIP erstellt: {zip_path} ({size_mb:.1f} MB, {len(pdf_files)} PDFs)")

    return pdf_files


def main():
    parser = argparse.ArgumentParser(description="alfer HTML → PDF Konvertierung")
    parser.add_argument("--input",      help="Einzelne HTML-Datei")
    parser.add_argument("--output",     help="Ausgabe PDF-Datei (Einzel)")
    parser.add_argument("--batch",      action="store_true", help="Batch-Modus")
    parser.add_argument("--input-dir",  default="./html",    help="Eingabe-Verzeichnis (Batch)")
    parser.add_argument("--output-dir", default="./pdf",     help="Ausgabe-Verzeichnis (Batch)")
    parser.add_argument("--output-zip", help="ZIP-Datei für Batch-Export")
    args = parser.parse_args()

    if not check_weasyprint():
        sys.exit(1)

    if args.batch:
        zip_path = Path(args.output_zip) if args.output_zip else None
        export_batch(
            input_dir=Path(args.input_dir),
            output_dir=Path(args.output_dir),
            zip_path=zip_path,
        )
    elif args.input:
        html_path = Path(args.input)
        if not html_path.exists():
            print(f"FEHLER: Datei nicht gefunden: {html_path}")
            sys.exit(1)
        pdf_path = Path(args.output) if args.output else html_path.with_suffix(".pdf")
        success = export_single(html_path, pdf_path)
        sys.exit(0 if success else 1)
    else:
        print("FEHLER: --input oder --batch angeben.")
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
