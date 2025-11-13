import sys
from pathlib import Path
from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
MD_FILE = ROOT / "Document_Coordinateur.md"
OUTPUT_FILE = ROOT / "Document_Coordinateur.docx"


def add_code_block(document: Document, code_lines):
    if not code_lines:
        return
    paragraph = document.add_paragraph()
    run = paragraph.add_run("\n".join(code_lines))
    run.font.name = "Courier New"
    run.font.size = Pt(10)
    paragraph.style = "No Spacing"


def add_heading(document: Document, text: str, level: int):
    level = max(1, min(level, 4))
    document.add_heading(text.strip(), level=level)


def convert_markdown_to_docx(md_path: Path, output_path: Path):
    if not md_path.exists():
        raise FileNotFoundError(f"Fichier introuvable: {md_path}")

    lines = md_path.read_text(encoding="utf-8").splitlines()
    document = Document()
    document.core_properties.title = "Projet de Web Scraping Python"

    in_code_block = False
    code_lines = []

    for line in lines:
        stripped = line.strip()

        if line.startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                add_code_block(document, code_lines)
                in_code_block = False
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if not stripped:
            document.add_paragraph("")
            continue

        if stripped.startswith("#"):
            hash_count = 0
            for char in stripped:
                if char == "#":
                    hash_count += 1
                else:
                    break
            heading_text = stripped[hash_count:].strip()
            add_heading(document, heading_text, hash_count)
            continue

        if stripped.startswith(">"):
            paragraph = document.add_paragraph()
            run = paragraph.add_run(stripped.lstrip("> ").strip())
            run.italic = True
            continue

        # Numbered list detection (e.g., "1. Item")
        parts = stripped.split(".", 1)
        if parts[0].isdigit() and len(parts) > 1:
            document.add_paragraph(stripped, style="List Number")
            continue

        if stripped.startswith("- "):
            document.add_paragraph(stripped[2:].strip(), style="List Bullet")
            continue

        document.add_paragraph(line)

    if in_code_block:
        add_code_block(document, code_lines)

    appendix_items = [
        ("Interface principale", "docs/images/interface_principale.png", "Capture à insérer"),
        ("Historique des sessions", "docs/images/historique.png", "Capture à insérer"),
        ("Détails session", "docs/images/details_session.png", "Capture à insérer"),
        ("Paramétrage avancé", "docs/images/config_panel.png", "Capture à insérer"),
        ("Résultats JSON", "docs/images/json_view.png", "Capture à insérer"),
    ]

    if appendix_items:
        document.add_page_break()
        add_heading(document, "Annexe : Emplacements pour captures d’écran", level=2)
        for title, path, comment in appendix_items:
            document.add_paragraph(f"Titre : {title}")
            document.add_paragraph(f"Fichier attendu : {path}")
            document.add_paragraph(f"Commentaire : {comment}")
            document.add_paragraph("")

    document.save(output_path)
    return output_path


def main():
    try:
        output = convert_markdown_to_docx(MD_FILE, OUTPUT_FILE)
        print(f"Document généré: {output}")
    except Exception as exc:
        print(f"Erreur lors de la génération du document Word: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
